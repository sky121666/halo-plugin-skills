#!/usr/bin/env python3
"""Optional notification wrapper for `scripts/check-upstream-releases.py`.

Pure Python 3 standard library (+ OS `osascript`/`notify-send` for desktop alerts,
and `curl -q -K -` for HTTPS webhooks). Silent when all managed plugins are up to
date with zero errors; alerts on new upstream releases, discovery errors, or Halo
Store HTML layout/parsing breakage.
"""
import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
DEFAULT_SKILLS_ROOT = REPO_ROOT / 'skills'
BUNDLED_DETECTOR_PATH = SCRIPT_DIR / 'check-upstream-releases.py'
BUNDLED_INSPECTOR_PATH = DEFAULT_SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/inspect-plugin-url.py'

DEFAULT_WEBHOOK_ENV = 'HALO_NOTIFY_WEBHOOK'
WEBHOOK_FORMATS = ('json', 'bark', 'feishu', 'dingtalk', 'wecom', 'slack', 'discord')
STDERR_TAIL_LIMIT = 16 * 1024
CURL_META_PREFIX = '__CURL_META__\t'
STORE_PARSE_HINTS = (
    'halo store',
    'incomplete halo store',
    'unverified halo store',
    'could not parse stable release',
    'only pre-release versions found',
    'pagination exceeds',
)
_APPLESCRIPT_NOTIFY = (
    'on run argv\n'
    '  display notification (item 2 of argv) with title (item 1 of argv) subtitle (item 3 of argv)\n'
    'end run'
)


def _load_bundled_module(name: str, path: Path):
    if not path.is_file():
        raise RuntimeError(f'Unable to locate bundled module: {path}')
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _clean_text(value, max_len: int) -> str:
    text = str(value or '').replace('\x00', '').replace('\r', ' ').replace('\n', ' ')
    collapsed = ' '.join(text.split())
    if len(collapsed) <= max_len:
        return collapsed
    return collapsed[: max(0, max_len - 1)].rstrip() + '…'


def _is_store_layout_error(err: dict) -> bool:
    msg = str(err.get('message') or '').lower()
    upstream = str(err.get('upstream') or '').lower()
    return any(hint in msg for hint in STORE_PARSE_HINTS) or (
        'www.halo.run/store/apps/' in upstream and ('parse' in msg or 'http ' in msg or 'timeout' in msg)
    )


