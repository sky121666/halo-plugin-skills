"""Offline unit tests for repo-purity-check.py and github-issue-bot.py."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest import mock

purity_spec = importlib.util.spec_from_file_location('repo_purity', Path(__file__).with_name('repo-purity-check.py'))
purity = importlib.util.module_from_spec(purity_spec)
purity_spec.loader.exec_module(purity)

bot_spec = importlib.util.spec_from_file_location('issue_bot', Path(__file__).with_name('github-issue-bot.py'))
bot = importlib.util.module_from_spec(bot_spec)
bot_spec.loader.exec_module(bot)


class RepoPurityAndBotTests(unittest.TestCase):
    def test_current_repository_passes_purity_gate(self):
        repo_root = Path(__file__).resolve().parents[1]
        report = purity.check_repo(repo_root)
        self.assertEqual([], report['errors'])
        self.assertGreater(report['checkedFiles'], 50)

    def test_purity_gate_blocks_local_paths_and_tokens(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'leak.md'
            # Build path dynamically so this test file itself stays pure
            bad_path = '/' + 'Users' + '/alice/secret.txt'
            p.write_text(f'path: {bad_path}\n', encoding='utf-8')
            report = purity.check_repo(Path(tmp))
            self.assertEqual('blocked', report['status'])
            self.assertTrue(any('local-macos-path' in e for e in report['errors']))

    def test_purity_gate_ignores_local_magpie_plugin_metadata_file_and_dir(self):
        bad_path = '/' + 'Users' + '/alice/.magpie/plugins/halo-plugin-skills'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'README.md').write_text('# clean\n', encoding='utf-8')
            (root / '.magpie-plugin').write_text(f'{{"installPath": "{bad_path}"}}\n', encoding='utf-8')
            report = purity.check_repo(root)
            self.assertEqual('passed', report['status'])
            self.assertEqual([], report['errors'])

            # Real file with local path is still blocked
            (root / 'leak.md').write_text(f'path: {bad_path}\n', encoding='utf-8')
            blocked = purity.check_repo(root)
            self.assertEqual('blocked', blocked['status'])
            self.assertTrue(any('leak.md' in e for e in blocked['errors']))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / '.magpie-plugin').mkdir()
            (root / '.magpie-plugin/meta.json').write_text(f'{{"installPath": "{bad_path}"}}\n', encoding='utf-8')
            report = purity.check_repo(root)
            self.assertEqual('passed', report['status'])
            self.assertEqual([], report['errors'])

    def test_issue_bot_extracts_url_and_formats_new_and_updated_cards(self):
        body = '### 插件链接\n\nhttps://www.halo.run/store/apps/app-lsaaxitg\n'
        self.assertEqual('https://www.halo.run/store/apps/app-lsaaxitg', bot.extract_target_url(body))

        probe = {
            'haloPluginId': 'plugin-demo',
            'sourceKind': 'github',
            'version': '1.0.0',
            'requiresHalo': '>=2.26.0',
            'suggestedSlug': 'demo',
            'upstream': 'https://github.com/example/plugin-demo',
            'sourceRef': 'v1.0.0',
            'sourceCommit': 'b' * 40,
            'candidateSurfaces': ['route', 'finder'],
            'keyFilesToReview': {'docs': ['README.md'], 'finders': ['DemoFinder.java']},
        }
        md_new = bot.build_triage_markdown(probe['upstream'], probe, [])
        self.assertIn('待纳管新插件', md_new)
        self.assertIn('approved', md_new)

        md_upd = bot.build_triage_markdown(
            probe['upstream'],
            {**probe, 'version': '1.1.0'},
            [{'pluginId': 'plugin-demo', 'skill': 'halo-plugin-demo', 'documentationBaseline': '1.0.0'}],
        )
        self.assertIn('发现上游新版', md_upd)
        self.assertIn('`1.0.0` → **`1.1.0`**', md_upd)

    def test_inspector_filters_out_test_paths(self):
        insp_path = Path(__file__).resolve().parents[1] / 'skills/halo-plugin-skill-creator/scripts/inspect-plugin-url.py'
        insp_spec = importlib.util.spec_from_file_location('inspect_url', insp_path)
        insp = importlib.util.module_from_spec(insp_spec)
        insp_spec.loader.exec_module(insp)
        self.assertTrue(insp.is_test_path('src/test/java/run/halo/mcpserver/McpAccessKeyEndpointTest.java'))
        self.assertTrue(insp.is_test_path('app/src/test/java/Foo.java'))
        self.assertTrue(insp.is_test_path('ui/packages/sdk/src/core.test.ts'))
        self.assertTrue(insp.is_test_path('packages/widget/tests/e2e.js'))
        self.assertFalse(insp.is_test_path('src/main/java/run/halo/mcpserver/McpAccessKeyEndpoint.java'))
        self.assertFalse(insp.is_test_path('dev/theme-integration.md'))

    def test_scaffold_rejects_already_managed_plugin_before_git_checkout(self):
        fake_inspector = mock.Mock()
        fake_inspector.inspect_url.return_value = {
            'suggestedSlug': 'photos',
            'haloPluginId': 'PluginPhotos',
            'version': '2.2.0',
            'requiresHalo': '>=2.22.0',
            'candidateSurfaces': ['route'],
        }
        fake_checker = mock.Mock()
        fake_checker.inspect.return_value = {
            'records': [{'pluginId': 'PluginPhotos', 'skill': 'halo-plugin-photos', 'documentationBaseline': '2.1.2'}]
        }

        def _fake_load(name, _path):
            if name == 'inspect_url':
                return fake_inspector
            if name == 'check_contracts':
                return fake_checker
            return mock.Mock()

        with mock.patch.object(bot, 'load_module', side_effect=_fake_load), \
             mock.patch.object(bot.subprocess, 'check_call') as git_mock:
            with self.assertRaises(RuntimeError) as ctx:
                bot.run_scaffold_branch(42, 'https://github.com/halo-sigs/plugin-photos')
            self.assertIn('already managed', str(ctx.exception))
            git_mock.assert_not_called()

    def test_triage_markdown_renders_github_fallback_and_unverified_id_warning(self):
        probe = {
            'haloPluginId': 'pluginsteamview',
            'pluginIdSource': 'jar-filename',
            'pluginIdNeedsVerification': True,
            'sourceKind': 'official-distribution',
            'version': '1.2.0',
            'requiresHalo': '>=2.22.0',
            'suggestedSlug': 'steamview',
            'upstream': 'https://www.halo.run/store/apps/app-hq8t1vfs',
            'releaseNotesUrl': 'https://www.halo.run/store/apps/app-hq8t1vfs/releases/app-release-dnhldbdi',
            'linkedGithubRepo': 'https://github.com/example/plugin-steamview',
            'fallbackReason': 'No stable X.Y.Z git tag found',
        }
        md = bot.build_triage_markdown(probe['upstream'], probe, [])
        self.assertIn('metadata.name', md)
        self.assertIn('jar-filename', md)
        self.assertIn('降级提示', md)
        self.assertIn('https://github.com/example/plugin-steamview', md)
        self.assertIn('app-release-dnhldbdi', md)

        # Registered alias `pluginsteamview` matches existing `halo-plugin-steamview` instead of proposing onboarding
        records = [{'pluginId': 'steamview', 'skill': 'halo-plugin-steamview', 'documentationBaseline': '1.2.0'}]
        md_existing = bot.build_triage_markdown(
            probe['upstream'], probe, records, alias_map={'pluginsteamview': 'halo-plugin-steamview'}
        )
        self.assertIn('已在活跃索引中且基线一致', md_existing)
        self.assertIn('halo-plugin-steamview', md_existing)

    def test_scaffold_rejects_unverified_inferred_plugin_id_before_git_checkout(self):
        fake_inspector = mock.Mock()
        fake_inspector.inspect_url.return_value = {
            'suggestedSlug': 'brandnew',
            'haloPluginId': 'brandnew',
            'pluginIdSource': 'jar-filename',
            'pluginIdNeedsVerification': True,
            'version': '1.0.0',
            'requiresHalo': '>=2.27.0',
            'upstream': 'https://www.halo.run/store/apps/app-brandnew',
        }
        fake_checker = mock.Mock()
        fake_checker.inspect.return_value = {'records': []}
        fake_scaffolder = mock.Mock()
        fake_scaffolder.load_existing_aliases.return_value = {}

        def _fake_load(name, _path):
            return {'inspect_url': fake_inspector, 'check_contracts': fake_checker, 'scaffold_skill': fake_scaffolder}[name]

        with mock.patch.object(bot, 'load_module', side_effect=_fake_load), \
             mock.patch.object(bot.subprocess, 'check_call') as git_mock:
            with self.assertRaises(RuntimeError) as ctx:
                bot.run_scaffold_branch(99, 'https://www.halo.run/store/apps/app-brandnew')
            self.assertIn('unverified', str(ctx.exception))
            git_mock.assert_not_called()

    def test_extract_target_url_skips_attachments_and_core_repo_and_purity_blocks_win_path_and_symlink_dir(self):
        self.assertEqual(
            'https://github.com/halo-sigs/plugin-katex',
            bot.extract_target_url(
                '![shot](https://github.com/user-attachments/assets/abc123)\n'
                'Repo: https://github.com/halo-sigs/plugin-katex。'
            ),
        )
        self.assertEqual(
            'https://www.halo.run/store/apps/app-ISCsX',
            bot.extract_target_url(
                'For https://github.com/halo-dev/halo 2.27 add https://www.halo.run/store/apps/app-ISCsX/releases'
            ),
        )
        md = bot.build_triage_markdown(
            'https://github.com/halo-sigs/plugin-katex',
            {
                'sourceKind': 'github',
                'haloPluginId': 'plugin-katex',
                'suggestedSlug': 'katex',
                'version': '3.0.0',
                'requiresHalo': '>=2.22.2',
                'candidateSurfaces': ['script-injection'],
                'keyFilesToReview': {'processors': ['src/main/java/run/halo/katex/KaTeXHeadProcessor.java']},
            },
            [],
        )
        self.assertIn('Processor/Handler', md)
        self.assertIn('KaTeXHeadProcessor.java', md)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'win.md').write_text('C:' + '\\Users\\' + 'alice\\demo.txt\n', encoding='utf-8')
            (root / 'real_dir').mkdir()
            (root / 'link_dir').symlink_to(root / 'real_dir')
            errs = purity.check_repo(root)['errors']
            self.assertTrue(any('local-windows-path' in e for e in errs))
            self.assertTrue(any('symlink directory' in e for e in errs))

    def test_triage_distinguishes_downgrade_and_unknown_and_scaffold_requires_manifest_and_halo(self):
        existing = [{'skill': 'halo-plugin-demo', 'pluginId': 'demo', 'documentationBaseline': '2.0.0'}]
        md_down = bot.build_triage_markdown(
            'https://github.com/o/demo',
            {'sourceKind': 'github', 'haloPluginId': 'demo', 'suggestedSlug': 'demo', 'version': '1.5.0'},
            existing,
        )
        self.assertIn('低于当前基线', md_down)
        self.assertNotIn('基线一致', md_down)

        md_unk = bot.build_triage_markdown(
            'https://github.com/o/demo',
            {'sourceKind': 'github', 'haloPluginId': 'demo', 'suggestedSlug': 'demo', 'version': None},
            existing,
        )
        self.assertIn('暂未核实', md_unk)
        self.assertNotIn('基线一致', md_unk)

        for bad_probe, needle in (
            ({
                'sourceKind': 'github', 'haloPluginId': 'brandnew', 'suggestedSlug': 'brandnew',
                'version': '1.0.0', 'requiresHalo': '>=2.26.0', 'manifestUrl': None,
                'upstream': 'https://github.com/o/brandnew',
            }, 'plugin.yaml'),
            ({
                'sourceKind': 'github', 'haloPluginId': 'brandnew', 'suggestedSlug': 'brandnew',
                'version': '1.0.0', 'requiresHalo': None,
                'manifestUrl': 'https://github.com/o/brandnew/blob/' + ('a' * 40) + '/plugin.yaml',
                'upstream': 'https://github.com/o/brandnew',
            }, 'requiresHalo'),
        ):
            fake_insp = mock.Mock()
            fake_insp.inspect_url.return_value = bad_probe
            fake_chk = mock.Mock()
            fake_chk.inspect.return_value = {'records': []}
            fake_scf = mock.Mock()
            fake_scf.load_existing_aliases.return_value = {}
            with mock.patch.object(bot, 'load_module', side_effect=lambda n, _p: {'inspect_url': fake_insp, 'check_contracts': fake_chk, 'scaffold_skill': fake_scf}[n]), \
                 mock.patch.object(bot.subprocess, 'check_call') as git_mock:
                with self.assertRaises(RuntimeError) as ctx:
                    bot.run_scaffold_branch(101, 'https://github.com/o/brandnew')
                self.assertIn(needle, str(ctx.exception))
                git_mock.assert_not_called()


if __name__ == '__main__':
    unittest.main()
