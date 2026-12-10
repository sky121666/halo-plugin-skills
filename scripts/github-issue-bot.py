#!/usr/bin/env python3
"""GitHub Issue triage & maintainer-approved Draft PR preparer for halo-plugin-skills."""
import argparse
import importlib.util
import json
import os
import re
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = REPO_ROOT / 'skills'

URL_EXTRACT_RE = re.compile(
    r'https://(?:github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+|www\.halo\.run/(?:store/apps/app-[A-Za-z0-9]+|docs/[A-Za-z0-9/_-]+))'
)
BOT_MARKER = '<!-- halo-plugin-skills-bot -->'


def load_module(name, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


IGNORED_GH_OWNERS = frozenset({
    'user-attachments', 'orgs', 'topics', 'sponsors', 'apps', 'marketplace',
    'settings', 'features', 'security', 'collections', 'events', 'explore',
    'about', 'pricing', 'login', 'signup', 'issues', 'pulls', 'notifications', 'search',
})
IGNORED_GH_REPOS = frozenset({
    ('halo-dev', 'halo'),
    ('halo-dev', 'docs'),
    ('halo-dev', 'console'),
    ('halo-dev', 'cli'),
    ('halo-dev', 'dev-skills'),
})
GH_OWNER_REPO_RE = re.compile(r'^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)$')
STATUS_BADGE_MAP = {
    'added': '[A]',
    'modified': '[M]',
    'renamed': '[R]',
    'removed': '[D]',
}


def extract_target_url(issue_body: str):
    if not issue_body:
        return None
    for m in URL_EXTRACT_RE.finditer(issue_body):
        url = m.group(0).rstrip('.,;)`]')
        m_gh = GH_OWNER_REPO_RE.match(url)
        if m_gh:
            owner_low = m_gh.group(1).lower()
            repo_low = m_gh.group(2).removesuffix('.git').lower()
            if owner_low in IGNORED_GH_OWNERS or (owner_low, repo_low) in IGNORED_GH_REPOS or repo_low == 'halo-plugin-skills':
                continue
            return url
        return url
    return None


def parse_semver(ver: str):
    m = re.fullmatch(r'(\d+)\.(\d+)\.(\d+)', (ver or '').strip())
    return tuple(int(x) for x in m.groups()) if m else None


def _clean_inline_md(value: str) -> str:
    return ' '.join(str(value or '').replace('`', "'").replace('|', '/').split())


def _norm_url(u: str) -> str:
    return str(u or '').strip().rstrip('/').removesuffix('.git').lower()


def find_existing_record(probe: dict, existing_records: list, alias_map=None, upstream_map=None):
    """Match a probed plugin against managed skills by canonical ID, alias, skill name, or upstream URL."""
    pid = (probe.get('haloPluginId') or '').strip()
    slug = (probe.get('suggestedSlug') or '').strip()
    candidate_ids = [pid] + [str(a).strip() for a in (probe.get('haloPluginAliases') or []) if str(a).strip()]
    candidate_ids_low = {c.lower() for c in candidate_ids if c}
    rec_by_skill = {r['skill']: r for r in existing_records}

    if alias_map:
        alias_low = {k.lower(): v for k, v in alias_map.items()}
        for cid in candidate_ids:
            owner = alias_low.get(cid.lower())
            if owner and owner in rec_by_skill:
                return rec_by_skill[owner]

    if upstream_map:
        for key in ('upstream', 'linkedGithubRepo', 'discoveredViaHaloStore'):
            norm = _norm_url(probe.get(key))
            if norm and norm in upstream_map and upstream_map[norm] in rec_by_skill:
                return rec_by_skill[upstream_map[norm]]

    for r in existing_records:
        if r['pluginId'].lower() in candidate_ids_low or (slug and r['skill'] == f'halo-plugin-{slug}'):
            return r
    return None


def _load_baseline_meta(skills_root: Path):
    meta = {}
    for src in sorted(skills_root.glob('halo-plugin-*/SOURCE.md')):
        sname = src.parent.name
        if sname in {'halo-plugin-adaptation-contract', 'halo-plugin-dev', 'halo-plugin-skill-creator'}:
            continue
        try:
            txt = src.read_text(encoding='utf-8')
        except (OSError, UnicodeError):
            continue
        fields = dict(re.findall(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', txt, re.M))
        meta[sname] = {
            'upstream': fields.get('upstream', '').strip(),
            'sourceRef': fields.get('sourceRef', '').strip(),
            'sourceCommit': fields.get('sourceCommit', '').strip(),
            'version': fields.get('version', '').strip(),
            'requiresHalo': fields.get('requiresHalo', '').strip(),
        }
    return meta


def _load_upstream_map(skills_root: Path):
    return {
        _norm_url(info['upstream']): sname
        for sname, info in _load_baseline_meta(skills_root).items()
        if info.get('upstream')
    }


def build_triage_markdown(
    url: str,
    probe: dict,
    existing_records: list,
    alias_map=None,
    upstream_map=None,
    compare_info=None,
):
    pid = probe.get('haloPluginId') or 'unknown'
    ver = probe.get('version') or 'unknown'
    req = probe.get('requiresHalo') or 'unknown'
    kind = probe.get('sourceKind') or 'unknown'
    slug = probe.get('suggestedSlug') or 'custom'
    upstream = probe.get('upstream') or url

    matched = find_existing_record(probe, existing_records, alias_map=alias_map, upstream_map=upstream_map)
    is_newer = False
    is_same = False
    if matched:
        cur_ver = matched['documentationBaseline']
        cur_t, new_t = parse_semver(cur_ver), parse_semver(ver)
        if cur_t and new_t and new_t > cur_t:
            is_newer = True
            status_line = f'🔄 **已纳管插件发现上游新版**：`{cur_ver}` → **`{ver}`**（对应技能 `{matched["skill"]}`）'
        elif cur_t and new_t and new_t == cur_t:
            is_same = True
            status_line = f'✅ **该插件已在活跃索引中且基线一致**：`{matched["skill"]}`（基线 `{cur_ver}`）'
        elif cur_t and new_t and new_t < cur_t:
            status_line = f'⚠️ **探测版本低于当前基线（疑似撤回发版）**：探测 `{ver}` < 基线 `{cur_ver}`（对应技能 `{matched["skill"]}`）'
        else:
            status_line = f'⚠️ **该插件已在活跃索引中，但上游版本暂未核实**：`{matched["skill"]}`（基线 `{cur_ver}`，探测 `{ver}`）'
    else:
        status_line = f'🆕 **待纳管新插件**：建议技能目录 `skills/halo-plugin-{slug}`'

    pid_cell = f'`{pid}`'
    if probe.get('pluginIdNeedsVerification'):
        id_src = _clean_inline_md(probe.get('pluginIdSource') or 'inferred')
        pid_cell += f' *（由 `{id_src}` 推断，须核实 `plugin.yaml` 中真实 `metadata.name`）*'

    lines = [
        BOT_MARKER,
        '### 🤖 Halo 插件契约自动探测报告',
        '',
        status_line,
        '',
        '| 字段 | 探测结果 |',
        '| --- | --- |',
        f'| Canonical Plugin ID | {pid_cell} |',
        f'| 来源类型 (`sourceKind`) | `{kind}` |',
        f'| 最新稳定版本 | `{ver}` |',
        f'| Halo 版本约束 | `{req}` |',
        f'| 上游地址 | {upstream} |',
    ]
    if probe.get('linkedGithubRepo'):
        lines.append(f'| 关联 GitHub 仓库 | {probe["linkedGithubRepo"]} *（已降级为商店发行探测）* |')
    if probe.get('sourceCommit'):
        lines.append(f'| 锁定 Ref / Commit | `{probe.get("sourceRef")}` (`{probe["sourceCommit"][:12]}`) |')
    if probe.get('releaseNotesUrl') and kind == 'official-distribution':
        lines.append(f'| 商店发版详情页 | {probe["releaseNotesUrl"]} |')
    if is_newer and compare_info and compare_info.get('compareUrl'):
        cmp_url = compare_info['compareUrl']
        commits = compare_info.get('totalCommits')
        total_files = compare_info.get('totalChangedFiles')
        stats = (
            f'（{commits} commits / {total_files} files）'
            if isinstance(commits, int) and isinstance(total_files, int)
            else ''
        )
        lines.append(f'| 上游变更对比 | [Compare]({cmp_url}){stats} |')
    if probe.get('candidateSurfaces'):
        lines.append(f'| 初步识别切面 | `{", ".join(probe["candidateSurfaces"])}` |')

    if probe.get('fallbackReason'):
        reason = _clean_inline_md(probe['fallbackReason'])
        lines += [
            '',
            f'> ⚠️ **降级提示**：关联 GitHub 仓库未能解析出固定 `X.Y.Z` 稳定 Tag（`{reason}`），已自动降级为 Halo 应用市场 `official-distribution` 探测。请勿直接将默认分支源码当作商店新版的固定证据，并在纳管前核实发行包 `plugin.yaml` 的真实 `metadata.name`。',
        ]
    if probe.get('releaseParseError'):
        perr = _clean_inline_md(probe['releaseParseError'])
        lines += [
            '',
            f'> ⚠️ **版本解析受阻**：`{perr}`',
        ]

    if is_newer and compare_info:
        diffs = compare_info.get('highSignalFiles') or []
        if diffs:
            lines += ['', '#### 上游主题切面变更 Diff']
            for d in diffs:
                badge = STATUS_BADGE_MAP.get(d.get('status', 'modified'), '[M]')
                fname = d.get('filename', '')
                prev = d.get('previousFilename') or ''
                if d.get('status') == 'renamed' and prev:
                    lines.append(f'- `{badge}` `{prev}` → `{fname}`')
                else:
                    lines.append(f'- `{badge}` `{fname}`')
            if compare_info.get('truncated'):
                lines.append('- *（更多变更文件请查看上方 Compare 链接）*')
        elif compare_info.get('compareError'):
            cerr = _clean_inline_md(compare_info['compareError'])
            lines += ['', f'> ℹ️ Compare API 暂不可用（`{cerr}`），请结合 Compare 链接与下方固定源码清单人工核查。']

    kf = probe.get('keyFilesToReview') or {}
    highlights = []
    for key, label in (
        ('docs', '文档'),
        ('finders', 'Finder'),
        ('routers', 'Router/Endpoint'),
        ('processors', 'Processor/Handler'),
        ('templates', '模板'),
    ):
        items = kf.get(key) or []
        if items:
            sample = ', '.join(f'`{x}`' for x in items[:4])
            more = f' 等 {len(items)} 个' if len(items) > 4 else ''
            highlights.append(f'- **{label}**：{sample}{more}')
    if highlights:
        lines += ['', '#### 待核查固定版本源码清单', *highlights]

    if not matched:
        lines += [
            '',
            '> **维护者操作**：确认该插件具备主题／前端适配价值后，为本 Issue 添加 `approved` 标签，机器人将自动创建脚手架分支与 Draft PR（CI 会拦截 `TODO:` 直至完成实质源码契约核查）。',
        ]
    elif is_newer:
        lines += [
            '',
            '> **维护者操作**：',
            '> 1. 添加 `approved` 标签可自动归档 `references/history/<oldVer>/`、更新基线元数据并生成含 `TODO:` 拦截的追更 Draft PR；',
            '> 2. 或直接交给本地 AI Agent 核查上述 Diff 后提交 PR。',
        ]
    elif is_same:
        lines += [
            '',
            '> **维护者提示**：若本 Issue 用于反馈既有文档／契约纠偏，无需添加 `approved` 标签；核实固定版本源码后直接通过 PR 修正即可。',
        ]
    return '\n'.join(lines)


def _fetch_compare_for_matched(probe: dict, matched: dict, baseline_meta: dict, gh_token: str | None):
    if probe.get('sourceKind') != 'github':
        return None
    bmeta = baseline_meta.get(matched['skill'], {})
    base_ref = bmeta.get('sourceRef') or bmeta.get('sourceCommit')
    head_ref = probe.get('sourceRef') or probe.get('sourceCommit')
    if not base_ref or not head_ref:
        return None
    updater = load_module('contract_updater', Path(__file__).resolve().with_name('_contract_updater.py'))
    return updater.fetch_github_compare(probe['upstream'], base_ref, head_ref, gh_token=gh_token)


def run_triage(issue_body: str):
    url = extract_target_url(issue_body)
    if not url:
        return {
            'foundUrl': False,
            'markdown': f'{BOT_MARKER}\n⚠️ 未在 Issue 内容中识别到有效的 `https://www.halo.run/store/apps/app-*` 或 `https://github.com/<owner>/<repo>` 链接，请补充插件链接后编辑 Issue 重新触发。',
        }
    inspector = load_module('inspect_url', SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/inspect-plugin-url.py')
    checker = load_module('check_contracts', SKILLS_ROOT / 'halo-plugin-adaptation-contract/scripts/check-halo-contracts.py')
    scaffolder = load_module('scaffold_skill', SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/scaffold-plugin-skill.py')
    probe = inspector.inspect_url(url, allow_incomplete=True)
    records = checker.inspect(SKILLS_ROOT).get('records', [])
    alias_map = scaffolder.load_existing_aliases(SKILLS_ROOT)
    baseline_meta = _load_baseline_meta(SKILLS_ROOT)
    upstream_map = {_norm_url(v['upstream']): k for k, v in baseline_meta.items() if v.get('upstream')}

    matched = find_existing_record(probe, records, alias_map=alias_map, upstream_map=upstream_map)
    compare_info = None
    if matched:
        cur_t = parse_semver(matched['documentationBaseline'])
        new_t = parse_semver(probe.get('version') or '')
        if cur_t and new_t and new_t > cur_t:
            gh_token = inspector.get_github_token() if hasattr(inspector, 'get_github_token') else None
            compare_info = _fetch_compare_for_matched(probe, matched, baseline_meta, gh_token)

    result = {
        'foundUrl': True,
        'url': url,
        'probe': probe,
        'markdown': build_triage_markdown(
            url,
            probe,
            records,
            alias_map=alias_map,
            upstream_map=upstream_map,
            compare_info=compare_info,
        ),
    }
    if compare_info is not None:
        result['compare'] = compare_info
    return result


def run_scaffold_branch(issue_number: int, issue_body: str):
    url = extract_target_url(issue_body)
    if not url:
        raise RuntimeError('No valid Halo Store or GitHub plugin URL found in approved issue.')
    inspector = load_module('inspect_url', SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/inspect-plugin-url.py')
    scaffolder = load_module('scaffold_skill', SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/scaffold-plugin-skill.py')
    checker = load_module('check_contracts', SKILLS_ROOT / 'halo-plugin-adaptation-contract/scripts/check-halo-contracts.py')

    probe = inspector.inspect_url(url)
    slug = probe['suggestedSlug']
    pid = probe['haloPluginId']
    ver = probe.get('version')
    req = (probe.get('requiresHalo') or '').strip()
    if not ver:
        raise RuntimeError(f'Could not resolve exact X.Y.Z version for {url}')

    existing_records = checker.inspect(SKILLS_ROOT).get('records', [])
    raw_aliases = scaffolder.load_existing_aliases(SKILLS_ROOT) if hasattr(scaffolder, 'load_existing_aliases') else {}
    alias_map = raw_aliases if isinstance(raw_aliases, dict) else {}
    upstream_map = _load_upstream_map(SKILLS_ROOT)
    matched = find_existing_record(probe, existing_records, alias_map=alias_map, upstream_map=upstream_map)
    if matched:
        raise RuntimeError(
            f'Plugin {pid} is already managed by {matched["skill"]} (canonical ID {matched["pluginId"]}, '
            f'baseline {matched["documentationBaseline"]}); auto-scaffold only supports onboarding new plugins.'
        )
    if probe.get('pluginIdNeedsVerification'):
        raise RuntimeError(
            f'Probed plugin ID {pid!r} is inferred from {probe.get("pluginIdSource")!r} and unverified; '
            'verify real metadata.name from plugin.yaml and run scaffold-plugin-skill.py manually.'
        )
    if probe.get('sourceKind') == 'github' and not probe.get('manifestUrl'):
        raise RuntimeError(
            f'Could not locate pinned plugin.yaml manifest for {url}; '
            'verify canonical metadata.name and spec.requires manually before scaffolding.'
        )
    if not req:
        raise RuntimeError(
            f'Could not resolve exact requiresHalo constraint from pinned manifest/evidence for {url}; '
            'verify spec.requires and run scaffold-plugin-skill.py manually.'
        )

    surfaces = probe.get('candidateSurfaces') or ['route']
    branch = f'bot/plugin-{slug}-issue-{issue_number}'
    subprocess.check_call(['git', 'checkout', '-B', branch], cwd=REPO_ROOT)

    ns = argparse.Namespace(
        skills_root=SKILLS_ROOT,
        slug=slug,
        plugin_id=pid,
        aliases=', '.join(probe.get('haloPluginAliases') or [pid]),
        version=ver,
        requires_halo=req,
        surfaces=', '.join(surfaces),
        source_kind=probe['sourceKind'],
        upstream=probe['upstream'],
        documentation=probe['documentationUrl'],
        requirements_evidence=probe.get('manifestUrl') or probe.get('requirementsEvidenceUrl'),
        plugin_id_evidence=probe.get('manifestUrl') or probe['documentationUrl'],
        release_notes=probe['releaseNotesUrl'],
        release_history=probe.get('releaseHistoryUrl') or '',
        source_ref=probe.get('sourceRef') or '',
        source_commit=probe.get('sourceCommit') or '',
        description=f'Halo {pid} 插件适配契约：版本匹配与主题集成切面说明。',
        display_name='',
        contract_summary='',
        validation_notes='',
        date='',
        overwrite=False,
    )
    res = scaffolder.scaffold(ns)
    return {'branch': branch, 'probe': probe, 'scaffold': res}


def _prepare_matched_update(issue_number: int, probe: dict, matched: dict, baseline_meta: dict, inspector):
    cur_ver = matched['documentationBaseline']
    new_ver = (probe.get('version') or '').strip()
    cur_t, new_t = parse_semver(cur_ver), parse_semver(new_ver)
    if not (cur_t and new_t and new_t > cur_t):
        if cur_t and new_t and new_t == cur_t:
            reason = 'up_to_date'
            msg = f'ℹ️ 已纳管技能 `{matched["skill"]}`（`{matched["pluginId"]}`）当前基线 `{cur_ver}` 已与上游一致，无需生成追更 Draft PR。'
        elif cur_t and new_t and new_t < cur_t:
            reason = 'downgrade_skipped'
            msg = f'⚠️ 上游探测版本 `{new_ver}` 低于当前基线 `{cur_ver}`（疑似撤回发版），已跳过自动生成追更 Draft PR。'
        else:
            reason = 'unverified_version'
            msg = f'⚠️ 未能解析出高于 `{cur_ver}` 的上游稳定版本号（探测结果：`{new_ver or "unknown"}`），已跳过自动生成追更 Draft PR。'
        return {
            'action': 'noop',
            'reason': reason,
            'skill': matched['skill'],
            'pluginId': matched['pluginId'],
            'baselineVersion': cur_ver,
            'upstreamVersion': new_ver or 'unknown',
            'comment': f'{BOT_MARKER}\n{msg}',
        }

    updater = load_module('contract_updater', Path(__file__).resolve().with_name('_contract_updater.py'))
    gh_token = inspector.get_github_token() if hasattr(inspector, 'get_github_token') else None
    compare_info = _fetch_compare_for_matched(probe, matched, baseline_meta, gh_token)
    if (SKILLS_ROOT / matched['skill'] / 'references/history' / cur_ver).exists():
        raise FileExistsError(f'Historical snapshot already exists for {matched["skill"]} {cur_ver}')

    slug = matched['skill'].removeprefix('halo-plugin-')
    branch = f'bot/update-{slug}-issue-{issue_number}'
    subprocess.check_call(['git', 'checkout', '-B', branch], cwd=REPO_ROOT)
    res = updater.prepare_contract_update(SKILLS_ROOT, matched['skill'], probe, compare_info=compare_info)
    return {
        'action': 'update',
        'branch': branch,
        'probe': probe,
        'update': res,
        'compare': compare_info,
    }


def run_approved_branch(issue_number: int, issue_body: str):
    url = extract_target_url(issue_body)
    if not url:
        raise RuntimeError('No valid Halo Store or GitHub plugin URL found in approved issue.')
    inspector = load_module('inspect_url', SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/inspect-plugin-url.py')
    scaffolder = load_module('scaffold_skill', SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/scaffold-plugin-skill.py')
    checker = load_module('check_contracts', SKILLS_ROOT / 'halo-plugin-adaptation-contract/scripts/check-halo-contracts.py')

    probe = inspector.inspect_url(url, allow_incomplete=True)
    records = checker.inspect(SKILLS_ROOT).get('records', [])
    alias_map = scaffolder.load_existing_aliases(SKILLS_ROOT) if hasattr(scaffolder, 'load_existing_aliases') else {}
    baseline_meta = _load_baseline_meta(SKILLS_ROOT)
    upstream_map = {_norm_url(v['upstream']): k for k, v in baseline_meta.items() if v.get('upstream')}
    matched = find_existing_record(probe, records, alias_map=alias_map, upstream_map=upstream_map)
    if not matched:
        res = run_scaffold_branch(issue_number, issue_body)
        return {'action': 'scaffold', **res}
    return _prepare_matched_update(issue_number, probe, matched, baseline_meta, inspector)


def run_update_prep_branch(issue_number: int, issue_body: str):
    url = extract_target_url(issue_body)
    if not url:
        raise RuntimeError('No valid Halo Store or GitHub plugin URL found in issue.')
    inspector = load_module('inspect_url', SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/inspect-plugin-url.py')
    scaffolder = load_module('scaffold_skill', SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/scaffold-plugin-skill.py')
    checker = load_module('check_contracts', SKILLS_ROOT / 'halo-plugin-adaptation-contract/scripts/check-halo-contracts.py')

    probe = inspector.inspect_url(url, allow_incomplete=True)
    records = checker.inspect(SKILLS_ROOT).get('records', [])
    alias_map = scaffolder.load_existing_aliases(SKILLS_ROOT) if hasattr(scaffolder, 'load_existing_aliases') else {}
    baseline_meta = _load_baseline_meta(SKILLS_ROOT)
    upstream_map = {_norm_url(v['upstream']): k for k, v in baseline_meta.items() if v.get('upstream')}
    matched = find_existing_record(probe, records, alias_map=alias_map, upstream_map=upstream_map)
    if not matched:
        raise RuntimeError(f'Plugin {probe.get("haloPluginId") or url} is not yet managed; use --mode scaffold.')
    return _prepare_matched_update(issue_number, probe, matched, baseline_meta, inspector)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['triage', 'scaffold', 'update-prep', 'approved'], required=True)
    parser.add_argument('--output-file', type=Path, help='Optional path to write JSON result')
    args = parser.parse_args()

    issue_body = os.environ.get('ISSUE_BODY', '')
    if args.mode == 'triage':
        result = run_triage(issue_body)
    elif args.mode == 'scaffold':
        issue_num = int(os.environ['ISSUE_NUMBER'])
        result = {'action': 'scaffold', **run_scaffold_branch(issue_num, issue_body)}
    elif args.mode == 'update-prep':
        issue_num = int(os.environ['ISSUE_NUMBER'])
        result = run_update_prep_branch(issue_num, issue_body)
    else:
        issue_num = int(os.environ['ISSUE_NUMBER'])
        result = run_approved_branch(issue_num, issue_body)

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output_file:
        args.output_file.write_text(payload, encoding='utf-8')
    print(payload)


if __name__ == '__main__':
    main()
