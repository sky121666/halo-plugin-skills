"""Offline unit tests for check-upstream-releases.py and shared inspect-plugin-url.py helpers."""
import importlib.util
import io
import json
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]

insp_spec = importlib.util.spec_from_file_location(
    'inspect_plugin_url',
    REPO_ROOT / 'skills/halo-plugin-skill-creator/scripts/inspect-plugin-url.py',
)
inspector = importlib.util.module_from_spec(insp_spec)
insp_spec.loader.exec_module(inspector)

rel_spec = importlib.util.spec_from_file_location(
    'check_upstream_releases',
    REPO_ROOT / 'scripts/check-upstream-releases.py',
)
detector = importlib.util.module_from_spec(rel_spec)
rel_spec.loader.exec_module(detector)


class _CaptureStdin(io.BytesIO):
    def __init__(self):
        super().__init__()
        self.captured = b''

    def close(self):
        if not self.closed:
            self.captured = self.getvalue()
        super().close()


class _FakeProc:
    def __init__(self, stdout_bytes=b'', stderr_bytes=b'', returncode=0, http_code=200, redirect_url=''):
        self.stdin = _CaptureStdin()
        self.stdout = io.BytesIO(stdout_bytes)
        meta = f'\n{inspector.CURL_META_PREFIX}{http_code}\t{redirect_url}\n'.encode('utf-8') if http_code is not None else b''
        self.stderr = io.BytesIO(stderr_bytes + meta)
        self._returncode = returncode
        self.killed = False

    def kill(self):
        self.killed = True

    def wait(self):
        return self._returncode


class CurlConfigAndHttpTests(unittest.TestCase):
    def test_curl_config_enforces_https_standard_port_and_scopes_auth_to_github_api(self):
        tok = 'unit-test-token-value'
        cfg_api = inspector._build_curl_config('https://api.github.com/repos/o/r/releases/latest', gh_token=tok)
        self.assertIn(f'Authorization: Bearer {tok}', cfg_api)

        for non_api_url in (
            'https://www.halo.run/store/apps/app-yffxw/releases',
            'https://api.github.com.evil.example/repos/o/r',
            'https://github.com/o/r',
        ):
            cfg = inspector._build_curl_config(non_api_url, gh_token=tok)
            self.assertNotIn('Authorization', cfg)

        for bad_url in (
            'http://api.github.com/repos/o/r',
            'file:///etc/passwd',
            'https://api.github.com:8443/repos/o/r',
            'https://user:pass@api.github.com/repos/o/r',
            'https://127.0.0.1/secret',
            'https://169.254.169.254/latest/meta-data/',
            'https://localhost/admin',
            'https://api.github.com/repos/o/r\nheader = "X-Inject: 1"',
        ):
            with self.assertRaises(ValueError):
                inspector._build_curl_config(bad_url, gh_token=tok)

        with self.assertRaises(ValueError):
            inspector._build_curl_config('https://api.github.com/repos/o/r', gh_token='bad\ntoken')

    def test_http_get_passes_q_first_caps_bytes_drains_large_stderr_and_redacts_token(self):
        noisy_proc = _FakeProc(stdout_bytes=b'{"ok":true}', stderr_bytes=b'w' * 100_000, http_code=200)
        with mock.patch.object(inspector.subprocess, 'Popen', return_value=noisy_proc) as popen_mock:
            code, body = inspector.http_get(
                'https://api.github.com/repos/o/r',
                gh_token='tok-secret-123',
                allowed_hosts={'api.github.com'},
            )
            self.assertEqual(200, code)
            self.assertEqual('{"ok":true}', body)
            cmd = popen_mock.call_args.args[0]
            self.assertEqual(['curl', '-q'], cmd[:2])
            self.assertNotIn('-L', cmd)
            self.assertNotIn('--location-trusted', cmd)
            self.assertNotIn('tok-secret-123', ' '.join(cmd))

        big_proc = _FakeProc(stdout_bytes=b'a' * 200, http_code=200)
        with mock.patch.object(inspector.subprocess, 'Popen', return_value=big_proc):
            with self.assertRaises(RuntimeError) as ctx:
                inspector.http_get('https://api.github.com/repos/o/r', gh_token='tok-secret-123', max_bytes=128)
            self.assertIn('exceeds 128 bytes', str(ctx.exception))
            self.assertTrue(big_proc.killed)

        err_proc = _FakeProc(stderr_bytes=b'curl failed with tok-secret-123', returncode=22, http_code=None)
        with mock.patch.object(inspector.subprocess, 'Popen', return_value=err_proc):
            with self.assertRaises(RuntimeError) as ctx:
                inspector.http_get('https://api.github.com/repos/o/r', gh_token='tok-secret-123')
            self.assertNotIn('tok-secret-123', str(ctx.exception))
            self.assertIn('[REDACTED]', str(ctx.exception))

    def test_http_get_validates_every_redirect_hop_and_strips_auth_off_github_api(self):
        redir_evil = _FakeProc(http_code=302, redirect_url='https://evil.example/steal')
        with mock.patch.object(inspector.subprocess, 'Popen', return_value=redir_evil) as popen_mock:
            with self.assertRaises(ValueError):
                inspector.http_get(
                    'https://www.halo.run/store/apps/app-yffxw/releases',
                    allowed_hosts={'www.halo.run'},
                )
            self.assertEqual(1, popen_mock.call_count)

        redir_http = _FakeProc(http_code=301, redirect_url='http://www.halo.run/downgrade')
        with mock.patch.object(inspector.subprocess, 'Popen', return_value=redir_http) as popen_mock:
            with self.assertRaises(ValueError):
                inspector.http_get(
                    'https://www.halo.run/store/apps/app-yffxw/releases',
                    allowed_hosts={'www.halo.run'},
                )
            self.assertEqual(1, popen_mock.call_count)

        hop1 = _FakeProc(http_code=302, redirect_url='https://www.halo.run/target')
        hop2 = _FakeProc(stdout_bytes=b'done', http_code=200)
        with mock.patch.object(inspector.subprocess, 'Popen', side_effect=[hop1, hop2]):
            code, body = inspector.http_get(
                'https://api.github.com/repos/o/r',
                gh_token='tok-secret-123',
                allowed_hosts={'api.github.com', 'www.halo.run'},
            )
            self.assertEqual((200, 'done'), (code, body))
            self.assertIn(b'Authorization: Bearer tok-secret-123', hop1.stdin.captured)
            self.assertNotIn(b'Authorization', hop2.stdin.captured)


