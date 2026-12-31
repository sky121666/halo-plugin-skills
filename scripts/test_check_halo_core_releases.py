"""Offline tests for the Halo core release detector."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('check_halo_core_releases', ROOT / 'scripts/check-halo-core-releases.py')
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)


class ParsingTests(unittest.TestCase):
    def test_git_tags_ignore_prereleases_and_keep_peeled_commit(self):
        raw = '\n'.join([
            f'{"1" * 40}\trefs/tags/v2.27.0',
            f'{"2" * 40}\trefs/tags/v2.27.0^{{}}',
            f'{"3" * 40}\trefs/tags/v2.28.0-beta.1',
            f'{"4" * 40}\trefs/tags/v2.28.0',
            f'{"5" * 40}\trefs/tags/v2.28.0^{{}}',
        ])
        got = core.parse_git_tags(raw)
        self.assertEqual(['2.27.0', '2.28.0'], [item['tag'].removeprefix('v') for item in got])
        self.assertEqual('5' * 40, got[-1]['commit'])

    def test_official_parser_selects_paid_stable_rows_only(self):
        html = '''
        <tr><td><div class="font-semibold text-highlighted">2.28.0-beta.4</div>
          <span>付费版</span><span>测试版</span></td></tr>
        <tr><td><div class="font-semibold text-highlighted">2.27.4</div>
          <span>付费版</span></td></tr>
        <tr><td><div class="font-semibold text-highlighted">2.28.0</div>
          <span>付费版</span></td></tr>
        '''
        self.assertEqual(['2.27.4', '2.28.0'], [item['version'] for item in core.extract_official_stable_versions(html)])

    def test_requires_halo_lower_bound_and_invalid_range(self):
        self.assertEqual((2, 27, 0), core.parse_halo_requirement('>=2.25.0 <3.0.0, >=2.27.0')['minimum'])
        self.assertEqual((2, 25, 0), core.parse_halo_requirement('^2.25.0')['minimum'])
        self.assertIsNone(core.parse_halo_requirement('latest'))

    def test_requires_halo_exact_pin_sets_both_bounds(self):
        for expr in ('=2.20.0', '2.20.0'):
            parsed = core.parse_halo_requirement(expr)
            self.assertEqual((2, 20, 0), parsed['minimum'])
            self.assertTrue(parsed['minimumInclusive'])
            self.assertEqual((2, 20, 0), parsed['maximum'])
            self.assertTrue(parsed['maximumInclusive'])

    def test_requires_halo_preserves_upper_bound(self):
        parsed = core.parse_halo_requirement('>=2.28.0 <2.30.0')
        self.assertEqual((2, 28, 0), parsed['minimum'])
        self.assertEqual((2, 30, 0), parsed['maximum'])
        self.assertFalse(parsed['maximumInclusive'])

    def test_requires_halo_expands_caret_and_tilde_ranges(self):
        caret = core.parse_halo_requirement('^2.28.0')
        self.assertEqual((2, 28, 0), caret['minimum'])
        self.assertEqual((3, 0, 0), caret['maximum'])
        self.assertFalse(caret['maximumInclusive'])

        tilde = core.parse_halo_requirement('~2.28.0')
        self.assertEqual((2, 28, 0), tilde['minimum'])
        self.assertEqual((2, 29, 0), tilde['maximum'])
        self.assertFalse(tilde['maximumInclusive'])

    def test_requires_halo_caret_handles_zero_major_versions(self):
        minor = core.parse_halo_requirement('^0.2.3')
        self.assertEqual((0, 3, 0), minor['maximum'])
        patch = core.parse_halo_requirement('^0.0.3')
        self.assertEqual((0, 0, 4), patch['maximum'])

    def test_core_baseline_requires_exact_stable_versions(self):
        for field, value in (
            ('version', '2.28.0-beta.1'),
            ('version', 'release-2.28.0'),
            ('latestVersion', '2.29.0-rc.1'),
        ):
            with self.subTest(field=field, value=value), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / core.CORE_SKILL).mkdir()
                fields = {
                    'version': '2.28.0',
                    'latestVersion': '2.28.0',
                    'auditScope': 'halo-core',
                }
                fields[field] = value
                source = '\n'.join(f'{key}: {item}' for key, item in fields.items()) + '\n'
                (root / core.CORE_SKILL / 'SOURCE.md').write_text(source, encoding='utf-8')
                with self.assertRaises(RuntimeError):
                    core.read_core_baseline(root)


class CompatibilityTests(unittest.TestCase):
    def test_plugin_compatibility_classifies_conflict_and_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, source in {
                'halo-plugin-ok': 'haloPluginId: PluginOk\nrequiresHalo: ">=2.20.0"\nlifecycle: active\n',
                'halo-plugin-new': 'haloPluginId: PluginNew\nrequiresHalo: ">=2.29.0"\nlifecycle: active\n',
                'halo-plugin-unknown': 'haloPluginId: PluginUnknown\nrequiresHalo: unreleased\nlifecycle: active\n',
                'halo-plugin-archived': 'haloPluginId: PluginArchived\nrequiresHalo: ">=9.0.0"\nlifecycle: archived\n',
            }.items():
                path = root / name
                path.mkdir()
                (path / 'SOURCE.md').write_text(source, encoding='utf-8')
            report = core.scan_plugin_compatibility(root, '2.28.0')
        self.assertEqual(['halo-plugin-ok'], [item['skill'] for item in report['compatible']])
        self.assertEqual(['halo-plugin-new'], [item['skill'] for item in report['conflicts']])
        self.assertEqual(['halo-plugin-unknown'], [item['skill'] for item in report['reviews']])

    def test_plugin_upper_bound_is_a_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, req in (
                ('halo-plugin-bounded', '>=2.28.0 <2.30.0'),
                ('halo-plugin-upper-only', '<2.30.0'),
                ('halo-plugin-exact-pin', '=2.28.0'),
            ):
                plugin = root / name
                plugin.mkdir()
                (plugin / 'SOURCE.md').write_text(
                    f'haloPluginId: {name}\nrequiresHalo: "{req}"\nlifecycle: active\n',
                    encoding='utf-8',
                )
            report_230 = core.scan_plugin_compatibility(root, '2.30.0')
            report_228 = core.scan_plugin_compatibility(root, '2.28.0')
        self.assertEqual(
            ['halo-plugin-bounded', 'halo-plugin-exact-pin', 'halo-plugin-upper-only'],
            [item['skill'] for item in report_230['conflicts']],
        )
        self.assertEqual(0, report_230['reviewCount'])
        self.assertEqual(
            ['halo-plugin-bounded', 'halo-plugin-exact-pin', 'halo-plugin-upper-only'],
            [item['skill'] for item in report_228['compatible']],
        )


class DetectorTests(unittest.TestCase):
    def test_fetch_community_release_uses_fixed_official_repo(self):
        fake = SimpleNamespace(
            returncode=0,
            stdout=f'{"a" * 40}\trefs/tags/v2.28.0^{{}}\n',
            stderr='',
        )
        runner = mock.Mock(return_value=fake)
        release = core.fetch_community_release(git_runner=runner)
        self.assertEqual('2.28.0', release['version'])
        cmd = runner.call_args.args[0]
        self.assertEqual(['git', 'ls-remote', '--tags', '--', core.COMMUNITY_REPO_URL], cmd)

    def test_official_fetch_restricts_host(self):
        http = mock.Mock()
        http.http_get.return_value = (200, '<tr><td><div class="font-semibold">2.28.0</div><span>付费版</span></td></tr>')
        core.fetch_official_release(http_safe=http)
        kwargs = http.http_get.call_args.kwargs
        self.assertEqual({core.RELEASE_HOST}, kwargs['allowed_hosts'])

    def test_check_all_reports_update_and_plugin_impact(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / core.CORE_SKILL).mkdir()
            (root / core.CORE_SKILL / 'SOURCE.md').write_text(
                'version: 2.27.0\nauditScope: halo-core\n', encoding='utf-8'
            )
            plugin = root / 'halo-plugin-demo'
            plugin.mkdir()
            (plugin / 'SOURCE.md').write_text(
                'haloPluginId: PluginDemo\nrequiresHalo: ">=2.27.0"\nlifecycle: active\n', encoding='utf-8'
            )
            git_runner = mock.Mock(return_value=SimpleNamespace(
                returncode=0,
                stdout=f'{"a" * 40}\trefs/tags/v2.28.0^{{}}\n',
                stderr='',
            ))
            report = core.check_all(root, editions=('community',), git_runner=git_runner)
        self.assertEqual(1, report['coreUpdatesCount'])
        self.assertEqual('2.28.0', report['updates'][0]['upstreamVersion'])
        self.assertEqual(1, report['updates'][0]['pluginCompatibility']['compatibleCount'])

    def test_check_all_rejects_upstream_regression(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / core.CORE_SKILL).mkdir()
            (root / core.CORE_SKILL / 'SOURCE.md').write_text(
                'version: 2.28.0\nauditScope: halo-core\n', encoding='utf-8'
            )
            runner = mock.Mock(return_value=SimpleNamespace(
                returncode=0,
                stdout=f'{"a" * 40}\trefs/tags/v2.27.0^{{}}\n',
                stderr='',
            ))
            report = core.check_all(root, editions=('community',), git_runner=runner)
        self.assertEqual(1, report['errorCount'])
        self.assertIn('older than recorded version 2.28.0', report['errors'][0]['message'])
        self.assertEqual(0, report['upToDateCount'])

    def test_check_all_rejects_regression_below_recorded_latest_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / core.CORE_SKILL).mkdir()
            (root / core.CORE_SKILL / 'SOURCE.md').write_text(
                'version: 2.28.0\nlatestVersion: 2.29.0\nauditScope: halo-core\n', encoding='utf-8'
            )
            runner = mock.Mock(return_value=SimpleNamespace(
                returncode=0,
                stdout=f'{"a" * 40}\trefs/tags/v2.28.0^{{}}\n',
                stderr='',
            ))
            report = core.check_all(root, editions=('community',), git_runner=runner)
        self.assertEqual(1, report['errorCount'])
        self.assertIn('older than recorded version 2.29.0', report['errors'][0]['message'])
        self.assertEqual(0, report['upToDateCount'])

    def test_check_all_counts_verified_release_as_up_to_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / core.CORE_SKILL).mkdir()
            (root / core.CORE_SKILL / 'SOURCE.md').write_text(
                'version: 2.28.0\nlatestVersion: 2.28.0\nauditScope: halo-core\n', encoding='utf-8'
            )
            runner = mock.Mock(return_value=SimpleNamespace(
                returncode=0,
                stdout=f'{"a" * 40}\trefs/tags/v2.28.0^{{}}\n',
                stderr='',
            ))
            report = core.check_all(root, editions=('community',), git_runner=runner)
        self.assertEqual(0, report['errorCount'])
        self.assertEqual(1, report['upToDateCount'])


if __name__ == '__main__':
    unittest.main()
