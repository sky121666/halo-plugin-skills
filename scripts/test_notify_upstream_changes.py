"""Offline unit tests for scripts/notify-upstream-changes.py."""
import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location(
    'notify_upstream_changes',
    REPO_ROOT / 'scripts/notify-upstream-changes.py',
)
notifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(notifier)


class _CaptureStdin(io.BytesIO):
    def __init__(self):
        super().__init__()
        self.captured = b''

    def close(self):
        if not self.closed:
            self.captured = self.getvalue()
        super().close()


class _FakeProc:
    def __init__(self, stdout_bytes=b'', stderr_bytes=b'', returncode=0, http_code=200):
        self.stdin = _CaptureStdin()
        self.stdout = io.BytesIO(stdout_bytes)
        meta = f'\n{notifier.CURL_META_PREFIX}{http_code}\t\n'.encode('utf-8') if http_code is not None else b''
        self.stderr = io.BytesIO(stderr_bytes + meta)
        self._returncode = returncode
        self.killed = False

    def kill(self):
        self.killed = True

    def wait(self):
        return self._returncode


_PUBLIC_DNS = [(2, 1, 6, '', ('93.184.216.34', 443))]


class ClassifyAndFormatTests(unittest.TestCase):
    def test_up_to_date_report_stays_silent(self):
        report = {
            'checkedAt': '2026-12-08T07:00:00.000Z',
            'totalPlugins': 19,
            'updatesCount': 0,
            'errorCount': 0,
            'updates': [],
            'errors': [],
        }
        summary = notifier.classify_report(report)
        self.assertEqual('up_to_date', summary['status'])
        self.assertFalse(summary['shouldNotify'])
        self.assertFalse(summary['coreChecked'])
        self.assertNotIn('核心', summary['title'])

    def test_store_layout_errors_are_labeled_separately_and_updates_combined(self):
        store_only = {
            'checkedAt': '2026-12-08T07:00:00.000Z',
            'totalPlugins': 19,
            'updatesCount': 0,
            'errorCount': 1,
            'updates': [],
            'errors': [{
                'skill': 'halo-plugin-docsme',
                'pluginId': 'plugin-docsme',
                'upstream': 'https://www.halo.run/store/apps/app-yffxw',
                'message': 'Incomplete Halo Store release coverage at .../releases',
            }],
        }
        s1 = notifier.classify_report(store_only)
        self.assertEqual('errors', s1['status'])
        self.assertTrue(s1['shouldNotify'])
        self.assertEqual(1, s1['storeErrorCount'])
        self.assertIn('商店页面', s1['title'])
        self.assertIn('[商店解析/改版]', s1['markdown'])

        both = {
            'checkedAt': '2026-12-08T07:00:00.000Z',
            'totalPlugins': 19,
            'updatesCount': 1,
            'errorCount': 1,
            'updates': [{
                'skill': 'halo-plugin-photos',
                'pluginId': 'PluginPhotos',
                'sourceKind': 'github',
                'baselineVersion': '2.1.2',
                'upstreamVersion': '2.2.0',
                'compareUrl': 'https://github.com/halo-sigs/plugin-photos/compare/v2.1.2...v2.2.0',
            }],
            'errors': [{
                'skill': 'halo-plugin-steamview',
                'pluginId': 'steamview',
                'upstream': 'https://www.halo.run/store/apps/app-hq8t1vfs',
                'message': 'Could not parse stable release version',
            }],
        }
        s2 = notifier.classify_report(both)
        self.assertEqual('updates_and_errors', s2['status'])
        self.assertIn('PluginPhotos 2.1.2→2.2.0', s2['body'])
        self.assertIn('compare/v2.1.2...v2.2.0', s2['markdown'])

        for fmt in notifier.WEBHOOK_FORMATS:
            payload = notifier.build_webhook_payload(s2, fmt)
            self.assertIsInstance(payload, dict)
            json.dumps(payload)
            if fmt == 'json':
                self.assertEqual('halo-plugin-skills.upstream-check', payload['event'])
                self.assertEqual('updates_and_errors', payload['status'])
                self.assertEqual(1, payload['updatesCount'])
            elif fmt == 'bark':
                self.assertEqual('halo-plugin-skills', payload['group'])
                self.assertTrue(payload['title'] and payload['body'])
            elif fmt == 'feishu':
                self.assertEqual('text', payload['msg_type'])
                self.assertIn('PluginPhotos', payload['content']['text'])
            elif fmt == 'dingtalk':
                self.assertEqual('markdown', payload['msgtype'])
                self.assertIn('PluginPhotos', payload['markdown']['text'])
            elif fmt == 'wecom':
                self.assertEqual('markdown', payload['msgtype'])
                self.assertIn('PluginPhotos', payload['markdown']['content'])
            elif fmt == 'slack':
                self.assertIn('PluginPhotos', payload['text'])
            elif fmt == 'discord':
                self.assertIn('PluginPhotos', payload['content'])

    def test_core_update_is_included_in_summary_without_changing_plugin_counts(self):
        report = {
            'checkedAt': '2026-12-20T00:00:00Z',
            'totalPlugins': 32,
            'updatesCount': 0,
            'errorCount': 0,
            'pluginErrorCount': 0,
            'updates': [],
            'errors': [],
            'coreUpdatesCount': 1,
            'coreErrorCount': 0,
            'coreChecked': True,
            'coreUpdates': [{
                'edition': 'community',
                'baselineVersion': '2.28.0',
                'upstreamVersion': '2.29.0',
                'releaseUrl': 'https://github.com/halo-dev/halo/releases/tag/v2.29.0',
            }],
            'coreErrors': [],
        }
        summary = notifier.classify_report(report)
        self.assertTrue(summary['shouldNotify'])
        self.assertEqual(0, summary['updatesCount'])
        self.assertEqual(1, summary['coreUpdatesCount'])
        self.assertIn('2.28.0', summary['markdown'])

    def test_skipped_core_check_does_not_claim_core_was_checked(self):
        report = {
            'checkedAt': '2026-12-20T00:00:00Z',
            'totalPlugins': 32,
            'updatesCount': 0,
            'errorCount': 0,
            'updates': [],
            'errors': [],
            'coreUpdates': [],
            'coreErrors': [],
            'coreUpdatesCount': 0,
            'coreErrorCount': 0,
            'coreChecked': False,
        }
        summary = notifier.classify_report(report)
        self.assertFalse(summary['coreChecked'])
        self.assertEqual('插件巡检无更新', summary['title'].split('：', 1)[1])
        self.assertIn('32 个插件均无新版本', summary['subtitle'])
        self.assertNotIn('核心', summary['markdown'])

    def test_count_mismatch_or_bad_shape_is_rejected(self):
        with self.assertRaises(ValueError):
            notifier.classify_report({'updates': [], 'errors': [], 'updatesCount': 1, 'errorCount': 0})
        with self.assertRaises(ValueError):
            notifier.classify_report({'updates': [], 'errors': [], 'errorCount': True})
        with self.assertRaises(ValueError):
            notifier.classify_report({'updates': [], 'errors': [], 'coreUpdatesCount': True})
        with self.assertRaises(ValueError):
            notifier.classify_report({'updates': [], 'errors': [], 'coreErrorCount': False})
        with self.assertRaises(ValueError):
            notifier.classify_report({'updates': [], 'errors': [], 'coreChecked': 'false'})
        with self.assertRaises(ValueError):
            notifier.classify_report([])

    def test_standalone_core_report_and_core_store_errors_are_classified(self):
        standalone = {
            'checkedAt': '2026-12-20T00:00:00Z',
            'totalCoreEditions': 2,
            'coreUpdatesCount': 1,
            'errorCount': 1,
            'updates': [{
                'edition': 'community',
                'baselineVersion': '2.28.0',
                'upstreamVersion': '2.29.0',
                'releaseUrl': 'https://github.com/halo-dev/halo/releases/tag/v2.29.0',
            }],
            'errors': [{
                'edition': 'official-distribution',
                'upstream': 'https://www.halo.run/store/apps/app-core',
                'message': 'Could not parse stable release version',
            }],
        }
        summary = notifier.classify_report(standalone)
        self.assertTrue(summary['coreChecked'])
        self.assertEqual('updates_and_errors', summary['status'])
        self.assertEqual(0, summary['updatesCount'])
        self.assertEqual(1, summary['coreUpdatesCount'])
        self.assertEqual(1, summary['errorCount'])
        self.assertEqual(1, summary['storeErrorCount'])
        self.assertIn('[商店解析/改版]', summary['markdown'])
        self.assertIn('商店解析异常', summary['body'])


