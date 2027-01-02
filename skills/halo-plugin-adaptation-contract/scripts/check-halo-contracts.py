#!/usr/bin/env python3
"""Read-only consistency checks for local Halo source contracts; no network/runtime tests."""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
from pathlib import Path


NON_PLUGIN_SKILLS = {
    'halo-plugin-adaptation-contract',
    'halo-plugin-dev',
    'halo-plugin-skill-creator',
}
CORE_SKILL = 'halo-core-adaptation-contract'
URL_RE = re.compile(r'https?://\S+')
SURFACE_EVIDENCE_PATTERNS = {
    'route': re.compile(r"(?:路由|\broutes?\b|(?:^|[\s`\"'(])/[a-z][a-z0-9_{}.*-]*(?:/[a-z0-9_{}.*-]+)*)", re.I | re.M),
    'template': re.compile(r'(?:模板|\btemplates?\b|\.html\b|thymeleaf|\bth:)', re.I),
    'fragment': re.compile(r'(?:片段|\bfragments?\b|th:fragment|th:replace|th:insert)', re.I),
    'finder': re.compile(r'(?:\bfinder\b|[a-z]+Finder\.)', re.I),
    'rest-api': re.compile(r'(?:\brest\b|/apis?/[a-z0-9._-]+|/v1alpha\d/|/proxy/|\b(?:GET|POST|PUT|DELETE|PATCH)\s+/|\bendpoints?\b|接口)', re.I),
    'js-api': re.compile(r'(?:\bjs[- ]?api\b|window\.[a-zA-Z_$]|globalThis\.|\bJavaScript\b|\bSDK\b|脚本|全局|CustomEvent|dispatchEvent|方法|调用)', re.I),
    'css-vars': re.compile(r'(?:(?<![-<!])--[a-z][a-z0-9-]+|css\s*变量|\bcss-vars?\b|自定义属性|样式变量)', re.I),
    'color-scheme': re.compile(r'(?:color-scheme|暗色|深色|浅色|明暗|夜间|暗黑|dark\s*mode|prefers-color-scheme|主题色)', re.I),
    'script-injection': re.compile(r'(?:注入|TemplateHeadProcessor|<script|\.js\b|自定义元素|<[a-z]+-[a-z-]+|web\s*component|pjax|swup|script-injection|assets/static|静态资源)', re.I),
    'head-injection': re.compile(r'(?:注入|TemplateHeadProcessor|<head|<meta|<link|<script|head-injection|静态资源)', re.I),
    'availability-guard': re.compile(r'(?:pluginFinder\.available|可用性|未安装|未启用|停用|判空|降级|回退|守卫|availability-guard|可选插件)', re.I),
    'permission': re.compile(r'(?:权限|鉴权|授权|登录|角色|会员|付费|加密|密码|受限|\bpermissions?\b|\brbac\b|access)', re.I),
    'application-form': re.compile(r'(?:表单|申请|提交|\bform\b|submit)', re.I),
    'auth-flow': re.compile(r'(?:认证|登录|注册|鉴权|凭证|\bauth\b|\blogin\b|\boauth\b|\bpasskey\b|\bwebauthn\b|\bldap\b)', re.I),
    'login-template': re.compile(r'(?:登录|login\.html|gateway_fragments|\.halo-form|登录模板|登录页)', re.I),
    'code-dom': re.compile(r'(?:代码块|<pre|<code|shiki-code|highlight|hljs|语法高亮)', re.I),
    'dom-selector': re.compile(r'(?:选择器|\bselector\b|\bdom\b|data-[a-z-]+|容器|节点|元素)', re.I),
    'permalink': re.compile(r'(?:permalink|固定链接|锚点|#comment)', re.I),
    'plugin-sdk': re.compile(r'(?:\bsdk\b|扩展点|\bextension\b|\bmaven\b|\bgradle\b|\bspi\b|plugin-sdk)', re.I),
    'reading-progress': re.compile(r'(?:阅读进度|reading[- ]?progress|滚动|scroll)', re.I),
    'rss-feed': re.compile(r'(?:\brss\b|\batom\b|\bfeed\b|\.xml\b|订阅)', re.I),
    'rss-finder': re.compile(r'(?:\brss\b|\bfeed\b|\bfinder\b|订阅)', re.I),
    'sitemap': re.compile(r'(?:sitemap|\.xml\b|站点地图)', re.I),
    'settings': re.compile(r'(?:设置|\bsettings?\b|配置项|\bconfig\b)', re.I),
    'widget': re.compile(r'(?:\bwidget\b|小组件|挂件|组件)', re.I),
    'template-tag': re.compile(r'(?:<halo:|自定义标签|template-tag|comment-widget)', re.I),
    'websocket': re.compile(r'(?:websocket|\bws://|\bwss://|长连接)', re.I),
}