def classify_report(report: dict) -> dict:
    """Validate and summarize a `check-upstream-releases.py` JSON report."""
    if not isinstance(report, dict):
        raise ValueError('Release report must be a JSON object')
    updates = report.get('updates')
    errors = report.get('errors')
    if not isinstance(updates, list) or not isinstance(errors, list):
        raise ValueError('Release report must contain list fields `updates` and `errors`')

    declared_updates = report.get('updatesCount')
    declared_errors = report.get('errorCount')
    if declared_updates is not None and (
        not isinstance(declared_updates, int) or isinstance(declared_updates, bool) or declared_updates != len(updates)
    ):
        raise ValueError(f'Report mismatch: updatesCount={declared_updates!r} != len(updates)={len(updates)}')
    if declared_errors is not None and (
        not isinstance(declared_errors, int) or isinstance(declared_errors, bool) or declared_errors != len(errors)
    ):
        raise ValueError(f'Report mismatch: errorCount={declared_errors!r} != len(errors)={len(errors)}')

    total_plugins = report.get('totalPlugins')
    checked_at = _clean_text(report.get('checkedAt') or '', 40)
    store_errors = [e for e in errors if isinstance(e, dict) and _is_store_layout_error(e)]
    other_errors = [e for e in errors if not (isinstance(e, dict) and _is_store_layout_error(e))]

    has_updates = len(updates) > 0
    has_errors = len(errors) > 0
    if has_updates and has_errors:
        status = 'updates_and_errors'
        title = 'Halo Plugin Skills：发现新版与探测异常'
        subtitle = f'{len(updates)} 个更新 · {len(errors)} 个异常'
    elif has_updates:
        status = 'updates'
        title = 'Halo Plugin Skills：发现插件新版本'
        subtitle = f'{len(updates)} 个插件有新版本'
    elif has_errors:
        status = 'errors'
        if store_errors and not other_errors:
            title = 'Halo Plugin Skills：商店页面／解析异常'
        else:
            title = 'Halo Plugin Skills：上游巡检异常'
        subtitle = f'{len(errors)} 项探测失败' + (f'（含 {len(store_errors)} 项商店解析）' if store_errors else '')
    else:
        status = 'up_to_date'
        title = 'Halo Plugin Skills：巡检无更新'
        count_label = f'{total_plugins} 个' if isinstance(total_plugins, int) else '全部'
        subtitle = f'{count_label}已纳管插件均为最新'

    # Short body for desktop notification
    body_parts = []
    if updates:
        u_items = [
            f"{_clean_text(u.get('pluginId') or u.get('skill'), 32)} "
            f"{_clean_text(u.get('baselineVersion'), 16)}→{_clean_text(u.get('upstreamVersion'), 16)}"
            for u in updates[:4]
            if isinstance(u, dict)
        ]
        more = f' 等 {len(updates)} 个' if len(updates) > 4 else ''
        body_parts.append('更新: ' + ', '.join(u_items) + more)
    if store_errors:
        s_items = [_clean_text(e.get('pluginId') or e.get('skill') or 'store', 32) for e in store_errors[:3]]
        more = f' 等 {len(store_errors)} 项' if len(store_errors) > 3 else ''
        body_parts.append('商店解析异常: ' + ', '.join(s_items) + more)
    if other_errors:
        o_items = [
            _clean_text((e.get('pluginId') or e.get('skill') or 'repo') if isinstance(e, dict) else str(e), 32)
            for e in other_errors[:3]
        ]
        more = f' 等 {len(other_errors)} 项' if len(other_errors) > 3 else ''
        body_parts.append('探测失败: ' + ', '.join(o_items) + more)
    desktop_body = _clean_text('；'.join(body_parts) if body_parts else f'检查时间 {checked_at}', 240)

    # Full Markdown summary for webhooks / stdout
    md_lines = [f'### {title}', '']
    meta_bits = []
    if checked_at:
        meta_bits.append(f'检查时间：`{checked_at}`')
    if isinstance(total_plugins, int):
        meta_bits.append(f'已纳管：`{total_plugins}`')
    meta_bits.append(f'新版本：`{len(updates)}`')
    meta_bits.append(f'异常：`{len(errors)}`')
    md_lines.append(' | '.join(meta_bits))

    if updates:
        md_lines += ['', '**发现新版本**']
        for u in updates[:20]:
            if not isinstance(u, dict):
                continue
            pid = _clean_text(u.get('pluginId') or u.get('skill') or 'unknown', 48)
            old_v = _clean_text(u.get('baselineVersion') or '?', 20)
            new_v = _clean_text(u.get('upstreamVersion') or '?', 20)
            kind = _clean_text(u.get('sourceKind') or '', 24)
            link = _clean_text(u.get('compareUrl') or u.get('releaseUrl') or '', 200)
            suffix = f' ({kind})' if kind else ''
            link_part = f' — {link}' if link else ''
            md_lines.append(f'- `{pid}`: `{old_v}` → **`{new_v}`**{suffix}{link_part}')
        if len(updates) > 20:
            md_lines.append(f'- … 其余 {len(updates) - 20} 个更新已省略')

    if errors:
        md_lines += ['', '**探测／解析异常**']
        for e in errors[:20]:
            if isinstance(e, dict):
                tag = '[商店解析/改版] ' if _is_store_layout_error(e) else ''
                label = _clean_text(e.get('pluginId') or e.get('skill') or 'global', 48)
                msg = _clean_text(e.get('message') or 'unknown error', 220)
                md_lines.append(f'- {tag}`{label}`: {msg}')
            else:
                md_lines.append(f'- {_clean_text(e, 220)}')
        if len(errors) > 20:
            md_lines.append(f'- … 其余 {len(errors) - 20} 项异常已省略')

    markdown = '\n'.join(md_lines)
    if len(markdown) > 4000:
        markdown = markdown[:3990].rstrip() + '\n…(已截断)'

    return {
        'status': status,
        'shouldNotify': has_updates or has_errors,
        'title': _clean_text(title, 80),
        'subtitle': _clean_text(subtitle, 100),
        'body': desktop_body,
        'markdown': markdown,
        'updatesCount': len(updates),
        'errorCount': len(errors),
        'storeErrorCount': len(store_errors),
        'checkedAt': checked_at,
        'totalPlugins': total_plugins,
    }


