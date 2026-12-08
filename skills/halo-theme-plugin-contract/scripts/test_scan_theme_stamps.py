"""Offline unit tests for scan-theme-stamps.py."""
import importlib.util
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


if __name__ == '__main__':
    unittest.main()
