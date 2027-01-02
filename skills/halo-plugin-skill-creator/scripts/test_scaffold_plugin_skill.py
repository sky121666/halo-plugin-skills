"""Offline unit tests for scaffold-plugin-skill.py + check-halo-contracts.py integration."""
import argparse
import importlib.util
import os
import shutil
import tempfile
import unittest
from pathlib import Path

creator_spec = importlib.util.spec_from_file_location(
    'scaffold_plugin', Path(__file__).with_name('scaffold-plugin-skill.py')
)
scaffolder = importlib.util.module_from_spec(creator_spec)
creator_spec.loader.exec_module(scaffolder)

check_spec = importlib.util.spec_from_file_location(
    'halo_check',
    Path(__file__).resolve().parents[2] / 'halo-plugin-adaptation-contract/scripts/check-halo-contracts.py',
)
checker = importlib.util.module_from_spec(check_spec)
check_spec.loader.exec_module(checker)


def _snapshot_tree(root: Path) -> dict[str, bytes]:
    snap = {}
    stack = [(str(root), '')]
    while stack:
        cur, pref = stack.pop()
        with os.scandir(cur) as it:
            for entry in it:
                rel = f'{pref}/{entry.name}' if pref else entry.name
                if entry.is_dir(follow_symlinks=False):
                    stack.append((entry.path, rel))
                else:
                    with open(entry.path, 'rb') as fh:
                        snap[rel] = fh.read()
    return snap


def _restore_tree(root: Path, snapshot: dict[str, bytes]) -> None:
    seen = set()

    def _clean(cur: str, pref: str):
        with os.scandir(cur) as it:
            entries = list(it)
        for entry in entries:
            rel = f'{pref}/{entry.name}' if pref else entry.name
            if entry.is_symlink():
                os.unlink(entry.path)
            elif entry.is_dir(follow_symlinks=False):
                _clean(entry.path, rel)
                try:
                    os.rmdir(entry.path)
                except OSError:
                    pass
            else:
                expected = snapshot.get(rel)
                if expected is None:
                    os.unlink(entry.path)
                else:
                    seen.add(rel)
                    with open(entry.path, 'rb') as fh:
                        if fh.read() != expected:
                            with open(entry.path, 'wb') as out:
                                out.write(expected)

    _clean(str(root), '')
    for rel in snapshot.keys() - seen:
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(snapshot[rel])


class ScaffoldPluginSkillTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls._repo = Path(cls._tmp.name)
        cls._skills = cls._repo / 'skills'
        origin_repo = Path(__file__).resolve().parents[3]
        shutil.copy2(origin_repo / 'README.md', cls._repo / 'README.md')
        shutil.copytree(origin_repo / 'skills', cls._skills, ignore=shutil.ignore_patterns('__pycache__'))
        cls._snapshot = _snapshot_tree(cls._repo)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.repo = self._repo
        self.skills = self._skills

    def tearDown(self):
        _restore_tree(self._repo, self._snapshot)

    def make_args(self, **overrides):
        defaults = dict(
            skills_root=self.skills,
            slug='rss-demo',
            plugin_id='PluginRssDemo',
            aliases='PluginRssDemo, plugin-rss-demo',
            version='1.2.0',
            requires_halo='>=2.26.0',
            surfaces='route, rss-feed',
            source_kind='github',
            upstream='https://github.com/example/plugin-rss-demo',
            documentation='https://github.com/example/plugin-rss-demo/blob/' + ('a' * 40) + '/README.md',
            requirements_evidence='https://github.com/example/plugin-rss-demo/blob/' + ('a' * 40) + '/src/main/resources/plugin.yaml',
            plugin_id_evidence='https://github.com/example/plugin-rss-demo/blob/' + ('a' * 40) + '/src/main/resources/plugin.yaml',
            release_notes='https://github.com/example/plugin-rss-demo/releases/tag/v1.2.0',
            release_history='',
            source_ref='v1.2.0',
            source_commit='a' * 40,
            description='Halo RSS demo plugin contract: feed routes and XML output.',
            display_name='',
            contract_summary='- Route `/rss-demo.xml` exposes public feed items.',
            validation_notes='- Verify empty feed and XML content-type headers.',
            date='2026-12-08',
            overwrite=False,
        )
        defaults.update(overrides)
        return argparse.Namespace(**defaults)

    def test_scaffold_passes_full_contract_check_when_completed(self):
        before = len(checker.inspect(self.skills)['records'])
        res = scaffolder.scaffold(self.make_args())
        self.assertEqual('halo-plugin-rss-demo', res['skill'])
        self.assertEqual(before + 1, res['activeSkillCount'])
        self.assertFalse(res['hasTodoInContract'])

        report = checker.inspect(self.skills)
        self.assertEqual([], report['errors'])
        self.assertEqual(before + 1, len(report['records']))
        self.assertIn('PluginRssDemo', (self.repo / 'README.md').read_text(encoding='utf-8'))

    def test_unfinished_todo_placeholder_is_blocked_by_contract_check(self):
        res = scaffolder.scaffold(self.make_args(contract_summary='', validation_notes=''))
        self.assertTrue(res['hasTodoInContract'])
        report = checker.inspect(self.skills)
        self.assertTrue(any('unfinished TODO placeholder' in e for e in report['errors']))

    def test_excluded_plugin_forum_is_rejected(self):
        with self.assertRaises(ValueError):
            scaffolder.scaffold(self.make_args(slug='forum', plugin_id='plugin-forum'))

    def test_yaml_escaping_newline_rejection_and_readme_tree_count_update(self):
        before = len(checker.inspect(self.skills)['records'])
        with self.assertRaises(ValueError):
            scaffolder.scaffold(self.make_args(plugin_id='Bad\npolicy: auto'))
        res = scaffolder.scaffold(
            self.make_args(
                description='包含 "双引号" 与 \\ 反斜杠的 Halo 契约说明',
                display_name='Halo "Demo" 插件',
            )
        )
        skill_md = (Path(res['skillDir']) / 'SKILL.md').read_text(encoding='utf-8')
        openai_yaml = (Path(res['skillDir']) / 'agents/openai.yaml').read_text(encoding='utf-8')
        readme_text = (self.repo / 'README.md').read_text(encoding='utf-8')
        self.assertIn(r'description: "包含 \"双引号\" 与 \\ 反斜杠的 Halo 契约说明"', skill_md)
        self.assertIn('## 共用规则', skill_md)
        self.assertIn('../halo-plugin-adaptation-contract/references/version-model.md', skill_md)
        self.assertIn('../halo-theme-plugin-contract/SKILL.md', skill_md)
        self.assertIn('matrix-schema.md#源码契约印章-halo-contract', skill_md)
        self.assertNotIn('{pid}', skill_md)
        self.assertIn(r'display_name: "Halo \"Demo\" 插件"', openai_yaml)
        self.assertIn(f'# {before + 1} 个已验证插件契约技能', readme_text)

    def test_scaffold_preserves_readme_sections_when_example_row_appears_later(self):
        readme = self.repo / 'README.md'
        sentinel = 'KEEP_THIS_MAINTENANCE_SECTION_INTACT'
        example_row = '| `Example` | `skills/halo-plugin-example` | `1.0.0` | `>=2.26.0` | `route` |'
        readme.write_text(
            readme.read_text(encoding='utf-8') + f'\n## 示例区\n\n{sentinel}\n\n{example_row}\n',
            encoding='utf-8',
        )
        scaffolder.scaffold(self.make_args())
        updated = readme.read_text(encoding='utf-8')
        self.assertIn(sentinel, updated)
        self.assertIn(example_row, updated)
        self.assertIn('`PluginRssDemo`', updated)

    def test_scaffold_updates_real_heading_not_fenced_example_and_fails_atomically_on_bad_readme(self):
        readme = self.repo / 'README.md'
        orig = readme.read_text(encoding='utf-8')
        # Broken separator must raise BEFORE creating skill dir or mutating index
        broken = orig.replace('| --- | --- | --- | --- | --- |', '| bad | sep |', 1)
        readme.write_text(broken, encoding='utf-8')
        index_path = self.skills / 'halo-plugin-adaptation-contract/references/plugin-skill-index.md'
        index_before = index_path.read_text(encoding='utf-8')
        with self.assertRaises(ValueError):
            scaffolder.scaffold(self.make_args())
        self.assertFalse((self.skills / 'halo-plugin-rss-demo').exists())
        self.assertEqual(index_before, index_path.read_text(encoding='utf-8'))

        # Fenced code block containing same headings before real section must stay untouched
        fenced_intro = '```markdown\n## 技能目录（99 个）\n### 插件契约基线（99 个）\n```\n\n'
        readme.write_text(fenced_intro + orig, encoding='utf-8')
        res = scaffolder.scaffold(self.make_args())
        after = readme.read_text(encoding='utf-8')
        self.assertIn('## 技能目录（99 个）', after)
        self.assertIn('### 插件契约基线（99 个）', after)
        self.assertIn(f'### 插件契约基线（{res["activeSkillCount"]} 个）', after)


if __name__ == '__main__':
    unittest.main()
