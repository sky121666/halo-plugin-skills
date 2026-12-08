#!/usr/bin/env python3
"""GitHub Issue triage & maintainer-approved Draft PR scaffolder for halo-plugin-skills."""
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


def extract_target_url(issue_body: str):
    if not issue_body:
        return None
    for m in URL_EXTRACT_RE.finditer(issue_body):
        url = m.group(0).rstrip('.,;)`]')
        if not url.endswith('/halo-plugin-skills'):
            return url
    return None


def parse_semver(ver: str):
    m = re.fullmatch(r'(\d+)\.(\d+)\.(\d+)', (ver or '').strip())
    return tuple(int(x) for x in m.groups()) if m else None


def _clean_inline_md(value: str) -> str:
    return ' '.join(str(value or '').replace('`', "'").replace('|', '/').split())


def build_triage_markdown(url: str, probe: dict, existing_records: list):
    pid = probe.get('haloPluginId') or 'unknown'
    ver = probe.get('version') or 'unknown'
    req = probe.get('requiresHalo') or 'unknown'
    kind = probe.get('sourceKind') or 'unknown'
    slug = probe.get('suggestedSlug') or 'custom'
    upstream = probe.get('upstream') or url

    matched = next((r for r in existing_records if r['pluginId'] == pid or r['skill'] == f'halo-plugin-{slug}'), None)
    if matched:
        cur_ver = matched['documentationBaseline']
        cur_t, new_t = parse_semver(cur_ver), parse_semver(ver)
        if cur_t and new_t and new_t > cur_t:
            status_line = f'🔄 **已纳管插件发现上游新版**：`{cur_ver}` → **`{ver}`**（对应技能 `{matched["skill"]}`）'
        else:
            status_line = f'✅ **该插件已在活跃索引中且基线一致**：`{matched["skill"]}`（基线 `{cur_ver}`）'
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

    kf = probe.get('keyFilesToReview') or {}
    highlights = []
    for key, label in (('docs', '文档'), ('finders', 'Finder'), ('routers', 'Router/Endpoint'), ('templates', '模板')):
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
    return '\n'.join(lines)


def run_triage(issue_body: str):
    url = extract_target_url(issue_body)
    if not url:
        return {
            'foundUrl': False,
            'markdown': f'{BOT_MARKER}\n⚠️ 未在 Issue 内容中识别到有效的 `https://www.halo.run/store/apps/app-*` 或 `https://github.com/<owner>/<repo>` 链接，请补充插件链接后编辑 Issue 重新触发。',
        }
    inspector = load_module('inspect_url', SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/inspect-plugin-url.py')
    checker = load_module('check_contracts', SKILLS_ROOT / 'halo-plugin-adaptation-contract/scripts/check-halo-contracts.py')
    probe = inspector.inspect_url(url, allow_incomplete=True)
    records = checker.inspect(SKILLS_ROOT).get('records', [])
    return {
        'foundUrl': True,
        'url': url,
        'probe': probe,
        'markdown': build_triage_markdown(url, probe, records),
    }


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
    req = probe.get('requiresHalo') or '>=2.20.0'
    if not ver:
        raise RuntimeError(f'Could not resolve exact X.Y.Z version for {url}')

    existing_records = checker.inspect(SKILLS_ROOT).get('records', [])
    matched = next((r for r in existing_records if r['pluginId'] == pid or r['skill'] == f'halo-plugin-{slug}'), None)
    if matched:
        raise RuntimeError(
            f'Plugin {pid} is already managed by {matched["skill"]} (baseline {matched["documentationBaseline"]}); '
            'auto-scaffold only supports onboarding new plugins.'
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=['triage', 'scaffold'], required=True)
    parser.add_argument('--output-file', type=Path, help='Optional path to write JSON result')
    args = parser.parse_args()

    issue_body = os.environ.get('ISSUE_BODY', '')
    if args.mode == 'triage':
        result = run_triage(issue_body)
    else:
        issue_num = int(os.environ['ISSUE_NUMBER'])
        result = run_scaffold_branch(issue_num, issue_body)

    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output_file:
        args.output_file.write_text(payload, encoding='utf-8')
    print(payload)


if __name__ == '__main__':
    main()
