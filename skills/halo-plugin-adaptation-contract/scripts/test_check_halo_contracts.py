"""Isolated failure-path checks; never changes installed skills."""
import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('halo_check', Path(__file__).with_name('check-halo-contracts.py'))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


class ContractChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        origin = Path(__file__).resolve().parents[2]
        for p in origin.glob('halo-plugin-*'):
            if p.name not in {'halo-plugin-dev', 'halo-plugin-skill-creator'} and p.is_dir():
                shutil.copytree(p, self.root / p.name, ignore=shutil.ignore_patterns('__pycache__'))

    def alter(self, rel, old, new):
        p = self.root / rel
        text = p.read_text()
        self.assertIn(old, text)
        p.write_text(text.replace(old, new))

    def test_inventory_is_consistent(self):
        r = check.inspect(self.root)
        self.assertEqual([], r['errors'])
        self.assertGreaterEqual(len(r['records']), 16)

    def test_duplicate_source_field_is_blocked(self):
        p = self.root / 'halo-plugin-photos/SOURCE.md'
        p.write_text(p.read_text() + '\nversion: 9.9.9\n')
        self.assertTrue(any('duplicate field version' in e for e in check.inspect(self.root)['errors']))

    def test_contract_drift_is_blocked(self):
        self.alter('halo-plugin-photos/references/contract.md', '| Documentation baseline | `2.1.2` |', '| Documentation baseline | `2.1.1` |')
        self.assertTrue(any('contract baseline' in e for e in check.inspect(self.root)['errors']))

    def test_missing_history_is_blocked(self):
        (self.root / 'halo-plugin-comment-widget/references/history/3.2.2/contract.md').unlink()
        self.assertTrue(any('missing reference' in e for e in check.inspect(self.root)['errors']))

    def test_history_requires_its_own_halo_evidence(self):
        self.alter('halo-plugin-comment-widget/references/history/3.2.2/SOURCE.md', 'requiresHalo: >=2.26.0', 'requiresHalo: ')
        self.assertTrue(any('historical baseline lacks' in e for e in check.inspect(self.root)['errors']))

    def test_alias_collision_is_blocked(self):
        self.alter('halo-plugin-photos/SOURCE.md', 'haloPluginAliases: PluginPhotos', 'haloPluginAliases: PluginPhotos, equipment')
        self.assertTrue(any('conflicts with' in e for e in check.inspect(self.root)['errors']))

    def test_newer_release_is_warning_not_automatic_baseline_change(self):
        self.alter('halo-plugin-photos/SOURCE.md', 'latestVersion: 2.1.2', 'latestVersion: 2.2.0')
        r = check.inspect(self.root)
        self.assertEqual([], r['errors'])
        self.assertTrue(any('observed latest' in w for w in r['warnings']))
        self.assertEqual('2.1.2', next(x for x in r['records'] if x['pluginId'] == 'PluginPhotos')['documentationBaseline'])

    def test_empty_required_value_is_blocked(self):
        self.alter('halo-plugin-photos/SOURCE.md', 'requiresHalo: >=2.22.0', 'requiresHalo: ')
        self.assertTrue(any('missing requiresHalo' in e for e in check.inspect(self.root)['errors']))

    def test_missing_index_row_is_blocked(self):
        p = self.root / 'halo-plugin-adaptation-contract/references/plugin-skill-index.md'
        p.write_text('\n'.join(x for x in p.read_text().splitlines() if '| `PluginPhotos` |' not in x))
        self.assertTrue(any('index/inventory' in e for e in check.inspect(self.root)['errors']))

    def test_invalid_contract_encoding_is_blocked(self):
        (self.root / 'halo-plugin-photos/references/contract.md').write_bytes(b'\xff')
        self.assertTrue(any('unreadable contract' in e for e in check.inspect(self.root)['errors']))

    def test_invalid_surfaces_is_blocked(self):
        self.alter('halo-plugin-photos/SOURCE.md', 'surfaces: route, template, finder, rest-api', 'surfaces: Route_Bad!')
        self.assertTrue(any('invalid surfaces list' in e for e in check.inspect(self.root)['errors']))


if __name__ == '__main__':
    unittest.main()
