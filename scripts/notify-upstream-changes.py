#!/usr/bin/env python3
"""Optional notification wrapper for Halo core and plugin release detectors.

Pure Python 3 standard library (+ OS `osascript`/`notify-send` for desktop alerts,
and `curl -q -K -` for HTTPS webhooks). Silent when managed core and plugins are
up to date with zero errors; alerts on new releases, discovery errors, or Halo Store
HTML layout/parsing breakage.
"""
import argparse
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import urllib.parse
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
DEFAULT_SKILLS_ROOT = REPO_ROOT / 'skills'
BUNDLED_DETECTOR_PATH = SCRIPT_DIR / 'check-upstream-releases.py'
BUNDLED_CORE_DETECTOR_PATH = SCRIPT_DIR / 'check-halo-core-releases.py'
BUNDLED_HTTP_SAFE_PATH = DEFAULT_SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/_http_safe.py'

DEFAULT_WEBHOOK_ENV = 'HALO_NOTIFY_WEBHOOK'
WEBHOOK_FORMATS = ('json', 'bark', 'feishu', 'dingtalk', 'wecom', 'slack', 'discord')
CURL_META_PREFIX = '__CURL_META__\t'
_APPLESCRIPT_NOTIFY = (
    'on run argv\n'
    '  display notification (item 2 of argv) with title (item 1 of argv) subtitle (item 3 of argv)\n'
    'end run'
)
STORE_PARSE_HINTS = (
    'halo store', 'incomplete halo store', 'unverified halo store',
    'could not parse stable release', 'only pre-release versions found', 'pagination exceeds',
)


def _load_bundled_module(name: str, path: Path):
    if not path.is_file():
        raise RuntimeError(f'Unable to locate bundled module: {path}')
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _clean_text(value, max_len: int) -> str:
    collapsed = ' '.join(str(value or '').replace('\x00', '').replace('\r', ' ').replace('\n', ' ').split())
    return collapsed if len(collapsed) <= max_len else collapsed[: max(0, max_len - 1)].rstrip() + '…'


def _is_store_layout_error(err: dict) -> bool:
    msg = str(err.get('message') or '').lower()
    upstream = str(err.get('upstream') or '').lower()
    return any(hint in msg for hint in STORE_PARSE_HINTS) or (
        'www.halo.run/store/apps/' in upstream and any(k in msg for k in ('parse', 'http ', 'timeout'))
    )


def _validate_int_count(label: str, field: str, declared, actual: int) -> None:
    if declared is not None and (not isinstance(declared, int) or isinstance(declared, bool) or declared != actual):
        raise ValueError(f'{label} report mismatch: {field}={declared!r} != len({actual})')


def _validate_report_lists(report: dict):
    if not isinstance(report, dict):
        raise ValueError('plugin report must be a JSON object')
    updates, errors = report.get('updates'), report.get('errors')
    if not isinstance(updates, list) or not isinstance(errors, list):
        raise ValueError('plugin report must contain list fields `updates` and `errors`')
    _validate_int_count('plugin', 'updatesCount', report.get('updatesCount'), len(updates))
    declared_e = report.get('pluginErrorCount', report.get('errorCount'))
    _validate_int_count('plugin', 'errorCount', declared_e, len(errors))
    return updates, errors


