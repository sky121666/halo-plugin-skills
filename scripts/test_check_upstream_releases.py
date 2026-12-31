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
                inspector.http_get(
                    'https://api.github.com/repos/o/r',
                    gh_token='tok-secret-123',
                    max_bytes=128,
                    allowed_hosts={'api.github.com'},
                )
            self.assertIn('exceeds 128 bytes', str(ctx.exception))
            self.assertTrue(big_proc.killed)

        err_proc = _FakeProc(stderr_bytes=b'curl failed with tok-secret-123', returncode=22, http_code=None)
        with mock.patch.object(inspector.subprocess, 'Popen', return_value=err_proc):
            with self.assertRaises(RuntimeError) as ctx:
                inspector.http_get(
                    'https://api.github.com/repos/o/r',
                    gh_token='tok-secret-123',
                    allowed_hosts={'api.github.com'},
                )
            self.assertNotIn('tok-secret-123', str(ctx.exception))
            self.assertIn('[REDACTED]', str(ctx.exception))

        # Transient curl exit 28 timeout retries once on idempotent GET
        timeout_proc = _FakeProc(stderr_bytes=b'Connection timed out', returncode=28, http_code=None)
        ok_proc = _FakeProc(stdout_bytes=b'recovered', http_code=200)
        with mock.patch.object(inspector.subprocess, 'Popen', side_effect=[timeout_proc, ok_proc]) as p_mock:
            code, body = inspector.http_get(
                'https://www.halo.run/store/apps/app-demo',
                allowed_hosts={'www.halo.run'},
            )
            self.assertEqual((200, 'recovered'), (code, body))
            self.assertEqual(2, p_mock.call_count)

        # Halo Store repo-url with trailing slash upgrades cleanly to github sourceKind
        store_html = '<repo-stats repo-url="https://github.com/halo-sigs/plugin-umami/"></repo-stats>'
        fake_gh = {'sourceKind': 'github', 'haloPluginId': 'plugin-umami', 'version': '1.5.0'}
        with mock.patch.object(inspector, 'http_get', return_value=(200, store_html)), \
             mock.patch.object(inspector, 'inspect_github', return_value=dict(fake_gh)) as gh_mock:
            got = inspector.inspect_halo_store('app-KfOps', None)
            gh_mock.assert_called_once_with('halo-sigs', 'plugin-umami', None)
            self.assertEqual('github', got['sourceKind'])
            self.assertEqual('https://www.halo.run/store/apps/app-KfOps', got['discoveredViaHaloStore'])

    def test_validation_errors_omit_secret_path_query_and_untrusted_dns_is_pinned(self):
        for bad in (
            'http://hooks.example.test/secret-path-xyz?token=abc999',
            'https://hooks.example.test:8443/secret-path-xyz?token=abc999',
            'https://alice:pw123@hooks.example.test/secret-path-xyz',
        ):
            with self.assertRaises(ValueError) as ctx:
                inspector._validate_https_url(bad)
            msg = str(ctx.exception)
            self.assertNotIn('secret-path-xyz', msg)
            self.assertNotIn('abc999', msg)
            self.assertNotIn('pw123', msg)

        # Hostname resolving to loopback/private IP is rejected on untrusted generic URLs
        private_dns = [(2, 1, 6, '', ('127.0.0.1', 443))]
        with mock.patch.object(inspector._http_safe.socket, 'getaddrinfo', return_value=private_dns):
            with self.assertRaises(ValueError) as ctx:
                inspector.http_get('https://rebind.example.test/docs')
            self.assertIn('non-global', str(ctx.exception))

        # Global IP resolution pins exact address via curl `resolve =`
        public_dns = [(2, 1, 6, '', ('93.184.216.34', 443))]
        ok_proc = _FakeProc(stdout_bytes=b'ok', http_code=200)
        with mock.patch.object(inspector._http_safe.socket, 'getaddrinfo', return_value=public_dns), \
             mock.patch.object(inspector.subprocess, 'Popen', return_value=ok_proc):
            code, body = inspector.http_get('https://docs.example.test/page')
        self.assertEqual((200, 'ok'), (code, body))
        self.assertIn(b'resolve = "docs.example.test:443:93.184.216.34"', ok_proc.stdin.captured)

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

    def test_jar_yaml_title_and_html_strip_are_linear_time_and_handle_annotations_first(self):
        t0 = time.monotonic()
        self.assertEqual([], list(inspector._iter_jar_filenames('a' * 120_000)))
        self.assertIsNone(inspector._extract_title_text('<title ' * 20_000))
        _ = inspector._flatten_html_text('<' * 120_000)
        manifest_evil = 'metadata:\n' + ('   \n' * 10_000) + '  name: "plugin-safe" # comment\nspec:\n  requires: ">=2.26.0"\n  displayName: \'Safe Plugin\'\n'
        parsed = inspector.parse_plugin_yaml(manifest_evil)
        elapsed = time.monotonic() - t0
        self.assertLess(elapsed, 0.5)
        self.assertEqual('plugin-safe', parsed['haloPluginId'])
        self.assertEqual('>=2.26.0', parsed['requiresHalo'])
        self.assertEqual('Safe Plugin', parsed['displayName'])

        manifest_annot_first = (
            'apiVersion: plugin.halo.run/v1alpha1\n'
            'kind: Plugin\n'
            'metadata:\n'
            '  annotations:\n'
            '    store.halo.run/app-id: app-demo\n'
            '    name: nested-annotation-not-plugin-id\n'
            '  name: canonical-plugin\n'
            'spec:\n'
            '  author:\n'
            '    displayName: AuthorName\n'
            '  requires: ">=2.26.0"\n'
            '  displayName: "Canonical Display"\n'
        )
        p2 = inspector.parse_plugin_yaml(manifest_annot_first)
        self.assertEqual('canonical-plugin', p2['haloPluginId'])
        self.assertEqual('>=2.26.0', p2['requiresHalo'])
        self.assertEqual('Canonical Display', p2['displayName'])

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

    def test_halo_store_follows_pagination_and_rejects_overflow_or_unverified_higher_release(self):
        p1 = (
            '<a href="/store/apps/app-yffxw/releases/app-release-p1" aria-label="版本号: 1.0.9">1.0.9</a>'
            '<a href="?page=2&amp;size=30" rel="next" aria-label="下一页">Next</a>'
        )
        p2 = '<a href="/store/apps/app-yffxw/releases/app-release-p2" aria-label="版本号: 2.0.0">2.0.0</a>'
        pages = {
            'https://www.halo.run/store/apps/app-yffxw/releases?page=2&size=30': p2,
            'https://www.halo.run/store/apps/app-yffxw/releases/app-release-p1': '<title>应用版本：Demo 1.0.9 - Halo</title>',
            'https://www.halo.run/store/apps/app-yffxw/releases/app-release-p2': '<title>应用版本：Demo 2.0.0 - Halo</title>',
        }
        best = inspector.parse_halo_store_releases(
            'https://www.halo.run/store/apps/app-yffxw/releases',
            p1,
            lambda u: (200, pages[u]),
            max_pages=5,
        )
        self.assertEqual('2.0.0', best['version'])
        self.assertEqual('https://www.halo.run/store/apps/app-yffxw/releases/app-release-p2', best['releaseUrl'])

        # Pagination exceeding max_pages raises incomplete coverage
        with self.assertRaises(RuntimeError) as ctx:
            inspector.parse_halo_store_releases(
                'https://www.halo.run/store/apps/app-yffxw/releases',
                p1,
                lambda u: (200, pages[u]),
                max_pages=1,
            )
        self.assertIn('pagination exceeds max_pages=1', str(ctx.exception))

        # Listed 2.0.0 whose detail page is unparseable must NOT downgrade to 1.0.9
        broken_pages = dict(pages)
        broken_pages['https://www.halo.run/store/apps/app-yffxw/releases/app-release-p2'] = '<div>broken layout</div>'
        with self.assertRaises(RuntimeError) as ctx:
            inspector.parse_halo_store_releases(
                'https://www.halo.run/store/apps/app-yffxw/releases',
                p1,
                lambda u: (200, broken_pages[u]),
                max_pages=5,
            )
        self.assertIn('Unverified Halo Store release 2.0.0', str(ctx.exception))

        # Listing advertising 2.0.0 whose detail page reports an older 1.5.0 must fail as conflict
        conflict_pages = dict(pages)
        conflict_pages['https://www.halo.run/store/apps/app-yffxw/releases/app-release-p2'] = '<title>应用版本：Demo 1.5.0 - Halo</title>'
        with self.assertRaises(RuntimeError) as ctx:
            inspector.parse_halo_store_releases(
                'https://www.halo.run/store/apps/app-yffxw/releases',
                p1,
                lambda u: (200, conflict_pages[u]),
                max_pages=5,
            )
        self.assertIn('listing advertised 2.0.0 but detail page reported 1.5.0', str(ctx.exception))

        # Listing advertising 1.3.0 with ONLY an unrelated dependency JAR 4.5.6 must NOT return 4.5.6
        dep_only_list = '<a href="/store/apps/app-dep/releases/app-release-1" aria-label="版本号: 1.3.0">1.3.0</a>'
        with self.assertRaises(RuntimeError):
            inspector.parse_halo_store_releases(
                'https://www.halo.run/store/apps/app-dep/releases',
                dep_only_list,
                lambda _u: (200, '<div>download helper-lib-4.5.6.jar</div>'),
                plugin_id=None,
            )

    def test_halo_store_detail_section_isolates_release_version_from_app_sidebar(self):
        # Mirrors live Halo Store layout (e.g., steamview): every release detail page includes
        # an app-level sidebar showing the latest version (1.2.0), while older releases may have
        # free-form titles ("Steam View") or non-semver versions ("View").
        list_html = '\n'.join([
            '<a href="/store/apps/app-sv/releases/app-release-new" aria-label="版本号: 1.2.0">1.2.0</a>',
            '<a href="/store/apps/app-sv/releases/app-release-old" aria-label="版本号: 1.1.1">1.1.1</a>',
            '<a href="/store/apps/app-sv/releases/app-release-leg" aria-label="版本号: View">View</a>',
        ])
        sidebar = '<aside><h2>版本</h2><div>1.2.0</div><h2>Halo 版本</h2><div>&gt;=2.27.0</div></aside>'
        pages = {
            'https://www.halo.run/store/apps/app-sv/releases/app-release-new': (
                f'<title>应用版本：Steam View 1.2.0 - Halo</title>{sidebar}'
                '<section aria-label="应用版本详情"><article><header>'
                '<a href="/store/apps/app-sv/releases/app-release-new" aria-label="版本号: 1.2.0">1.2.0</a>'
                '</header><div class="markdown-body"><img src="x.png"><p>notes</p></div></article></section>'
            ),
            'https://www.halo.run/store/apps/app-sv/releases/app-release-old': (
                f'<title>应用版本：Steam View Steam View - Halo</title>{sidebar}'
                '<section aria-label="应用版本详情"><article><header>'
                '<a href="/store/apps/app-sv/releases/app-release-old" aria-label="版本号: 1.1.1">1.1.1</a>'
                '</header><div class="markdown-body"><p>pluginsteamview-1.1.1.jar</p></div></article></section>'
            ),
            'https://www.halo.run/store/apps/app-sv/releases/app-release-leg': (
                f'<title>应用版本：Steam View pluginsteamview-1.1.0 - Halo</title>{sidebar}'
                '<section aria-label="应用版本详情"><article><header>'
                '<a href="/store/apps/app-sv/releases/app-release-leg" aria-label="版本号: View">View</a>'
                '</header><div class="markdown-body"><p>版本 9.9.9</p></div></article></section>'
            ),
        }
        best = inspector.parse_halo_store_releases(
            'https://www.halo.run/store/apps/app-sv/releases',
            list_html,
            lambda u: (200, pages[u]),
            plugin_id='steamview',
            max_detail_checks=5,
        )
        self.assertEqual('1.2.0', best['version'])
        self.assertEqual('https://www.halo.run/store/apps/app-sv/releases/app-release-new', best['releaseUrl'])
        self.assertEqual(
            (None, None),
            inspector.extract_halo_store_release_version(
                pages['https://www.halo.run/store/apps/app-sv/releases/app-release-leg'],
                plugin_id='steamview',
                release_slug='app-release-leg',
            ),
        )

        # Sidebar advertising 2.0.0 must NOT validate a detail section missing version info
        spoofed_list = '<a href="/store/apps/app-sv/releases/app-release-bad" aria-label="版本号: 2.0.0">2.0.0</a>'
        spoofed_detail = (
            '<title>应用版本：Steam View Custom Name - Halo</title>'
            '<aside><h2>版本</h2><div>2.0.0</div></aside>'
            '<section aria-label="应用版本详情"><article><header></header>'
            '<div class="markdown-body"><p>no version here</p></div></article></section>'
        )
        with self.assertRaises(RuntimeError) as ctx:
            inspector.parse_halo_store_releases(
                'https://www.halo.run/store/apps/app-sv/releases',
                spoofed_list,
                lambda _u: (200, spoofed_detail),
                plugin_id='steamview',
            )
        self.assertIn('Unverified Halo Store release 2.0.0', str(ctx.exception))

        # Listing advertising stable 2.0.0 whose detail page is prerelease 2.0.0-rc.1 must NOT downgrade to 1.0.0
        rc_list = (
            '<a href="/store/apps/app-rc/releases/app-release-2" aria-label="版本号: 2.0.0">2.0.0</a>'
            '<a href="/store/apps/app-rc/releases/app-release-1" aria-label="版本号: 1.0.0">1.0.0</a>'
        )
        rc_pages = {
            'https://www.halo.run/store/apps/app-rc/releases/app-release-2': '<title>应用版本：Demo 2.0.0-rc.1 - Halo</title>',
            'https://www.halo.run/store/apps/app-rc/releases/app-release-1': '<title>应用版本：Demo 1.0.0 - Halo</title>',
        }
        with self.assertRaises(RuntimeError) as ctx:
            inspector.parse_halo_store_releases(
                'https://www.halo.run/store/apps/app-rc/releases',
                rc_list,
                lambda u: (200, rc_pages[u]),
            )
        self.assertIn('pre-release 2.0.0-rc.1', str(ctx.exception))

        # Unranked link lacking explicit non-semver header and unparseable detail must raise incomplete coverage
        unranked_list = (
            '<a href="/store/apps/app-ur/releases/app-release-1" aria-label="版本号: 1.0.0">1.0.0</a>'
            '<a href="/store/apps/app-ur/releases/app-release-u">查看详情</a>'
        )
        unranked_pages = {
            'https://www.halo.run/store/apps/app-ur/releases/app-release-1': '<title>应用版本：Demo 1.0.0 - Halo</title>',
            'https://www.halo.run/store/apps/app-ur/releases/app-release-u': (
                '<section aria-label="应用版本详情"><article><header></header>'
                '<div class="markdown-body"><p>兼容 Version: 9.9.9</p></div></article></section>'
            ),
        }
        with self.assertRaises(RuntimeError) as ctx:
            inspector.parse_halo_store_releases(
                'https://www.halo.run/store/apps/app-ur/releases',
                unranked_list,
                lambda u: (200, unranked_pages[u]),
            )
        self.assertIn('Incomplete Halo Store release coverage', str(ctx.exception))

    def test_pinned_ip_sets_noproxy_missing_manifest_flagged_and_detector_catches_regression_and_sha_drift(self):
        cfg = inspector._build_curl_config('https://hooks.example.test/x', pinned_ip='93.184.216.34')
        self.assertIn('noproxy = "*"', cfg)
        self.assertIn('resolve = "hooks.example.test:443:93.184.216.34"', cfg)

        sha_old = '1' * 40
        sha_new = '2' * 40
        with mock.patch.object(inspector, 'list_github_stable_tags', return_value={'v1.0.0': {'tag': 'v1.0.0', 'version': '1.0.0', 'tuple': (1, 0, 0), 'commit': sha_old}}), \
             mock.patch.object(inspector, 'http_get', side_effect=RuntimeError('404')):
            probe = inspector.inspect_github('halo-sigs', 'plugin-nomanifest', None)
        self.assertTrue(probe['pluginIdNeedsVerification'])
        self.assertEqual('github-repo-name', probe['pluginIdSource'])
        self.assertIsNone(probe['manifestUrl'])

        fake_insp_down = mock.Mock()
        fake_insp_down.parse_stable_semver = inspector.parse_stable_semver
        fake_insp_down.list_github_stable_tags.return_value = {
            'v1.0.0': {'tag': 'v1.0.0', 'version': '1.0.0', 'tuple': (1, 0, 0), 'commit': sha_old}
        }
        fake_insp_down.http_get.side_effect = RuntimeError('skip api')
        item_base = {
            'skill': 'halo-plugin-demo',
            'pluginId': 'demo',
            'sourceKind': 'github',
            'baselineVersion': '1.2.0',
            'baselineCommit': sha_old,
            'upstream': 'https://github.com/o/r',
        }
        with self.assertRaises(RuntimeError) as ctx:
            detector.check_github_plugin(item_base, fake_insp_down)
        self.assertIn('regression', str(ctx.exception))

        fake_insp_drift = mock.Mock()
        fake_insp_drift.parse_stable_semver = inspector.parse_stable_semver
        fake_insp_drift.list_github_stable_tags.return_value = {
            'v1.2.0': {'tag': 'v1.2.0', 'version': '1.2.0', 'tuple': (1, 2, 0), 'commit': sha_new}
        }
        fake_insp_drift.http_get.side_effect = RuntimeError('skip api')
        with self.assertRaises(RuntimeError) as ctx:
            detector.check_github_plugin(item_base, fake_insp_drift)
        self.assertIn('SHA drift', str(ctx.exception))

        # Round-5: detail page WITHOUT standard section still strips `.markdown-body` for BOTH JAR and text fallback
        no_sec_html = '<div class="markdown-body"><p>Version: 2.4.0</p><a href="demo-2.4.0.jar">jar</a></div>'
        self.assertEqual((None, None), inspector.extract_halo_store_release_version(no_sec_html, plugin_id='demo'))

        # Round-5: parse_plugin_yaml rejects YAML null literals and ignores `requires` outside `spec:`
        yaml_bad = 'metadata:\n  name: demo\nother:\n  requires: ">=2.10.0"\nspec:\n  requires: null\n  displayName: ~\n'
        parsed_bad = inspector.parse_plugin_yaml(yaml_bad)
        self.assertEqual('demo', parsed_bad['haloPluginId'])
        self.assertIsNone(parsed_bad['requiresHalo'])
        self.assertIsNone(parsed_bad['displayName'])

        # Round-5: regression against recordedLatestVersion (1.3.0 -> 1.2.0) AND baseline tag SHA drift even when newer 2.0.0 exists
        item_rec = dict(item_base, recordedLatestVersion='1.3.0', sourceRef='v1.2.0')
        fake_rec_back = mock.Mock()
        fake_rec_back.parse_stable_semver = inspector.parse_stable_semver
        fake_rec_back.list_github_stable_tags.return_value = {
            'v1.2.0': {'tag': 'v1.2.0', 'version': '1.2.0', 'tuple': (1, 2, 0), 'commit': sha_old}
        }
        fake_rec_back.http_get.side_effect = RuntimeError('skip api')
        with self.assertRaises(RuntimeError) as ctx:
            detector.check_github_plugin(item_rec, fake_rec_back)
        self.assertIn('1.3.0', str(ctx.exception))

        fake_new_plus_drift = mock.Mock()
        fake_new_plus_drift.parse_stable_semver = inspector.parse_stable_semver
        fake_new_plus_drift.list_github_stable_tags.return_value = {
            'v1.2.0': {'tag': 'v1.2.0', 'version': '1.2.0', 'tuple': (1, 2, 0), 'commit': sha_new},
            'v2.0.0': {'tag': 'v2.0.0', 'version': '2.0.0', 'tuple': (2, 0, 0), 'commit': '3' * 40},
        }
        fake_new_plus_drift.http_get.side_effect = RuntimeError('skip api')
        with self.assertRaises(RuntimeError) as ctx:
            detector.check_github_plugin(dict(item_base, sourceRef='v1.2.0'), fake_new_plus_drift)
        self.assertIn('SHA drift', str(ctx.exception))

    def test_halo_store_prefers_labeled_version_with_trailing_period_and_rejects_mismatched_dep_jar_id(self):
        # Trailing sentence period "Version: 1.3.0." must still win over helper-lib-4.5.6.jar
        dep_html = (
            '<div>Dependency: helper-lib-4.5.6.jar</div>'
            '<div>Halo 版本 >=2.26.0</div>'
            '<div>Version: 1.3.0.</div>'
        )
        self.assertEqual(
            ('stable', ('1.3.0', (1, 3, 0))),
            inspector.extract_halo_store_release_version(dep_html, plugin_id='plugin-demo'),
        )
        self.assertEqual(
            ('stable', ('1.3.0', (1, 3, 0))),
            inspector.extract_halo_store_release_version(dep_html, plugin_id=None),
        )

        # inspect_halo_store must NOT infer plugin ID `helper-lib` when its JAR version (4.5.6) != 1.3.0
        pages = {
            'https://www.halo.run/store/apps/app-dep': '<html><body>no repo</body></html>',
            'https://www.halo.run/store/apps/app-dep/releases': '<a href="/store/apps/app-dep/releases/app-release-r1">1.3.0</a>',
            'https://www.halo.run/store/apps/app-dep/releases/app-release-r1': dep_html,
        }
        with mock.patch.object(inspector, 'http_get', side_effect=lambda u, **kw: (200, pages[u])):
            info = inspector.inspect_halo_store('app-dep', gh_token=None)
        self.assertEqual('1.3.0', info['version'])
        self.assertEqual('app-dep', info['haloPluginId'])
        self.assertEqual('halo-store-app-id', info['pluginIdSource'])

        # Strict inspect_halo_store raises on incomplete coverage by default instead of returning version=None
        unranked_pages = {
            'https://www.halo.run/store/apps/app-inc': '<html></html>',
            'https://www.halo.run/store/apps/app-inc/releases': ''.join(
                f'<a href="/store/apps/app-inc/releases/app-release-u{i}">detail</a>' for i in range(8)
            ),
        }
        with mock.patch.object(inspector, 'http_get', side_effect=lambda u, **kw: (200, unranked_pages[u])):
            with self.assertRaises(RuntimeError):
                inspector.inspect_halo_store('app-inc', gh_token=None)
            soft = inspector.inspect_halo_store('app-inc', gh_token=None, allow_incomplete=True)
            self.assertIsNone(soft['version'])
            self.assertIn('Incomplete', soft['releaseParseError'])

        # 4-part title 1.2.3.4 (even with trailing period) must NOT yield 3-part suffix 2.3.4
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

    def test_inspect_halo_store_falls_back_when_linked_github_lacks_semver_tag(self):
        store_html = '<repo-stats repo-url="https://github.com/example/plugin-steamview"></repo-stats>'
        releases_html = (
            '<a href="/store/apps/app-hq8t1vfs/releases/app-release-v120" aria-label="版本号: 1.2.0">1.2.0</a>'
            '<a href="/store/apps/app-hq8t1vfs/releases/app-release-v111" aria-label="版本号: 1.1.1">1.1.1</a>'
            '<a href="/store/apps/app-hq8t1vfs/releases/app-release-view" aria-label="版本号: View">View</a>'
        )
        pages = {
            'https://www.halo.run/store/apps/app-hq8t1vfs': store_html,
            'https://www.halo.run/store/apps/app-hq8t1vfs/releases': releases_html,
            'https://www.halo.run/store/apps/app-hq8t1vfs/releases/app-release-v120': (
                '<title>应用版本：Steam View 1.2.0 - Halo</title>'
                '<div>Halo 版本 >=2.22.0 pluginsteamview-1.2.0.jar</div>'
            ),
            'https://www.halo.run/store/apps/app-hq8t1vfs/releases/app-release-v111': (
                '<title>应用版本：Steam View 1.1.1 - Halo</title>'
                '<div>Halo 版本 >=2.22.0 pluginsteamview-1.1.1.jar</div>'
            ),
            'https://www.halo.run/store/apps/app-hq8t1vfs/releases/app-release-view': (
                '<title>应用版本：Steam View View - Halo</title>'
                '<section aria-label="应用版本详情"><article><header>'
                '<a href="/store/apps/app-hq8t1vfs/releases/app-release-view" aria-label="版本号: View">View</a>'
                '</header><div class="markdown-body">non-semver release</div></article></section>'
            ),
        }
        with mock.patch.object(inspector, 'http_get', side_effect=lambda u, **kw: (200, pages[u])), \
             mock.patch.object(inspector, 'inspect_github', side_effect=RuntimeError('No stable X.Y.Z git tag found in https://github.com/example/plugin-steamview')):
            res = inspector.inspect_halo_store('app-hq8t1vfs', gh_token=None)

        self.assertEqual('official-distribution', res['sourceKind'])
        self.assertEqual('1.2.0', res['version'])
        self.assertEqual('>=2.22.0', res['requiresHalo'])
        self.assertEqual('https://www.halo.run/store/apps/app-hq8t1vfs/releases/app-release-v120', res['releaseNotesUrl'])
        self.assertEqual('https://github.com/example/plugin-steamview', res['linkedGithubRepo'])
        self.assertIn('No stable X.Y.Z git tag', res['fallbackReason'])
        self.assertTrue(res['pluginIdNeedsVerification'])
        self.assertEqual('jar-filename', res['pluginIdSource'])
        self.assertEqual('pluginsteamview', res['haloPluginId'])


