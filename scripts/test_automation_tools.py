"""Offline unit tests for automation upgrades: compare diff, update prep, auto-tag, community queue, and package bump."""
import importlib.util
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(['git', *args], cwd=repo, text=True).strip()


def _init_git_repo(repo: Path) -> None:
    _git(repo, 'init', '-q')
    with open(repo / '.git/config', 'a', encoding='utf-8') as fh:
        fh.write('[user]\n\tname = Tester\n\temail = tester@example.org\n')


def _git_commit_all(repo: Path, message: str) -> str:
    _git(repo, 'add', '.')
    _git(repo, 'commit', '-q', '-m', message)
    head_txt = (repo / '.git/HEAD').read_text(encoding='utf-8').strip()
    if head_txt.startswith('ref: '):
        ref_path = repo / '.git' / head_txt[5:].strip()
        if ref_path.is_file():
            return ref_path.read_text(encoding='utf-8').strip()
    return _git(repo, 'rev-parse', 'HEAD')


def _copy_skills_fixture(tmp_root: Path) -> None:
    shutil.copytree(REPO_ROOT / 'skills', tmp_root / 'skills', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy2(REPO_ROOT / 'README.md', tmp_root / 'README.md')
    (tmp_root / 'LICENSE').write_text('MIT\n', encoding='utf-8')


updater = _load('contract_updater', 'scripts/_contract_updater.py')
bot = _load('github_issue_bot', 'scripts/github-issue-bot.py')
tagger = _load('detect_release_tags', 'scripts/detect-release-tags.py')
queue_mod = _load('check_community_queue', 'scripts/check-community-queue.py')
bumper = _load('bump_package_version', 'scripts/bump-package-version.py')
checker = _load('check_halo_contracts', 'skills/halo-plugin-adaptation-contract/scripts/check-halo-contracts.py')
audit = _load('security_audit', 'scripts/security-and-quality-audit.py')


class ContractUpdaterTests(unittest.TestCase):
    def test_high_signal_diff_path_filtering(self):
        self.assertTrue(updater.is_high_signal_diff_path('src/main/resources/plugin.yaml'))
        self.assertTrue(updater.is_high_signal_diff_path('src/main/java/cn/sky/music/app/MusicFinder.java'))
        self.assertTrue(updater.is_high_signal_diff_path('docs/开发与接口.md'))
        self.assertTrue(updater.is_high_signal_diff_path('src/main/resources/static/card.js'))
        self.assertFalse(updater.is_high_signal_diff_path('src/test/java/cn/sky/music/app/MusicFinderTest.java'))
        self.assertFalse(updater.is_high_signal_diff_path('frontstage/mini-player/index.test.ts'))
        self.assertFalse(updater.is_high_signal_diff_path('docs/screenshots/music-lyrics.webp'))

    def test_fetch_github_compare_parses_diffs_and_handles_http_errors(self):
        fake_http = mock.Mock()
        fake_http.http_get.return_value = (
            200,
            json.dumps({
                'total_commits': 12,
                'files': [
                    {'status': 'modified', 'filename': 'src/main/resources/plugin.yaml'},
                    {'status': 'renamed', 'filename': 'src/main/java/cn/sky/music/app/MusicFinder.java', 'previous_filename': 'src/main/java/cn/sky/ncm/finder/NcmFinder.java'},
                    {'status': 'added', 'filename': 'src/test/java/cn/sky/music/app/MusicFinderTest.java'},
                    {'status': 'modified', 'filename': 'docs/screenshots/hero.png'},
                ],
            }),
        )
        res = updater.fetch_github_compare(
            'https://github.com/sky121666/halo-plugin-ncm',
            'v0.1.1',
            'v1.0.0',
            http_safe=fake_http,
            gh_token='tok',
        )
        self.assertEqual('https://github.com/sky121666/halo-plugin-ncm/compare/v0.1.1...v1.0.0', res['compareUrl'])
        self.assertEqual(12, res['totalCommits'])
        self.assertEqual(4, res['totalChangedFiles'])
        self.assertIsNone(res['compareError'])
        self.assertEqual(2, len(res['highSignalFiles']))
        self.assertEqual('renamed', res['highSignalFiles'][1]['status'])
        self.assertEqual('src/main/java/cn/sky/ncm/finder/NcmFinder.java', res['highSignalFiles'][1]['previousFilename'])

        fake_http.http_get.side_effect = RuntimeError('HTTP 403 rate limit')
        err_res = updater.fetch_github_compare('https://github.com/o/r', 'v1.0.0', 'v1.1.0', http_safe=fake_http)
        self.assertEqual([], err_res['highSignalFiles'])
        self.assertIn('403', err_res['compareError'])

    def test_prepare_contract_update_archives_history_and_passes_offline_schema_except_todo(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            _copy_skills_fixture(tmp_root)

            cur_fields = checker.fields(tmp_root / 'skills/halo-plugin-moments/SOURCE.md', [])
            cur_ver = cur_fields['version']
            old_ref = cur_fields['sourceRef']
            cur_halo_req = cur_fields['requiresHalo']
            old_commit = cur_fields['sourceCommit']
            major, minor, _ = updater._parse_semver(cur_ver)
            next_ver = f'{major}.{minor + 1}.0'
            h_major, h_minor, _ = updater._parse_semver(cur_halo_req.lstrip('>='))
            next_halo_req = f'>={h_major}.{h_minor + 1}.0'
            self.assertNotEqual(cur_halo_req, next_halo_req)
            new_commit = 'a' * 40
            probe = {
                'sourceKind': 'github',
                'haloPluginId': 'PluginMoments',
                'version': next_ver,
                'sourceRef': f'v{next_ver}',
                'sourceCommit': new_commit,
                'requiresHalo': next_halo_req,
                'manifestUrl': f'https://github.com/halo-sigs/plugin-moments/blob/{new_commit}/src/main/resources/plugin.yaml',
                'documentationUrl': f'https://github.com/halo-sigs/plugin-moments/blob/{new_commit}/dev/theme-api.md',
                'releaseNotesUrl': f'https://github.com/halo-sigs/plugin-moments/releases/tag/v{next_ver}',
                'keyFilesToReview': {'docs': ['dev/theme-api.md']},
            }
            cmp_info = {
                'compareUrl': f'https://github.com/halo-sigs/plugin-moments/compare/{old_ref}...v{next_ver}',
                'highSignalFiles': [{'status': 'modified', 'filename': 'dev/theme-api.md', 'previousFilename': ''}],
            }
            res = updater.prepare_contract_update(
                tmp_root / 'skills',
                'halo-plugin-moments',
                probe,
                date_str='2026-12-10',
                compare_info=cmp_info,
            )
            self.assertEqual('updated_draft', res['status'])
            self.assertEqual(cur_ver, res['oldVersion'])
            self.assertEqual(next_ver, res['version'])

            hist_src = tmp_root / f'skills/halo-plugin-moments/references/history/{cur_ver}/SOURCE.md'
            hist_cnt = tmp_root / f'skills/halo-plugin-moments/references/history/{cur_ver}/contract.md'
            self.assertTrue(hist_src.is_file())
            self.assertTrue(hist_cnt.is_file())
            hist_src_text = hist_src.read_text(encoding='utf-8')
            self.assertIn('contractReference: contract.md', hist_src_text)
            self.assertIn(f'sourceCommit: {old_commit}', hist_src_text)
            self.assertIn(f'requiresHalo: {cur_halo_req}', hist_src_text)
            self.assertIn('[SOURCE.md](SOURCE.md)', hist_cnt.read_text(encoding='utf-8'))

            new_src_text = (tmp_root / 'skills/halo-plugin-moments/SOURCE.md').read_text(encoding='utf-8')
            self.assertIn(f'requiresHalo: {next_halo_req}', new_src_text)
            self.assertIn(f'latestRequiresHalo: {next_halo_req}', new_src_text)
            new_cnt_text = (tmp_root / 'skills/halo-plugin-moments/references/contract.md').read_text(encoding='utf-8')
            self.assertIn(next_halo_req, new_cnt_text)
            readme_lines = (tmp_root / 'README.md').read_text(encoding='utf-8').splitlines()
            moments_rows = [line for line in readme_lines if line.startswith('| `PluginMoments` |')]
            self.assertEqual(1, len(moments_rows))
            self.assertIn(f'`{next_halo_req}`', moments_rows[0])

            chk = checker.inspect(tmp_root / 'skills')
            self.assertEqual(['halo-plugin-moments: contract contains unfinished TODO placeholder'], chk['errors'])
            self.assertEqual([], chk['warnings'])

    def test_prepare_contract_update_supports_official_distribution(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            _copy_skills_fixture(tmp_root)

            cur_ver = checker.fields(tmp_root / 'skills/halo-plugin-docsme/SOURCE.md', [])['version']
            major, minor, _ = updater._parse_semver(cur_ver)
            next_ver = f'{major}.{minor + 1}.0'

            probe = {
                'sourceKind': 'official-distribution',
                'haloPluginId': 'plugin-docsme',
                'version': next_ver,
                'requiresHalo': '>=2.28.0',
                'requirementsEvidenceUrl': 'https://www.halo.run/store/apps/app-yffxw/releases/app-release-new123',
                'releaseNotesUrl': 'https://www.halo.run/store/apps/app-yffxw/releases/app-release-new123',
                'documentationUrl': 'https://www.halo.run/docs/docsme/develop/theme',
            }
            res = updater.prepare_contract_update(tmp_root / 'skills', 'halo-plugin-docsme', probe, date_str='2026-12-10')
            self.assertEqual(next_ver, res['version'])
            # Official-distribution index row must retain updated release notes link (F028)
            idx_text = (tmp_root / 'skills/halo-plugin-adaptation-contract/references/plugin-skill-index.md').read_text(encoding='utf-8')
            self.assertIn(f'[{next_ver} 发行说明](https://www.halo.run/store/apps/app-yffxw/releases/app-release-new123)', idx_text)
            chk = checker.inspect(tmp_root / 'skills')
            self.assertEqual(['halo-plugin-docsme: contract contains unfinished TODO placeholder'], chk['errors'])

    def test_replace_version_tokens_does_not_double_replace_prefix_versions(self):
        # F026: 1.2.3 -> 1.2.30 must not corrupt v1.2.3 into v1.2.300
        self.assertEqual(
            'upstream stable tag v1.2.30 (1.2.30)',
            updater._replace_version_tokens('upstream stable tag v1.2.3 (1.2.3)', 'v1.2.3', 'v1.2.30', '1.2.3', '1.2.30'),
        )


class IssueBotUpgradeTests(unittest.TestCase):
    def test_triage_markdown_renders_compare_diff_and_guidance(self):
        probe = {
            'haloPluginId': 'plugin-demo',
            'sourceKind': 'github',
            'version': '1.2.0',
            'requiresHalo': '>=2.27.0',
            'suggestedSlug': 'demo',
            'upstream': 'https://github.com/example/plugin-demo',
            'sourceRef': 'v1.2.0',
            'sourceCommit': 'c' * 40,
            'candidateSurfaces': ['route', 'finder'],
        }
        cmp_info = {
            'compareUrl': 'https://github.com/example/plugin-demo/compare/v1.0.0...v1.2.0',
            'totalCommits': 8,
            'totalChangedFiles': 15,
            'highSignalFiles': [
                {'status': 'modified', 'filename': 'src/main/resources/plugin.yaml', 'previousFilename': ''},
                {'status': 'renamed', 'filename': 'src/main/java/DemoFinder.java', 'previousFilename': 'src/main/java/OldFinder.java'},
            ],
            'truncated': False,
            'compareError': None,
        }
        md = bot.build_triage_markdown(
            probe['upstream'],
            probe,
            [{'pluginId': 'plugin-demo', 'skill': 'halo-plugin-demo', 'documentationBaseline': '1.0.0'}],
            compare_info=cmp_info,
        )
        self.assertIn('上游变更对比', md)
        self.assertIn('8 commits / 15 files', md)
        self.assertIn('上游主题切面变更 Diff', md)
        self.assertIn('`[R]` `src/main/java/OldFinder.java` → `src/main/java/DemoFinder.java`', md)
        self.assertIn('追更 Draft PR', md)

    def test_run_approved_branch_routes_noop_update_and_scaffold(self):
        fake_chk = mock.Mock()
        fake_chk.inspect.return_value = {
            'records': [{'pluginId': 'plugin-demo', 'skill': 'halo-plugin-demo', 'documentationBaseline': '1.0.0'}]
        }
        fake_scf = mock.Mock()
        fake_scf.load_existing_aliases.return_value = {'plugin-demo': 'halo-plugin-demo'}

        with tempfile.TemporaryDirectory() as tmp:
            tmp_skills = Path(tmp) / 'skills'
            (tmp_skills / 'halo-plugin-demo').mkdir(parents=True)
            (tmp_skills / 'halo-plugin-demo/SOURCE.md').write_text(
                'upstream: https://github.com/o/demo\nsourceRef: v1.0.0\nsourceCommit: ' + ('a' * 40) + '\nversion: 1.0.0\n',
                encoding='utf-8',
            )

            fake_insp = mock.Mock()
            fake_insp.get_github_token.return_value = None
            fake_insp.inspect_url.return_value = {
                'sourceKind': 'github',
                'haloPluginId': 'plugin-demo',
                'suggestedSlug': 'demo',
                'version': '1.0.0',
                'upstream': 'https://github.com/o/demo',
            }
            fake_upd = mock.Mock()

            def _load(name, _path):
                return {
                    'inspect_url': fake_insp,
                    'check_contracts': fake_chk,
                    'scaffold_skill': fake_scf,
                    'contract_updater': fake_upd,
                }[name]

            with mock.patch.object(bot, 'SKILLS_ROOT', tmp_skills), \
                 mock.patch.object(bot, 'load_module', side_effect=_load), \
                 mock.patch.object(bot.subprocess, 'check_call') as git_mock:
                res_noop = bot.run_approved_branch(10, 'https://github.com/o/demo')
                self.assertEqual('noop', res_noop['action'])
                self.assertEqual('up_to_date', res_noop['reason'])
                git_mock.assert_not_called()

            fake_insp.inspect_url.return_value = {
                'sourceKind': 'github',
                'haloPluginId': 'plugin-demo',
                'suggestedSlug': 'demo',
                'version': '1.1.0',
                'sourceRef': 'v1.1.0',
                'sourceCommit': 'b' * 40,
                'requiresHalo': '>=2.27.0',
                'upstream': 'https://github.com/o/demo',
            }
            fake_upd.fetch_github_compare.return_value = {'compareUrl': 'https://github.com/o/demo/compare/v1.0.0...v1.1.0'}
            fake_upd.prepare_contract_update.return_value = {'status': 'updated_draft', 'version': '1.1.0', 'oldVersion': '1.0.0'}

            with mock.patch.object(bot, 'SKILLS_ROOT', tmp_skills), \
                 mock.patch.object(bot, 'load_module', side_effect=_load), \
                 mock.patch.object(bot.subprocess, 'check_call') as git_mock:
                res_upd = bot.run_approved_branch(11, 'https://github.com/o/demo')
                self.assertEqual('update', res_upd['action'])
                self.assertEqual('bot/update-demo-issue-11', res_upd['branch'])
                git_mock.assert_called_once_with(['git', 'checkout', '-B', 'bot/update-demo-issue-11'], cwd=bot.REPO_ROOT)

            # F030: validation failure during dry_run must abort BEFORE git checkout -B
            fake_upd.prepare_contract_update.side_effect = ValueError('Missing HTTPS releaseNotesUrl')
            with mock.patch.object(bot, 'SKILLS_ROOT', tmp_skills), \
                 mock.patch.object(bot, 'load_module', side_effect=_load), \
                 mock.patch.object(bot.subprocess, 'check_call') as git_mock:
                with self.assertRaises(ValueError):
                    bot.run_approved_branch(13, 'https://github.com/o/demo')
                git_mock.assert_not_called()
            fake_upd.prepare_contract_update.side_effect = None

            fake_insp.inspect_url.return_value = {
                'sourceKind': 'github',
                'haloPluginId': 'plugin-new',
                'suggestedSlug': 'new',
                'version': '0.1.0',
                'upstream': 'https://github.com/o/new-plugin',
            }
            with mock.patch.object(bot, 'SKILLS_ROOT', tmp_skills), \
                 mock.patch.object(bot, 'load_module', side_effect=_load), \
                 mock.patch.object(bot, 'run_scaffold_branch', return_value={'action': 'scaffold', 'branch': 'bot/plugin-new-issue-12'}) as scf_mock:
                res_scf = bot.run_approved_branch(12, 'https://github.com/o/new-plugin')
                self.assertEqual('scaffold', res_scf['action'])
                self.assertEqual('bot/plugin-new-issue-12', res_scf['branch'])
                scf_mock.assert_called_once_with(12, 'https://github.com/o/new-plugin')


class DetectReleaseTagsTests(unittest.TestCase):
    def test_detects_halo_core_version_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_git_repo(repo)
            source = repo / 'skills/halo-core-adaptation-contract/SOURCE.md'
            source.parent.mkdir(parents=True)
            source.write_text('product: Halo\nversion: 2.28.0\nlifecycle: active\nauditScope: halo-core\n', encoding='utf-8')
            sha = _git_commit_all(repo, 'core baseline')
            report = tagger.detect_release_tags(repo, before='0' * 40, after=sha)
            self.assertEqual(['Halo@2.28.0'], [item['tag'] for item in report['candidates']])

    def test_detects_only_version_bumps_and_new_skills_and_creates_annotated_tags(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_git_repo(repo)

            for s, pid, ver in (('halo-plugin-alpha', 'PluginAlpha', '1.0.0'), ('halo-plugin-gamma', 'gamma', '3.0.0')):
                (repo / 'skills' / s).mkdir(parents=True)
                (repo / 'skills' / s / 'SOURCE.md').write_text(
                    f'haloPluginId: {pid}\nversion: {ver}\nlifecycle: active\nlastChecked: 2026-12-08\n',
                    encoding='utf-8',
                )
            c1 = _git_commit_all(repo, 'init')

            (repo / 'skills/halo-plugin-alpha/SOURCE.md').write_text(
                'haloPluginId: PluginAlpha\nversion: 1.1.0\nlifecycle: active\nlastChecked: 2026-12-10\n',
                encoding='utf-8',
            )
            (repo / 'skills/halo-plugin-alpha/references/history/1.0.0').mkdir(parents=True)
            (repo / 'skills/halo-plugin-alpha/references/history/1.0.0/SOURCE.md').write_text(
                'haloPluginId: PluginAlpha\nversion: 1.0.0\nlifecycle: active\n',
                encoding='utf-8',
            )
            (repo / 'skills/halo-plugin-gamma/SOURCE.md').write_text(
                'haloPluginId: gamma\nversion: 3.0.0\nlifecycle: active\nlastChecked: 2026-12-10\n',
                encoding='utf-8',
            )
            (repo / 'skills/halo-plugin-beta').mkdir(parents=True)
            (repo / 'skills/halo-plugin-beta/SOURCE.md').write_text(
                'haloPluginId: plugin-beta\nversion: 2.0.0\nlifecycle: active\n',
                encoding='utf-8',
            )
            c2 = _git_commit_all(repo, 'update alpha and add beta')

            report = tagger.detect_release_tags(repo, before=c1, after=c2, apply=True)
            self.assertEqual(['PluginAlpha@1.1.0', 'plugin-beta@2.0.0'], report['created'])
            self.assertEqual(['PluginAlpha@1.1.0', 'plugin-beta@2.0.0'], report['toCreate'])

            again = tagger.detect_release_tags(repo, before=c1, after=c2, apply=True)
            self.assertEqual([], again['toCreate'])
            self.assertEqual([], again['created'])
            self.assertTrue(all(c['alreadyExists'] for c in again['candidates']))

    def test_include_package_tag_creates_once_skips_existing_and_blocks_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_git_repo(repo)
            (repo / '.claude-plugin').mkdir()
            (repo / '.codex-plugin').mkdir()
            (repo / 'README.md').write_text('# demo\n', encoding='utf-8')
            for rel, ver in (
                ('.claude-plugin/plugin.json', '1.0.0'),
                ('.codex-plugin/plugin.json', '1.0.0'),
            ):
                (repo / rel).write_text(json.dumps({'name': 'halo-plugin-skills', 'version': ver}) + '\n', encoding='utf-8')
            c1 = _git_commit_all(repo, 'v1.0.0')

            # 1. Initial release creates v1.0.0
            first = tagger.detect_release_tags(repo, before='0' * 40, after=c1, apply=True, include_package_tag=True)
            self.assertEqual(['v1.0.0'], first['created'])
            self.assertEqual('package', first['candidates'][0]['kind'])

            # 2. Doc-only commit with existing v1.0.0 silently skips
            (repo / 'README.md').write_text('# demo updated\n', encoding='utf-8')
            c2 = _git_commit_all(repo, 'docs only')
            noop = tagger.detect_release_tags(repo, before=c1, after=c2, apply=True, include_package_tag=True)
            self.assertEqual([], noop['candidates'])
            self.assertEqual([], noop['created'])

            # 3. Version bump to 1.1.0 creates v1.1.0 once, second run skips existing
            for rel in ('.claude-plugin/plugin.json', '.codex-plugin/plugin.json'):
                (repo / rel).write_text(json.dumps({'name': 'halo-plugin-skills', 'version': '1.1.0'}) + '\n', encoding='utf-8')
            c3 = _git_commit_all(repo, 'bump 1.1.0')
            bumped = tagger.detect_release_tags(repo, before=c2, after=c3, apply=True, include_package_tag=True)
            self.assertEqual(['v1.1.0'], bumped['created'])
            again = tagger.detect_release_tags(repo, before=c2, after=c3, apply=True, include_package_tag=True)
            self.assertEqual([], again['created'])
            self.assertTrue(again['candidates'][0]['alreadyExists'])

            # 4. Manifest version drift blocks with ValueError
            (repo / '.codex-plugin/plugin.json').write_text(json.dumps({'name': 'halo-plugin-skills', 'version': '1.2.0'}) + '\n', encoding='utf-8')
            c4 = _git_commit_all(repo, 'drifted manifests')
            with self.assertRaises(ValueError):
                tagger.detect_release_tags(repo, before=c3, after=c4, apply=False, include_package_tag=True)

            # 5. Unhashable non-string version values (dict/list) block cleanly without TypeError (F008/F009)
            (repo / '.codex-plugin/plugin.json').write_text(json.dumps({'name': 'halo-plugin-skills', 'version': {'bad': 1}}) + '\n', encoding='utf-8')
            (repo / '.claude-plugin/plugin.json').write_text(json.dumps({'name': 'halo-plugin-skills', 'version': ['1.2.0']}) + '\n', encoding='utf-8')
            bad_report = bumper.inspect_package_versions(repo)
            self.assertEqual('blocked', bad_report['status'])
            self.assertFalse(bad_report['consistent'])
            self.assertTrue(any('invalid version' in e for e in bad_report['errors']))
            c5 = _git_commit_all(repo, 'unhashable version')
            with self.assertRaises(ValueError):
                tagger.detect_release_tags(repo, before=c4, after=c5, apply=False, include_package_tag=True)


class CommunityQueueAndPackageVersionTests(unittest.TestCase):
    def test_infer_repo_and_classify_community_queue(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.check_call(['git', 'init'], cwd=repo, stdout=subprocess.DEVNULL)
            subprocess.check_call(['git', 'remote', 'add', 'origin', 'git@github.com:sky121666/halo-plugin-skills.git'], cwd=repo)
            self.assertEqual('sky121666/halo-plugin-skills', queue_mod.infer_github_repo(repo))

        fake_http = mock.Mock()
        fake_http.http_get.side_effect = [
            (200, json.dumps([
                {'number': 1, 'title': '[Plugin]: demo', 'labels': [{'name': 'plugin-request'}], 'html_url': 'https://github.com/o/r/issues/1', 'updated_at': '2026-12-10T00:00:00Z'},
                {'number': 2, 'title': '[Update]: foo', 'labels': [{'name': 'contract-update'}], 'html_url': 'https://github.com/o/r/issues/2', 'updated_at': '2026-12-10T00:00:00Z'},
                {'number': 3, 'title': '[Plugin]: approved item', 'labels': [{'name': 'plugin-request'}, {'name': 'approved'}], 'html_url': 'https://github.com/o/r/issues/3', 'updated_at': '2026-12-10T00:00:00Z'},
                {'number': 4, 'title': 'PR mirror in issues endpoint', 'pull_request': {}, 'labels': []},
            ])),
            (200, json.dumps([
                {'number': 4, 'title': 'chore(plugin): bot draft', 'draft': True, 'head': {'ref': 'bot/plugin-demo-issue-3'}, 'user': {'login': 'github-actions[bot]'}, 'html_url': 'https://github.com/o/r/pull/4', 'updated_at': '2026-12-10T00:00:00Z'},
                {'number': 5, 'title': 'feat: manual pr', 'draft': False, 'head': {'ref': 'feat/x'}, 'user': {'login': 'alice'}, 'html_url': 'https://github.com/o/r/pull/5', 'updated_at': '2026-12-10T00:00:00Z'},
            ])),
        ]
        q = queue_mod.fetch_community_queue('sky121666/halo-plugin-skills', http_safe=fake_http, gh_token='tok')
        self.assertEqual(5, q['actionableCount'])
        self.assertEqual(1, len(q['contractUpdates']))
        self.assertEqual(1, len(q['approvedIssues']))
        self.assertEqual(1, len(q['pendingPluginRequests']))
        self.assertEqual(1, len(q['botDraftPrs']))
        self.assertEqual(1, len(q['otherOpenPrs']))
        md = queue_mod.format_markdown(q)
        self.assertIn('待关注项：**5**', md)
        self.assertIn('bot/plugin-demo-issue-3', md)

    def test_package_version_check_and_bump_pass_manifest_audit(self):
        check_now = bumper.inspect_package_versions(REPO_ROOT)
        self.assertTrue(check_now['consistent'])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(REPO_ROOT / '.claude-plugin', root / '.claude-plugin')
            shutil.copytree(REPO_ROOT / '.codex-plugin', root / '.codex-plugin')

            next_patch = bumper.compute_next_version(check_now['currentVersion'], 'patch')
            dry = bumper.update_package_versions(root, next_patch, dry_run=True)
            self.assertEqual('dry-run', dry['status'])
            self.assertEqual(check_now['currentVersion'], bumper.inspect_package_versions(root)['currentVersion'])

            next_minor = bumper.compute_next_version(check_now['currentVersion'], 'minor')
            res = bumper.update_package_versions(root, next_minor)
            self.assertEqual('updated', res['status'])
            self.assertEqual(next_minor, bumper.inspect_package_versions(root)['currentVersion'])

            # Ensure updated manifests satisfy security-and-quality-audit manifest checks
            report = audit.audit_repo(root)
            self.assertEqual([], report['errors'])

    def test_package_version_syncs_root_plugin_json_when_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(REPO_ROOT / '.claude-plugin', root / '.claude-plugin')
            shutil.copytree(REPO_ROOT / '.codex-plugin', root / '.codex-plugin')
            cur = bumper.inspect_package_versions(root)['currentVersion']
            (root / 'plugin.json').write_text(
                json.dumps({'name': 'halo-plugin-skills', 'version': '0.9.0'}, indent=2) + '\n',
                encoding='utf-8',
            )
            drifted = bumper.inspect_package_versions(root)
            self.assertFalse(drifted['consistent'])
            self.assertIn('plugin.json#version', drifted['slots'])

            (root / 'plugin.json').write_text(
                json.dumps({'name': 'halo-plugin-skills', 'version': cur}, indent=2) + '\n',
                encoding='utf-8',
            )
            self.assertTrue(bumper.inspect_package_versions(root)['consistent'])

            next_patch = bumper.compute_next_version(cur, 'patch')
            res = bumper.update_package_versions(root, next_patch)
            self.assertIn('plugin.json', res['updatedFiles'])
            self.assertIn('plugin.json', res['suggestedCommands'][0])
            self.assertEqual(next_patch, json.loads((root / 'plugin.json').read_text(encoding='utf-8'))['version'])
            self.assertTrue(bumper.inspect_package_versions(root)['consistent'])

    def test_check_bump_against_base_enforces_mandatory_skill_bump(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _init_git_repo(repo)
            shutil.copytree(REPO_ROOT / '.claude-plugin', repo / '.claude-plugin')
            shutil.copytree(REPO_ROOT / '.codex-plugin', repo / '.codex-plugin')
            (repo / 'README.md').write_text('# demo\n', encoding='utf-8')
            (repo / 'skills/demo').mkdir(parents=True)
            (repo / 'skills/demo/SKILL.md').write_text('# demo\n', encoding='utf-8')
            base_sha = _git_commit_all(repo, 'base')
            base_ver = bumper.inspect_package_versions(repo)['currentVersion']

            # 1. Non-skill change passes without version bump
            (repo / 'README.md').write_text('# demo updated\n', encoding='utf-8')
            ok_docs = bumper.check_bump_against_base(repo, base_sha, base_ver)
            self.assertEqual([], ok_docs['errors'])
            self.assertFalse(ok_docs['bumpRequired'])

            # 2. Tracked skill edit without bump is blocked
            (repo / 'skills/demo/SKILL.md').write_text('# demo edited\n', encoding='utf-8')
            blocked_edit = bumper.check_bump_against_base(repo, base_sha, base_ver)
            self.assertTrue(blocked_edit['bumpRequired'])
            self.assertIn('skills/demo/SKILL.md', blocked_edit['changedSkillFiles'])
            self.assertTrue(any('without bumping package version' in e for e in blocked_edit['errors']))

            # 3. Untracked new skill file without bump is blocked
            (repo / 'skills/demo/SKILL.md').write_text('# demo\n', encoding='utf-8')
            (repo / 'skills/demo/NEW.md').write_text('# new\n', encoding='utf-8')
            blocked_new = bumper.check_bump_against_base(repo, base_sha, base_ver)
            self.assertTrue(blocked_new['bumpRequired'])
            self.assertIn('skills/demo/NEW.md', blocked_new['changedSkillFiles'])
            self.assertTrue(any('without bumping package version' in e for e in blocked_new['errors']))

            # 4. Bumping patch allows skill change
            next_patch = bumper.compute_next_version(base_ver, 'patch')
            bumper.update_package_versions(repo, next_patch)
            ok_bumped = bumper.check_bump_against_base(repo, base_sha, next_patch)
            self.assertEqual([], ok_bumped['errors'])
            self.assertTrue(ok_bumped['bumpRequired'])
            self.assertEqual(0, bumper.main(['--repo-root', str(repo), '--check', '--diff-base', base_sha]))

            # 5. Version regression is blocked
            regressed = bumper.check_bump_against_base(repo, base_sha, '0.0.1')
            self.assertTrue(any('regressed' in e for e in regressed['errors']))

            # 6. Invalid diff-base ref is blocked
            invalid = bumper.check_bump_against_base(repo, '--bad', next_patch)
            self.assertTrue(any('Invalid git ref' in e for e in invalid['errors']))

    def test_contract_checker_validates_core_contract_and_surface_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            shutil.copytree(REPO_ROOT / 'skills/halo-plugin-adaptation-contract', tmp_root / 'skills/halo-plugin-adaptation-contract')
            shutil.copytree(REPO_ROOT / 'skills/halo-core-adaptation-contract', tmp_root / 'skills/halo-core-adaptation-contract')
            shutil.copytree(REPO_ROOT / 'skills/halo-plugin-photos', tmp_root / 'skills/halo-plugin-photos')
            # Minimal index pointing only to photos
            idx = tmp_root / 'skills/halo-plugin-adaptation-contract/references/plugin-skill-index.md'
            idx.write_text('| `PluginPhotos` | [halo-plugin-photos](../../halo-plugin-photos/SOURCE.md) |\n', encoding='utf-8')
            router_src = tmp_root / 'skills/halo-plugin-adaptation-contract/SOURCE.md'
            router_src.write_text(
                re.sub(r'^activeSkillCount:.*$', 'activeSkillCount: 1', router_src.read_text(encoding='utf-8'), flags=re.M),
                encoding='utf-8',
            )

            core_fields = checker.fields(tmp_root / 'skills/halo-core-adaptation-contract/SOURCE.md', [])
            core_ver = core_fields['version']
            delta_ref = core_fields['sourceDeltaReference']

            ok = checker.inspect(tmp_root / 'skills')
            self.assertEqual([], ok['errors'])
            self.assertEqual(core_ver, ok['coreRecord']['documentationBaseline'])

            # Missing core sourceDeltaReference is blocked
            delta_path = tmp_root / 'skills/halo-core-adaptation-contract' / delta_ref
            delta_path.unlink()
            bad_core = checker.inspect(tmp_root / 'skills')
            self.assertTrue(any(f'missing reference: {delta_ref}' in e for e in bad_core['errors']))
            shutil.copy2(
                REPO_ROOT / 'skills/halo-core-adaptation-contract' / delta_ref,
                delta_path,
            )

            # Declaring an undocumented surface in SOURCE.md is blocked
            photos_src = tmp_root / 'skills/halo-plugin-photos/SOURCE.md'
            photos_src.write_text(
                photos_src.read_text(encoding='utf-8').replace(
                    'surfaces: route, template, finder, rest-api',
                    'surfaces: route, template, finder, rest-api, websocket',
                ),
                encoding='utf-8',
            )
            bad_surf = checker.inspect(tmp_root / 'skills')
            self.assertTrue(any('contract does not cover declared surface(s): websocket' in e for e in bad_surf['errors']))


class SyncQueueTests(unittest.TestCase):
    def test_same_target_across_days_issues_and_batch_pr(self):
        def pull(number, title, body='', repo='owner/repo', base='main'):
            return dict(number=number, title=title, body=body, draft=number % 2 == 0,
                        html_url=f'https://github.com/owner/repo/pull/{number}',
                        head={'ref': f'chore/upstream-sync-2026-12-{number:02}', 'repo': {'full_name': repo}},
                        base={'ref': base})
        http = mock.Mock()
        pulls = [
            pull(1, 'docs(plugin): 同步 PluginFeed 1.5.0 适配契约'),
            pull(2, 'docs(plugin): 更新 plugin-ncm 1.0.1 -> 1.0.2 适配契约'),
            pull(3, 'multiple', '<!-- halo-contract-update: plugin-ncm@1.0.2 -->\n<!-- halo-contract-update: PluginPhotos@2.1.2 -->'),
            pull(4, 'docs(plugin): 同步 PluginFeed 1.5.1 适配契约', repo='fork/repo'),
            pull(5, 'docs(plugin): 同步 PluginFeed 1.5.1 适配契约', base='other'),
            pull(6, 'docs(plugin): 同步 PluginFeed 1.5.1-beta 适配契约'),
        ]
        http.http_get.side_effect = [(200, '[]'), (200, json.dumps([pull(7, 'unrelated')]*100)), (200, json.dumps(pulls))]
        report = queue_mod.fetch_community_queue('owner/repo', http_safe=http, gh_token='test')
        self.assertIn('page=2', http.http_get.call_args.args[0])
        self.assertEqual([1], [p['number'] for p in report['openSyncs']['PluginFeed@1.5.0']])
        self.assertEqual([2, 3], [p['number'] for p in report['openSyncs']['plugin-ncm@1.0.2']])
        plan = queue_mod.sync_plan(report, ['PluginFeed@1.5.1', 'PluginFeed@1.5.0', 'PluginPhotos@2.1.2', 'PluginFeed@1.5.1'])
        self.assertEqual(['PluginFeed@1.5.1'], plan['pending'])
        self.assertEqual({'PluginFeed@1.5.0', 'PluginPhotos@2.1.2'}, set(plan['alreadyOpen']))
        for bad in ('PluginFeed@1.5.1-beta', 'PluginFeed@1.5', 'x@1.0.0 extra'):
            with self.assertRaises(ValueError):
                queue_mod.sync_plan(report, [bad])

if __name__ == '__main__':
    unittest.main()
