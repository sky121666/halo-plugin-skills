#!/usr/bin/env python3
"""Deterministic scaffolder and index registrar for a new Halo plugin adaptation skill."""
import argparse
import datetime as dt
import importlib.util
import json
import re
from pathlib import Path


def _load_contract_checker():
    # Always load bundled sibling checker relative to this script, never from --skills-root.
    target = Path(__file__).resolve().parents[2] / 'halo-plugin-adaptation-contract/scripts/check-halo-contracts.py'
    spec = importlib.util.spec_from_file_location('halo_contract_checker_shared', target)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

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


def _require_single_line(name: str, value: str) -> str:
    text = str(value or '').strip()
    if any(ch in text for ch in ('\r', '\n', '\x00')):
        raise ValueError(f'{name} must be a single line without control characters')
    return text


def _yaml_quote(value: str) -> str:
    return json.dumps(_require_single_line('yaml-scalar', value), ensure_ascii=False)


def scaffold(args):
    skills_root = args.skills_root.resolve()
    slug = _require_single_line('slug', args.slug).removeprefix('halo-plugin-').strip('/')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) or slug in RESERVED_SLUGS:
        raise ValueError(f'Invalid or reserved plugin skill slug: {slug}')
    skill_name = f'halo-plugin-{slug}'
    skill_dir = skills_root / skill_name
    if skill_dir.exists() and not args.overwrite:
        raise FileExistsError(f'Skill directory already exists: {skill_dir}')

    pid = _require_single_line('pluginId', args.plugin_id)
    if not pid or pid in EXCLUDED_PLUGIN_IDS or not re.fullmatch(r'[A-Za-z0-9._-]+', pid):
        raise ValueError(f'Excluded or invalid haloPluginId: {pid}')

    version = _require_single_line('version', args.version)
    if not SEMVER_RE.fullmatch(version):
        raise ValueError(f'version must be exact X.Y.Z: {version}')
    args.version = version
    args.requires_halo = _require_single_line('requiresHalo', args.requires_halo)
    args.description = _require_single_line('description', args.description)
    if args.source_ref:
        args.source_ref = _require_single_line('sourceRef', args.source_ref)
    if args.release_history:
        args.release_history = _require_single_line('releaseHistory', args.release_history)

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

    for url_name, attr_name in (
        ('upstream', 'upstream'),
        ('documentation', 'documentation'),
        ('requirementsEvidence', 'requirements_evidence'),
        ('pluginIdEvidence', 'plugin_id_evidence'),
        ('releaseNotes', 'release_notes'),
    ):
        url_val = _require_single_line(url_name, getattr(args, attr_name))
        if not url_val.startswith('https://') or any(c.isspace() for c in url_val):
            raise ValueError(f'{url_name} must be a single-token https:// URL: {url_val}')
        setattr(args, attr_name, url_val)

    if args.source_kind == 'github':
        if not re.fullmatch(r'[0-9a-f]{40}', args.source_commit or ''):
            raise ValueError('sourceCommit must be a 40-char lowercase hex SHA for github sourceKind')
        if (args.source_ref or '').removeprefix('v') != args.version:
            raise ValueError(f'sourceRef ({args.source_ref}) must match version ({args.version})')
    elif args.source_kind != 'official-distribution':
        raise ValueError(f'Unsupported sourceKind: {args.source_kind}')

    today = _require_single_line('date', args.date) if args.date else dt.datetime.now(dt.timezone.utc).date().isoformat()
    display_name = _require_single_line('displayName', args.display_name) if args.display_name else f'Halo {pid} 插件适配'
    surfaces_str = ', '.join(surfaces)
    aliases_str = ', '.join(_require_single_line('aliases', a) for a in alias_list)
    rel_history = args.release_history or (
        f'{args.upstream.rstrip("/")}/releases'
    )

    # 1. Write SKILL.md
    skill_md = f"""---
name: {skill_name}
description: {_yaml_quote(args.description)}
---

# Halo `{pid}` 插件适配契约

先阅读 [SOURCE.md](SOURCE.md) 确认规范插件 ID、文档基线版本、上游观测版本与核查日期，再按需阅读 [契约详情](references/contract.md) 对应切面。

- **版本选择**：目标站点或主题版本与当前基线不一致时，遵循 [版本归属与选择模型](../halo-plugin-adaptation-contract/references/version-model.md)，优先读取 `references/history/` 历史快照或对应版本的固定源码证据；禁止将文档基线写成“站点已安装版本”或“已通过实测”。
- **源码维护**：更新 `SOURCE.md` 与契约前须核查固定 Tag/Commit 的 `plugin.yaml`、发布说明与受影响接口；无人值守巡检保持 `policy: report-only`，仅在用户明确授权时修改基线。
- **主题兼容与自动印章**：主题适配与实测矩阵遵循 `halo-theme-plugin-contract`，记录保留在目标主题仓库中。新建或修改 `{pid}` 相关主题源码时，在受影响的模板（`<!--/* @halo-contract ... */-->`）或 CSS/JS 源码（`/* @halo-contract ... */`）写入 `plugin={pid} surface=<已用切面> contract=<采用基线X.Y.Z>`，规范见 [源码契约印章](../halo-theme-plugin-contract/references/matrix-schema.md#源码契约印章-halo-contract)。

## 插件专属边界

- 禁止仅因插件出现在站点清单或上游已发布，就将其标记为“主题已适配”。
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
  display_name: {_yaml_quote(display_name)}
  short_description: {_yaml_quote(f'Halo {pid} 插件适配契约基线')}
  default_prompt: {_yaml_quote(f'使用 ${skill_name} 核查或适配 Halo {pid} 插件契约。')}
policy:
  allow_implicit_invocation: false
"""

    # Pre-validate README.md & prepare index/router updates BEFORE writing any files (fail atomically).
    router_dir = skills_root / 'halo-plugin-adaptation-contract'
    index_path = router_dir / 'references/plugin-skill-index.md'
    new_row = f'| `{pid}` | [{skill_name}](../../{skill_name}/SOURCE.md) | [主文档]({args.documentation}) |'
    active_count = None
    updated_index = None
    if index_path.is_file():
        lines = index_path.read_text(encoding='utf-8').splitlines()
        row_re = re.compile(r'^[ ]{0,3}\| `([^`]+)` \| \[(halo-plugin-[^\]]+)\]\(')
        first_idx = next((i for i, l in enumerate(lines) if row_re.match(l)), None)
        if first_idx is not None:
            end_idx = first_idx
            while end_idx < len(lines) and row_re.match(lines[end_idx]):
                end_idx += 1
            rows_by_skill = {}
            for i in range(first_idx, end_idx):
                m = row_re.match(lines[i])
                rows_by_skill[m.group(2)] = lines[i]
            rows_by_skill[skill_name] = new_row
            sorted_rows = [rows_by_skill[k] for k in sorted(rows_by_skill)]
            active_count = len(sorted_rows)
            lines[first_idx:end_idx] = sorted_rows
        updated_index = '\n'.join(lines) + '\n'
        if active_count is not None:
            updated_index = re.sub(r'active skill 数量仍为 \d+', f'active skill 数量仍为 {active_count}', updated_index)

    repo_readme = skills_root.parent / 'README.md'
    updated_readme = None
    if repo_readme.is_file():
        r_lines = repo_readme.read_text(encoding='utf-8').splitlines()
        checker_mod = _load_contract_checker()
        span = checker_mod.find_readme_baseline_table(r_lines)
        if span['heading_idx'] is not None:
            if span['table_error']:
                raise ValueError(span['table_error'])
            data_start, data_end = span['data_start'], span['data_end']
            readme_row_re = re.compile(r'^[ ]{0,3}\| `([^`]+)` \| `(skills/halo-plugin-[^`]+)` \|')
            rmap = {}
            for i in range(data_start, data_end):
                m = readme_row_re.match(r_lines[i])
                if not m:
                    raise ValueError(f'README.md: malformed row inside baseline table: {r_lines[i].strip()}')
                rmap[m.group(2)] = r_lines[i]
            rmap[f'skills/{skill_name}'] = (
                f'| `{pid}` | `skills/{skill_name}` | `{args.version}` | `{args.requires_halo}` | `{surfaces_str}` |'
            )
            sorted_r = [rmap[k] for k in sorted(rmap)]
            existing_skill_dirs = {
                p.name for p in skills_root.iterdir()
                if p.is_dir() and (p / 'SKILL.md').is_file()
            }
            existing_skill_dirs.add(skill_name)
            total_skills = len(existing_skill_dirs)
            # Update headings by exact parsed line indices (never matches fenced code examples).
            h_idx = span['heading_idx']
            h_pad = r_lines[h_idx][:len(r_lines[h_idx]) - len(r_lines[h_idx].lstrip(' '))]
            r_lines[h_idx] = f'{h_pad}### 插件契约基线（{len(sorted_r)} 个）'
            t_idx = span['total_idx']
            if t_idx is not None:
                t_pad = r_lines[t_idx][:len(r_lines[t_idx]) - len(r_lines[t_idx].lstrip(' '))]
                r_lines[t_idx] = f'{t_pad}## 技能目录（{total_skills} 个）'
            r_lines[data_start:data_end] = sorted_r
            r_out = '\n'.join(r_lines) + '\n'
            updated_readme = re.sub(r'# \d+ 个已验证插件契约技能', f'# {len(sorted_r)} 个已验证插件契约技能', r_out)

    (skill_dir / 'references').mkdir(parents=True, exist_ok=True)
    (skill_dir / 'agents').mkdir(parents=True, exist_ok=True)
    (skill_dir / 'SKILL.md').write_text(skill_md, encoding='utf-8')
    (skill_dir / 'SOURCE.md').write_text(source_md, encoding='utf-8')
    (skill_dir / 'references/contract.md').write_text(contract_md, encoding='utf-8')
    (skill_dir / 'agents/openai.yaml').write_text(openai_yaml, encoding='utf-8')

    if updated_index is not None:
        index_path.write_text(updated_index, encoding='utf-8')

    router_src_path = router_dir / 'SOURCE.md'
    if router_src_path.is_file() and active_count is not None:
        rtxt = router_src_path.read_text(encoding='utf-8')
        rtxt = re.sub(r'^activeSkillCount:\s*\d+', f'activeSkillCount: {active_count}', rtxt, flags=re.M)
        rtxt = re.sub(r'^lastChecked:\s*\S+', f'lastChecked: {today}', rtxt, flags=re.M)
        router_src_path.write_text(rtxt, encoding='utf-8')

    if updated_readme is not None:
        repo_readme.write_text(updated_readme, encoding='utf-8')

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