def build_webhook_payload(summary: dict, fmt: str) -> dict:
    """Format a notification summary for common webhook receivers."""
    title = summary['title']
    subtitle = summary['subtitle']
    body = summary['body']
    markdown = summary['markdown']

    if fmt == 'json':
        return {
            'event': 'halo-plugin-skills.upstream-check',
            'status': summary['status'],
            'title': title,
            'subtitle': subtitle,
            'body': body,
            'markdown': markdown,
            'checkedAt': summary['checkedAt'],
            'totalPlugins': summary['totalPlugins'],
            'updatesCount': summary['updatesCount'],
            'errorCount': summary['errorCount'],
            'storeErrorCount': summary['storeErrorCount'],
        }
    if fmt == 'bark':
        return {
            'title': title,
            'subtitle': subtitle,
            'body': body,
            'group': 'halo-plugin-skills',
        }
    if fmt == 'feishu':
        return {
            'msg_type': 'text',
            'content': {'text': markdown},
        }
    if fmt == 'dingtalk':
        return {
            'msgtype': 'markdown',
            'markdown': {'title': title, 'text': markdown},
        }
    if fmt == 'wecom':
        return {
            'msgtype': 'markdown',
            'markdown': {'content': markdown},
        }
    if fmt == 'slack':
        return {'text': markdown}
    if fmt == 'discord':
        content = markdown if len(markdown) <= 1950 else (markdown[:1940].rstrip() + '\n…')
        return {'content': content}
    raise ValueError(f'Unsupported webhook format: {fmt} (expected: {", ".join(WEBHOOK_FORMATS)})')


