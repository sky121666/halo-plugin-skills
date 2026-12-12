"""Offline unit tests for scan-theme-stamps.py."""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('scan_stamps', Path(__file__).with_name('scan-theme-stamps.py'))
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)


class ThemeStampScannerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.theme = Path(self.tmp.name)
        (self.theme / 'templates').mkdir()
        (self.theme / 'assets').mkdir()
        self.skills_root = Path(__file__).resolve().parents[2]

    def test_detects_up_to_date_and_upgrade_delta(self):
        (self.theme / 'templates/post.html').write_text(
            '<!--/* @halo-contract plugin=PluginCommentWidget surface=template-tag,css-vars contract=3.3.2 */-->\n'
            '<halo:comment group="content.halo.run" kind="Post" th:attr="name=${post.metadata.name}" />\n',
            encoding='utf-8',
        )
        (self.theme / 'assets/search.css').write_text(
            '/* @halo-contract plugin=PluginSearchWidget surface=css-vars,color-scheme contract=1.8.0 */\n',
            encoding='utf-8',
        )
        res = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual([], res['errors'])
        self.assertEqual('upgrade-available', res['status'])
        self.assertEqual(1, res['summary']['upToDateCount'])
        self.assertEqual(1, res['summary']['upgradeAvailableCount'])
        baselines, _ = scanner.load_skill_baselines(self.skills_root)
        up = res['upgrades'][0]
        self.assertEqual('PluginCommentWidget', up['plugin'])
        self.assertEqual('3.3.2', up['fromContract'])
        self.assertEqual(baselines['PluginCommentWidget']['baselineVersion'], up['toBaseline'])
        self.assertTrue(up['historySnapshotExists'])

    def test_rejects_latest_contract_and_warns_plain_html_comment(self):
        (self.theme / 'templates/links.html').write_text(
            '<!-- @halo-contract plugin=PluginLinks surface=route,template contract=latest -->\n',
            encoding='utf-8',
        )
        res = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual('blocked', res['status'])
        self.assertTrue(any('never latest' in e for e in res['errors']))
        self.assertTrue(any('Thymeleaf strips it' in w for w in res['warnings']))


    def test_zero_and_unmanaged_stamps_never_pass(self):
        self.assertEqual('no-coverage', scanner.scan_theme(self.theme, self.skills_root)['status'])
        page = self.theme / 'templates/post.html'
        page.write_text('<halo:comment/>')
        report = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual(['PluginCommentWidget'], report['coverage']['missingStamps'])
        page.write_text('/* @halo-contract plugin=missing surface=custom:x contract=1.0.0 */')
        self.assertEqual('no-coverage', scanner.scan_theme(self.theme, self.skills_root)['status'])

    def test_theme_alias_without_shared_skill_is_reported_instead_of_crashing(self):
        (self.theme / 'scripts').mkdir()
        (self.theme / 'scripts/audit-plugin-inventory.mjs').write_text(
            "export const THEME_PLUGIN_MANIFEST = Object.freeze([{id: 'local-only', aliases: ['local-alias']}]);")
        (self.theme / 'assets/theme.css').write_text(
            '/* @halo-contract plugin=local-alias surface=custom:local contract=1.0.0 */')
        report = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual('no-coverage', report['status'])
        self.assertEqual(['local-only'], report['coverage']['unindexedPlugins'])
        self.assertEqual('unindexed-plugin', report['stamps'][0]['status'])
        self.assertEqual('local-only', report['stamps'][0]['plugin'])

    def test_empty_surface_list_is_blocked(self):
        for surface in (',,', 'custom:', 'css-vars,custom:'):
            with self.subTest(surface=surface):
                (self.theme / 'assets/empty.css').write_text(
                    f'/* @halo-contract plugin=PluginSearchWidget surface={surface} contract=1.8.0 */')
                self.assertEqual('blocked', scanner.scan_theme(self.theme, self.skills_root)['status'])

    def test_static_manifest_not_executed_and_declaration_is_not_a_test(self):
        (self.theme / 'scripts').mkdir()
        (self.theme / 'scripts/plugin-contracts.mjs').write_text(
            'export const pluginContracts = [{plugin: "plugin-ncm", contractVersion: "1.0.1", '
            'testedVersion: "1.0.2", surface: "music"}]; throw Error("never run");')
        (self.theme / 'assets/search.css').write_text(
            '/* @halo-contract plugin=PluginSearchWidget surface=css-vars contract=1.8.0 */')
        report = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual('partial', report['status'])
        self.assertEqual(['plugin-ncm'], report['coverage']['missingStamps'])
        self.assertEqual('declared-only', report['matrix'][0]['evidenceStatus'])
        self.assertEqual('upgrade-available', report['matrix'][0]['baselineStatus'])

    def test_strict_coverage_requires_every_declared_surface(self):
        (self.theme / 'docs').mkdir()
        (self.theme / 'docs/插件适配契约.md').write_text(
            '| Plugin | Surface | Contract version |\n|---|---|---|\n'
            '| PluginSearchWidget | css-vars | 1.8.0 |\n'
            '| PluginSearchWidget | template-tag | 1.8.0 |\n')
        path = self.theme / 'assets/search.css'
        stamp = '/* @halo-contract plugin=PluginSearchWidget surface=css-vars contract=1.8.0 */'
        path.write_text(stamp)
        report = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual('partial', report['status'])
        self.assertEqual([], report['coverage']['missingStamps'])
        self.assertEqual([{'plugin': 'PluginSearchWidget', 'surface': 'template-tag'}],
                         report['coverage']['missingSurfaces'])
        impact = scanner.scan_themes([self.theme], self.skills_root)['impactByPlugin']
        self.assertEqual(['template-tag'], impact['PluginSearchWidget'][0]['missingSurfaces'])
        cmd = [sys.executable, '-B', scanner.__file__, '--theme-dir', str(self.theme), '--require-coverage']
        self.assertEqual(1, subprocess.run(cmd, capture_output=True).returncode)
        path.write_text(stamp.replace('css-vars', 'css-vars,custom:template-tag'))
        self.assertEqual('complete', scanner.scan_theme(self.theme, self.skills_root)['coverage']['status'])
        self.assertEqual(0, subprocess.run(cmd, capture_output=True).returncode)

    def test_matrix_sources_must_agree_even_without_stamps(self):
        (self.theme / 'docs').mkdir()
        (self.theme / 'scripts').mkdir()
        table = ('| Plugin | Surface | Contract version |\n|---|---|---|\n'
                 '| PluginSearchWidget | css-vars | 1.8.0 |\n')
        path = self.theme / 'docs/插件适配契约.md'
        path.write_text(table)
        (self.theme / 'scripts/plugin-contracts.mjs').write_text(
            'export const pluginContracts = [{plugin: "PluginSearchWidget", surface: "css-vars", '
            'contractVersion: "1.7.0"}];')
        for stamp in ('', '/* @halo-contract plugin=PluginSearchWidget surface=css-vars contract=1.7.0 */'):
            with self.subTest(stamp=stamp):
                (self.theme / 'assets/search.css').write_text(stamp)
                report = scanner.scan_theme(self.theme, self.skills_root)
                self.assertEqual('blocked', report['status'])
                for detail in ('PluginSearchWidget/css-vars', '1.8.0', '1.7.0', '插件适配契约.md', 'plugin-contracts.mjs'):
                    self.assertIn(detail, report['errors'][0])
        path.write_text('# 历史快照\n' + table)
        self.assertEqual([], scanner.scan_theme(self.theme, self.skills_root)['errors'])
        path.write_text(table.replace('1.8.0', '1.7.0'))
        self.assertEqual([], scanner.scan_theme(self.theme, self.skills_root)['errors'])

    def test_matching_sources_preserve_all_required_hosts(self):
        (self.theme / 'docs').mkdir()
        table = ('| Plugin | Surface | Contract version | Hosts |\n|---|---|---|---|\n'
                 '| PluginSearchWidget | css-vars | 1.8.0 | templates/post.html |\n')
        (self.theme / 'docs/插件适配契约.md').write_text(table)
        (self.theme / 'docs/plugin-adaptation.md').write_text(table.replace('post.html', 'page.html'))
        marker = '<!-- plugin-contract: PluginSearchWidget; surface: css-vars; contract-version: 1.8.0 -->'
        (self.theme / 'assets/search.css').write_text(
            '/* @halo-contract plugin=PluginSearchWidget surface=css-vars contract=1.8.0 */')
        (self.theme / 'templates/post.html').write_text(marker)
        report = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual([], report['errors'])
        self.assertEqual('partial', report['status'])
        self.assertEqual(['templates/page.html'], report['matrix'][1]['missingHosts'])
        (self.theme / 'templates/page.html').write_text(marker)
        report = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual([], report['errors'])
        self.assertEqual('complete', report['coverage']['status'])

    def matrix_and_record(self):
        (self.theme / 'docs').mkdir()
        path = self.theme / 'docs/插件适配契约.md'
        table = ('| Plugin | Surface | Contract version | Tested version | Test record | Hosts | Scope | Exclusions |\n'
                 '|---|---|---|---|---|---|---|---|\n'
                 '| plugin-ncm | card | 1.0.1 | — | — | templates/post.html | cards | vip |\n'
                 '\n| ID | Plugin | Surface | Tested version | Kind | Result | Theme revision | Hosts | Scope | Exclusions | Date | Halo | Site | Inventory | Scenarios | Evidence |\n'
                 '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n')
        record = '| t1 | plugin-ncm | card | 1.0.1 | live | passed | abc | templates/post.html | cards | vip | 2026-12-01 | 2.27.4 | test | inv | enter | notes |\n'
        return path, table, record

    def test_explicit_no_exclusions_and_required_evidence_fields(self):
        path, table, record = self.matrix_and_record()
        linked = table.replace('— | —', '1.0.1 | t1').replace('vip', '—')
        full = record.replace('vip', '—')
        path.write_text(linked + full)
        report = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual([], report['errors'])
        self.assertEqual('same-version', report['matrix'][0]['evidenceStatus'])
        path.write_text(table.replace('vip', '—') + full)
        auto = scanner.scan_theme(self.theme, self.skills_root, theme_revision='abc')['matrix'][0]
        self.assertTrue(auto['autoLinked'])
        for invalid in (linked + record, linked.replace('Exclusions', 'Other') + full,
                        (linked + full).replace('—', ''),
                        linked.replace('Exclusions', 'Other', 1) + full,
                        linked.replace('Exclusions | Date', 'Other | Date') + full,
                        linked + full.replace('notes', '—')):
            with self.subTest(invalid=invalid):
                path.write_text(invalid)
                self.assertEqual('blocked', scanner.scan_theme(self.theme, self.skills_root)['status'])

    def test_matrix_record_join_and_marker_conflict(self):
        path, table, record = self.matrix_and_record()
        path.write_text(table + record)
        page = self.theme / 'templates/post.html'
        marker = '<!-- plugin-contract: plugin-ncm; surface: card; contract-version: 1.0.1; status: confirmed -->'
        page.write_text(marker)
        def report():
            return scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual('t1', report()['matrix'][0]['candidateRecord'])
        self.assertEqual('unlinked', report()['matrix'][0]['evidenceStatus'])
        auto = scanner.scan_theme(self.theme, self.skills_root, theme_revision='abc')['matrix'][0]
        self.assertTrue(auto['autoLinked'])
        self.assertEqual('t1', auto['testRecord'])
        self.assertEqual('same-build', auto['buildStatus'])
        self.assertEqual(table + record, path.read_text())
        self.assertNotIn('candidateRecord', scanner.scan_theme(self.theme, self.skills_root, theme_revision='xyz')['matrix'][0])
        path.write_text(table + record + record.replace('t1', 't2'))
        self.assertNotIn('candidateRecord', report()['matrix'][0])
        for invalid in ('failed', 'skipped'):
            path.write_text(table + record.replace('passed', invalid))
            self.assertNotIn('candidateRecord', report()['matrix'][0])
        path.write_text(table.replace('— | —', '1.0.1 | t1') + record)
        self.assertEqual('same-version', report()['matrix'][0]['evidenceStatus'])
        self.assertEqual('different-build', scanner.scan_theme(self.theme, self.skills_root, theme_revision='def')['matrix'][0]['buildStatus'])
        path.write_text(path.read_text().replace('passed', 'failed'))
        self.assertEqual('blocked', report()['status'])
        path.write_text(table + record)
        page.write_text(marker.replace('1.0.1', '1.0.2'))
        self.assertEqual('blocked', report()['status'])

    def test_historical_matrix_does_not_claim_coverage(self):
        (self.theme / 'docs').mkdir()
        (self.theme / 'docs/plugin-adaptation.md').write_text(
            '# 历史快照\n| Plugin | Surface | Contract version | Tested version |\n'
            '|---|---|---|---|\n| plugin-shiki | code | 1.4.1 | 1.4.1 |\n')
        self.assertEqual('historical', scanner.scan_theme(self.theme, self.skills_root)['matrix'][0]['scope'])

    def test_multi_theme_inventory_alias_and_static_only_surfaces(self):
        (self.theme / 'scripts').mkdir()
        (self.theme / 'scripts/audit-plugin-inventory.mjs').write_text(
            "export const THEME_PLUGIN_MANIFEST = Object.freeze([{id: 'seo', aliases: ['plugin-seo']}]);")
        (self.theme / 'templates/post.html').write_text("/plugins/plugin-seo/assets/static/card.js")
        (self.theme / 'docs').mkdir()
        (self.theme / 'docs/plugin-adaptation.md').write_text(
            '# 历史快照\n| Plugin | Static-only surface | Surface IDs |\n'
            '|---|---|---|\n| plugin-shiki | code | highlight, lifecycle |\n\n'
            '| Evidence ID | Plugin | Scope | Version | Result | Evidence type |\n'
            '|---|---|---|---|---|---|\n| sample | plugin-shiki | highlight | 1.5.2 | pass | fixture |\n')
        other = self.theme / 'other'
        other.mkdir()
        (other / 'style.css').write_text('/* @halo-contract plugin=shiki surface=custom:content contract=1.5.2 */')
        (self.theme / 'output').mkdir()
        (self.theme / 'output/old.html').write_text('/plugins/ghost/assets/stale.js')
        result = scanner.scan_themes([self.theme, other], self.skills_root)['impactByPlugin']
        self.assertEqual({'seo', 'shiki'}, set(result))
        self.assertEqual(2, len(result['shiki']))
        self.assertIn('highlight', result['shiki'][0]['surfaces'])
        self.assertEqual(['1.5.2'], result['shiki'][1]['contracts'])
        guards = scanner.scan_theme(self.theme, self.skills_root)['matrix']
        self.assertEqual('fixture-only', guards[0]['evidenceStatus'])
        self.assertNotIn('testedVersion', guards[0])
        self.assertEqual('unlinked', guards[1]['evidenceStatus'])

if __name__ == '__main__':
    unittest.main()