def classify_report(report: dict) -> dict:
    """Validate and summarize plugin, standalone Halo core, or combined JSON reports."""
    if not isinstance(report, dict):
        raise ValueError('report must be a JSON object')
    is_standalone_core = 'totalCoreEditions' in report and 'coreUpdates' not in report and 'totalPlugins' not in report
    if is_standalone_core:
        core_updates, core_errors = report.get('updates'), report.get('errors')
        if not isinstance(core_updates, list) or not isinstance(core_errors, list):
            raise ValueError('core report must contain list fields `updates` and `errors`')
        _validate_int_count('core', 'coreUpdatesCount', report.get('coreUpdatesCount'), len(core_updates))
        _validate_int_count('core', 'errorCount', report.get('errorCount'), len(core_errors))
        updates, errors, core_checked = [], [], True
    else:
        updates, errors = _validate_report_lists(report)
        if 'coreChecked' in report:
            if not isinstance(report['coreChecked'], bool):
                raise ValueError('Combined report field `coreChecked` must be a boolean')
            core_checked = report['coreChecked']
        else:
            core_checked = any(k in report for k in ('coreUpdates', 'coreErrors', 'coreUpdatesCount', 'coreErrorCount'))
        core_updates, core_errors = report.get('coreUpdates', []), report.get('coreErrors', [])
        if not isinstance(core_updates, list) or not isinstance(core_errors, list):
            raise ValueError('Combined report fields `coreUpdates` and `coreErrors` must be lists')
        _validate_int_count('Combined', 'coreUpdatesCount', report.get('coreUpdatesCount'), len(core_updates))
        _validate_int_count('Combined', 'coreErrorCount', report.get('coreErrorCount'), len(core_errors))

    total_errors = errors + core_errors
    store_errors = [e for e in total_errors if isinstance(e, dict) and _is_store_layout_error(e)]
    other_errors = [e for e in total_errors if not (isinstance(e, dict) and _is_store_layout_error(e))]
    has_updates, has_errors = bool(updates or core_updates), bool(total_errors)
    status = (
        'updates_and_errors' if (has_updates and has_errors) else
        'updates' if has_updates else
        'errors' if has_errors else 'up_to_date'
    )

    count_label = f'{report.get("totalPlugins")} 个插件' if isinstance(report.get('totalPlugins'), int) else '全部插件'
    core_prefix = f'{len(core_updates)} 个核心更新 · ' if core_checked else ''
    if has_updates and has_errors:
        title = 'Halo Plugin Skills：发现核心／插件新版与探测异常' if core_checked else 'Halo Plugin Skills：发现插件新版与探测异常'
        subtitle = f'{core_prefix}{len(updates)} 个插件更新 · {len(total_errors)} 个异常'
    elif has_updates:
        title = 'Halo Plugin Skills：发现 Halo 核心／插件新版本' if core_checked else 'Halo Plugin Skills：发现插件新版本'
        subtitle = f'{core_prefix}{len(updates)} 个插件更新'
    elif has_errors:
        if store_errors and not other_errors:
            title = 'Halo Plugin Skills：商店页面／核心或插件探测异常' if core_checked else 'Halo Plugin Skills：商店页面／插件探测异常'
        else:
            title = 'Halo Plugin Skills：上游巡检异常' if core_checked else 'Halo Plugin Skills：插件巡检异常'
        subtitle = f'{len(total_errors)} 项探测失败' + (f'（含 {len(store_errors)} 项商店解析）' if store_errors else '')
    else:
        title = 'Halo Plugin Skills：核心与插件巡检无更新' if core_checked else 'Halo Plugin Skills：插件巡检无更新'
        subtitle = f'{count_label}与 Halo 核心均为最新' if core_checked else f'{count_label}均无新版本'

    body_parts = []
    if core_updates:
        c_items = [
            f"Halo {_clean_text(u.get('edition') or 'core', 20)} "
            f"{_clean_text(u.get('baselineVersion'), 16)}→{_clean_text(u.get('upstreamVersion'), 16)}"
            for u in core_updates[:3] if isinstance(u, dict)
        ]
        body_parts.append('核心更新: ' + ', '.join(c_items))
    if updates:
        u_items = [
            f"{_clean_text(u.get('pluginId') or u.get('skill'), 32)} "
            f"{_clean_text(u.get('baselineVersion'), 16)}→{_clean_text(u.get('upstreamVersion'), 16)}"
            for u in updates[:4] if isinstance(u, dict)
        ]
        body_parts.append('插件更新: ' + ', '.join(u_items) + (f' 等 {len(updates)} 个' if len(updates) > 4 else ''))
    if store_errors:
        s_items = [_clean_text(e.get('pluginId') or e.get('skill') or e.get('edition') or 'store', 32) for e in store_errors[:3]]
        body_parts.append('商店解析异常: ' + ', '.join(s_items) + (f' 等 {len(store_errors)} 项' if len(store_errors) > 3 else ''))
    if other_errors:
        o_items = [
            _clean_text((e.get('pluginId') or e.get('skill') or e.get('edition') or 'repo') if isinstance(e, dict) else str(e), 32)
            for e in other_errors[:3]
        ]
        body_parts.append('探测失败: ' + ', '.join(o_items) + (f' 等 {len(other_errors)} 项' if len(other_errors) > 3 else ''))
    checked_at = _clean_text(report.get('checkedAt') or '', 40)
    desktop_body = _clean_text('；'.join(body_parts) if body_parts else f'检查时间 {checked_at}', 240)

    md_lines = [f'### {title}', '']
    meta_bits = []
    if checked_at:
        meta_bits.append(f'检查时间：`{checked_at}`')
    if isinstance(report.get('totalPlugins'), int):
        meta_bits.append(f'已纳管插件：`{report["totalPlugins"]}`')
    if core_checked:
        meta_bits.append(f'核心更新：`{len(core_updates)}`')
    meta_bits += [f'插件更新：`{len(updates)}`', f'异常：`{len(total_errors)}`']
    md_lines.append(' | '.join(meta_bits))
    if core_updates:
        md_lines += ['', '**Halo 核心新版本**']
        for update in core_updates[:10]:
            if not isinstance(update, dict):
                continue
            edition = _clean_text(update.get('edition') or 'core', 24)
            old_v, new_v = _clean_text(update.get('baselineVersion') or '?', 20), _clean_text(update.get('upstreamVersion') or '?', 20)
            link = _clean_text(update.get('releaseUrl') or '', 200)
            manual = '，需人工复核接口' if update.get('requiresManualReview') else ''
            md_lines.append(f'- `Halo/{edition}`: `{old_v}` → **`{new_v}`**{manual}' + (f' — {link}' if link else ''))
    if updates:
        md_lines += ['', '**插件新版本**']
        for u in updates[:20]:
            if not isinstance(u, dict):
                continue
            pid = _clean_text(u.get('pluginId') or u.get('skill') or 'unknown', 48)
            old_v, new_v = _clean_text(u.get('baselineVersion') or '?', 20), _clean_text(u.get('upstreamVersion') or '?', 20)
            kind = _clean_text(u.get('sourceKind') or '', 24)
            link = _clean_text(u.get('compareUrl') or u.get('releaseUrl') or '', 200)
            md_lines.append(f'- `{pid}`: `{old_v}` → **`{new_v}`**' + (f' ({kind})' if kind else '') + (f' — {link}' if link else ''))
        if len(updates) > 20:
            md_lines.append(f'- … 其余 {len(updates) - 20} 个更新已省略')
    if total_errors:
        md_lines += ['', '**探测／解析异常**']
        for error in total_errors[:20]:
            if isinstance(error, dict):
                tag = '[商店解析/改版] ' if error in store_errors else ''
                label = _clean_text(error.get('pluginId') or error.get('skill') or error.get('edition') or 'global', 48)
                md_lines.append(f'- {tag}`{label}`: {_clean_text(error.get("message") or "unknown error", 220)}')
            else:
                md_lines.append(f'- {_clean_text(error, 220)}')
        if len(total_errors) > 20:
            md_lines.append(f'- … 其余 {len(total_errors) - 20} 项异常已省略')

    markdown = '\n'.join(md_lines)
    if len(markdown) > 4000:
        markdown = markdown[:3990].rstrip() + '\n…(已截断)'
    return {
        'status': status,
        'shouldNotify': has_updates or has_errors,
        'title': _clean_text(title, 80),
        'subtitle': _clean_text(subtitle, 120),
        'body': desktop_body,
        'markdown': markdown,
        'updatesCount': len(updates),
        'coreUpdatesCount': len(core_updates),
        'errorCount': len(total_errors),
        'coreErrorCount': len(core_errors),
        'coreChecked': core_checked,
        'storeErrorCount': len(store_errors),
        'checkedAt': checked_at,
        'totalPlugins': report.get('totalPlugins'),
    }