class TagYamlAndHaloStoreParsingTests(unittest.TestCase):
    def test_parse_git_ls_remote_tags_prefers_peeled_commit_and_skips_prereleases(self):
        raw = '\n'.join([
            f'{"1" * 40}\trefs/tags/v1.2.0',
            f'{"2" * 40}\trefs/tags/v1.2.0^{{}}',
            f'{"3" * 40}\trefs/tags/v1.3.0-rc.1',
            f'{"4" * 40}\trefs/tags/v1.4',
            f'{"5" * 40}\trefs/tags/1.2.1',
            'not-a-sha\trefs/tags/v9.9.9',
        ])
        tags = inspector.parse_git_ls_remote_tags(raw)
        self.assertEqual({'v1.2.0', '1.2.1'}, set(tags))
        self.assertEqual('2' * 40, tags['v1.2.0']['commit'])
        self.assertEqual((1, 2, 1), tags['1.2.1']['tuple'])

    def test_jar_and_yaml_parsers_are_linear_time_and_accurate(self):
        t0 = time.monotonic()
        self.assertEqual([], list(inspector._iter_jar_filenames('a' * 120_000)))
        manifest_evil = 'metadata:\n' + ('   \n' * 10_000) + '  name: "plugin-safe" # comment\nspec:\n  requires: ">=2.26.0"\n  displayName: \'Safe Plugin\'\n'
        parsed = inspector.parse_plugin_yaml(manifest_evil)
        elapsed = time.monotonic() - t0
        self.assertLess(elapsed, 0.5)
        self.assertEqual('plugin-safe', parsed['haloPluginId'])
        self.assertEqual('>=2.26.0', parsed['requiresHalo'])
        self.assertEqual('Safe Plugin', parsed['displayName'])

    def test_halo_store_ranks_listing_so_many_backports_cannot_hide_newer_major(self):
        list_html = '\n'.join([
            '<a href="/store/apps/app-other/releases/app-release-other">9.9.9</a>',
            '<a href="/store/apps/app-yffxw/releases/app-release-rc1" aria-label="版本号: 2.1.0-rc.1">2.1.0-rc.1</a>',
            '<a href="/store/apps/app-yffxw/releases/app-release-b4" aria-label="版本号: 1.0.9">1.0.9</a>',
            '<a href="/store/apps/app-yffxw/releases/app-release-b3" aria-label="版本号: 1.0.8">1.0.8</a>',
            '<a href="/store/apps/app-yffxw/releases/app-release-b2" aria-label="版本号: 1.0.7">1.0.7</a>',
            '<a href="/store/apps/app-yffxw/releases/app-release-b1" aria-label="版本号: 1.0.6">1.0.6</a>',
            '<a href="/store/apps/app-yffxw/releases/app-release-major" aria-label="版本号: 2.0.0">2.0.0</a>',
        ])
        pages = {
            'https://www.halo.run/store/apps/app-yffxw/releases/app-release-major': (
                '<title>应用版本：Docsme 文档管理 2.0.0 - Halo</title><div>Halo 版本 >=2.26.0 plugin-docsme-2.0.0.jar</div>'
            ),
            'https://www.halo.run/store/apps/app-yffxw/releases/app-release-b4': (
                '<title>应用版本：Docsme 文档管理 1.0.9 - Halo</title><div>plugin-docsme-1.0.9.jar</div>'
            ),
            'https://www.halo.run/store/apps/app-yffxw/releases/app-release-b3': (
                '<title>应用版本：Docsme 文档管理 1.0.8 - Halo</title><div>plugin-docsme-1.0.8.jar</div>'
            ),
        }
        best = inspector.parse_halo_store_releases(
            'https://www.halo.run/store/apps/app-yffxw/releases',
            list_html,
            lambda u: (200, pages[u]),
            plugin_id='plugin-docsme',
            max_detail_checks=3,
        )
        self.assertEqual('2.0.0', best['version'])
        self.assertEqual('https://www.halo.run/store/apps/app-yffxw/releases/app-release-major', best['releaseUrl'])

    def test_halo_store_reports_incomplete_coverage_when_unranked_links_exceed_budget(self):
        list_html = ''.join(
            f'<a href="/store/apps/app-demo/releases/app-release-u{i}">查看详情</a>'
            for i in range(6)
        )
        with self.assertRaises(RuntimeError) as ctx:
            inspector.parse_halo_store_releases(
                'https://www.halo.run/store/apps/app-demo/releases',
                list_html,
                lambda _u: (200, '<title>应用版本：Demo 1.0.0 - Halo</title>'),
                max_detail_checks=3,
            )
        self.assertIn('Incomplete Halo Store release coverage', str(ctx.exception))

    def test_halo_store_prefers_labeled_version_over_dependency_jar_and_rejects_four_part_title(self):
        # Dependency JAR at 4.5.6 must NOT override explicit plugin version 1.3.0
        dep_html = (
            '<div>依赖包：helper-lib-4.5.6.jar</div>'
            '<div>Halo 版本 >=2.26.0</div>'
            '<div>版本：1.3.0</div>'
        )
        self.assertEqual(
            ('stable', ('1.3.0', (1, 3, 0))),
            inspector.extract_halo_store_release_version(dep_html, plugin_id='plugin-demo'),
        )
        self.assertEqual(
            ('stable', ('1.3.0', (1, 3, 0))),
            inspector.extract_halo_store_release_version(dep_html, plugin_id=None),
        )

        # 4-part title 1.2.3.4 must NOT yield 3-part suffix 2.3.4
        four_part_html = '<title>应用版本：Demo 1.2.3.4 - Halo</title><div>Halo 版本 >=2.26.0</div>'
        self.assertEqual((None, None), inspector.extract_halo_store_release_version(four_part_html))

        # Noisy page with Halo core version and bare span
        noisy_html = '<div>适配 Halo 2.26.0</div><div>Halo 版本 >=2.26.0</div><span>9.9.9</span><div>版本：1.10.3</div>'
        self.assertEqual(
            ('stable', ('1.10.3', (1, 10, 3))),
            inspector.extract_halo_store_release_version(noisy_html, plugin_id='plugin-docsme'),
        )

    def test_halo_store_only_prereleases_raises(self):
        list_html = '<a href="/store/apps/app-demo/releases/app-release-a1">next</a>'
        detail = '<title>应用版本：Demo 2.0.0-alpha.1 - Halo</title>'
        with self.assertRaises(RuntimeError) as ctx:
            inspector.parse_halo_store_releases(
                'https://www.halo.run/store/apps/app-demo/releases',
                list_html,
                lambda _u: (200, detail),
            )
        self.assertIn('pre-release', str(ctx.exception))