class DeliverySecurityTests(unittest.TestCase):
    def test_macos_desktop_passes_untrusted_text_strictly_via_argv(self):
        summary = {
            'title': 'title "; do shell script "id"',
            'subtitle': 'sub `whoami`',
            'body': 'body \\"$(rm -rf /)"',
            'errorCount': 1,
        }
        fake_res = SimpleNamespace(returncode=0, stderr='')
        with mock.patch.object(notifier.platform, 'system', return_value='Darwin'), \
             mock.patch.object(notifier.shutil, 'which', return_value='/usr/bin/osascript'), \
             mock.patch.object(notifier.subprocess, 'run', return_value=fake_res) as run_mock:
            driver = notifier.send_desktop_notification(summary)
        self.assertEqual('macos-osascript', driver)
        cmd = run_mock.call_args.args[0]
        self.assertEqual(['osascript', '-e', notifier._APPLESCRIPT_NOTIFY], cmd[:3])
        self.assertEqual([summary['title'], summary['body'], summary['subtitle']], cmd[3:])
        self.assertNotIn('do shell script', cmd[2])

    def test_wecom_payload_respects_4096_utf8_byte_limit(self):
        long_zh = '中文测试内容插件更新说明' * 300  # > 10,000 UTF-8 bytes
        summary = {
            'status': 'updates',
            'title': '更新提醒',
            'subtitle': '19 个插件',
            'body': long_zh[:200],
            'markdown': long_zh,
            'checkedAt': '2026-12-08T00:00:00Z',
            'totalPlugins': 19,
            'updatesCount': 1,
            'errorCount': 0,
            'storeErrorCount': 0,
        }
        wecom = notifier.build_webhook_payload(summary, 'wecom')
        self.assertLessEqual(len(wecom['markdown']['content'].encode('utf-8')), 4096)
        ding = notifier.build_webhook_payload(summary, 'dingtalk')
        self.assertLessEqual(len(ding['markdown']['text'].encode('utf-8')), 4096)

    def test_webhook_uses_curl_q_stdin_rejects_unsafe_urls_checks_ack_and_redacts_secret_path(self):
        http_safe = notifier._load_bundled_module('halo_skills_http_safe', notifier.BUNDLED_HTTP_SAFE_PATH)
        secret_url = 'https://hooks.example.com/services/secret-token-xyz-999'
        ok_proc = _FakeProc(stdout_bytes=b'{"errcode":0,"errmsg":"ok"}', stderr_bytes=b'x' * 80_000, returncode=0, http_code=200)
        with mock.patch.object(http_safe.socket, 'getaddrinfo', return_value=_PUBLIC_DNS), \
             mock.patch.object(http_safe.subprocess, 'Popen', return_value=ok_proc) as popen_mock:
            code = notifier.send_webhook_notification(secret_url, {'hello': '世界'}, http_safe=http_safe, fmt='wecom')
        self.assertEqual(200, code)
        cmd = popen_mock.call_args.args[0]
        self.assertEqual(['curl', '-q'], cmd[:2])
        self.assertNotIn('-L', cmd)
        self.assertNotIn('secret-token-xyz-999', ' '.join(cmd))
        self.assertIn(b'request = "POST"', ok_proc.stdin.captured)
        self.assertIn(b'noproxy = "*"', ok_proc.stdin.captured)
        self.assertIn(b'resolve = "hooks.example.com:443:93.184.216.34"', ok_proc.stdin.captured)

        # Provider application-level rejection inside HTTP 200 must raise WITHOUT echoing raw errmsg/secrets
        rej_proc = _FakeProc(stdout_bytes=b'{"errcode":40058,"errmsg":"echo /hook/secret-token-xyz-999"}', http_code=200)
        with mock.patch.object(http_safe.socket, 'getaddrinfo', return_value=_PUBLIC_DNS), \
             mock.patch.object(http_safe.subprocess, 'Popen', return_value=rej_proc):
            with self.assertRaises(RuntimeError) as ctx:
                notifier.send_webhook_notification(secret_url, {'a': 1}, http_safe=http_safe, fmt='wecom')
        self.assertIn('40058', str(ctx.exception))
        self.assertNotIn('secret-token-xyz-999', str(ctx.exception))

        # Feishu long Chinese payload serialized with ensure_ascii=True must stay strictly under 20 KB
        big_summary = {
            'status': 'updates', 'title': 't', 'subtitle': 's', 'body': 'b',
            'markdown': '中文通知内容' * 1200,
            'checkedAt': '2026-12-08T00:00:00Z', 'totalPlugins': 1,
            'updatesCount': 1, 'errorCount': 0, 'storeErrorCount': 0,
        }
        feishu_payload = notifier.build_webhook_payload(big_summary, 'feishu')
        wire_len = len(json.dumps(feishu_payload, ensure_ascii=True).encode('utf-8'))
        self.assertLessEqual(wire_len, 20000)

        # Slack and Bark must reject empty HTTP 200 and `{}`; boolean False must NOT match numeric 0
        for fmt_bad, body_bad in (
            ('slack', ''), ('slack', '{}'), ('slack', '{"ok":false}'),
            ('bark', ''), ('bark', '{}'), ('bark', '{"code":400}'),
            ('wecom', '{"errcode":false}'), ('feishu', '{"code":false}'),
        ):
            with self.assertRaises(RuntimeError, msg=f'{fmt_bad}:{body_bad}'):
                notifier.validate_webhook_response(fmt_bad, 200, body_bad)
        notifier.validate_webhook_response('slack', 200, 'ok')
        notifier.validate_webhook_response('slack', 200, '{"ok":true}')
        notifier.validate_webhook_response('bark', 200, '{"code":200}')

        # Partial path/query scrubbing strips webhook secrets even without full URL match
        scrubbed = notifier._scrub_webhook_url(
            'gateway rejected /services/SECRET_PATH?key=TOK999',
            'https://hooks.example.com/services/SECRET_PATH?key=TOK999',
        )
        self.assertNotIn('SECRET_PATH', scrubbed)
        self.assertNotIn('TOK999', scrubbed)
        # Malformed IPv6 URL must not crash _scrub_webhook_url (preserves exit code 3 in CLI)
        bad_ipv6 = 'https://[bad-ipv6/secret-token-xyz'
        scrubbed_bad = notifier._scrub_webhook_url(f'bad {bad_ipv6}', bad_ipv6)
        self.assertNotIn('secret-token-xyz', scrubbed_bad)
        self.assertIn('REDACTED', scrubbed_bad)

        feishu_rej = _FakeProc(stdout_bytes=b'{"code":19001,"msg":"bad sign"}', http_code=200)
        with mock.patch.object(http_safe.socket, 'getaddrinfo', return_value=_PUBLIC_DNS), \
             mock.patch.object(http_safe.subprocess, 'Popen', return_value=feishu_rej):
            with self.assertRaises(RuntimeError):
                notifier.send_webhook_notification(secret_url, {'a': 1}, http_safe=http_safe, fmt='feishu')

        err_proc = _FakeProc(stderr_bytes=f'failed connecting to {secret_url}'.encode('utf-8'), returncode=7, http_code=None)
        with mock.patch.object(http_safe.socket, 'getaddrinfo', return_value=_PUBLIC_DNS), \
             mock.patch.object(http_safe.subprocess, 'Popen', return_value=err_proc):
            with self.assertRaises(RuntimeError) as ctx:
                notifier.send_webhook_notification(secret_url, {'a': 1}, http_safe=http_safe)
        self.assertNotIn('secret-token-xyz-999', str(ctx.exception))
        self.assertIn('[REDACTED]', str(ctx.exception))

        for bad_url in (
            'http://hooks.example.com/plain/top-secret-key?tok=999',
            'https://127.0.0.1/internal/top-secret-key',
            'https://169.254.169.254/latest/meta-data/',
            'https://hooks.example.com:8443/custom/top-secret-key',
            'https://hooks.example.com/ok/top-secret-key\nheader = "X-Evil: 1"',
        ):
            with self.assertRaises(ValueError) as ctx:
                notifier.send_webhook_notification(bad_url, {'a': 1}, http_safe=http_safe)
            self.assertNotIn('top-secret-key', str(ctx.exception))
            self.assertNotIn('tok=999', str(ctx.exception))

        # Multi-arg transport exceptions (e.g., TimeoutExpired) must wrap as RuntimeError without TypeError (F022)
        boom_http = mock.Mock()
        boom_http.http_post_json.side_effect = notifier.subprocess.TimeoutExpired(
            ['curl', secret_url], 12
        )
        with self.assertRaises(RuntimeError) as ctx:
            notifier.send_webhook_notification(secret_url, {'a': 1}, http_safe=boom_http)
        self.assertNotIn('secret-token-xyz-999', str(ctx.exception))


