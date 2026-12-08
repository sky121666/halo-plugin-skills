#!/usr/bin/env python3
"""Deterministic scaffolder and index registrar for a new Halo plugin adaptation skill."""
import argparse
import datetime as dt
import json
import re
from pathlib import Path

RESERVED_SLUGS = {'adaptation-contract', 'dev', 'skill-creator'}
EXCLUDED_PLUGIN_IDS = {'plugin-forum'}
SURFACE_TOKEN_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
SEMVER_RE = re.compile(r'^\d+\.\d+\.\d+$')


def load_existing_aliases(skills_root):
    aliases = {}
    for src in sorted(skills_root.glob('halo-plugin-*/SOURCE.md')):
        sname = src.parent.name
        if sname in {'halo-plugin-adaptation-contract', 'halo-plugin-dev', 'halo-plugin-skill-creator'}:
            continue
        text = src.read_text(encoding='utf-8')
        d = dict(re.findall(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', text, re.M))
        pid = d.get('haloPluginId', '').strip()
        for item in [pid] + [x.strip() for x in d.get('haloPluginAliases', '').split(',') if x.strip()]:
            if item:
                aliases[item] = sname
    return aliases


def title_from_slug(slug):
    return ' '.join(part.capitalize() for part in slug.split('-'))


def scaffold(args):
    skills_root = args.skills_root.resolve()
    slug = args.slug.strip().removeprefix('halo-plugin-').strip('/')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or slug in RESERVED_SLUGS:
        raise ValueError(f'Invalid or reserved plugin skill slug: {slug}')
    skill_name = f'halo-plugin-{slug}'
    skill_dir = skills_root / skill_name
    if skill_dir.exists() and not args.overwrite:
        raise FileExistsError(f'Skill directory already exists: {skill_dir}')

    pid = args.plugin_id.strip()
    if not pid or pid in EXCLUDED_PLUGIN_IDS:
        raise ValueError(f'Excluded or invalid haloPluginId: {pid}')

    if not SEMVER_RE.fullmatch(args.version):
        raise ValueError(f'version must be exact X.Y.Z: {args.version}')

    surfaces = [s.strip() for s in args.surfaces.split(',') if s.strip()]
    if not surfaces or any(not SURFACE_TOKEN_RE.fullmatch(s) for s in surfaces) or len(set(surfaces)) != len(surfaces):
        raise ValueError(f'Invalid or duplicate surfaces list: {args.surfaces}')

    alias_list = [a.strip() for a in (args.aliases or pid).split(',') if a.strip()]
    if pid not in alias_list:
        alias_list.insert(0, pid)
    alias_list = list(dict.fromkeys(alias_list))

    existing_aliases = load_existing_aliases(skills_root)
    for a in alias_list:
        owner = existing_aliases.get(a)
        if owner and owner != skill_name:
            raise ValueError(f'Alias "{a}" conflicts with existing skill {owner}')

    for url_name, url_val in (
        ('upstream', args.upstream),
        ('documentation', args.documentation),
        ('requirementsEvidence', args.requirements_evidence),
        ('pluginIdEvidence', args.plugin_id_evidence),
        ('releaseNotes', args.release_notes),
    ):
        if not (url_val or '').startswith('https://'):
            raise ValueError(f'{url_name} must be an https:// URL: {url_val}')

    if args.source_kind == 'github':
        if not re.fullmatch(r'[0-9a-f]{40}', args.source_commit or ''):
            raise ValueError('sourceCommit must be a 40-char lowercase hex SHA for github sourceKind')
        if (args.source_ref or '').removeprefix('v') != args.version:
            raise ValueError(f'sourceRef ({args.source_ref}) must match version ({args.version})')
    elif args.source_kind != 'official-distribution':
        raise ValueError(f'Unsupported sourceKind: {args.source_kind}')

    today = args.date or dt.datetime.now(dt.timezone.utc).date().isoformat()
    display_name = args.display_name or f'Halo Plugin {title_from_slug(slug)}'
    surfaces_str = ', '.join(surfaces)
    aliases_str = ', '.join(alias_list)
    rel_history = args.release_history or (
        f'{args.upstream.rstrip("/")}/releases'
    )

    # 1. Write SKILL.md
    skill_md = f"""---
name: {skill_name}
description: "{args.description.strip()}"
---

# Halo {pid} Adaptation

Read [SOURCE.md](SOURCE.md) for identity, explanation baseline, observed upstream version and review dates, then [the contract](references/contract.md) for the relevant surface.

For an installed or target version, follow [version selection](../halo-plugin-adaptation-contract/references/version-model.md). Use exact-version evidence/history when it differs from the explanation baseline; never label a baseline as installed, latest forever, or runtime-tested.

For source maintenance, verify the relevant primary docs, manifest and release changes before updating SOURCE.md and the contract. Keep future unattended maintenance report-only; follow the current user's authorization for edits. For theme compatibility, use `halo-theme-plugin-contract` and keep its matrix and test evidence in the target repository. When writing or updating theme files for `{pid}`, stamp each adapted template (`<!--/* @halo-contract ... */-->`) or CSS/JS source (`/* @halo-contract ... */`) with `plugin={pid} surface=<used-surfaces> contract=<adopted-X.Y.Z>` per [source stamps](../halo-theme-plugin-contract/references/matrix-schema.md#source-file-contract-stamps-halo-contract).

Report source/document status separately from site and theme status. Read only evidence needed for the requested surface; the contract is a focused guide, not an exhaustive API manual.
"""

    # 2. Write SOURCE.md
    source_lines = [
        f'# {pid} Source',
        '',
        f'upstream: {args.upstream}',
        f'version: {args.version}',
    ]
    if args.source_kind == 'github':
        source_lines.append(
            f'versionSource: upstream stable tag {args.source_ref}; fixed manifest and theme-facing source reviewed separately'
        )
    else:
        source_lines.append(
            f'versionSource: official distribution release {args.version}; official theme guide reviewed separately'
        )
    source_lines += [
        r'tagPattern: ^v?[0-9]+\.[0-9]+(?:\.[0-9]+)?(?:[-+][0-9A-Za-z.-]+)?$',
        'policy: report-only',
        'auditScope: halo-plugin',
        f'haloPluginId: {pid}',
        f'haloPluginAliases: {aliases_str}',
        f'surfaces: {surfaces_str}',
        f'sourceKind: {args.source_kind}',
        'lifecycle: active',
    ]
    if args.source_kind == 'github':
        source_lines += [
            f'sourceRef: {args.source_ref}',
            f'sourceCommit: {args.source_commit}',
        ]
    else:
        source_lines.append('sourceAvailability: official-docs-and-distribution')
    source_lines += [
        f'documentation: {args.documentation}',
        f'releaseHistory: {rel_history}',
        f'releaseNotes: {args.release_notes}',
        f'lastChecked: {today}',
        'contractReference: references/contract.md',
        f'latestRequiresHalo: {args.requires_halo}',
        f'requiresHalo: {args.requires_halo}',
        f'requirementsEvidence: {args.requirements_evidence}',
        f'pluginIdEvidence: {args.plugin_id_evidence}',
        'sourceSchemaVersion: 2',
        f'latestVersion: {args.version}',
        f'knowledgeRevision: {today}.1',
        f'contentReviewedAt: {today}',
        (
            'reviewScope: fixed manifest, release notes and theme-facing source; no runtime tests'
            if args.source_kind == 'github'
            else 'reviewScope: official release metadata and current documentation; no public fixed source or runtime tests'
        ),
        'applicability: exact-baseline-only',
        '',
        '`version` is the explanation baseline, not an installed version. Field meanings: [version model](../halo-plugin-adaptation-contract/references/version-model.md).',
        '',
    ]
    source_md = '\n'.join(source_lines)

    # 3. Write references/contract.md
    evidence_line = (
        f'`{args.source_ref}` / `{args.source_commit}`；{today} 核对 manifest、文档与主题侧接口'
        if args.source_kind == 'github'
        else f'{today} 核对官方发行 `{args.version}` 与当前主题文档；无公开固定源码'
    )
    contract_body = args.contract_summary.strip() if args.contract_summary else 'TODO: 填写经核实的路由、模板、Finder 方法签名与返回类型、CSS 变量或 API 边界。'
    validation_body = args.validation_notes.strip() if args.validation_notes else 'TODO: 填写空状态、禁用状态、参数边界与明暗配色等验证要点（本记录未执行站点实测）。'
    contract_md = f"""# {pid} Contract

版本、来源和适用范围见 [SOURCE.md](../SOURCE.md)。本记录是静态源码／文档审查，不代表站点安装或主题实测。

## Baseline

| Field | Value |
| --- | --- |
| Plugin ID | `{pid}` |
| Documentation baseline | `{args.version}` |
| Baseline Halo requirement | `{args.requires_halo}` |
| Evidence | {evidence_line} |
| Skill policy | `report-only` |

## 主题接口

{contract_body}

## 验证边界

{validation_body}

## 固定来源

- [主契约与主题文档]({args.documentation})
- [版本要求与插件清单证据]({args.requirements_evidence})
- [{args.version} 发行说明]({args.release_notes})
"""

    # 4. Write agents/openai.yaml
    openai_yaml = f"""interface:
  display_name: "{display_name}"
  short_description: "Halo plugin adaptation contract baseline"
  default_prompt: "Use ${skill_name} to audit or update this Halo plugin adaptation contract."
policy:
  allow_implicit_invocation: false
"""

    (skill_dir / 'references').mkdir(parents=True, exist_ok=True)
    (skill_dir / 'agents').mkdir(parents=True, exist_ok=True)
    (skill_dir / 'SKILL.md').write_text(skill_md, encoding='utf-8')
    (skill_dir / 'SOURCE.md').write_text(source_md, encoding='utf-8')
    (skill_dir / 'references/contract.md').write_text(contract_md, encoding='utf-8')
    (skill_dir / 'agents/openai.yaml').write_text(openai_yaml, encoding='utf-8')

    # 5. Update plugin-skill-index.md & router SOURCE.md
    router_dir = skills_root / 'halo-plugin-adaptation-contract'
    index_path = router_dir / 'references/plugin-skill-index.md'
    new_row = f'| `{pid}` | [{skill_name}](../../{skill_name}/SOURCE.md) | [Documentation]({args.documentation}) |'
    active_count = None
    if index_path.is_file():
        lines = index_path.read_text(encoding='utf-8').splitlines()
        row_re = re.compile(r'^\| `([^`]+)` \| \[(halo-plugin-[^\]]+)\]\(')
        table_idxs = [i for i, l in enumerate(lines) if row_re.match(l)]
        rows_by_skill = {}
        for i in table_idxs:
            m = row_re.match(lines[i])
            rows_by_skill[m.group(2)] = lines[i]
        rows_by_skill[skill_name] = new_row
        sorted_rows = [rows_by_skill[k] for k in sorted(rows_by_skill)]
        active_count = len(sorted_rows)
        if table_idxs:
            start, end = table_idxs[0], table_idxs[-1]
            lines[start:end + 1] = sorted_rows
        updated_index = '\n'.join(lines) + '\n'
        updated_index = re.sub(r'active skill 数量仍为 \d+', f'active skill 数量仍为 {active_count}', updated_index)
        index_path.write_text(updated_index, encoding='utf-8')

    router_src_path = router_dir / 'SOURCE.md'
    if router_src_path.is_file() and active_count is not None:
        rtxt = router_src_path.read_text(encoding='utf-8')
        rtxt = re.sub(r'^activeSkillCount:\s*\d+', f'activeSkillCount: {active_count}', rtxt, flags=re.M)
        rtxt = re.sub(r'^lastChecked:\s*\S+', f'lastChecked: {today}', rtxt, flags=re.M)
        router_src_path.write_text(rtxt, encoding='utf-8')

    # 6. Update root README.md plugin table if present
    repo_readme = skills_root.parent / 'README.md'
    if repo_readme.is_file():
        r_lines = repo_readme.read_text(encoding='utf-8').splitlines()
        readme_row_re = re.compile(r'^\| `([^`]+)` \| `(skills/halo-plugin-[^`]+)` \|')
        r_idxs = [i for i, l in enumerate(r_lines) if readme_row_re.match(l)]
        if r_idxs:
            rmap = {}
            for i in r_idxs:
                m = readme_row_re.match(r_lines[i])
                rmap[m.group(2)] = r_lines[i]
            rmap[f'skills/{skill_name}'] = (
                f'| `{pid}` | `skills/{skill_name}` | `{args.version}` | `{args.requires_halo}` | `{surfaces_str}` |'
            )
            sorted_r = [rmap[k] for k in sorted(rmap)]
            r_lines[r_idxs[0]:r_idxs[-1] + 1] = sorted_r
            r_out = '\n'.join(r_lines) + '\n'
            r_out = re.sub(r'### 插件契约基线（\d+ 个）', f'### 插件契约基线（{len(sorted_r)} 个）', r_out)
            total_skills = len([p for p in skills_root.iterdir() if p.is_dir() and (p / 'SKILL.md').is_file()])
            r_out = re.sub(r'## 技能目录（\d+ 个）', f'## 技能目录（{total_skills} 个）', r_out)
            repo_readme.write_text(r_out, encoding='utf-8')

    return {
        'status': 'scaffolded',
        'skill': skill_name,
        'skillDir': str(skill_dir),
        'pluginId': pid,
        'version': args.version,
        'activeSkillCount': active_count,
        'hasTodoInContract': 'TODO:' in contract_md,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skills-root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--slug', required=True)
    parser.add_argument('--plugin-id', required=True)
    parser.add_argument('--aliases', default='')
    parser.add_argument('--version', required=True)
    parser.add_argument('--requires-halo', required=True)
    parser.add_argument('--surfaces', required=True)
    parser.add_argument('--source-kind', choices=['github', 'official-distribution'], required=True)
    parser.add_argument('--upstream', required=True)
    parser.add_argument('--documentation', required=True)
    parser.add_argument('--requirements-evidence', required=True)
    parser.add_argument('--plugin-id-evidence', required=True)
    parser.add_argument('--release-notes', required=True)
    parser.add_argument('--release-history', default='')
    parser.add_argument('--source-ref', default='')
    parser.add_argument('--source-commit', default='')
    parser.add_argument('--description', required=True)
    parser.add_argument('--display-name', default='')
    parser.add_argument('--contract-summary', default='')
    parser.add_argument('--validation-notes', default='')
    parser.add_argument('--date', default='')
    parser.add_argument('--overwrite', action='store_true')
    args = parser.parse_args()
    res = scaffold(args)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