def _truncate_utf8_bytes(text: str, max_bytes: int, suffix: str = '\n…(已截断)') -> str:
    raw = text.encode('utf-8')
    if len(raw) <= max_bytes:
        return text
    budget = max(0, max_bytes - len(suffix.encode('utf-8')))
    return raw[:budget].decode('utf-8', errors='ignore').rstrip() + suffix


def _fit_json_wire_bytes(text: str, build_fn, max_wire_bytes: int, suffix: str = '\n…(已截断)') -> dict:
    """Trim `text` so `json.dumps(payload, ensure_ascii=True)` stays strictly within `max_wire_bytes`."""
    payload = build_fn(text)
    if len(json.dumps(payload, ensure_ascii=True).encode('utf-8')) <= max_wire_bytes:
        return payload
    lo, hi, best = 0, len(text), build_fn(suffix)
    while lo <= hi:
        mid = (lo + hi) // 2
        cand_payload = build_fn(text[:mid].rstrip() + suffix)
        if len(json.dumps(cand_payload, ensure_ascii=True).encode('utf-8')) <= max_wire_bytes:
            best, lo = cand_payload, mid + 1
        else:
            hi = mid - 1
    return best


def _safe_code_token(val) -> str:
    if isinstance(val, bool) or val is None:
        return '?'
    if isinstance(val, int):
        return str(val)
    text = str(val).strip()
    return text if re.fullmatch(r'[A-Za-z0-9._-]{1,32}', text) else '?'


