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


def _load_bundled_module(name: str, path: Path):
    if not path.is_file():
        raise RuntimeError(f'Unable to locate bundled module: {path}')
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_SUMMARY = _load_bundled_module('halo_notify_summary', SCRIPT_DIR / '_notify_summary.py')
classify_report = _SUMMARY.classify_report


def _clean_text(value, max_len: int) -> str:
    text = str(value or '').replace('\x00', '').replace('\r', ' ').replace('\n', ' ')
    collapsed = ' '.join(text.split())
    if len(collapsed) <= max_len:
        return collapsed
    return collapsed[: max(0, max_len - 1)].rstrip() + '…'



def _truncate_utf8_bytes(text: str, max_bytes: int, suffix: str = '\n…(已截断)') -> str:
    raw = text.encode('utf-8')
    if len(raw) <= max_bytes:
        return text
    suffix_bytes = suffix.encode('utf-8')
    budget = max(0, max_bytes - len(suffix_bytes))
    trimmed = raw[:budget].decode('utf-8', errors='ignore').rstrip()
    return trimmed + suffix


def _fit_json_wire_bytes(text: str, build_fn, max_wire_bytes: int, suffix: str = '\n…(已截断)') -> dict:
    """Trim `text` so `json.dumps(payload, ensure_ascii=True)` stays strictly within `max_wire_bytes`."""
    payload = build_fn(text)
    if len(json.dumps(payload, ensure_ascii=True).encode('utf-8')) <= max_wire_bytes:
        return payload
    lo, hi = 0, len(text)
    best = build_fn(suffix)
    while lo <= hi:
        mid = (lo + hi) // 2
        cand_text = text[:mid].rstrip() + suffix
        cand_payload = build_fn(cand_text)
        if len(json.dumps(cand_payload, ensure_ascii=True).encode('utf-8')) <= max_wire_bytes:
            best = cand_payload
            lo = mid + 1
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
    import urllib.parse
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
            'coreUpdatesCount': summary['coreUpdatesCount'],
            'coreChecked': summary['coreChecked'],
            'errorCount': summary['errorCount'],
            'coreErrorCount': summary['coreErrorCount'],
            'storeErrorCount': summary['storeErrorCount'],
        }
    if fmt == 'bark':
        return {
            'title': _truncate_utf8_bytes(title, 256, '…'),
            'subtitle': _truncate_utf8_bytes(subtitle, 256, '…'),
            'body': _truncate_utf8_bytes(body, 2000, '…'),
            'group': 'halo-plugin-skills',
        }
    if fmt == 'feishu':
        # Feishu custom bot enforces a 20 KB (20,480-byte) total JSON request body limit.
        return _fit_json_wire_bytes(
            markdown,
            lambda t: {'msg_type': 'text', 'content': {'text': t}},
            max_wire_bytes=20000,
        )
    if fmt == 'dingtalk':
        return {
            'msgtype': 'markdown',
            'markdown': {
                'title': _truncate_utf8_bytes(title, 256, '…'),
                'text': _truncate_utf8_bytes(markdown, 4096),
            },
        }
    if fmt == 'wecom':
        # WeCom markdown `content` limit is strictly 4,096 UTF-8 bytes.
        return {
            'msgtype': 'markdown',
            'markdown': {'content': _truncate_utf8_bytes(markdown, 4096)},
        }
    if fmt == 'slack':
        return {'text': _truncate_utf8_bytes(markdown, 12000)}
    if fmt == 'discord':
        content = markdown if len(markdown) <= 1950 else (markdown[:1940].rstrip() + '\n…')
        return {'content': content}
    raise ValueError(f'Unsupported webhook format: {fmt} (expected: {", ".join(WEBHOOK_FORMATS)})')


def validate_webhook_response(fmt: str, http_code: int, resp_body: str) -> None:
    """Validate explicit provider acknowledgment without echoing raw response text (prevents secret leaks)."""
    text = (resp_body or '').strip()
    if fmt in {'wecom', 'dingtalk'}:
        if not text:
            raise RuntimeError(f'{fmt} webhook returned empty body (HTTP {http_code})')
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f'{fmt} webhook returned non-JSON response (HTTP {http_code})') from exc
        errcode = data.get('errcode') if isinstance(data, dict) else None
        if not isinstance(data, dict) or isinstance(errcode, bool) or errcode != 0:
            raise RuntimeError(f'{fmt} webhook rejected message (HTTP {http_code}, errcode={_safe_code_token(errcode)})')
        return
    if fmt == 'feishu':
        if not text:
            raise RuntimeError(f'feishu webhook returned empty body (HTTP {http_code})')
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f'feishu webhook returned non-JSON response (HTTP {http_code})') from exc
        raw_code = data.get('code', data.get('StatusCode')) if isinstance(data, dict) else None
        if isinstance(raw_code, bool) or raw_code != 0:
            raise RuntimeError(f'feishu webhook rejected message (HTTP {http_code}, code={_safe_code_token(raw_code)})')
        return
    if fmt == 'bark':
        if not text:
            raise RuntimeError(f'bark webhook returned empty body (HTTP {http_code})')
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f'bark webhook returned non-JSON response (HTTP {http_code})') from exc
        bcode = data.get('code') if isinstance(data, dict) else None
        if not isinstance(data, dict) or isinstance(bcode, bool) or bcode != 200:
            raise RuntimeError(f'bark webhook rejected message (HTTP {http_code}, code={_safe_code_token(bcode)})')
        return
    if fmt == 'slack':
        if not text:
            raise RuntimeError(f'slack webhook returned empty body (HTTP {http_code})')
        if text.lower() == 'ok':
            return
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f'slack webhook rejected message (HTTP {http_code})') from exc
        if not isinstance(data, dict) or data.get('ok') is not True:
            raise RuntimeError(f'slack webhook rejected message (HTTP {http_code}, ok=false)')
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


def send_webhook_notification(url: str, payload: dict, http_safe=None, timeout: int = 12, fmt: str = 'json') -> int:
    """POST JSON payload to an HTTPS webhook via shared `_http_safe.http_post_json` and verify ack."""
    if http_safe is None:
        http_safe = _load_bundled_module('halo_skills_http_safe', BUNDLED_HTTP_SAFE_PATH)
    try:
        http_code, resp_body = http_safe.http_post_json(
            url,
            payload,
            timeout=timeout,
            user_agent='halo-plugin-skills-notifier/1.0',
            allowed_hosts=None,
        )
    except Exception as exc:
        safe_msg = str(exc).replace(str(url or '').strip(), '[REDACTED_WEBHOOK]')
        raise type(exc)(safe_msg) from None
    validate_webhook_response(fmt, http_code, resp_body)
    return http_code


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description='Send optional notifications when Halo core/plugin upstream releases or store parsing errors occur.',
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
        '--core-edition',
        choices=('community', 'official', 'all', 'none'),
        default='all',
        help='Halo core release source to check during --run (default: all; use none for plugin-only compatibility)',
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
            send_webhook_notification(webhook_url, payload, fmt=args.webhook_format)
        except Exception as exc:
            safe_err = _scrub_webhook_url(str(exc), webhook_url)
            delivery_errors.append(f'webhook: {safe_err}')

    if delivery_errors:
        print(json.dumps({'status': 'notify_failed', 'errors': delivery_errors}, ensure_ascii=False), file=sys.stderr)
        return 3
    return run_error_exit


if __name__ == '__main__':
    raise SystemExit(main())