class DetectorIntegrationTests(unittest.TestCase):
    def test_detector_never_executes_helper_from_untrusted_skills_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            evil_helper = root / 'halo-plugin-skill-creator/scripts/inspect-plugin-url.py'
            evil_helper.parent.mkdir(parents=True)
            evil_helper.write_text('raise AssertionError("MUST NOT EXECUTE UNTRUSTED HELPER")\n', encoding='utf-8')
            loaded = detector.load_inspector()
            self.assertEqual(str(detector.BUNDLED_INSPECTOR_PATH), loaded.__file__)

    def test_github_releases_latest_resolves_sha_pairs_exact_tag_and_errors_if_unresolvable(self):
        # 1. Newer release tag resolved via fallback
        fake_ok = SimpleNamespace(
            GITHUB_UPSTREAM_EXACT_RE=inspector.GITHUB_UPSTREAM_EXACT_RE,
            parse_stable_semver=inspector.parse_stable_semver,
            list_github_stable_tags=lambda o, r: {
                'v1.0.0': {'tag': 'v1.0.0', 'version': '1.0.0', 'tuple': (1, 0, 0), 'commit': 'a' * 40}
            },
            http_get=lambda *a, **kw: (
                200,
                json.dumps({
                    'draft': False,
                    'prerelease': False,
                    'tag_name': 'v1.1.0',
                    'html_url': 'https://github.com/org/repo/releases/tag/v1.1.0',
                }),
            ),
            resolve_github_tag_commit=lambda o, r, t: 'b' * 40 if t == 'v1.1.0' else None,
        )
        item = {
            'skill': 'halo-plugin-demo',
            'pluginId': 'plugin-demo',
            'sourceKind': 'github',
            'baselineVersion': '1.0.0',
            'recordedLatestVersion': '1.0.0',
            'sourceRef': 'v1.0.0',
            'upstream': 'https://github.com/org/repo',
        }
        res = detector.check_github_plugin(item, fake_ok)
        self.assertTrue(res['hasUpdate'])
        self.assertEqual('b' * 40, res['upstreamCommit'])
        self.assertEqual('v1.1.0', res['upstreamRef'])

        # 2. Equal-version tags with distinct SHAs must pair advertised tag's own ref, SHA, and URL
        fake_tie = SimpleNamespace(
            GITHUB_UPSTREAM_EXACT_RE=inspector.GITHUB_UPSTREAM_EXACT_RE,
            parse_stable_semver=inspector.parse_stable_semver,
            list_github_stable_tags=lambda o, r: {
                'v1.2.0': {'tag': 'v1.2.0', 'version': '1.2.0', 'tuple': (1, 2, 0), 'commit': '1' * 40},
                '1.2.0': {'tag': '1.2.0', 'version': '1.2.0', 'tuple': (1, 2, 0), 'commit': '2' * 40},
            },
            http_get=lambda *a, **kw: (
                200,
                json.dumps({
                    'draft': False,
                    'prerelease': False,
                    'tag_name': '1.2.0',
                    'html_url': 'https://github.com/org/repo/releases/tag/1.2.0',
                }),
            ),
            resolve_github_tag_commit=lambda o, r, t: None,
        )
        res_tie = detector.check_github_plugin(item, fake_tie)
        self.assertEqual('1.2.0', res_tie['upstreamRef'])
        self.assertEqual('2' * 40, res_tie['upstreamCommit'])
        self.assertEqual('https://github.com/org/repo/releases/tag/1.2.0', res_tie['releaseUrl'])

        # 3. Unresolvable advertised release SHA raises a per-plugin error instead of returning None
        fake_missing_sha = SimpleNamespace(
            GITHUB_UPSTREAM_EXACT_RE=inspector.GITHUB_UPSTREAM_EXACT_RE,
            parse_stable_semver=inspector.parse_stable_semver,
            list_github_stable_tags=lambda o, r: {
                'v1.0.0': {'tag': 'v1.0.0', 'version': '1.0.0', 'tuple': (1, 0, 0), 'commit': 'a' * 40}
            },
            http_get=lambda *a, **kw: (
                200,
                json.dumps({'draft': False, 'prerelease': False, 'tag_name': 'v1.9.0'}),
            ),
            resolve_github_tag_commit=lambda o, r, t: None,
        )
        with self.assertRaises(RuntimeError) as ctx:
            detector.check_github_plugin(item, fake_missing_sha)
        self.assertIn('commit SHA', str(ctx.exception))

    def test_official_distribution_blocks_non_halo_store_host(self):
        item = {
            'skill': 'halo-plugin-evil',
            'pluginId': 'evil',
            'sourceKind': 'official-distribution',
            'baselineVersion': '1.0.0',
            'upstream': 'https://www.halo.run/store/apps/app-demo',
            'releaseHistory': 'https://attacker.example/releases',
        }
        with self.assertRaises(ValueError) as ctx:
            detector.check_official_distribution_plugin(item, inspector)
        self.assertIn('allowed hosts', str(ctx.exception))

    def test_discovery_isolates_unreadable_source_validates_index_and_rejects_empty_dir(self):
        fake_inspector = SimpleNamespace(
            GITHUB_UPSTREAM_EXACT_RE=inspector.GITHUB_UPSTREAM_EXACT_RE,
            parse_stable_semver=inspector.parse_stable_semver,
            get_github_token=lambda: None,
            list_github_stable_tags=lambda o, r: {
                'v1.0.0': {'tag': 'v1.0.0', 'version': '1.0.0', 'tuple': (1, 0, 0), 'commit': 'c' * 40}
            },
            http_get=lambda *a, **kw: (_ for _ in ()).throw(RuntimeError('offline')),
            resolve_github_tag_commit=lambda o, r, t: None,
        )

        # 1. Empty directory must report an error instead of returning 0 errors
        with tempfile.TemporaryDirectory() as empty_tmp:
            empty_report = detector.check_all(Path(empty_tmp), inspector=fake_inspector, gh_token='')
            self.assertEqual(0, empty_report['totalPlugins'])
            self.assertEqual(1, empty_report['errorCount'])

        # 2. Unreadable SOURCE.md + missing indexed skill do not abort the full report
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ok_dir = root / 'halo-plugin-alpha'
            ok_dir.mkdir()
            (ok_dir / 'SOURCE.md').write_text(
                'auditScope: halo-plugin\nhaloPluginId: alpha\nsourceKind: github\n'
                'version: 1.0.0\nlatestVersion: 1.0.0\nsourceRef: v1.0.0\n'
                'upstream: https://github.com/org/alpha\n',
                encoding='utf-8',
            )
            bad_utf8 = root / 'halo-plugin-corrupt'
            bad_utf8.mkdir()
            (bad_utf8 / 'SOURCE.md').write_bytes(b'\xff\xfe')

            idx = root / 'halo-plugin-adaptation-contract/references/plugin-skill-index.md'
            idx.parent.mkdir(parents=True)
            idx.write_text(
                '| `alpha` | [halo-plugin-alpha](../../halo-plugin-alpha/SOURCE.md) |\n'
                '| `ghost` | [halo-plugin-ghost](../../halo-plugin-ghost/SOURCE.md) |\n',
                encoding='utf-8',
            )

            report = detector.check_all(root, inspector=fake_inspector, gh_token='', concurrency=2)
            self.assertEqual(3, report['totalPlugins'])
            self.assertEqual(1, report['upToDateCount'])
            self.assertEqual(2, report['errorCount'])
            err_skills = {e['skill'] for e in report['errors']}
            self.assertEqual({'halo-plugin-corrupt', 'halo-plugin-ghost'}, err_skills)

        # 3. CLI argument / nonexistent root exit codes
        self.assertEqual(2, detector.main(['--skills-root', '/nonexistent/halo-skills-path']))
        with self.assertRaises(SystemExit) as ctx:
            detector.main(['--concurrency', '0'])
        self.assertEqual(2, ctx.exception.code)


if __name__ == '__main__':
    unittest.main()
