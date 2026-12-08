#!/usr/bin/env python3
"""Read-only consistency checks for local Halo source contracts; no network/runtime tests."""
import argparse
import datetime as dt
import json
import re
from pathlib import Path


NON_PLUGIN_SKILLS = {
    'halo-plugin-adaptation-contract',
    'halo-plugin-dev',
    'halo-plugin-skill-creator',
}


def fields(path, errors):
    values = {}
    try:
        text = path.read_text(encoding='utf-8')
    except (OSError, UnicodeError) as exc:
        errors.append(f'{path}: {exc}')
        return values
    for key, value in re.findall(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', text, re.M):
        if key in values:
            errors.append(f'{path}: duplicate field {key}')
        values[key] = value
    return values


def local_ref(base, value, errors):
    target = (base / value).resolve()
    if not target.is_relative_to(base.resolve()):
        errors.append(f'{base}: reference escapes skill: {value}')
    elif not target.is_file():
        errors.append(f'{base}: missing reference: {value}')
    return target


def check_readme_table(root, records, errors):
    """When running against the repository layout, require and validate the README.md baseline table."""
    resolved_root = root.resolve()
    repo_dir = resolved_root.parent
    readme_path = repo_dir / 'README.md'
    has_repo_markers = (
        (repo_dir / '.github').is_dir()
        or (repo_dir / 'CONTRIBUTING.md').is_file()
        or (repo_dir / 'LICENSE').is_file()
        or readme_path.exists()
    )
    is_repo_layout = resolved_root.name == 'skills' and has_repo_markers
    if not is_repo_layout:
        return
    if not readme_path.is_file():
        errors.append('README.md: missing required repository README.md')
        return
    try:
        text = readme_path.read_text(encoding='utf-8')
    except (OSError, UnicodeError) as exc:
        errors.append(f'README.md: unreadable: {exc}')
        return

    lines = text.splitlines()
    # Allow only 0-3 leading spaces per CommonMark (4+ spaces or tabs render as indented code blocks).
    heading_re = re.compile(r'^[ ]{0,3}### 插件契约基线（(\d+) 个）[ \t]*$')
    total_re = re.compile(r'^[ ]{0,3}## 技能目录（(\d+) 个）[ \t]*$')
    # Match top-level and list-indented Markdown fenced code blocks (any leading whitespace or list marker).
    fence_re = re.compile(r'^[ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+)?(`{3,}|~{3,})(.*)$')

    def _step_fence(line, active):
        fm = fence_re.match(line)
        if not fm:
            return active, False
        seq, rest = fm.group(1), fm.group(2)
        marker = seq[0]
        if active is None:
            # Per CommonMark, backtick info strings cannot contain backticks.
            if marker == '`' and '`' in rest:
                return active, False
            return (marker, len(seq)), True
        if active[0] == marker and len(seq) >= active[1] and not rest.strip():
            return None, True
        return active, False

    heading_idx = None
    heading_count = None
    total_count = None
    active_fence = None
    for idx, line in enumerate(lines):
        active_fence, toggled = _step_fence(line, active_fence)
        if toggled or active_fence is not None:
            continue
        tm = total_re.match(line)
        if tm and total_count is None:
            total_count = int(tm.group(1))
        hm = heading_re.match(line)
        if hm and heading_idx is None:
            heading_idx = idx
            heading_count = int(hm.group(1))

    if heading_idx is None:
        errors.append('README.md: missing required section heading `### 插件契约基线（N 个）`')
        return
    if heading_count != len(records):
        errors.append(f'README.md: plugin baseline heading count={heading_count} != {len(records)}')

    total_skills = len([p for p in root.iterdir() if p.is_dir() and (p / 'SKILL.md').is_file()])
    if total_count is None:
        errors.append('README.md: missing required section heading `## 技能目录（N 个）`')
    elif total_count != total_skills:
        errors.append(f'README.md: total skill heading count={total_count} != {total_skills}')

    # Parse ONLY rows inside `### 插件契约基线（...）` outside code fences and indented code blocks (<=3 leading spaces).
    row_re = re.compile(
        r'^[ ]{0,3}\| `([^`]+)` \| `skills/(halo-plugin-[^`]+)` \| `([^`]+)` \| `([^`]+)` \| `([^`]+)` \|[ \t]*$'
    )
    section_break_re = re.compile(r'^[ ]{0,3}(?:#|---[ \t]*$)')
    rows = {}
    active_fence = None
    for line in lines[heading_idx + 1:]:
        active_fence, toggled = _step_fence(line, active_fence)
        if toggled or active_fence is not None:
            continue
        if section_break_re.match(line):
            break
        m = row_re.match(line)
        if not m:
            continue
        pid, sname, ver, req, surfaces = m.groups()
        if sname in rows:
            errors.append(f'README.md: duplicate baseline row for {sname}')
            continue
        rows[sname] = (pid, ver, req, surfaces)

    rec_map = {r['skill']: r for r in records}
    if set(rows) != set(rec_map):
        missing = sorted(set(rec_map) - set(rows))
        extra = sorted(set(rows) - set(rec_map))
        if missing:
            errors.append(f'README.md: missing baseline row(s): {missing}')
        if extra:
            errors.append(f'README.md: unexpected baseline row(s): {extra}')
    for sname, rec in rec_map.items():
        if sname not in rows:
            continue
        pid, ver, req, surfaces = rows[sname]
        expected_surfaces = ', '.join(rec['surfaces'])
        if pid != rec['pluginId']:
            errors.append(f'README.md: {sname} pluginId `{pid}` != `{rec["pluginId"]}`')
        if ver != rec['documentationBaseline']:
            errors.append(f'README.md: {sname} version `{ver}` != `{rec["documentationBaseline"]}`')
        if req != rec['requiresHalo']:
            errors.append(f'README.md: {sname} requiresHalo `{req}` != `{rec["requiresHalo"]}`')
        if surfaces != expected_surfaces:
            errors.append(f'README.md: {sname} surfaces `{surfaces}` != `{expected_surfaces}`')


def inspect(root):
    errors, warnings, stale_notices, records = [], [], [], []
    router = root / 'halo-plugin-adaptation-contract'
    index_path = router / 'references/plugin-skill-index.md'
    try:
        index = index_path.read_text(encoding='utf-8')
    except (OSError, UnicodeError) as exc:
        return {'status': 'blocked', 'errors': [str(exc)], 'warnings': [], 'staleNotices': [], 'records': []}
    indexed = re.findall(r'\| `([^`]+)` \| \[(halo-plugin-[^\]]+)\]\(\.\./\.\./[^)]+/SOURCE\.md\)', index)
    names = [name for _, name in indexed]
    if len(set(names)) != len(names):
        errors.append('index: duplicate skill entry')
    if len({pid for pid, _ in indexed}) != len(indexed):
        errors.append('index: duplicate canonical plugin ID')
    found = {p.name for p in root.glob('halo-plugin-*')
             if p.is_dir() and p.name not in NON_PLUGIN_SKILLS}
    if set(names) != found:
        errors.append(f'index/inventory mismatch: {sorted(set(names) ^ found)}')
    router_src = fields(router / 'SOURCE.md', errors)
    if router_src.get('activeSkillCount') and router_src.get('activeSkillCount') != str(len(indexed)):
        errors.append(f'router SOURCE.md activeSkillCount={router_src.get("activeSkillCount")} != {len(indexed)}')
    required = ['sourceSchemaVersion', 'version', 'latestVersion', 'knowledgeRevision',
                'lastChecked', 'contentReviewedAt', 'reviewScope', 'applicability',
                'haloPluginId', 'haloPluginAliases', 'surfaces', 'requiresHalo',
                'requirementsEvidence', 'pluginIdEvidence', 'upstream', 'sourceKind',
                'policy', 'auditScope', 'lifecycle', 'contractReference', 'documentation']
    aliases = {}
    for pid, name in indexed:
        base = root / name
        d = fields(base / 'SOURCE.md', errors)
        for key in required:
            if not d.get(key):
                errors.append(f'{name}: missing {key}')
        if d.get('sourceSchemaVersion') != '2':
            errors.append(f'{name}: unsupported sourceSchemaVersion')
        if d.get('haloPluginId') != pid:
            errors.append(f'{name}: canonical ID differs from index')
        if d.get('policy') != 'report-only' or d.get('auditScope') != 'halo-plugin' or d.get('lifecycle') != 'active':
            errors.append(f'{name}: unexpected source maintenance policy/scope/lifecycle')
        if d.get('applicability') != 'exact-baseline-only':
            errors.append(f'{name}: applicability needs explicit schema/reviewer support')
        for key in ['version', 'latestVersion']:
            if not re.fullmatch(r'\d+\.\d+\.\d+', d.get(key, '')):
                errors.append(f'{name}: {key} is not an exact stable release')
        if d.get('version') != d.get('latestVersion'):
            warnings.append(f'{name}: explanation baseline differs from observed latest; inspect target-specific evidence')
        for key in ['lastChecked', 'contentReviewedAt']:
            try:
                day = dt.date.fromisoformat(d.get(key, ''))
                age = (dt.datetime.now(dt.timezone.utc).date() - day).days
                if age > 14:
                    stale_notices.append(f'{name}: {key} is {age} days old; not proof of version drift')
            except ValueError:
                errors.append(f'{name}: invalid {key}')
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}\.\d+', d.get('knowledgeRevision', '')):
            errors.append(f'{name}: invalid knowledgeRevision')
        for key in ['documentation', 'requirementsEvidence', 'pluginIdEvidence', 'upstream']:
            if not d.get(key, '').startswith('https://'):
                errors.append(f'{name}: {key} lacks an HTTPS evidence URL')
        if d.get('sourceKind') == 'github':
            if not re.fullmatch(r'[0-9a-f]{40}', d.get('sourceCommit', '')):
                errors.append(f'{name}: invalid sourceCommit')
            if d.get('sourceRef', '').removeprefix('v') != d.get('version'):
                errors.append(f'{name}: sourceRef differs from baseline')
        for alias in [pid] + [x.strip() for x in d.get('haloPluginAliases', '').split(',') if x.strip()]:
            if alias in aliases and aliases[alias] != name:
                errors.append(f'{name}: alias {alias} conflicts with {aliases[alias]}')
            aliases[alias] = name
        raw_surfaces = [x.strip() for x in d.get('surfaces', '').split(',') if x.strip()]
        if not raw_surfaces or any(not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', s) for s in raw_surfaces):
            errors.append(f'{name}: invalid surfaces list')
        elif len(set(raw_surfaces)) != len(raw_surfaces):
            errors.append(f'{name}: duplicate token in surfaces')
        contract_path = local_ref(base, d.get('contractReference', 'references/contract.md'), errors)
        if contract_path.is_file():
            try:
                c = contract_path.read_text(encoding='utf-8')
            except (OSError, UnicodeError) as exc:
                errors.append(f'{name}: unreadable contract: {exc}')
                c = ''
            if f'| Documentation baseline | `{d.get("version")}` |' not in c:
                errors.append(f'{name}: contract baseline differs from SOURCE.md')
            if f'| Plugin ID | `{pid}` |' not in c:
                errors.append(f'{name}: contract plugin ID differs from SOURCE.md')
            if 'TODO:' in c:
                errors.append(f'{name}: contract contains unfinished TODO placeholder')
        history_targets = []
        if d.get('historyReference'):
            history_targets.append(local_ref(base, d['historyReference'], errors))
        hist_root = base / 'references/history'
        if hist_root.is_dir():
            for hdir in sorted(p for p in hist_root.iterdir() if p.is_dir()):
                href = local_ref(base, f'references/history/{hdir.name}/contract.md', errors)
                if href not in history_targets:
                    history_targets.append(href)
        for history in history_targets:
            h = fields(history.parent / 'SOURCE.md', errors)
            if h.get('version') != history.parent.name:
                errors.append(f'{name}: historical folder/version mismatch')
            if not h.get('requiresHalo') or not h.get('requirementsEvidence', '').startswith('https://'):
                errors.append(f'{name}: historical baseline lacks Halo requirement evidence')
            if h.get('version') == d.get('version'):
                errors.append(f'{name}: history duplicates current version')
            if h.get('contractReference') != 'contract.md':
                errors.append(f'{name}: historical source does not resolve its contract')
        skill = base / 'SKILL.md'
        if not skill.is_file():
            errors.append(f'{name}: missing SKILL.md')
        records.append({'skill': name, 'pluginId': pid, 'documentationBaseline': d.get('version'),
                        'observedLatest': d.get('latestVersion'), 'checkedAt': d.get('lastChecked'),
                        'knowledgeRevision': d.get('knowledgeRevision'), 'requiresHalo': d.get('requiresHalo'),
                        'surfaces': raw_surfaces})
    check_readme_table(root, records, errors)
    return {'status': 'blocked' if errors else 'warning' if warnings else 'passed',
            'scope': 'offline source/index/contract consistency only; upstream freshness and runtime untested',
            'errors': errors, 'warnings': warnings, 'staleNotices': stale_notices, 'records': records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skills-root', type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    result = inspect(args.skills_root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