def _scrub_webhook_url(text: str, webhook_url: str) -> str:
    if not webhook_url:
        return str(text)
    out = str(text).replace(webhook_url, '[REDACTED_WEBHOOK]')
    try:
        parts = urllib.parse.urlsplit(webhook_url)
    except ValueError:
        return 'invalid webhook URL ([REDACTED])'
    for secret in (
        parts.path + (f'?{parts.query}' if parts.query else ''),
        parts.path if len(parts.path) > 1 else '',
        parts.query,
        parts.username or '',
        parts.password or '',
    ):
        if secret and len(secret) > 1:
            out = out.replace(secret, '[REDACTED]')
    return out


def build_webhook_payload(summary: dict, fmt: str) -> dict:
    """Format a notification summary enforcing per-provider UTF-8 and final JSON wire byte limits."""
    title, subtitle, body, markdown = summary['title'], summary['subtitle'], summary['body'], summary['markdown']
    if fmt == 'json':
        return {
            'event': 'halo-plugin-skills.upstream-check',
            **{k: summary[k] for k in (
                'status', 'title', 'subtitle', 'body', 'markdown', 'checkedAt', 'totalPlugins',
                'updatesCount', 'coreUpdatesCount', 'coreChecked', 'errorCount', 'coreErrorCount', 'storeErrorCount',
            )},
        }
    if fmt == 'bark':
        return {
            'title': _truncate_utf8_bytes(title, 256, '…'),
            'subtitle': _truncate_utf8_bytes(subtitle, 256, '…'),
            'body': _truncate_utf8_bytes(body, 2000, '…'),
            'group': 'halo-plugin-skills',
        }
    if fmt == 'feishu':
        return _fit_json_wire_bytes(markdown, lambda t: {'msg_type': 'text', 'content': {'text': t}}, max_wire_bytes=20000)
    if fmt == 'dingtalk':
        return {'msgtype': 'markdown', 'markdown': {'title': _truncate_utf8_bytes(title, 256, '…'), 'text': _truncate_utf8_bytes(markdown, 4096)}}
    if fmt == 'wecom':
        return {'msgtype': 'markdown', 'markdown': {'content': _truncate_utf8_bytes(markdown, 4096)}}
    if fmt == 'slack':
        return {'text': _truncate_utf8_bytes(markdown, 12000)}
    if fmt == 'discord':
        return {'content': markdown if len(markdown) <= 1950 else (markdown[:1940].rstrip() + '\n…')}
    raise ValueError(f'Unsupported webhook format: {fmt} (expected: {", ".join(WEBHOOK_FORMATS)})')


def validate_webhook_response(fmt: str, http_code: int, resp_body: str) -> None:
    """Validate explicit provider acknowledgment without echoing raw response text (prevents secret leaks)."""
    text = (resp_body or '').strip()
    if fmt in {'wecom', 'dingtalk', 'feishu', 'bark', 'slack'}:
        if not text:
            raise RuntimeError(f'{fmt} webhook returned empty body (HTTP {http_code})')
        if fmt == 'slack' and text.lower() == 'ok':
            return
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f'{fmt} webhook returned non-JSON response (HTTP {http_code})') from exc
        if fmt == 'slack':
            if not isinstance(data, dict) or data.get('ok') is not True:
                raise RuntimeError(f'slack webhook rejected message (HTTP {http_code}, ok=false)')
            return
        if fmt in {'wecom', 'dingtalk'}:
            label, val, expected = 'errcode', (data.get('errcode') if isinstance(data, dict) else None), 0
        elif fmt == 'feishu':
            label, val, expected = 'code', (data.get('code', data.get('StatusCode')) if isinstance(data, dict) else None), 0
        else:
            label, val, expected = 'code', (data.get('code') if isinstance(data, dict) else None), 200
        if not isinstance(data, dict) or isinstance(val, bool) or val != expected:
            raise RuntimeError(f'{fmt} webhook rejected message (HTTP {http_code}, {label}={_safe_code_token(val)})')
        return
    if text:
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return
        if isinstance(data, dict) and data.get('ok') is False:
            raise RuntimeError(f'{fmt} webhook returned ok=false (HTTP {http_code})')