def send_desktop_notification(summary: dict, timeout: int = 8) -> str:
    """Send an OS desktop notification safely (passes all strings as argv, never interpolated)."""
    system = platform.system()
    title = summary['title']
    subtitle = summary['subtitle']
    body = summary['body']

    if system == 'Darwin':
        if not shutil.which('osascript'):
            raise RuntimeError('osascript not found on macOS')
        proc = subprocess.run(
            ['osascript', '-e', _APPLESCRIPT_NOTIFY, title, body, subtitle],
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f'osascript failed ({proc.returncode}): {proc.stderr.strip()}')
        return 'macos-osascript'

    if system == 'Linux':
        if not shutil.which('notify-send'):
            raise RuntimeError('notify-send not found on Linux')
        urgency = 'critical' if summary['errorCount'] > 0 else 'normal'
        proc = subprocess.run(
            ['notify-send', '-u', urgency, '--', f'{title} ({subtitle})', body],
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(f'notify-send failed ({proc.returncode}): {proc.stderr.strip()}')
        return 'linux-notify-send'

    raise RuntimeError(f'Desktop notification is unsupported on platform: {system}')


def send_webhook_notification(url: str, payload: dict, inspector=None, timeout: int = 12) -> int:
    """POST JSON payload to an HTTPS webhook via `curl -q -K -` without leaking URL in process argv."""
    if inspector is None:
        inspector = _load_bundled_module('inspect_plugin_url', BUNDLED_INSPECTOR_PATH)

    clean_url, host, _ = inspector._validate_https_url(url, allowed_hosts=None)
    sanitized_url = inspector._sanitize_curl_value(clean_url, 'webhook-url')
    # ensure_ascii=True avoids encoding/escaping edge cases across curl versions in `-K -` configs.
    json_body = json.dumps(payload, ensure_ascii=True)
    sanitized_body = inspector._sanitize_curl_value(json_body, 'webhook-body')

    config_text = (
        f'url = "{sanitized_url}"\n'
        'request = "POST"\n'
        'header = "User-Agent: halo-plugin-skills-notifier/1.0"\n'
        'header = "Content-Type: application/json; charset=utf-8"\n'
        f'data-raw = "{sanitized_body}"\n'
    )
    cmd = [
        'curl',
        '-q',
        '-sS',
        '--proto', '=https',
        '--max-time', str(int(timeout)),
        '--output', os.devnull,
        '-w', f'%{{stderr}}\n{CURL_META_PREFIX}%{{http_code}}\t%{{redirect_url}}\n',
        '-K', '-',
    ]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    timed_out = threading.Event()
    stderr_tail = bytearray()

    def _kill():
        timed_out.set()
        try:
            proc.kill()
        except OSError:
            pass

    def _drain_stderr(stream):
        try:
            while True:
                chunk = stream.read(4096)
                if not chunk:
                    break
                if len(chunk) >= STDERR_TAIL_LIMIT:
                    stderr_tail[:] = chunk[-STDERR_TAIL_LIMIT:]
                else:
                    stderr_tail.extend(chunk)
                    overflow = len(stderr_tail) - STDERR_TAIL_LIMIT
                    if overflow > 0:
                        del stderr_tail[:overflow]
        except OSError:
            pass

    timer = threading.Timer(timeout + 3, _kill)
    stderr_thread = threading.Thread(target=_drain_stderr, args=(proc.stderr,), daemon=True)
    timer.start()
    stderr_thread.start()
    try:
        assert proc.stdin is not None and proc.stderr is not None
        try:
            proc.stdin.write(config_text.encode('utf-8'))
        except BrokenPipeError:
            pass
        finally:
            try:
                proc.stdin.close()
            except OSError:
                pass

        returncode = proc.wait()
        stderr_thread.join(timeout=2)
        raw_stderr = bytes(stderr_tail).decode('utf-8', errors='replace')
        http_code, _, diag = inspector._parse_curl_stderr(raw_stderr)
        if diag:
            diag = diag.replace(clean_url, f'https://{host}/[REDACTED]')
            url_tail = clean_url.split(host, 1)[1] if host in clean_url else ''
            if url_tail and len(url_tail) > 1:
                diag = diag.replace(url_tail, '/[REDACTED]')
        if timed_out.is_set():
            raise RuntimeError('Webhook notification timed out')
        if returncode != 0:
            detail = f': {diag}' if diag else ''
            raise RuntimeError(f'curl exited {returncode} sending webhook{detail}')
        if http_code is None or not (200 <= http_code < 300):
            raise RuntimeError(f'Webhook returned HTTP {http_code}')
        return http_code
    finally:
        timer.cancel()
        if proc.stderr is not None:
            try:
                proc.stderr.close()
            except OSError:
                pass


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description='Send optional notifications when Halo plugin upstream releases or store parsing errors occur.',
        epilog=(
            'Exit codes: 0 = ok, 1 = upstream detection errors present (`--run` mode), '
            '2 = invalid args / report, 3 = notification delivery failed.'
        ),
    )
    src_group = parser.add_mutually_exclusive_group()
    src_group.add_argument(
        '--run',
        action='store_true',
        help='Run bundled check-upstream-releases.py first (prints its JSON unless --markdown is set)',
    )
    src_group.add_argument(
        '--report',
        type=Path,
        help='Read JSON report from file instead of stdin',
    )
    parser.add_argument(
        '--skills-root',
        type=Path,
        default=DEFAULT_SKILLS_ROOT,
        help='Skills directory when using --run (default: ./skills)',
    )
    parser.add_argument(
        '--concurrency',
        type=int,
        default=6,
        help='Max parallel upstream checks when using --run, 1-32 (default: 6)',
    )
    parser.add_argument(
        '--desktop',
        action='store_true',
        help='Send native desktop notification (macOS osascript / Linux notify-send)',
    )
    parser.add_argument(
        '--webhook-env',
        default=DEFAULT_WEBHOOK_ENV,
        help=f'Environment variable holding optional HTTPS webhook URL (default: {DEFAULT_WEBHOOK_ENV})',
    )
    parser.add_argument(
        '--webhook-format',
        choices=WEBHOOK_FORMATS,
        default='json',
        help='Payload schema for webhook delivery (default: json)',
    )
    parser.add_argument(
        '--markdown',
        action='store_true',
        help='Print formatted Markdown summary to stdout (instead of raw JSON in --run mode)',
    )
    parser.add_argument(
        '--always',
        action='store_true',
        help='Send notification even when updatesCount == 0 and errorCount == 0 (useful for testing)',
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Print notification plan JSON to stderr without actually sending notifications',
    )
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
        report = detector.check_all(skills_root, concurrency=args.concurrency)
        if report.get('errorCount', 0) > 0:
            run_error_exit = 1
    else:
        try:
            if args.report:
                raw_text = args.report.read_text(encoding='utf-8')
            else:
                raw_text = sys.stdin.read()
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

    channels_plan = []
    if args.desktop:
        channels_plan.append('desktop')
    if webhook_url:
        channels_plan.append(f'webhook:{args.webhook_format}')

    if args.dry_run:
        plan = {
            'notified': False,
            'dryRun': True,
            'status': summary['status'],
            'channels': channels_plan,
            'title': summary['title'],
            'subtitle': summary['subtitle'],
            'body': summary['body'],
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
            payload = build_webhook_payload(summary, args.webhook_format)
            send_webhook_notification(webhook_url, payload)
        except Exception as exc:
            delivery_errors.append(f'webhook: {exc}')

    if delivery_errors:
        print(json.dumps({'status': 'notify_failed', 'errors': delivery_errors}, ensure_ascii=False), file=sys.stderr)
        return 3
    return run_error_exit


if __name__ == '__main__':
    raise SystemExit(main())
