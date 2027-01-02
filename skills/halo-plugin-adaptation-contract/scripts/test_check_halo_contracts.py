"""Isolated failure-path checks; never changes installed skills."""
import datetime as dt
import importlib.util
import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('halo_check', Path(__file__).with_name('check-halo-contracts.py'))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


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


class ContractChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls._root = Path(cls._tmp.name)
        origin = Path(__file__).resolve().parents[2]
        for p in origin.glob('halo-plugin-*'):
            if p.name not in {'halo-plugin-dev', 'halo-plugin-skill-creator'} and p.is_dir():
                shutil.copytree(p, cls._root / p.name, ignore=shutil.ignore_patterns('__pycache__'))
        cls._snapshot = _snapshot_tree(cls._root)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def setUp(self):
        self.root = self._root

    def tearDown(self):
        _restore_tree(self._root, self._snapshot)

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

    def _photos_version(self):
        txt = (self.root / 'halo-plugin-photos/SOURCE.md').read_text(encoding='utf-8')
        return re.search(r'^version:\s*(\S+)$', txt, re.M).group(1)

    def test_contract_drift_is_blocked(self):
        cur = self._photos_version()
        drifted = '0.0.1' if cur != '0.0.1' else '0.0.2'
        self.alter('halo-plugin-photos/references/contract.md', f'| Documentation baseline | `{cur}` |', f'| Documentation baseline | `{drifted}` |')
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
        cur = self._photos_version()
        maj, minor, patch = (int(x) for x in cur.split('.'))
        newer = f'{maj}.{minor + 1}.{patch}'
        self.alter('halo-plugin-photos/SOURCE.md', f'latestVersion: {cur}', f'latestVersion: {newer}')
        r = check.inspect(self.root)
        self.assertEqual([], r['errors'])
        self.assertTrue(any('observed latest' in w for w in r['warnings']))
        self.assertEqual(cur, next(x for x in r['records'] if x['pluginId'] == 'PluginPhotos')['documentationBaseline'])

    def test_empty_required_value_is_blocked(self):
        txt = (self.root / 'halo-plugin-photos/SOURCE.md').read_text(encoding='utf-8')
        m = re.search(r'^requiresHalo:\s*.+$', txt, re.M)
        self.assertIsNotNone(m)
        self.alter('halo-plugin-photos/SOURCE.md', m.group(0), 'requiresHalo: ')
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

    def test_stale_review_dates_do_not_inflate_actionable_warnings(self):
        # Normalize fixture so version == latestVersion for every plugin, making this test independent of live drift.
        today = dt.datetime.now(dt.timezone.utc).date()
        stale_day = (today - dt.timedelta(days=45)).isoformat()
        fresh_day = today.isoformat()
        for src in self.root.glob('halo-plugin-*/SOURCE.md'):
            if src.parent.name in check.NON_PLUGIN_SKILLS:
                continue
            txt = src.read_text(encoding='utf-8')
            vm = re.search(r'^version:\s*(\S+)$', txt, re.M)
            if vm:
                txt = re.sub(r'^latestVersion:\s*\S+$', f'latestVersion: {vm.group(1)}', txt, flags=re.M)
            txt = re.sub(r'^lastChecked:\s*\S+$', f'lastChecked: {fresh_day}', txt, flags=re.M)
            review_val = stale_day if src.parent.name == 'halo-plugin-photos' else fresh_day
            txt = re.sub(r'^contentReviewedAt:\s*\S+$', f'contentReviewedAt: {review_val}', txt, flags=re.M)
            src.write_text(txt, encoding='utf-8')

        r = check.inspect(self.root)
        self.assertEqual([], r['errors'])
        self.assertEqual([], r['warnings'])
        self.assertEqual('passed', r['status'])
        self.assertEqual(1, len(r['staleNotices']))
        self.assertIn('halo-plugin-photos: contentReviewedAt', r['staleNotices'][0])

    def test_readme_baseline_table_drift_heading_removal_and_code_fence_bypass(self):
        with tempfile.TemporaryDirectory() as repo_tmp:
            repo_dir = Path(repo_tmp)
            origin_repo = Path(__file__).resolve().parents[3]
            shutil.copy2(origin_repo / 'README.md', repo_dir / 'README.md')
            skills_dir = repo_dir / 'skills'
            shutil.copytree(origin_repo / 'skills', skills_dir, ignore=shutil.ignore_patterns('__pycache__'))
            self.assertEqual([], check.inspect(skills_dir)['errors'])

            readme = repo_dir / 'README.md'
            orig_txt = readme.read_text(encoding='utf-8')
            photos_src = (skills_dir / 'halo-plugin-photos/SOURCE.md').read_text(encoding='utf-8')
            cur_ver = re.search(r'^version:\s*(\S+)$', photos_src, re.M).group(1)
            fake_ver = '9.9.9' if cur_ver != '9.9.9' else '9.9.8'

            # 1. Version mismatch in README row is blocked
            old_prefix = f'| `PluginPhotos` | `skills/halo-plugin-photos` | `{cur_ver}` |'
            self.assertIn(old_prefix, orig_txt)
            readme.write_text(
                orig_txt.replace(old_prefix, f'| `PluginPhotos` | `skills/halo-plugin-photos` | `{fake_ver}` |'),
                encoding='utf-8',
            )
            self.assertTrue(any('README.md: halo-plugin-photos version' in e for e in check.inspect(skills_dir)['errors']))

            # 2. Removing the baseline heading is blocked (cannot skip the gate)
            readme.write_text(re.sub(r'^### 插件契约基线（\d+ 个）$', '### 其他说明', orig_txt, flags=re.M), encoding='utf-8')
            self.assertTrue(any('missing required section heading' in e for e in check.inspect(skills_dir)['errors']))

            # 3. Moving a missing row into a top-level OR list-indented fenced code block inside the section is blocked
            row_line = next(l for l in orig_txt.splitlines() if l.startswith(old_prefix))
            without_row = '\n'.join(l for l in orig_txt.splitlines() if l != row_line)
            with_indented_fence = without_row.replace(
                '\n---\n\n## 双向版本标签',
                f'\n- 示例：\n    ```markdown\n    {row_line}\n    ```\n\n---\n\n## 双向版本标签',
            )
            readme.write_text(with_indented_fence, encoding='utf-8')
            self.assertTrue(any('missing baseline row' in e for e in check.inspect(skills_dir)['errors']))

            # 3b. Indenting the heading and all baseline rows by 4 spaces (CommonMark code block) is blocked
            indented_lines = []
            in_tbl = False
            for line in orig_txt.splitlines():
                if line.startswith('### 插件契约基线（'):
                    in_tbl = True
                    indented_lines.append('    ' + line)
                elif in_tbl and (line.startswith('---') or line.startswith('## ')):
                    in_tbl = False
                    indented_lines.append(line)
                elif in_tbl and line.strip():
                    indented_lines.append('    ' + line)
                else:
                    indented_lines.append(line)
            readme.write_text('\n'.join(indented_lines) + '\n', encoding='utf-8')
            self.assertTrue(any('missing required section heading' in e for e in check.inspect(skills_dir)['errors']))

            # 3c. Removing the GFM header or separator row under `### 插件契约基线` is blocked
            without_header = orig_txt.replace(
                '| Canonical Plugin ID | 技能目录 | 当前文档基线 | Halo 约束 | 适配切面 (`surfaces`) |\n'
                '| --- | --- | --- | --- | --- |\n',
                '',
            )
            readme.write_text(without_header, encoding='utf-8')
            self.assertTrue(any('baseline table header' in e or 'GFM separator' in e for e in check.inspect(skills_dir)['errors']))

            # 3c-2. Swapping header column names/order is blocked
            swapped_header = orig_txt.replace(
                '| 当前文档基线 | Halo 约束 |',
                '| Halo 约束 | 当前文档基线 |',
            )
            readme.write_text(swapped_header, encoding='utf-8')
            self.assertTrue(any('columns/order' in e for e in check.inspect(skills_dir)['errors']))

            # 3d. local_ref returns None for escaping paths so callers never read outside the skill dir
            escape_errs = []
            outside = repo_dir / 'outside-secret.md'
            outside.write_text('| Plugin ID | `evil` |\n', encoding='utf-8')
            self.assertIsNone(check.local_ref(skills_dir / 'halo-plugin-photos', '../../outside-secret.md', escape_errs))
            self.assertTrue(any('reference escapes skill' in e for e in escape_errs))

            # 4. Missing README.md in repository layout (with repo markers) is blocked instead of skipped
            (repo_dir / 'CONTRIBUTING.md').write_text('# contributing\n', encoding='utf-8')
            readme.unlink()
            self.assertTrue(any('missing required repository README.md' in e for e in check.inspect(skills_dir)['errors']))


    def test_same_version_revision_gate_includes_uncommitted_changes(self):
        import subprocess
        repo = self.root / 'repo'
        repo.mkdir()
        target = repo / 'skills/halo-plugin-example'
        (target / 'references').mkdir(parents=True)
        src = target / 'SOURCE.md'
        contract = target / 'references/contract.md'
        def write(revision, version='1.0.0'):
            src.write_text(f'version: {version}\nknowledgeRevision: {revision}\n')
        def git(*args):
            subprocess.run(['git', *args], cwd=repo, check=True, capture_output=True)
        write('2026-12-08.9')
        contract.write_text('old\n')
        git('init')
        git('add', 'skills')
        git('-c', 'user.name=Test', '-c', 'user.email=test@example.org', 'commit', '-m', 'base')
        def errors():
            return check.revision_errors(repo / 'skills', 'HEAD')
        self.assertEqual([], errors())
        contract.write_text('old\r\n')
        self.assertEqual([], errors())
        contract.write_text('changed\n')
        for revision in ('2026-12-08.9', '2026-12-08.8', '2026-12-07.12', '2026-02-30.1', 'bad'):
            write(revision)
            self.assertTrue(errors(), revision)
        write('2026-12-08.10')
        self.assertEqual([], errors())
        write('2026-12-09.1')
        self.assertEqual([], errors())
        write('2026-12-08.9', '1.1.0')
        self.assertEqual([], errors())
        self.assertTrue(check.revision_errors(repo / 'skills', 'missing-base'))

if __name__ == '__main__':
    unittest.main()
