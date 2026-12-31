"""Offline unit tests for scan-theme-stamps.py."""
import importlib.util
import json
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

    def binding_example(self):
        (self.theme / 'docs').mkdir()
        (self.theme / 'docs/plugin-adaptation.md').write_text(
            '| Plugin | Surface | Contract version |\n|---|---|---|\n'
            '| PluginSearchWidget | nav | 1.7.1 |\n'
            '| PluginSearchWidget | footer | 1.7.1 |\n')
        items = []
        for scene in ('nav', 'footer'):
            name = 'templates/' + scene + '.html'
            (self.theme / name).write_text(
                '<!--/* @halo-contract plugin=PluginSearchWidget surface=js-api contract=1.7.1 */-->\n'
                '<button onclick="SearchWidget.open()">search</button>')
            items.append(dict(plugin='PluginSearchWidget', surface=scene, interfaces=['js-api'],
                              sources={name: 'SearchWidget.open()'}))
        return items

    def mapped(self, items, checks=None):
        (self.theme / 'docs/plugin-surfaces.json').write_text(json.dumps({'bindings': items, 'checks': checks or {}}))
        return scanner.scan_theme(self.theme, self.skills_root)

    def test_mapping_is_scoped_to_scene_sources_and_all_required_interfaces(self):
        items = self.binding_example()
        items[0]['interfaces'].append('css-vars')
        report = self.mapped(items)
        self.assertEqual('partial', report['coverage']['status'])
        self.assertEqual([dict(plugin='PluginSearchWidget', surface='nav')], report['coverage']['missingSurfaces'])
        self.assertEqual(['css-vars'], report['matrix'][0]['mapping']['missingInterfaces'])
        foot = self.theme / 'templates/footer.html'
        foot.write_text(foot.read_text().replace('js-api', 'js-api,css-vars'))
        self.assertEqual('partial', self.mapped(items)['coverage']['status'])
        nav = self.theme / 'templates/nav.html'
        nav.write_text(foot.read_text())
        report = self.mapped(items)
        self.assertEqual('complete', report['coverage']['status'])
        self.assertEqual('unlinked', report['matrix'][0]['evidenceStatus'])
        nav.write_text(nav.read_text().replace('1.7.1', '1.8.0'))
        self.assertEqual('blocked', self.mapped(items)['status'])

    def test_bad_binding_does_not_read_other_files_or_create_coverage(self):
        items = self.binding_example()
        for patch in (dict(surface='missing'), dict(interfaces=['css_typo']), dict(interfaces=[]),
                      dict(sources={'../external.js': 'ok'}), dict(sources={'templates/nav.html': 'absent'}),
                      dict(sources={}), dict(checks=['missing'])):
            with self.subTest(patch=patch):
                self.assertEqual('blocked', self.mapped([{**items[0], **patch}])['status'])
        self.assertEqual('blocked', self.mapped(items + items)['status'])

    def test_custom_prefix_cannot_hide_duplicate_or_unmapped_rows(self):
        items = self.binding_example()
        path = self.theme / 'docs/plugin-adaptation.md'
        original = path.read_text()
        path.write_text(original + '| PluginSearchWidget | custom:nav | 1.7.1 |\n')
        self.assertEqual('blocked', self.mapped(items)['status'])
        path.write_text(original)
        (self.theme / 'docs/插件适配契约.md').write_text(
            '| Plugin | Surface | Contract version |\n|---|---|---|\n'
            '| PluginSearchWidget | custom:nav | 1.7.1 |\n')
        report = self.mapped(items)
        self.assertEqual([], report['errors'])
        self.assertEqual(2, report['coverage']['mappedCount'])
        self.assertTrue(all('mapping' in row for row in report['matrix']))
        self.assertEqual(2, len(report['regressionPlan'][0]['cases']))
        self.assertEqual('blocked', self.mapped(items + [dict(items[0], surface='custom:nav')])['status'])

    def test_same_interface_at_another_version_is_scoped_to_its_bound_files(self):
        items = self.binding_example()
        path = self.theme / 'docs/plugin-adaptation.md'
        path.write_text(path.read_text().replace('| nav |', '| js-api |').replace('footer | 1.7.1', 'footer | 1.8.0'))
        items[0]['surface'] = 'js-api'
        foot = self.theme / 'templates/footer.html'
        foot.write_text(foot.read_text().replace('1.7.1', '1.8.0'))
        report = self.mapped(items)
        self.assertEqual([], report['errors'])
        self.assertEqual('complete', report['coverage']['status'])
        foot.write_text(foot.read_text() + '/* @halo-contract plugin=PluginSearchWidget surface=custom:footer contract=1.7.1 */')
        self.assertEqual('blocked', self.mapped(items)['status'])

    def test_unknown_version_stays_unknown_and_in_review(self):
        (self.theme / 'docs').mkdir()
        (self.theme / 'docs/plugin-adaptation.md').write_text(
            '| Plugin | Static-only surface | Surface IDs |\n|---|---|---|\n'
            '| PluginSearchWidget | search | nav |\n')
        (self.theme / 'assets/search.css').write_text('/* @halo-contract plugin=PluginSearchWidget surface=css-vars contract=1.8.0 */')
        report = self.mapped([dict(plugin='PluginSearchWidget', surface='nav', interfaces=['css-vars'],
                                   sources={'assets/search.css': 'css-vars'})])
        self.assertIsNone(report['matrix'][0]['contract'])
        self.assertEqual('unknown-contract', report['versionReview'][0]['reason'])

    def test_recorded_observations_are_bound_to_inputs_and_never_promote_live_tests(self):
        items = self.binding_example()
        before = self.mapped(items)
        items[0].update(checkedDigest=before['matrix'][0]['mapping']['digest'], checks=['render'])
        checks = {'render': dict(kind='render', result='passed', date='2026-12-13',
                                 scope='public navigation', evidence='rendered button', exclusions='interaction')}
        first = self.mapped(items, checks)
        self.assertEqual('matched', first['matrix'][0]['mapping']['checkStatus'])
        self.assertEqual('unlinked', first['matrix'][0]['evidenceStatus'])
        with (self.theme / 'templates/nav.html').open('a') as f:
            f.write('<!-- changed -->')
        self.assertEqual('stale', self.mapped(items, checks)['matrix'][0]['mapping']['checkStatus'])
        checks['render']['kind'] = 'live'
        self.assertEqual('blocked', self.mapped(items, checks)['status'])

    def test_upgrade_plan_groups_exact_intervals_and_preserves_unreviewed_versions(self):
        items = self.binding_example()
        # Keep this pair fixed even when the repository advances to a later release.
        self.skills_root = self.theme / 'baselines'
        plugin = self.skills_root / 'halo-plugin-search-widget'
        plugin.mkdir(parents=True)
        (plugin / 'SOURCE.md').write_text('haloPluginId: PluginSearchWidget\nversion: 1.8.0\nsurfaces: js-api, css-vars\n')
        report = self.mapped(items)
        plan = report['regressionPlan']
        self.assertEqual(1, len(plan))
        self.assertEqual(['footer', 'nav'], [case['surface'] for case in plan[0]['cases']])
        self.assertIn('焦点', str(plan[0]['checks']))
        self.assertEqual('1.7.1', plan[0]['fromContract'])
        root = self.theme / 'docs/plugin-adaptation.md'
        root.write_text(root.read_text().replace('1.7.1', '1.2.3'))
        for path in (self.theme / 'templates').glob('*.html'):
            path.write_text(path.read_text().replace('1.7.1', '1.2.3'))
        group = self.mapped(items)['regressionPlan'][0]
        self.assertEqual('review', group['mode'])
        self.assertTrue(any('换页' in case['verify'] for case in group['checks']))

    def comment_matrix(self, rows):
        self.skills_root = self.theme / 'baselines'
        plugin = self.skills_root / 'halo-plugin-comment-widget'
        plugin.mkdir(parents=True)
        (plugin / 'SOURCE.md').write_text(
            'haloPluginId: PluginCommentWidget\nversion: 3.5.2\nsurfaces: template-tag, css-vars, permalink\n')
        (self.theme / 'docs').mkdir()
        (self.theme / 'docs/plugin-adaptation.md').write_text(
            '| Plugin | Surface | Contract version |\n|---|---|---|\n' +
            ''.join(f'| PluginCommentWidget | {name} | {version} |\n' for name, version in rows))

    def test_targeted_rule_keeps_uncovered_interfaces_in_review(self):
        self.comment_matrix([('post', '3.5.1'), ('page', '3.5.1')])
        bindings = []
        for scene, tags in [('post', ['template-tag', 'css-vars']), ('page', ['template-tag'])]:
            name = 'templates/' + scene + '.html'
            (self.theme / name).write_text('<halo:comment/>')
            bindings.append(dict(plugin='PluginCommentWidget', surface=scene, interfaces=tags,
                                 sources={name: '<halo:comment'}))
        report = self.mapped(bindings)
        self.assertEqual([], report['errors'])
        group, = report['regressionPlan']
        self.assertEqual('review', group['mode'])
        self.assertEqual({'page': [], 'post': ['css-vars']},
                         {c['surface']: c['uncoveredInterfaces'] for c in group['cases']})
        self.assertEqual(['page', 'post'], group['checks'][0]['targets'])
        self.assertTrue(any('亮暗' in c['verify'] for c in group['checks']))
        self.assertTrue(all(c['targets'] == ['post'] for c in group['checks'][1:]))
        self.assertNotIn('冷启动', str(group['checks']))
        self.assertIn('css-vars', scanner.surface_reader.markdown({'demo': report}))

    def test_unmapped_rows_match_only_registered_interfaces(self):
        self.comment_matrix([('template-tag', '3.5.1'), ('css-vars', '3.2.0'), ('post-comments', '3.1.0')])
        report = scanner.scan_theme(self.theme, self.skills_root)
        self.assertEqual(0, report['coverage']['mappedCount'])
        groups = {g['fromContract']: g for g in report['regressionPlan']}
        self.assertEqual('targeted', groups['3.5.1']['mode'])
        self.assertEqual(['template-tag'], groups['3.5.1']['cases'][0]['interfaces'])
        self.assertIn('回复数', str(groups['3.5.1']['checks']))
        self.assertIn('亮暗', str(groups['3.2.0']['checks']))
        self.assertEqual([], groups['3.1.0']['cases'][0]['interfaces'])
        self.assertEqual('review', groups['3.1.0']['mode'])

    def test_multiple_exact_rules_collectively_cover_a_stamp(self):
        group, = scanner.surface_reader.regression_plan([], [
            dict(status='upgrade-available', plugin='plugin-ncm', contract='1.0.1', skillBaseline='1.0.2',
                 surfaces=['js-api', 'script-injection'], file='player.js')
        ], {'plugin-ncm': {'skill': 'halo-plugin-ncm'}})
        self.assertEqual('targeted', group['mode'])
        self.assertEqual(2, len(group['checks']))
        self.assertEqual([], group['cases'][0]['uncoveredInterfaces'])

    def test_strict_checks_invalidate_on_failures_and_report_observed_version_separately(self):
        items = self.binding_example()
        initial = self.mapped(items)
        checks = {'c1': dict(kind='browser', result='passed', date='2026-12-13', scope='open',
                             evidence='rendered', assetVersion='9.9.9', exclusions='submit')}
        cmd = [sys.executable, '-B', scanner.__file__, '--theme-dir', str(self.theme), '--require-checks']
        self.assertEqual(1, subprocess.run(cmd, capture_output=True).returncode)
        for item, row in zip(items, initial['matrix']):
            item.update(checkedDigest=row['mapping']['digest'], checks=['c1'])
        report = self.mapped(items, checks)
        self.assertEqual(0, subprocess.run(cmd, capture_output=True).returncode)
        self.assertEqual('asset-differs', report['versionReview'][0]['reason'])
        self.assertNotIn('testedVersion', report['matrix'][0])
        checks['c1']['result'] = 'failed'
        self.assertEqual(2, self.mapped(items, checks)['summary']['supplementalCounts']['failed'])
        self.assertEqual(1, subprocess.run(cmd, capture_output=True).returncode)

    def test_multi_host_binding_requires_each_host_and_never_borrows_another_version(self):
        items = self.binding_example()
        table = ('| Plugin | Surface | Contract version | Hosts |\n|---|---|---|---|\n'
                 '| PluginSearchWidget | nav | 1.7.1 | templates/nav.html;templates/footer.html |\n')
        (self.theme / 'docs/plugin-adaptation.md').write_text(table)
        marker = '<!-- plugin-contract: PluginSearchWidget; surface: nav; contract-version: 1.7.1 -->'
        for path in (self.theme / 'templates').glob('*.html'):
            path.write_text(marker + path.read_text())
        items[0].pop('sources')
        self.assertEqual('complete', self.mapped(items[:1])['coverage']['status'])
        footer = self.theme / 'templates/footer.html'
        footer.write_text(marker)
        self.assertEqual('partial', self.mapped(items[:1])['coverage']['status'])
        footer.write_text('')
        self.assertEqual('blocked', self.mapped(items[:1])['status'])

    def test_stamp_only_deltas_markdown_and_source_boundaries(self):
        path = self.theme / 'assets/search.css'
        path.write_text('/* @halo-contract plugin=PluginSearchWidget surface=css-vars contract=1.0.0 */\n'
                        '/* @halo-contract plugin=PluginSearchWidget surface=js-api contract=1.0.0 */')
        report = scanner.scan_theme(self.theme, self.skills_root)
        group, = report['regressionPlan']
        case, = group['cases']
        self.assertEqual(['css-vars', 'js-api'], case['interfaces'])
        text = scanner.surface_reader.markdown({'<sample>': report})
        self.assertIn('&lt;sample&gt;', text)
        self.assertIn('assets/search.css', text)
        self.assertNotIn(str(self.theme), text)
        items = self.binding_example()
        (self.theme / 'assets/link.js').symlink_to(self.theme / 'templates/nav.html')
        items[0]['sources'] = {'assets/link.js': 'SearchWidget.open()'}
        self.assertEqual('blocked', self.mapped(items)['status'])

    def test_impact_rules_only_name_known_interfaces_and_explicit_version_pairs(self):
        index, _ = scanner.load_skill_baselines(self.skills_root)
        reader = scanner.surface_reader
        path = Path(reader.__file__).parents[1] / 'references/version-impact.json'
        rules = json.loads(path.read_text(), object_pairs_hook=reader._unique)
        for key, rule in rules.items():
            pid, versions = key.split('@')
            before, after = versions.split('..')
            self.assertLess(scanner.parse_semver(before), scanner.parse_semver(after))
            self.assertIn(rule['mode'], ('review', 'targeted'))
            self.assertTrue(rule['checks'])
            for check in rule['checks']:
                self.assertTrue(check['verify'].strip())
                self.assertTrue(check['interfaces'])
                self.assertFalse(set(check['interfaces']) - set(index[pid]['surfaces']))

    def test_mapping_gate_is_separate_from_stamp_and_test_coverage(self):
        items = self.binding_example()
        cmd = [sys.executable, '-B', scanner.__file__, '--theme-dir', str(self.theme), '--require-mapping']
        self.mapped(items[:1])
        self.assertEqual(1, subprocess.run(cmd, capture_output=True).returncode)
        self.mapped(items)
        self.assertEqual(0, subprocess.run(cmd, capture_output=True).returncode)
        (self.theme / 'templates/nav.html').write_text('SearchWidget.open()')
        self.assertEqual('partial', self.mapped(items)['coverage']['status'])
        self.assertEqual(0, subprocess.run(cmd, capture_output=True).returncode)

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

    def test_invalid_skill_baseline_version_marks_version_unknown_instead_of_up_to_date(self):
        # F043: external --skills-root with unparseable baselineVersion must warn and report version-unknown
        custom_skills = self.theme / 'custom-skills'
        bad_skill = custom_skills / 'halo-plugin-broken'
        bad_skill.mkdir(parents=True)
        (bad_skill / 'SOURCE.md').write_text(
            'haloPluginId: PluginBroken\nversion: invalid-ver\nsurfaces: js-api\n',
            encoding='utf-8',
        )
        (self.theme / 'templates/test.html').write_text(
            '<!--/* @halo-contract plugin=PluginBroken surface=js-api contract=1.0.0 */-->\n',
            encoding='utf-8',
        )
        report = scanner.scan_theme(self.theme, custom_skills)
        self.assertEqual('version-unknown', report['stamps'][0]['status'])
        self.assertTrue(any('not a valid X.Y.Z semver' in w for w in report['warnings']))

if __name__ == '__main__':
    unittest.main()