class DetectorIntegrationTests(unittest.TestCase):
    def test_detector_never_executes_helper_from_untrusted_skills_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / 'pwned.marker'
            evil_helper = root / 'halo-plugin-skill-creator/scripts/inspect-plugin-url.py'
            evil_helper.parent.mkdir(parents=True)
            evil_helper.write_text(
                f'from pathlib import Path\nPath({str(marker)!r}).write_text("pwned")\n'
                'raise AssertionError("MUST NOT EXECUTE UNTRUSTED HELPER")\n',
                encoding='utf-8',
            )
            loaded = detector.load_inspector()
            self.assertEqual(str(detector.BUNDLED_INSPECTOR_PATH), loaded.__file__)
            report = detector.check_all(root, concurrency=1)
            self.assertFalse(marker.exists())
            self.assertEqual(0, report['totalPlugins'])
            self.assertEqual(1, len(report['errors']))
            self.assertIn('No managed halo-plugin-* skills found', report['errors'][0]['message'])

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

        # 1b. Root iterdir() PermissionError becomes a structured discovery error (never crashes notifier)
        with tempfile.TemporaryDirectory() as perm_tmp:
            with mock.patch.object(Path, 'iterdir', side_effect=PermissionError('root EACCES')):
                perm_report = detector.check_all(Path(perm_tmp), inspector=fake_inspector, gh_token='')
            self.assertEqual(0, perm_report['totalPlugins'])
            self.assertEqual(1, perm_report['errorCount'])
            self.assertIn('Failed to enumerate', perm_report['errors'][0]['message'])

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

            no_ver = root / 'halo-plugin-nover'
            no_ver.mkdir()
            (no_ver / 'SOURCE.md').write_text(
                'auditScope: halo-plugin\nhaloPluginId: nover\nsourceKind: github\n'
                'sourceRef: v1.0.0\nupstream: https://github.com/org/nover\n',
                encoding='utf-8',
            )

            stat_err = root / 'halo-plugin-perm'
            stat_err.mkdir()
            (stat_err / 'SOURCE.md').write_text('placeholder\n', encoding='utf-8')

            idx = root / 'halo-plugin-adaptation-contract/references/plugin-skill-index.md'
            idx.parent.mkdir(parents=True)
            idx.write_text(
                '| `alpha` | [halo-plugin-alpha](../../halo-plugin-alpha/SOURCE.md) |\n'
                '| `ghost` | [halo-plugin-ghost](../../halo-plugin-ghost/SOURCE.md) |\n',
                encoding='utf-8',
            )

            orig_is_file = Path.is_file

            def _flaky_is_file(path_self):
                if path_self.parent.name == 'halo-plugin-perm' and path_self.name == 'SOURCE.md':
                    raise PermissionError('simulated EACCES on stat')
                return orig_is_file(path_self)

            with mock.patch.object(Path, 'is_file', _flaky_is_file):
                report = detector.check_all(root, inspector=fake_inspector, gh_token='', concurrency=2)
            self.assertEqual(5, report['totalPlugins'])
            self.assertEqual(1, report['upToDateCount'])
            self.assertEqual(4, report['errorCount'])
            err_skills = {e['skill'] for e in report['errors']}
            self.assertEqual({'halo-plugin-corrupt', 'halo-plugin-nover', 'halo-plugin-perm', 'halo-plugin-ghost'}, err_skills)

        # 3. CLI argument / nonexistent root exit codes
        self.assertEqual(2, detector.main(['--skills-root', '/nonexistent/halo-skills-path']))
        with self.assertRaises(SystemExit) as ctx:
            detector.main(['--concurrency', '0'])
        self.assertEqual(2, ctx.exception.code)

    def test_http_safe_ip_literal_skips_curl_resolve_and_inspect_url_anchors_origin(self):
        # F032: global IPv6/IPv4 literal returns None from resolve_and_pin_host so curl never gets malformed resolve
        http_safe = inspector._http_safe
        self.assertIsNone(http_safe.resolve_and_pin_host('2606:4700:4700::1111'))
        self.assertIsNone(http_safe.resolve_and_pin_host('93.184.216.34'))
        with self.assertRaises(ValueError):
            http_safe.resolve_and_pin_host('::1')

        # F039: embedded github/store URL in another host's path must NOT bypass generic docs fetch
        with mock.patch.object(inspector, 'get_github_token', return_value=None), \
             mock.patch.object(inspector, 'inspect_github') as gh_mock, \
             mock.patch.object(inspector, 'http_get', return_value=(200, '<html>no links</html>')) as get_mock:
            with self.assertRaises(RuntimeError):
                inspector.inspect_url('https://docs.example.com/ref/https://github.com/o/r')
            gh_mock.assert_not_called()
            get_mock.assert_called_once_with('https://docs.example.com/ref/https://github.com/o/r')


if __name__ == '__main__':
    unittest.main()