def _contract_covers_surface(surface: str, stripped_contract: str) -> bool:
    pat = SURFACE_EVIDENCE_PATTERNS.get(surface)
    if pat is not None:
        return bool(pat.search(stripped_contract))
    low = stripped_contract.lower()
    if surface in low or surface.replace('-', ' ') in low:
        return True
    parts = [p for p in surface.split('-') if len(p) >= 3]
    return bool(parts) and all(p in low for p in parts)


def _is_repo_layout(root: Path) -> bool:
    resolved_root = root.resolve()
    repo_dir = resolved_root.parent
    has_repo_markers = (
        (repo_dir / '.github').is_dir()
        or (repo_dir / 'CONTRIBUTING.md').is_file()
        or (repo_dir / 'LICENSE').is_file()
        or (repo_dir / 'README.md').exists()
    )
    return resolved_root.name == 'skills' and has_repo_markers


FIELD_LINE_RE = re.compile(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', re.M)
SEMVER_EXACT_RE = re.compile(r'\d+\.\d+\.\d+')
SHA40_RE = re.compile(r'[0-9a-f]{40}')
SURFACE_TOKEN_RE = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
INDEX_ENTRY_RE = re.compile(r'\| `([^`]+)` \| \[(halo-plugin-[^\]]+)\]\(\.\./\.\./[^)]+/SOURCE\.md\)')
REVISION_RE = re.compile(r'(\d{4}-\d\d-\d\d)\.([1-9]\d*)')
SAFE_DIFF_BASE_RE = re.compile(r'[a-zA-Z0-9_][a-zA-Z0-9_./@~^-]*')
HIST_DIFF_PATH_RE = re.compile(r'skills/(?:halo-plugin-[\w-]+|halo-core-adaptation-contract)/(SOURCE|references/contract)\.md')


def fields(path, errors):
    values = {}
    try:
        text = path.read_text(encoding='utf-8')
    except (OSError, UnicodeError) as exc:
        errors.append(f'{path}: {exc}')
        return values
    for key, value in FIELD_LINE_RE.findall(text):
        if key in values:
            errors.append(f'{path}: duplicate field {key}')
        values[key] = value
    return values


def local_ref(base, value, errors, base_resolved=None):
    raw = str(value or '').strip()
    if not raw or os.path.isabs(raw):
        errors.append(f'{base}: reference escapes skill: {value}')
        return None
    b_res = base_resolved if base_resolved is not None else os.path.realpath(base)
    target = os.path.realpath(os.path.join(b_res, raw))
    if target != b_res and not target.startswith(b_res + os.sep):
        errors.append(f'{base}: reference escapes skill: {value}')
        return None
    if not os.path.isfile(target):
        errors.append(f'{base}: missing reference: {value}')
        return None
    return Path(target)


README_ROW_RE = re.compile(
    r'^[ ]{0,3}\| `([^`]+)` \| `skills/(halo-plugin-[^`]+)` \| `([^`]+)` \| `([^`]+)` \| `([^`]+)` \|[ \t]*$'
)
_PIPE_LINE_RE = re.compile(r'^[ ]{0,3}\|.*\|[ \t]*$')
_GFM_SEP_CELL_RE = re.compile(r'^:?-{3,}:?$')


def _split_gfm_cells(line: str):
    stripped = line.strip()
    if not (stripped.startswith('|') and stripped.endswith('|')):
        return None
    return [cell.strip() for cell in stripped[1:-1].split('|')]


EXPECTED_README_HEADERS = (
    'Canonical Plugin ID',
    '技能目录',
    '当前文档基线',
    'Halo 约束',
    '适配切面 (`surfaces`)',
)
GITHUB_UPSTREAM_REPO_RE = re.compile(r'^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/?$')


def find_readme_baseline_table(lines):
    """Locate `### 插件契约基线（N 个）` and validate its exact 5-column GFM header, separator, and rows."""
    # Allow only 0-3 leading spaces per CommonMark (4+ spaces or tabs render as indented code blocks).
    heading_re = re.compile(r'^[ ]{0,3}### 插件契约基线（(\d+) 个）[ \t]*$')
    total_re = re.compile(r'^[ ]{0,3}## 技能目录（(\d+) 个）[ \t]*$')
    fence_re = re.compile(r'^[ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+)?(`{3,}|~{3,})(.*)$')

    def _step_fence(line, active):
        fm = fence_re.match(line)
        if not fm:
            return active, False
        seq, rest = fm.group(1), fm.group(2)
        marker = seq[0]
        if active is None:
            if marker == '`' and '`' in rest:
                return active, False
            return (marker, len(seq)), True
        if active[0] == marker and len(seq) >= active[1] and not rest.strip():
            return None, True
        return active, False

    heading_idx = None
    heading_count = None
    total_idx = None
    total_count = None
    active_fence = None
    for idx, line in enumerate(lines):
        active_fence, toggled = _step_fence(line, active_fence)
        if toggled or active_fence is not None:
            continue
        tm = total_re.match(line)
        if tm and total_count is None:
            total_idx = idx
            total_count = int(tm.group(1))
        hm = heading_re.match(line)
        if hm and heading_idx is None:
            heading_idx = idx
            heading_count = int(hm.group(1))

    result = {
        'total_idx': total_idx,
        'total_count': total_count,
        'heading_idx': heading_idx,
        'heading_count': heading_count,
        'header_idx': None,
        'sep_idx': None,
        'data_start': None,
        'data_end': None,
        'table_error': None,
    }
    if heading_idx is None:
        return result

    section_break_re = re.compile(r'^[ ]{0,3}(?:#|---[ \t]*$)')
    i = heading_idx + 1
    while i < len(lines) and not lines[i].strip():
        i += 1
    if i + 1 >= len(lines) or section_break_re.match(lines[i]) or not _PIPE_LINE_RE.match(lines[i]):
        result['table_error'] = 'README.md: missing GFM baseline table header immediately under `### 插件契约基线（N 个）`'
        return result
    header_cells = _split_gfm_cells(lines[i])
    sep_cells = _split_gfm_cells(lines[i + 1]) if _PIPE_LINE_RE.match(lines[i + 1]) else None
    if not header_cells or tuple(header_cells) != EXPECTED_README_HEADERS:
        result['table_error'] = (
            'README.md: invalid baseline table header columns/order under `### 插件契约基线（N 个）` '
            f'(expected {list(EXPECTED_README_HEADERS)}, got {header_cells})'
        )
        return result
    if not sep_cells or len(sep_cells) != 5 or any(not _GFM_SEP_CELL_RE.fullmatch(c) for c in sep_cells):
        result['table_error'] = 'README.md: missing or invalid GFM separator row in baseline table'
        return result

    data_start = i + 2
    data_end = data_start
    while data_end < len(lines):
        cur = lines[data_end]
        if not cur.strip() or section_break_re.match(cur) or not _PIPE_LINE_RE.match(cur):
            break
        data_end += 1

    result.update({
        'header_idx': i,
        'sep_idx': i + 1,
        'data_start': data_start,
        'data_end': data_end,
    })
    return result


def check_readme_table(root, records, errors):
    """When running against the repository layout, require and validate the README.md baseline table."""
    resolved_root = root.resolve()
    repo_dir = resolved_root.parent
    readme_path = repo_dir / 'README.md'
    if not _is_repo_layout(root):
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
    span = find_readme_baseline_table(lines)
    if span['heading_idx'] is None:
        errors.append('README.md: missing required section heading `### 插件契约基线（N 个）`')
        return
    if span['heading_count'] != len(records):
        errors.append(f'README.md: plugin baseline heading count={span["heading_count"]} != {len(records)}')

    total_skills = len([p for p in root.iterdir() if p.is_dir() and (p / 'SKILL.md').is_file()])
    if span['total_count'] is None:
        errors.append('README.md: missing required section heading `## 技能目录（N 个）`')
    elif span['total_count'] != total_skills:
        errors.append(f'README.md: total skill heading count={span["total_count"]} != {total_skills}')

    if span['table_error']:
        errors.append(span['table_error'])
        return

    rows = {}
    for line in lines[span['data_start']:span['data_end']]:
        m = README_ROW_RE.match(line)
        if not m:
            errors.append(f'README.md: malformed row inside baseline table: {line.strip()}')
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


def revision_number(value):
    match = REVISION_RE.fullmatch(value)
    if match:
        try:
            return dt.date.fromisoformat(match[1]), int(match[2])
        except ValueError:
            pass
    return None


def _git_batch_blobs(repo_dir, specs):
    if not specs:
        return {}
    raw = subprocess.run(['git', 'cat-file', '--batch'], input=('\n'.join(specs) + '\n').encode('utf-8'),
                         cwd=repo_dir, capture_output=True, check=True, timeout=15).stdout
    out, pos = {}, 0
    for spec in specs:
        nl = raw.find(b'\n', pos)
        if nl == -1:
            break
        hdr = raw[pos:nl].decode('utf-8', errors='replace')
        pos = nl + 1
        if hdr.endswith(' missing'):
            out[spec] = None
            continue
        _, obj_type, size_s = hdr.rsplit(' ', 2)
        size = int(size_s)
        out[spec] = raw[pos:pos + size].decode('utf-8') if obj_type == 'blob' else None
        pos += size + 1
    return out


def revision_errors(root, base):
    """Compare tracked baselines with the working tree, including staged and unstaged edits."""
    if not SAFE_DIFF_BASE_RE.fullmatch(base):
        return ['invalid revision diff base']
    git = lambda *a: subprocess.check_output(['git', *a], cwd=root.parent, text=True, stderr=subprocess.PIPE, timeout=15)
    errors = []
    try:
        ref = git('rev-parse', '--verify', base + '^{commit}').strip()
        paths = set(git('diff', '--name-only', '--no-renames', ref, '--', 'skills/').splitlines())
        changes = sorted({p.split('/')[1] for p in paths if HIST_DIFF_PATH_RE.fullmatch(p)} - NON_PLUGIN_SKILLS)
        specs = [f'{ref}:skills/{s}/{sub}' for s in changes if (root / s / 'SOURCE.md').is_file()
                 for sub in ('SOURCE.md', 'references/contract.md') if sub == 'SOURCE.md' or f'skills/{s}/{sub}' in paths]
        blobs = _git_batch_blobs(root.parent, specs)
        for skill in changes:
            old_src = blobs.get(f'{ref}:skills/{skill}/SOURCE.md')
            if old_src is None:
                continue
            old, now = dict(FIELD_LINE_RE.findall(old_src)), fields(root / skill / 'SOURCE.md', errors)
            if old.get('version') != now.get('version'):
                continue
            previous, current = revision_number(old.get('knowledgeRevision', '')), revision_number(now.get('knowledgeRevision', ''))
            contract = f'skills/{skill}/references/contract.md'
            old_c = blobs.get(f'{ref}:{contract}')
            changed = old_c is not None and old_c != (root.parent / contract).read_text(encoding='utf-8')
            if not previous or not current or current < previous or (changed and current == previous):
                errors.append(f'{skill}: knowledgeRevision must increase for same-version contract edits '
                              f'and must never regress (base {old.get("knowledgeRevision")})')
    except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
        errors.append(f'cannot check knowledgeRevision against {base}: {exc}')
    return errors


def _check_dates(name, d, errors, stale_notices, today=None):
    ref_day = today or dt.datetime.now(dt.timezone.utc).date()
    for key in ('lastChecked', 'contentReviewedAt'):
        try:
            age = (ref_day - dt.date.fromisoformat(d.get(key, ''))).days
            if age > 14:
                stale_notices.append(f'{name}: {key} is {age} days old; not proof of version drift')
        except ValueError:
            errors.append(f'{name}: invalid {key}')


def _collect_history_targets(base, d, errors, base_resolved=None):
    targets = []
    if d.get('historyReference') and d['historyReference'] != 'none':
        href_main = local_ref(base, d['historyReference'], errors, base_resolved)
        if href_main is not None:
            targets.append(href_main)
    hist_root = base / 'references/history'
    if hist_root.is_dir():
        for hdir in sorted(p for p in hist_root.iterdir() if p.is_dir()):
            href = local_ref(base, f'references/history/{hdir.name}/contract.md', errors, base_resolved)
            if href is not None and href not in targets:
                targets.append(href)
    return targets


def check_core_contract(root, errors, warnings, stale_notices, today=None):
    """Validate skills/halo-core-adaptation-contract when present or in repository layout."""
    base = root / CORE_SKILL
    if not base.is_dir():
        if _is_repo_layout(root):
            errors.append(f'{CORE_SKILL}: missing required core contract skill directory')
        return None
    if not (base / 'SKILL.md').is_file():
        errors.append(f'{CORE_SKILL}: missing SKILL.md')
    base_res = os.path.realpath(base)
    d = fields(base / 'SOURCE.md', errors)
    required = ['product', 'edition', 'version', 'latestVersion', 'sourceKind', 'lifecycle',
                'policy', 'auditScope', 'upstream', 'documentation', 'requirementsEvidence',
                'contractReference', 'lastChecked', 'contentReviewedAt', 'knowledgeRevision',
                'reviewScope']
    for key in required:
        if not d.get(key):
            errors.append(f'{CORE_SKILL}: missing {key}')
    if d.get('policy') != 'report-only' or d.get('auditScope') != 'halo-core' or d.get('lifecycle') != 'active':
        errors.append(f'{CORE_SKILL}: unexpected source maintenance policy/scope/lifecycle')
    for key in ['version', 'latestVersion']:
        if not SEMVER_EXACT_RE.fullmatch(d.get(key, '')):
            errors.append(f'{CORE_SKILL}: {key} is not an exact stable release')
    if d.get('version') != d.get('latestVersion'):
        warnings.append(f'{CORE_SKILL}: core baseline differs from observed latest; inspect release evidence')
    _check_dates(CORE_SKILL, d, errors, stale_notices, today)
    if not revision_number(d.get('knowledgeRevision', '')):
        errors.append(f'{CORE_SKILL}: invalid knowledgeRevision')
    for key in ['upstream', 'documentation', 'requirementsEvidence']:
        if not d.get(key, '').startswith('https://'):
            errors.append(f'{CORE_SKILL}: {key} lacks an HTTPS evidence URL')
    for opt_url in ['officialReleasePage', 'releaseNotes', 'releaseUrl', 'apiChangelog', 'commerceDocumentation']:
        if d.get(opt_url) and not d[opt_url].startswith('https://'):
            errors.append(f'{CORE_SKILL}: {opt_url} lacks an HTTPS evidence URL')
    if d.get('sourceKind') == 'github':
        if not GITHUB_UPSTREAM_REPO_RE.fullmatch(d.get('upstream', '').strip()):
            errors.append(f'{CORE_SKILL}: github sourceKind requires `https://github.com/<owner>/<repo>` upstream')
        if not SHA40_RE.fullmatch(d.get('sourceCommit', '')):
            errors.append(f'{CORE_SKILL}: invalid sourceCommit')
        if d.get('sourceRef', '').removeprefix('v') != d.get('version'):
            errors.append(f'{CORE_SKILL}: sourceRef differs from baseline')
    for opt_ref in ['officialToolsGuide', 'sourceDeltaReference']:
        if d.get(opt_ref):
            local_ref(base, d[opt_ref], errors, base_res)
    contract_path = local_ref(base, d.get('contractReference', 'references/contract.md'), errors, base_res)
    if contract_path is not None:
        try:
            c = contract_path.read_text(encoding='utf-8')
        except (OSError, UnicodeError) as exc:
            errors.append(f'{CORE_SKILL}: unreadable contract: {exc}')
            c = ''
        if d.get('version') and f'`{d.get("version")}`' not in c:
            errors.append(f'{CORE_SKILL}: contract baseline differs from SOURCE.md')
        if 'TODO:' in c:
            errors.append(f'{CORE_SKILL}: contract contains unfinished TODO placeholder')
    for history in _collect_history_targets(base, d, errors, base_res):
        h_src = local_ref(base, os.path.relpath(history.parent / 'SOURCE.md', base_res), errors, base_res)
        if h_src is None:
            continue
        h = fields(h_src, errors)
        if h.get('version') != history.parent.name:
            errors.append(f'{CORE_SKILL}: historical folder/version mismatch')
        if h.get('version') == d.get('version'):
            errors.append(f'{CORE_SKILL}: history duplicates current version')
        if h.get('contractReference') != 'contract.md':
            errors.append(f'{CORE_SKILL}: historical source does not resolve its contract')
    return {
        'skill': CORE_SKILL,
        'product': d.get('product'),
        'edition': d.get('edition'),
        'documentationBaseline': d.get('version'),
        'observedLatest': d.get('latestVersion'),
        'checkedAt': d.get('lastChecked'),
        'knowledgeRevision': d.get('knowledgeRevision'),
    }


def inspect(root, diff_base=''):
    errors, warnings, stale_notices, records = [], [], [], []
    today = dt.datetime.now(dt.timezone.utc).date()
    router = root / 'halo-plugin-adaptation-contract'
    index_path = router / 'references/plugin-skill-index.md'
    try:
        index = index_path.read_text(encoding='utf-8')
    except (OSError, UnicodeError) as exc:
        return {'status': 'blocked', 'errors': [str(exc)], 'warnings': [], 'staleNotices': [], 'records': []}
    indexed = INDEX_ENTRY_RE.findall(index)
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
        base_res = os.path.realpath(base)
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
            if not SEMVER_EXACT_RE.fullmatch(d.get(key, '')):
                errors.append(f'{name}: {key} is not an exact stable release')
        if d.get('version') != d.get('latestVersion'):
            warnings.append(f'{name}: explanation baseline differs from observed latest; inspect target-specific evidence')
        _check_dates(name, d, errors, stale_notices, today)
        if not revision_number(d.get('knowledgeRevision', '')):
            errors.append(f'{name}: invalid knowledgeRevision')
        for key in ['documentation', 'requirementsEvidence', 'pluginIdEvidence', 'upstream']:
            if not d.get(key, '').startswith('https://'):
                errors.append(f'{name}: {key} lacks an HTTPS evidence URL')
        if d.get('sourceKind') == 'github':
            if not GITHUB_UPSTREAM_REPO_RE.fullmatch(d.get('upstream', '').strip()):
                errors.append(f'{name}: github sourceKind requires `https://github.com/<owner>/<repo>` upstream')
            if not SHA40_RE.fullmatch(d.get('sourceCommit', '')):
                errors.append(f'{name}: invalid sourceCommit')
            if d.get('sourceRef', '').removeprefix('v') != d.get('version'):
                errors.append(f'{name}: sourceRef differs from baseline')
        for alias in [pid] + [x.strip() for x in d.get('haloPluginAliases', '').split(',') if x.strip()]:
            if alias in aliases and aliases[alias] != name:
                errors.append(f'{name}: alias {alias} conflicts with {aliases[alias]}')
            aliases[alias] = name
        raw_surfaces = [x.strip() for x in d.get('surfaces', '').split(',') if x.strip()]
        if not raw_surfaces or any(not SURFACE_TOKEN_RE.fullmatch(s) for s in raw_surfaces):
            errors.append(f'{name}: invalid surfaces list')
        elif len(set(raw_surfaces)) != len(raw_surfaces):
            errors.append(f'{name}: duplicate token in surfaces')
        contract_path = local_ref(base, d.get('contractReference', 'references/contract.md'), errors, base_res)
        if contract_path is not None:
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
            if c and raw_surfaces:
                stripped_c = URL_RE.sub('', c)
                uncovered = [s for s in raw_surfaces if not _contract_covers_surface(s, stripped_c)]
                if uncovered:
                    errors.append(f'{name}: contract does not cover declared surface(s): {", ".join(uncovered)}')
        for history in _collect_history_targets(base, d, errors, base_res):
            h_src = local_ref(base, os.path.relpath(history.parent / 'SOURCE.md', base_res), errors, base_res)
            if h_src is None:
                continue
            h = fields(h_src, errors)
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
    core_record = check_core_contract(root, errors, warnings, stale_notices, today)
    check_readme_table(root, records, errors)
    if diff_base:
        errors.extend(revision_errors(root.resolve(), diff_base))
    result = {'status': 'blocked' if errors else 'warning' if warnings else 'passed',
              'scope': 'offline source/index/contract consistency only; upstream freshness and runtime untested',
              'errors': errors, 'warnings': warnings, 'staleNotices': stale_notices, 'records': records}
    if core_record is not None:
        result['coreRecord'] = core_record
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skills-root', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--diff-base', default='', help='Require a newer knowledgeRevision for contract edits')
    args = parser.parse_args()
    result = inspect(args.skills_root, args.diff_base)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