def send_desktop_notification(summary: dict, timeout: int = 8) -> str:
    """Send an OS desktop notification safely (passes all strings as argv, never interpolated)."""
    system = platform.system()
    title, subtitle, body = summary['title'], summary['subtitle'], summary['body']
    if system == 'Darwin':
        if not shutil.which('osascript'):
            raise RuntimeError('osascript not found on macOS')
        proc = subprocess.run(['osascript', '-e', _APPLESCRIPT_NOTIFY, title, body, subtitle], text=True, capture_output=True, timeout=timeout, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f'osascript failed ({proc.returncode}): {proc.stderr.strip()}')
        return 'macos-osascript'
    if system == 'Linux':
        if not shutil.which('notify-send'):
            raise RuntimeError('notify-send not found on Linux')
        urgency = 'critical' if summary['errorCount'] > 0 else 'normal'
        proc = subprocess.run(['notify-send', '-u', urgency, '--', f'{title} ({subtitle})', body], text=True, capture_output=True, timeout=timeout, check=False)
        if proc.returncode != 0:
            raise RuntimeError(f'notify-send failed ({proc.returncode}): {proc.stderr.strip()}')
        return 'linux-notify-send'
    raise RuntimeError(f'Desktop notification is unsupported on platform: {system}')


def send_webhook_notification(url: str, payload: dict, http_safe=None, timeout: int = 12, fmt: str = 'json') -> int:
    """POST JSON payload to an HTTPS webhook via shared `_http_safe.http_post_json` and verify ack."""
    if http_safe is None:
        http_safe = _load_bundled_module('halo_skills_http_safe', BUNDLED_HTTP_SAFE_PATH)
    try:
        http_code, resp_body = http_safe.http_post_json(url, payload, timeout=timeout, user_agent='halo-plugin-skills-notifier/1.0', allowed_hosts=None)
    except ValueError as exc:
        raise ValueError(_scrub_webhook_url(str(exc), str(url or '').strip())) from None
    except Exception as exc:
        raise RuntimeError(_scrub_webhook_url(str(exc), str(url or '').strip())) from None
    validate_webhook_response(fmt, http_code, resp_body)
    return http_code


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description='Send optional notifications when Halo core/plugin upstream releases or store parsing errors occur.',
        epilog='Exit codes: 0 = ok, 1 = upstream detection errors (`--run`), 2 = invalid args/report, 3 = notification delivery failed.',
    )
    src_group = parser.add_mutually_exclusive_group()
    src_group.add_argument('--run', action='store_true', help='Run bundled check-upstream-releases.py first')
    src_group.add_argument('--report', type=Path, help='Read JSON report from file instead of stdin')
    parser.add_argument('--skills-root', type=Path, default=DEFAULT_SKILLS_ROOT, help='Skills directory when using --run')
    parser.add_argument('--concurrency', type=int, default=6, help='Max parallel upstream checks when using --run, 1-32')
    parser.add_argument('--core-edition', choices=('community', 'official', 'all', 'none'), default='all', help='Halo core release source during --run')
    parser.add_argument('--desktop', action='store_true', help='Send native desktop notification (macOS/Linux)')
    parser.add_argument('--webhook-env', default=DEFAULT_WEBHOOK_ENV, help=f'Env var holding optional HTTPS webhook URL (default: {DEFAULT_WEBHOOK_ENV})')
    parser.add_argument('--webhook-format', choices=WEBHOOK_FORMATS, default='json', help='Payload schema for webhook delivery')
    parser.add_argument('--markdown', action='store_true', help='Print formatted Markdown summary to stdout')
    parser.add_argument('--always', action='store_true', help='Send notification even when up to date')
    parser.add_argument('--dry-run', action='store_true', help='Print notification plan JSON to stderr without sending')
    args = parser.parse_args(argv)

    if not (1 <= args.concurrency <= 32):
        print(json.dumps({'status': 'blocked', 'error': '--concurrency must be between 1 and 32'}), file=sys.stderr)
        return 2

    run_error_exit = 0
    if args.run:
        try:
            skills_root = args.skills_root.resolve()
            is_dir = skills_root.is_dir()
        except OSError as exc:
            print(json.dumps({'status': 'blocked', 'error': f'Cannot access skillsRoot: {exc}'}, ensure_ascii=False), file=sys.stderr)
            return 2
        if not is_dir:
            print(json.dumps({'status': 'blocked', 'error': f'skillsRoot not found: {skills_root}'}, ensure_ascii=False), file=sys.stderr)
            return 2
        detector = _load_bundled_module('check_upstream_releases', BUNDLED_DETECTOR_PATH)
        plugin_report = detector.check_all(skills_root, concurrency=args.concurrency)
        report = dict(plugin_report)
        report.setdefault('coreUpdates', [])
        report.setdefault('coreErrors', [])
        report.setdefault('coreUpdatesCount', 0)
        report.setdefault('coreErrorCount', 0)
        report.setdefault('pluginErrorCount', plugin_report.get('errorCount', 0))
        report['coreChecked'] = args.core_edition != 'none'
        if args.core_edition != 'none':
            try:
                core_detector = _load_bundled_module('check_halo_core_releases', BUNDLED_CORE_DETECTOR_PATH)
                core_args = {'community': ('community',), 'official': ('official-distribution',), 'all': ('community', 'official-distribution')}[args.core_edition]
                core_report = core_detector.check_all(skills_root, editions=core_args)
                report['coreUpdates'] = core_report.get('updates', [])
                report['coreErrors'] = core_report.get('errors', [])
                report['coreUpdatesCount'] = len(report['coreUpdates'])
                report['coreErrorCount'] = len(report['coreErrors'])
                report['coreReport'] = core_report
            except Exception as exc:
                report['coreErrors'] = [{'edition': args.core_edition, 'upstream': 'https://releases.halo.run/', 'message': str(exc)}]
                report['coreErrorCount'] = 1
        report['errorCount'] = int(plugin_report.get('errorCount', 0)) + int(report.get('coreErrorCount', 0))
        if report.get('errorCount', 0) > 0:
            run_error_exit = 1
    else:
        try:
            raw_text = args.report.read_text(encoding='utf-8') if args.report else sys.stdin.read()
            report = json.loads(raw_text)
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            print(json.dumps({'status': 'blocked', 'error': f'Invalid release report input: {exc}'}, ensure_ascii=False), file=sys.stderr)
            return 2

    try:
        summary = classify_report(report)
    except ValueError as exc:
        print(json.dumps({'status': 'blocked', 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2

    if args.markdown:
        print(summary['markdown'])
    elif args.run:
        print(json.dumps(report, ensure_ascii=False, indent=2))

    should_send = summary['shouldNotify'] or args.always
    webhook_url = os.environ.get(args.webhook_env, '').strip() if args.webhook_env else ''
    if not should_send:
        if args.dry_run:
            print(json.dumps({'notified': False, 'reason': 'up_to_date', 'status': summary['status']}, ensure_ascii=False), file=sys.stderr)
        return run_error_exit

    channels_plan = (['desktop'] if args.desktop else []) + ([f'webhook:{args.webhook_format}'] if webhook_url else [])
    if args.dry_run:
        plan = {
            'notified': False, 'dryRun': True, 'status': summary['status'], 'channels': channels_plan,
            'title': summary['title'], 'subtitle': summary['subtitle'], 'body': summary['body'],
            'webhookPayload': build_webhook_payload(summary, args.webhook_format) if webhook_url else None,
        }
        print(json.dumps(plan, ensure_ascii=False, indent=2), file=sys.stderr)
        return run_error_exit

    delivery_errors = []
    if args.desktop:
        try:
            send_desktop_notification(summary)
        except Exception as exc:
            delivery_errors.append(f'desktop: {exc}')
    if webhook_url:
        try:
            send_webhook_notification(webhook_url, build_webhook_payload(summary, args.webhook_format), fmt=args.webhook_format)
        except Exception as exc:
            delivery_errors.append(f'webhook: {_scrub_webhook_url(str(exc), webhook_url)}')

    if delivery_errors:
        print(json.dumps({'status': 'notify_failed', 'errors': delivery_errors}, ensure_ascii=False), file=sys.stderr)
        return 3
    return run_error_exit


if __name__ == '__main__':
    raise SystemExit(main())