class CliIntegrationTests(unittest.TestCase):
    def test_run_mode_notifies_on_error_and_preserves_exit_code_1_and_stdout_report(self):
        fake_report = {
            'checkedAt': '2026-12-08T07:00:00.000Z',
            'totalPlugins': 1,
            'upToDateCount': 0,
            'updatesCount': 0,
            'errorCount': 1,
            'updates': [],
            'errors': [{'skill': 'halo-plugin-docsme', 'pluginId': 'plugin-docsme', 'message': 'Halo Store parse failed'}],
            'plugins': [],
        }
        fake_detector = SimpleNamespace(check_all=lambda root, concurrency=6: fake_report)
        out = io.StringIO()
        err = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, \
             mock.patch.object(notifier, '_load_bundled_module', return_value=fake_detector), \
             mock.patch.object(notifier, 'send_desktop_notification', return_value='macos-osascript') as desk_mock, \
             mock.patch.dict(os.environ, {}, clear=True), \
             contextlib.redirect_stdout(out), \
             contextlib.redirect_stderr(err):
            rc = notifier.main(['--run', '--skills-root', tmp, '--core-edition', 'none', '--desktop'])
        self.assertEqual(1, rc)
        desk_mock.assert_called_once()
        got_report = json.loads(out.getvalue())
        self.assertEqual(fake_report, {key: got_report[key] for key in fake_report})
        self.assertEqual([], got_report['coreUpdates'])
        self.assertEqual([], got_report['coreErrors'])
        self.assertFalse(got_report['coreChecked'])
        desktop_summary = desk_mock.call_args.args[0]
        self.assertNotIn('核心', desktop_summary['title'])

    def test_up_to_date_report_does_not_call_desktop_unless_always(self):
        ok_report = {'checkedAt': '2026-12-08T07:00:00.000Z', 'totalPlugins': 19, 'updatesCount': 0, 'errorCount': 0, 'updates': [], 'errors': []}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'report.json'
            p.write_text(json.dumps(ok_report), encoding='utf-8')
            with mock.patch.object(notifier, 'send_desktop_notification') as desk_mock, \
                 mock.patch.dict(os.environ, {}, clear=True):
                self.assertEqual(0, notifier.main(['--report', str(p), '--desktop']))
                desk_mock.assert_not_called()
                self.assertEqual(0, notifier.main(['--report', str(p), '--desktop', '--always']))
                desk_mock.assert_called_once()

    def test_delivery_failure_returns_exit_code_3_and_bad_json_returns_2(self):
        upd_report = {'updatesCount': 1, 'errorCount': 0, 'updates': [{'pluginId': 'x', 'baselineVersion': '1.0.0', 'upstreamVersion': '1.1.0'}], 'errors': []}
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'report.json'
            p.write_text(json.dumps(upd_report), encoding='utf-8')
            err = io.StringIO()
            with mock.patch.object(notifier, 'send_desktop_notification', side_effect=RuntimeError('no display')), \
                 mock.patch.dict(os.environ, {}, clear=True), \
                 contextlib.redirect_stderr(err):
                rc = notifier.main(['--report', str(p), '--desktop'])
            self.assertEqual(3, rc)
            self.assertIn('notify_failed', err.getvalue())

            bad = Path(tmp) / 'bad.json'
            bad.write_text('{broken', encoding='utf-8')
            err2 = io.StringIO()
            with contextlib.redirect_stderr(err2):
                self.assertEqual(2, notifier.main(['--report', str(bad), '--desktop']))


if __name__ == '__main__':
    unittest.main()
