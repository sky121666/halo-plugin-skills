"""Offline unit tests for repo-purity-check.py and github-issue-bot.py."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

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


if __name__ == '__main__':
    unittest.main()
