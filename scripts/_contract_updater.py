"""Deterministic GitHub compare diff and contract-update Draft preparer for halo-plugin-skills."""
import datetime as dt
import importlib.util
import json
from pathlib import Path
import re
import urllib.parse

REPO_ROOT = Path(__file__).resolve().parents[1]
SAFE_REF_RE = re.compile(r'^[A-Za-z0-9._-]{1,128}$')
GITHUB_UPSTREAM_EXACT_RE = re.compile(
    r'^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$'
)
HEX_SHA40_RE = re.compile(r'^[0-9a-f]{40}$')
SEMVER_RE = re.compile(r'^(\d+)\.(\d+)\.(\d+)$')
FIELD_LINE_RE = re.compile(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$')

HIGH_SIGNAL_EXACT_NAMES = frozenset({
    'plugin.yaml',
    'settings.yaml',
    'reverseproxy.yaml',
    'extensions.yaml',
    'ext-definitions.yaml',
    'readme.md',
    'readme_zh.md',
    'card.css',
    'card.js',
    'theme.css',
})
HIGH_SIGNAL_CODE_TOKENS = (
    'finder',
    'router',
    'controller',
    'endpoint',
    'headprocessor',
    'tagprocessor',
    'processor',
    'contenthandler',
    'injector',
    'dialect',
    'handler',
    'cardadapter',
    'legacy',
)
HISTORY_DROP_KEYS = frozenset({
    'historyReference',
    'sourceSchemaVersion',
    'latestVersion',
    'knowledgeRevision',
    'contentReviewedAt',
    'reviewScope',
    'applicability',
})


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _parse_semver(ver: str):
    m = SEMVER_RE.fullmatch(str(ver or '').strip())
    return tuple(int(x) for x in m.groups()) if m else None


def is_test_path(path: str) -> bool:
    low = str(path or '').replace('\\', '/').lower()
    parts = [seg for seg in low.split('/') if seg]
    if any(seg in {'__test__', '__tests__', 'tests'} for seg in parts):
        return True
    if '/src/test/' in f'/{low}':
        return True
    fname = parts[-1] if parts else ''
    return bool(
        re.search(r'(?:\.(?:test|spec)\.[a-z0-9]+|(?:tests?)\.(?:java|kt)|_test\.py)$', fname)
        or (fname.startswith('test_') and fname.endswith('.py'))
    )


def is_high_signal_diff_path(path: str) -> bool:
    """Return True if a changed upstream path belongs to theme-facing or manifest surfaces."""
    raw = str(path or '').strip()
    if not raw or is_test_path(raw):
        return False
    p = raw.replace('\\', '/').lstrip('/')
    low = p.lower()
    fname = low.rsplit('/', 1)[-1]
    if fname in HIGH_SIGNAL_EXACT_NAMES:
        return True
    if fname.startswith('role-template') and fname.endswith(('.yaml', '.yml')):
        return True
    if low.startswith(('docs/', 'dev/')) and low.endswith('.md'):
        return True
    if low.startswith('api-docs/') and low.endswith(('.json', '.yaml', '.yml')):
        return True
    if low.endswith(('.java', '.kt')) and any(tok in fname for tok in HIGH_SIGNAL_CODE_TOKENS):
        return True
    if (low.startswith('templates/') or '/templates/' in f'/{low}') and low.endswith('.html'):
        return True
    if '/static/' in f'/{low}' and low.endswith(('.css', '.js', '.mjs')):
        return True
    if low.startswith(('frontstage/', 'mini-player/', 'ui/src/editor/')):
        return True
    return False


def fetch_github_compare(
    upstream: str,
    base_ref: str,
    head_ref: str,
    *,
    http_safe=None,
    gh_token: str | None = None,
    timeout: int = 15,
) -> dict:
    """Query GitHub Compare API for high-signal contract file diffs; never raises on HTTP error."""
    m = GITHUB_UPSTREAM_EXACT_RE.fullmatch(str(upstream or '').strip())
    if not m:
        raise ValueError(f'Invalid GitHub upstream URL: {upstream!r}')
    owner, repo = m.group(1), m.group(2)
    base_s = str(base_ref or '').strip()
    head_s = str(head_ref or '').strip()
    if (
        not SAFE_REF_RE.fullmatch(base_s)
        or not SAFE_REF_RE.fullmatch(head_s)
        or base_s.startswith('-')
        or head_s.startswith('-')
    ):
        raise ValueError(f'Invalid GitHub compare refs: {base_ref!r} -> {head_ref!r}')

    compare_url = f'https://github.com/{owner}/{repo}/compare/{base_s}...{head_s}'
    api_url = (
        f'https://api.github.com/repos/{owner}/{repo}/compare/'
        f'{urllib.parse.quote(base_s, safe="._-")}...{urllib.parse.quote(head_s, safe="._-")}'
    )
    if http_safe is None:
        http_safe = _load_module(
            'halo_skills_http_safe',
            REPO_ROOT / 'skills/halo-plugin-skill-creator/scripts/_http_safe.py',
        )

    try:
        _, body = http_safe.http_get(
            api_url,
            gh_token=gh_token,
            accept='application/vnd.github+json',
            allowed_hosts={'api.github.com'},
            timeout=timeout,
        )
        data = json.loads(body)
        raw_files = data.get('files') if isinstance(data, dict) else []
        if not isinstance(raw_files, list):
            raw_files = []
        matched = []
        for entry in raw_files:
            if not isinstance(entry, dict):
                continue
            fname = str(entry.get('filename') or '')
            prev = str(entry.get('previous_filename') or '')
            if is_high_signal_diff_path(fname) or (prev and is_high_signal_diff_path(prev)):
                matched.append({
                    'status': str(entry.get('status') or 'modified'),
                    'filename': fname,
                    'previousFilename': prev,
                })
        return {
            'compareUrl': compare_url,
            'totalCommits': int(data.get('total_commits') or 0) if isinstance(data, dict) else 0,
            'totalChangedFiles': len(raw_files),
            'highSignalFiles': matched[:20],
            'truncated': len(matched) > 20,
            'compareError': None,
        }
    except Exception as exc:
        return {
            'compareUrl': compare_url,
            'totalCommits': None,
            'totalChangedFiles': None,
            'highSignalFiles': [],
            'truncated': False,
            'compareError': str(exc)[:200],
        }


def _rewrite_source_lines(
    raw_text: str,
    updates: dict[str, str],
    *,
    insert_after: dict[str, tuple[str, str]] | None = None,
    drop_keys: frozenset[str] = frozenset(),
    footer_line: str | None = None,
) -> str:
    lines = raw_text.splitlines()
    out = []
    seen = set()
    body_end = len(lines)
    for idx, line in enumerate(lines):
        if line.startswith('`version` is the explanation baseline') or line.startswith('Historical source snapshot'):
            body_end = idx
            break

    for line in lines[:body_end]:
        m = FIELD_LINE_RE.match(line)
        if m:
            key = m.group(1)
            if key in drop_keys:
                continue
            val = updates.get(key, m.group(2))
            out.append(f'{key}: {val}')
            seen.add(key)
            if insert_after and key in insert_after:
                ins_k, ins_v = insert_after[key]
                if ins_k not in seen and not any(FIELD_LINE_RE.match(l) and FIELD_LINE_RE.match(l).group(1) == ins_k for l in lines[:body_end]):
                    out.append(f'{ins_k}: {ins_v}')
                    seen.add(ins_k)
        else:
            out.append(line)

    for k, v in updates.items():
        if k not in seen and k not in drop_keys:
            out.append(f'{k}: {v}')
            seen.add(k)

    while out and not out[-1].strip():
        out.pop()
    if footer_line is not None:
        out.extend(['', footer_line])
    elif body_end < len(lines):
        out.append('')
        out.extend(lines[body_end:])
    return '\n'.join(out) + '\n'


def _resolve_updated_doc(old_doc: str, old_commit: str, new_commit: str, probe: dict) -> str:
    cand_doc = str(probe.get('documentationUrl') or '').strip()
    if probe.get('sourceKind') == 'github' and old_commit and new_commit:
        needle = f'/blob/{old_commit}/'
        if needle in old_doc:
            rel_part = old_doc.split(needle, 1)[1].split('#', 1)[0]
            docs_list = (probe.get('keyFilesToReview') or {}).get('docs') or []
            if not docs_list or rel_part in docs_list:
                return old_doc.replace(needle, f'/blob/{new_commit}/', 1)
            if cand_doc.startswith('https://'):
                return cand_doc
            return old_doc.replace(needle, f'/blob/{new_commit}/', 1)
    if old_doc.startswith('https://'):
        return old_doc
    if cand_doc.startswith('https://'):
        return cand_doc
    raise ValueError('Could not resolve HTTPS documentation URL')


def _build_todo_banner(old_ver: str, new_ver: str, compare_info: dict | None, release_notes: str) -> list[str]:
    lines = [
        f'> TODO: 请核查 `{old_ver}` → `{new_ver}` 上游固定源码／发行说明变更，补全本契约（旧基线快照已归档至 [history/{old_ver}/contract.md](history/{old_ver}/contract.md)）后移除本提示。',
    ]
    ref_link = (compare_info or {}).get('compareUrl') or release_notes
    if ref_link:
        lines.append(f'> - 变更参照：{ref_link}')
    diffs = (compare_info or {}).get('highSignalFiles') or []
    if diffs:
        sample = ', '.join(f'`{d["filename"]}`' for d in diffs[:10])
        more = f' 等 {len(diffs)} 个' if len(diffs) > 10 else ''
        lines.append(f'> - 待核查主题切面文件：{sample}{more}')
    return lines


def _replace_version_tokens(text: str, old_ref: str, new_ref: str, old_ver: str, new_ver: str) -> str:
    tokens = [t for t in (old_ref, old_ver) if t]
    if not tokens:
        return text
    ordered = sorted(set(tokens), key=len, reverse=True)
    pat = re.compile(r'(?<![0-9A-Za-z._-])(?:' + '|'.join(re.escape(t) for t in ordered) + r')(?![0-9A-Za-z._-])')
    return pat.sub(lambda m: new_ref if (old_ref and m.group(0) == old_ref) else new_ver, text)


def prepare_contract_update(
    skills_root: Path,
    skill_name: str,
    probe: dict,
    *,
    date_str: str = '',
    compare_info: dict | None = None,
    dry_run: bool = False,
) -> dict:
    """Archive old baseline to references/history/<oldVer>/ and prepare Draft PR contract updates."""
    sroot = skills_root.resolve()
    skill_dir = sroot / skill_name
    src_path = skill_dir / 'SOURCE.md'
    contract_path = skill_dir / 'references/contract.md'
    if not src_path.is_file() or not contract_path.is_file():
        raise FileNotFoundError(f'Missing SOURCE.md or contract.md in {skill_dir}')

    old_src_text = src_path.read_text(encoding='utf-8')
    old_contract_text = contract_path.read_text(encoding='utf-8')
    old_fields = {m.group(1): m.group(2) for line in old_src_text.splitlines() if (m := FIELD_LINE_RE.match(line))}

    old_ver = old_fields.get('version', '').strip()
    pid = old_fields.get('haloPluginId', '').strip()
    old_commit = old_fields.get('sourceCommit', '').strip()
    old_ref = old_fields.get('sourceRef', '').strip()
    old_req = old_fields.get('requiresHalo', '').strip()
    source_kind = old_fields.get('sourceKind', '').strip()
    effective_kind = str(probe.get('sourceKind') or source_kind).strip()
    old_doc = old_fields.get('documentation', '').strip()
    old_pid_ev = old_fields.get('pluginIdEvidence', '').strip()

    new_ver = str(probe.get('version') or '').strip()
    old_t, new_t = _parse_semver(old_ver), _parse_semver(new_ver)
    if not old_t or not new_t or new_t <= old_t:
        raise ValueError(f'Target version {new_ver!r} must be strictly newer than baseline {old_ver!r}')

    history_dir = skill_dir / 'references/history' / old_ver
    if history_dir.exists():
        raise FileExistsError(f'Historical snapshot directory already exists: {history_dir}')

    today = date_str.strip() or dt.datetime.now(dt.timezone.utc).date().isoformat()
    old_rev = old_fields.get('knowledgeRevision', '').strip()
    if old_rev.startswith(f'{today}.') and old_rev.split('.', 1)[1].isdigit():
        next_rev = f'{today}.{int(old_rev.split(".", 1)[1]) + 1}'
    else:
        next_rev = f'{today}.1'

    new_release_notes = str(probe.get('releaseNotesUrl') or '').strip()
    if not new_release_notes.startswith('https://'):
        raise ValueError(f'Missing HTTPS releaseNotesUrl for {skill_name} {new_ver}')

    if effective_kind == 'github':
        new_commit = str(probe.get('sourceCommit') or '').strip()
        new_ref = str(probe.get('sourceRef') or '').strip()
        new_req = str(probe.get('requiresHalo') or '').strip()
        new_req_ev = str(probe.get('manifestUrl') or '').strip()
        if not HEX_SHA40_RE.fullmatch(new_commit):
            raise ValueError(f'Invalid 40-char sourceCommit for {skill_name}: {new_commit!r}')
        if new_ref.removeprefix('v') != new_ver:
            raise ValueError(f'sourceRef {new_ref!r} does not match version {new_ver!r}')
        if not new_req_ev.startswith('https://') or not new_req:
            raise ValueError(f'Missing pinned plugin.yaml or requiresHalo for {skill_name} {new_ver}')
        new_pid_ev = new_req_ev
        old_ver_src = old_fields.get('versionSource', '')
        replaced_ver_src = _replace_version_tokens(old_ver_src, old_ref, new_ref, old_ver, new_ver)
        if old_ver_src and replaced_ver_src != old_ver_src:
            new_ver_src = replaced_ver_src
        else:
            new_ver_src = f'upstream stable tag {new_ref}; fixed manifest and theme-facing source reviewed separately'
    elif effective_kind == 'official-distribution':
        new_commit = ''
        new_ref = new_ver
        new_req = str(probe.get('requiresHalo') or old_req).strip()
        new_req_ev = str(probe.get('requirementsEvidenceUrl') or new_release_notes).strip()
        if not new_req or not new_req_ev.startswith('https://'):
            raise ValueError(f'Missing requiresHalo or requirementsEvidence for {skill_name}')
        new_pid_ev = old_pid_ev if old_pid_ev.startswith('https://') else new_req_ev
        old_ver_src = old_fields.get('versionSource', '')
        replaced_ver_src = _replace_version_tokens(old_ver_src, '', '', old_ver, new_ver)
        if old_ver_src and replaced_ver_src != old_ver_src:
            new_ver_src = replaced_ver_src
        else:
            new_ver_src = f'Halo Store stable release {new_ver}; official theme guide reviewed separately'
    else:
        raise ValueError(f'Unsupported sourceKind for contract update: {effective_kind!r}')

    new_doc = _resolve_updated_doc(old_doc, old_commit, new_commit, probe)

    # Prepare file payloads BEFORE writing anything
    hist_source_text = _rewrite_source_lines(
        old_src_text,
        {'contractReference': 'contract.md'},
        drop_keys=HISTORY_DROP_KEYS,
        footer_line=(
            f'Historical source snapshot archived on {today} when preparing update to {new_ver}. '
            f'`lastChecked` preserves the prior source-check date.'
        ),
    )
    hist_contract_text = old_contract_text.replace('[SOURCE.md](../SOURCE.md)', '[SOURCE.md](SOURCE.md)')

    top_updates = {
        'version': new_ver,
        'latestVersion': new_ver,
        'versionSource': new_ver_src,
        'documentation': new_doc,
        'releaseNotes': new_release_notes,
        'lastChecked': today,
        'contentReviewedAt': today,
        'knowledgeRevision': next_rev,
        'historyReference': f'references/history/{old_ver}/contract.md',
        'latestRequiresHalo': new_req,
        'requiresHalo': new_req,
        'requirementsEvidence': new_req_ev,
        'pluginIdEvidence': new_pid_ev,
    }
    if effective_kind != source_kind:
        top_updates['sourceKind'] = effective_kind
    if effective_kind == 'github':
        top_updates['sourceRef'] = new_ref
        top_updates['sourceCommit'] = new_commit

    top_source_text = _rewrite_source_lines(
        old_src_text,
        top_updates,
        insert_after={'contractReference': ('historyReference', f'references/history/{old_ver}/contract.md')},
    )

    c_lines = old_contract_text.splitlines()
    new_c_lines = []
    banner_inserted = False
    for line in c_lines:
        updated_line = line.replace(
            f'| Documentation baseline | `{old_ver}` |',
            f'| Documentation baseline | `{new_ver}` |',
        ).replace(
            f'| Baseline Halo requirement | `{old_req}` |',
            f'| Baseline Halo requirement | `{new_req}` |',
        )
        new_c_lines.append(updated_line)
        if not banner_inserted and line.startswith('# '):
            new_c_lines.extend(['', *_build_todo_banner(old_ver, new_ver, compare_info, new_release_notes)])
            banner_inserted = True
    if not banner_inserted:
        new_c_lines = [*_build_todo_banner(old_ver, new_ver, compare_info, new_release_notes), '', *new_c_lines]
    new_contract_text = '\n'.join(new_c_lines) + '\n'

    router_dir = sroot / 'halo-plugin-adaptation-contract'
    index_path = router_dir / 'references/plugin-skill-index.md'
    updated_index = None
    if index_path.is_file():
        idx_lines = index_path.read_text(encoding='utf-8').splitlines()
        row_prefix = f'| `{pid}` | [{skill_name}](../../{skill_name}/SOURCE.md) | '
        for i, line in enumerate(idx_lines):
            if line.startswith(row_prefix):
                suffix = (
                    f' · [{new_ver} 发行说明]({new_release_notes})'
                    if (effective_kind == 'official-distribution' or '发行说明](' in line)
                    else ''
                )
                idx_lines[i] = f'{row_prefix}[主文档]({new_doc}){suffix} |'
                break
        updated_index = '\n'.join(idx_lines) + '\n'

    router_src_path = router_dir / 'SOURCE.md'
    updated_router_src = None
    if router_src_path.is_file():
        rtxt = router_src_path.read_text(encoding='utf-8')
        updated_router_src = re.sub(r'^lastChecked:\s*\S+', f'lastChecked: {today}', rtxt, flags=re.M)

    readme_path = sroot.parent / 'README.md'
    updated_readme = None
    if readme_path.is_file():
        r_lines = readme_path.read_text(encoding='utf-8').splitlines()
        checker = _load_module('halo_contract_checker_updater', router_dir / 'scripts/check-halo-contracts.py')
        span = checker.find_readme_baseline_table(r_lines)
        if span['heading_idx'] is not None:
            if span['table_error']:
                raise ValueError(span['table_error'])
            for i in range(span['data_start'], span['data_end']):
                rm = checker.README_ROW_RE.match(r_lines[i])
                if rm and rm.group(2) == skill_name:
                    r_lines[i] = f'| `{pid}` | `skills/{skill_name}` | `{new_ver}` | `{new_req}` | `{rm.group(5)}` |'
                    break
            updated_readme = '\n'.join(r_lines) + '\n'

    # Commit all file writes atomically after validation
    if not dry_run:
        history_dir.mkdir(parents=True, exist_ok=True)
        (history_dir / 'SOURCE.md').write_text(hist_source_text, encoding='utf-8')
        (history_dir / 'contract.md').write_text(hist_contract_text, encoding='utf-8')
        src_path.write_text(top_source_text, encoding='utf-8')
        contract_path.write_text(new_contract_text, encoding='utf-8')
        if updated_index is not None:
            index_path.write_text(updated_index, encoding='utf-8')
        if updated_router_src is not None:
            router_src_path.write_text(updated_router_src, encoding='utf-8')
        if updated_readme is not None:
            readme_path.write_text(updated_readme, encoding='utf-8')

    return {
        'status': 'updated_draft',
        'skill': skill_name,
        'pluginId': pid,
        'oldVersion': old_ver,
        'version': new_ver,
        'requiresHalo': new_req,
        'historyDir': str(history_dir),
        'hasTodoInContract': True,
        'compareUrl': (compare_info or {}).get('compareUrl'),
    }
