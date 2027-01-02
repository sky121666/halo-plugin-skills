#!/usr/bin/env python3
"""Offline scanner for @halo-contract stamps in Halo theme source files."""
import argparse
import importlib.util
import json
import os
import re
from pathlib import Path

def _load_local(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


matrix_reader = _load_local('theme_matrix', '_theme_matrix.py')
surface_reader = _load_local('theme_surfaces', '_theme_surfaces.py')

SCAN_EXTENSIONS = {
    '.html', '.htm', '.css', '.scss', '.sass', '.less',
    '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.vue', '.svelte',
}
SKIP_DIRS = {
    '.git', 'node_modules', 'dist', 'build', 'out', 'target',
    '.gradle', '.next', '.nuxt', '.turbo', 'vendor', '__pycache__', 'output', 'coverage',
}

THYMELEAF_STAMP_RE = re.compile(r'<!--/\*\s*@halo-contract\s+([\s\S]*?)\*/-->')
BLOCK_STAMP_RE = re.compile(r'(?<!<!--)/\*\s*@halo-contract\s+([\s\S]*?)\*/(?!->)')
PLAIN_HTML_STAMP_RE = re.compile(r'<!--(?!/\*)\s*@halo-contract\s+([\s\S]*?)-->')
KV_RE = re.compile(r'([A-Za-z][A-Za-z0-9_-]*)=([^\s*/]+)')
SEMVER_RE = re.compile(r'^(\d+)\.(\d+)\.(\d+)$')
FIELD_LINE_RE = re.compile(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', re.M)
PLUGIN_HINT_RE = re.compile(r"""pluginFinder\.available\(\s*['"]([\w.-]+)['"]\s*\)|/plugins/([\w.-]+)/assets/""")
NCM_CARD_RE = re.compile(r'\bdata-(?:ncm|music)-card\b')
NATIVE_CONTRACT_RE = re.compile(r'<!--\s*(plugin-contract\s*:.*?)-->', re.S)
EXCLUDED_SKILLS = frozenset({'halo-plugin-adaptation-contract', 'halo-plugin-dev', 'halo-plugin-skill-creator'})


def parse_semver(ver):
    m = SEMVER_RE.fullmatch(ver or '')
    return tuple(int(x) for x in m.groups()) if m else None


def load_skill_baselines(skills_root):
    by_id = {}
    alias_to_id = {}
    try:
        with os.scandir(skills_root) as it:
            entries = sorted(it, key=lambda e: e.name)
    except OSError:
        return by_id, alias_to_id
    for entry in entries:
        sname = entry.name
        if not sname.startswith('halo-plugin-') or sname in EXCLUDED_SKILLS or not entry.is_dir():
            continue
        src_path = os.path.join(entry.path, 'SOURCE.md')
        try:
            with open(src_path, 'rb') as fh:
                text = fh.read().decode('utf-8', errors='replace')
        except OSError:
            continue
        data = dict(FIELD_LINE_RE.findall(text))
        pid = data.get('haloPluginId')
        if not pid:
            continue
        surfaces = [s.strip() for s in data.get('surfaces', '').split(',') if s.strip()]
        history_versions = []
        hist_dir = os.path.join(entry.path, 'references', 'history')
        try:
            with os.scandir(hist_dir) as hit:
                history_versions = sorted(h.name for h in hit if h.is_dir(follow_symlinks=False))
        except OSError:
            pass
        record = {
            'skill': sname,
            'pluginId': pid,
            'baselineVersion': data.get('version', ''),
            'observedLatest': data.get('latestVersion', ''),
            'knowledgeRevision': data.get('knowledgeRevision'),
            'requiresHalo': data.get('requiresHalo', ''),
            'surfaces': surfaces,
            'historyVersions': history_versions,
        }
        by_id[pid] = record
        alias_to_id[pid] = pid
        for alias in [a.strip() for a in data.get('haloPluginAliases', '').split(',') if a.strip()]:
            alias_to_id.setdefault(alias, pid)
    return by_id, alias_to_id


def extract_stamps(text, rel_path):
    if '@halo-contract' not in text:
        return []
    found = []
    for style, pattern in (
        ('thymeleaf', THYMELEAF_STAMP_RE),
        ('block', BLOCK_STAMP_RE),
        ('html-comment', PLAIN_HTML_STAMP_RE),
    ):
        for m in pattern.finditer(text):
            line = text.count('\n', 0, m.start()) + 1
            kv = dict(KV_RE.findall(m.group(1)))
            found.append({
                'file': rel_path,
                'line': line,
                'commentStyle': style,
                'raw': m.group(0).strip(),
                'fields': kv,
            })
    found.sort(key=lambda item: item['line'])
    return found


def inspect_source(text, path, aliases, observed, native, errors):
    # A literal reference is a hint, never evidence of a version or a successful test.
    ids = set()
    if 'pluginFinder.available' in text or '/plugins/' in text:
        for a, b in PLUGIN_HINT_RE.findall(text):
            ids.add(a or b)
    if '<halo:comment' in text:
        ids.add('PluginCommentWidget')
    if '--halo-hyperlink-card-' in text:
        ids.add('editor-hyperlink-card')
    if 'shiki-code' in text:
        ids.add('shiki')
    for name in ('vote', 'lottery'):
        if f'{name}-card' in text or f'{name}-block' in text:
            ids.add(name)
    if 'data-' in text and NCM_CARD_RE.search(text):
        ids.add('plugin-ncm')
    for pid in sorted(ids):
        observed.setdefault(aliases.get(pid, pid), set()).add(path)
    if not path.endswith(('.html', '.htm')) or 'plugin-contract' not in text:
        return
    for match in NATIVE_CONTRACT_RE.finditer(text):
        fields = dict((k.strip(), v.strip()) for k, _, v in
                      (part.partition(':') for part in match[1].split(';')))
        pid = fields.get('plugin-contract')
        version = fields.get('contract-version')
        if not pid or not parse_semver(version):
            errors.append(f'{path}: invalid plugin-contract marker')
            continue
        native.append(dict(file=path, plugin=aliases.get(pid, pid), surface=fields.get('surface'), contract=version))


surface_key = surface_reader.surface_key


def coverage_report(matrix, stamps, observed, native, by_id, errors):
    rows = [r for r in matrix if r['scope'] == 'current']
    declared = {}
    for row in rows:
        key = surface_key(row['plugin'], row['surface'])
        entry = declared.setdefault(key, {'versions': {}, 'hosts': set()})
        entry['hosts'].update(row['hosts'])
        if row['contract']:
            entry['versions'].setdefault(row['contract'], row['source'])
    for (pid, surface), entry in declared.items():
        if len(entry['versions']) > 1:
            details = ', '.join(f'{source}={version}' for version, source in entry['versions'].items())
            errors.append(f'conflicting matrix versions for {pid}/{surface}: {details}')

    marked = {}
    for marker in native:
        key = surface_key(marker['plugin'], marker['surface'])
        entry = declared.get(key)
        if entry and ((entry['versions'] and marker['contract'] not in entry['versions']) or
                      (entry['hosts'] and marker['file'] not in entry['hosts'])):
            errors.append(f'{marker["file"]}: plugin-contract disagrees with matrix for {key}')
        elif not entry and rows and marker['surface']:
            errors.append(f'{marker["file"]}: missing matrix row for {key}')
        marked.setdefault(key, set()).add(marker['file'])
    mapped = {surface_key(r['plugin'], r['surface']) for r in rows if 'mapping' in r}
    stamped = set()
    for item in stamps:
        if 'plugin' not in item:
            continue
        for surface in item['surfaces']:
            key = surface_key(item['plugin'], surface)
            stamped.add(key)
            entry = declared.get(key)
            # Mapped interfaces have already been checked within the selected files.
            if key not in mapped and entry and entry['versions'] and item['contract'] not in entry['versions']:
                errors.append(f'{item["file"]}: shared stamp disagrees with matrix for {key}')
    for row in rows:
        key = surface_key(row['plugin'], row['surface'])
        row['missingHosts'] = sorted(set(row['hosts']) - marked.get(key, set()))
    shared = {pid for pid, _ in stamped}
    matrix_ids = {pid for pid, _ in declared}
    gaps = {surface_key(r['plugin'], r['surface']) for r in rows if r.get('mapping', {}).get('missingInterfaces')}
    missing_surfaces = sorted((declared.keys() - mapped - stamped) | gaps)
    expected = matrix_ids | set(observed) | {m['plugin'] for m in native} | shared
    indexed = shared & by_id.keys()
    missing = expected - shared
    incomplete = (missing or missing_surfaces or shared - indexed or any(r['missingHosts'] for r in rows)
                  or (matrix_ids and expected - matrix_ids))
    status = 'no-coverage' if not indexed else 'partial' if incomplete else 'complete'
    return dict(status=status, observedPlugins=sorted(expected), indexedStamps=sorted(indexed),
                mappedCount=len(mapped), declaredCount=len(declared),
                unmapped=[dict(plugin=pid, surface=surface) for pid, surface in sorted(declared.keys() - mapped)],
                missingSurfaces=[dict(plugin=pid, surface=surface) for pid, surface in missing_surfaces],
                missingStamps=sorted(missing), unindexedPlugins=sorted(expected - by_id.keys()),
                missingMatrix=sorted(expected - matrix_ids), nativeMarkerCount=len(native),
                sourceHints={pid: sorted(paths) for pid, paths in sorted(observed.items())})


def scan_theme(theme_dir, skills_root, theme_revision=None, *, _baselines=None):
    errors, warnings, stamps, upgrades = [], [], [], []
    if not theme_dir.is_dir():
        return {
            'status': 'blocked',
            'errors': [f'theme directory not found: {theme_dir}'],
            'warnings': [],
            'summary': {},
            'stamps': [],
            'upgrades': [],
        }
    if _baselines is not None:
        by_id, alias_to_id = _baselines
    else:
        by_id, alias_to_id = load_skill_baselines(skills_root) if skills_root.is_dir() else ({}, {})
    alias_to_id = matrix_reader.theme_aliases(theme_dir, alias_to_id, errors)
    matrix = matrix_reader.load(theme_dir, by_id, alias_to_id, errors, theme_revision)
    bindings, checks = surface_reader.load(theme_dir, matrix, alias_to_id, by_id, errors)
    wanted = {p for item, _, hosts in bindings.values() for p in hosts | item.get('sources', {}).keys()}
    sources = {}
    manifest = theme_dir / 'theme.yaml'
    if 'theme.yaml' in wanted and manifest.is_file() and not manifest.is_symlink():
        sources['theme.yaml'] = manifest.read_text(encoding='utf-8')
    observed, native = {}, []
    scanned_files = 0

    def _iter_theme_files(dir_str, rel_prefix):
        try:
            with os.scandir(dir_str) as it:
                entries = sorted(it, key=lambda e: e.name)
        except OSError:
            return
        subdirs = []
        for entry in entries:
            name = entry.name
            is_link = entry.is_symlink()
            if not is_link and entry.is_dir(follow_symlinks=False):
                if name not in SKIP_DIRS and not name.startswith('.'):
                    subdirs.append((entry.path, f'{rel_prefix}/{name}' if rel_prefix else name))
                continue
            if is_link or '.test.' in name:
                continue
            dot = name.rfind('.')
            ext = name[dot:].lower() if dot > 0 else ''
            if ext not in SCAN_EXTENSIONS:
                continue
            rel_path = f'{rel_prefix}/{name}' if rel_prefix else name
            if rel_path.startswith(('templates/assets/', 'scripts/', 'tests/')):
                continue
            yield entry.path, rel_path, ext
        for sub_path, sub_rel in subdirs:
            yield from _iter_theme_files(sub_path, sub_rel)

    for fpath_str, rel_path, ext in _iter_theme_files(str(theme_dir), ''):
        scanned_files += 1
        with open(fpath_str, 'rb') as fh:
            text = fh.read().decode('utf-8', errors='replace')
        if rel_path in wanted:
            sources[rel_path] = text
        inspect_source(text, rel_path, alias_to_id, observed, native, errors)
        for item in extract_stamps(text, rel_path):
                kv = item['fields']
                loc = f"{rel_path}:{item['line']}"
                if ext in {'.html', '.htm'} and item['commentStyle'] == 'html-comment':
                    warnings.append(
                        f'{loc}: uses plain HTML comment; prefer <!--/* @halo-contract ... */--> so Thymeleaf strips it at render time'
                    )
                raw_plugin = kv.get('plugin', '').strip()
                raw_surface = kv.get('surface', '').strip()
                raw_contract = kv.get('contract', '').strip()

                surfaces = [s.strip() for s in raw_surface.split(',') if s.strip()]
                if not raw_plugin or not surfaces or 'custom:' in surfaces or not raw_contract:
                    errors.append(f'{loc}: stamp requires plugin=<id> surface=<s1,s2> contract=<X.Y.Z>')
                    stamps.append({**item, 'status': 'invalid'})
                    continue

                ver_tuple = parse_semver(raw_contract)
                if not ver_tuple:
                    errors.append(f'{loc}: invalid contract="{raw_contract}" (expected exact X.Y.Z, never latest)')
                    stamps.append({**item, 'status': 'invalid'})
                    continue

                canonical_id = alias_to_id.get(raw_plugin, raw_plugin)
                if canonical_id != raw_plugin:
                    warnings.append(f'{loc}: plugin="{raw_plugin}" is an alias; use canonical "{canonical_id}"')

                if canonical_id not in by_id:
                    if by_id:
                        warnings.append(f'{loc}: plugin="{raw_plugin}" is not in the active shared skill index')
                    stamps.append({
                        'file': rel_path,
                        'line': item['line'],
                        'commentStyle': item['commentStyle'],
                        'plugin': canonical_id,
                        'surfaces': surfaces,
                        'contract': raw_contract,
                        'status': 'unindexed-plugin',
                    })
                    continue

                meta = by_id[canonical_id]
                known_surfaces = set(meta['surfaces'])
                for s in surfaces:
                    if s.startswith('custom:'):
                        continue
                    if known_surfaces and s not in known_surfaces:
                        warnings.append(
                            f'{loc}: surface "{s}" not listed in {meta["skill"]}/SOURCE.md ({", ".join(meta["surfaces"])})'
                        )

                base_ver = meta['baselineVersion']
                base_tuple = parse_semver(base_ver)
                if base_tuple is None:
                    status = 'version-unknown'
                    warnings.append(
                        f'{loc}: {meta["skill"]} baselineVersion {base_ver!r} is not a valid X.Y.Z semver'
                    )
                elif ver_tuple < base_tuple:
                    status = 'upgrade-available'
                    upgrades.append({
                        'file': rel_path,
                        'line': item['line'],
                        'plugin': canonical_id,
                        'skill': meta['skill'],
                        'surfaces': surfaces,
                        'fromContract': raw_contract,
                        'toBaseline': base_ver,
                        'requiresHalo': meta['requiresHalo'],
                        'historySnapshotExists': raw_contract in meta['historyVersions'],
                    })
                elif base_tuple and ver_tuple > base_tuple:
                    status = 'ahead-of-baseline'
                    warnings.append(
                        f'{loc}: contract {raw_contract} is newer than {meta["skill"]} baseline {base_ver}'
                    )
                else:
                    status = 'up-to-date'

                stamps.append({
                    'file': rel_path,
                    'line': item['line'],
                    'commentStyle': item['commentStyle'],
                    'plugin': canonical_id,
                    'skill': meta['skill'],
                    'surfaces': surfaces,
                    'contract': raw_contract,
                    'skillBaseline': base_ver,
                    'status': status,
                })

    surface_reader.bind(bindings, checks, sources, stamps, native, errors)
    coverage = coverage_report(matrix, stamps, observed, native, by_id, errors)
    for r in matrix:
        state = r.get('mapping', {}).get('checkStatus')
        if state in ('failed', 'stale'):
            warnings.append(f'{r["plugin"]}/{r["surface"]}: supplemental check {state}')
    active = [r for r in matrix if r['scope'] == 'current']
    summary = {
        'matrixSurfaces': len(active),
        'supplementalCounts': {s: sum(r.get('mapping', {}).get('checkStatus', 'none') == s for r in active)
                               for s in ('matched', 'none', 'stale', 'failed')},
        'matrixUpgradeCount': sum(r['baselineStatus'] == 'upgrade-available' for r in active),
        'evidenceCounts': {status: sum(r['evidenceStatus'] == status for r in active)
                           for status in ('same-version', 'different-version', 'unlinked', 'declared-only',
                                          'fixture-only', 'invalid')},
        'scannedFiles': scanned_files,
        'totalStamps': len(stamps),
        'upToDateCount': sum(1 for s in stamps if s.get('status') == 'up-to-date'),
        'upgradeAvailableCount': len(upgrades),
        'errorCount': len(errors),
        'warningCount': len(warnings),
    }
    overall = coverage['status']
    if errors:
        overall = 'blocked'
    elif overall == 'complete':
        overall = 'upgrade-available' if upgrades or summary['matrixUpgradeCount'] else 'warning' if warnings else 'passed'
    return {
        'status': overall,
        'coverage': coverage,
        'matrix': matrix,
        'supplementalChecks': checks,
        'regressionPlan': surface_reader.regression_plan(matrix, stamps, by_id),
        'versionReview': surface_reader.version_review(active),
        'summary': summary,
        'upgrades': upgrades,
        'stamps': stamps,
        'warnings': warnings,
        'errors': errors,
    }


def scan_themes(themes, skills_root):
    """Project only portable theme names and observed interfaces into the reverse index."""
    reports, impact = {}, {}
    baselines = load_skill_baselines(skills_root) if skills_root.is_dir() else ({}, {})
    for theme in themes:
        name = theme.name
        if name in reports:
            raise ValueError(f'duplicate theme directory name: {name}')
        report = scan_theme(theme, skills_root, _baselines=baselines)
        reports[name] = report
        for pid in report.get('coverage', {}).get('observedPlugins', []):
            rows = [r for r in report['matrix'] if r['plugin'] == pid and r['scope'] == 'current']
            stamps = [s for s in report['stamps'] if s.get('plugin') == pid]
            impact.setdefault(pid, []).append({
                'theme': name,
                'surfaces': sorted({s for item in stamps for s in item['surfaces']} | {r['surface'] for r in rows}),
                'contracts': sorted({r['contract'] for r in rows + stamps if r['contract']}),
                'upgradeAvailable': any(r['baselineStatus'] == 'upgrade-available' for r in rows)
                                    or any(s['status'] == 'upgrade-available' for s in stamps),
                'hasSharedStamp': bool(stamps),
                'interfaces': sorted({i for r in rows for i in r.get('mapping', {}).get('interfaces', [])}),
                'missingSurfaces': [s['surface'] for s in report['coverage']['missingSurfaces'] if s['plugin'] == pid],
                'registered': pid not in report['coverage']['unindexedPlugins'],
            })
    return {'themes': reports, 'impactByPlugin': impact}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--theme-dir', type=Path, required=True, action='append', help='Theme root (repeat for reverse index)')
    parser.add_argument('--skills-root', type=Path, default=Path(__file__).resolve().parents[2],
                        help='Path to skills root containing halo-plugin-* directories')
    parser.add_argument('--theme-revision', help='Exact theme build identifier in test records')
    parser.add_argument('--require-coverage', action='store_true', help='Exit 1 on partial or absent coverage')
    parser.add_argument('--require-mapping', action='store_true', help='Require verified source bindings for every current scene')
    parser.add_argument('--require-checks', action='store_true', help='Require current bindings and matching supplemental checks')
    parser.add_argument('--regression-markdown', action='store_true', help='Print the version-specific checklist instead of JSON')
    args = parser.parse_args(argv)
    themes = [d.resolve() for d in args.theme_dir]
    if len(themes) > 1 and args.theme_revision:
        parser.error('--theme-revision is only valid with a single theme')
    try:
        if len(themes) == 1:
            result = scan_theme(themes[0], args.skills_root.resolve(), args.theme_revision)
            reports = [result]
        else:
            result = scan_themes(themes, args.skills_root.resolve())
            reports = list(result['themes'].values())
    except (ValueError, OSError) as exc:
        print(json.dumps({'status': 'blocked', 'errors': [str(exc)]}, ensure_ascii=False))
        return 2
    if args.regression_markdown:
        print(surface_reader.markdown({theme.name: report for theme, report in zip(themes, reports)}))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    if any(r['errors'] for r in reports):
        return 2
    if (args.require_mapping or args.require_checks) and any(
            not r['coverage']['mappedCount'] or r['coverage']['unmapped'] for r in reports):
        return 1
    if args.require_checks and any(r['summary']['supplementalCounts']['matched'] != r['summary']['matrixSurfaces']
                                   for r in reports):
        return 1
    return int(args.require_coverage and any(r['coverage']['status'] != 'complete' for r in reports))


if __name__ == '__main__':
    raise SystemExit(main())
