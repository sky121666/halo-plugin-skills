#!/usr/bin/env python3
"""Offline scanner for @halo-contract stamps in Halo theme source files."""
import argparse
import json
import os
import re
from pathlib import Path

SCAN_EXTENSIONS = {
    '.html', '.htm', '.css', '.scss', '.sass', '.less',
    '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.vue', '.svelte',
}
SKIP_DIRS = {
    '.git', 'node_modules', 'dist', 'build', 'out', 'target',
    '.gradle', '.next', '.nuxt', '.turbo', 'vendor', '__pycache__',
}

THYMELEAF_STAMP_RE = re.compile(r'<!--/\*\s*@halo-contract\s+([\s\S]*?)\*/-->')
BLOCK_STAMP_RE = re.compile(r'(?<!<!--)/\*\s*@halo-contract\s+([\s\S]*?)\*/(?!->)')
PLAIN_HTML_STAMP_RE = re.compile(r'<!--(?!/\*)\s*@halo-contract\s+([\s\S]*?)-->')
KV_RE = re.compile(r'([A-Za-z][A-Za-z0-9_-]*)=([^\s*/]+)')
SEMVER_RE = re.compile(r'^(\d+)\.(\d+)\.(\d+)$')


def parse_semver(ver):
    m = SEMVER_RE.fullmatch(ver or '')
    return tuple(int(x) for x in m.groups()) if m else None


def load_skill_baselines(skills_root):
    by_id = {}
    alias_to_id = {}
    for src in sorted(skills_root.glob('halo-plugin-*/SOURCE.md')):
        skill_dir = src.parent
        if skill_dir.name in {'halo-plugin-adaptation-contract', 'halo-plugin-dev', 'halo-plugin-skill-creator'}:
            continue
        text = src.read_text(encoding='utf-8', errors='replace')
        data = dict(re.findall(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', text, re.M))
        pid = data.get('haloPluginId')
        if not pid:
            continue
        surfaces = [s.strip() for s in data.get('surfaces', '').split(',') if s.strip()]
        history_versions = []
        hist_dir = skill_dir / 'references' / 'history'
        if hist_dir.is_dir():
            history_versions = sorted(p.name for p in hist_dir.iterdir() if p.is_dir())
        record = {
            'skill': skill_dir.name,
            'pluginId': pid,
            'baselineVersion': data.get('version', ''),
            'observedLatest': data.get('latestVersion', ''),
            'requiresHalo': data.get('requiresHalo', ''),
            'surfaces': surfaces,
            'historyVersions': history_versions,
        }
        by_id[pid] = record
        alias_to_id[pid] = pid
        for alias in [a.strip() for a in data.get('haloPluginAliases', '').split(',') if a.strip()]:
            alias_to_id.setdefault(alias, pid)
    return by_id, alias_to_id


def extract_stamps_from_file(file_path, rel_path):
    text = file_path.read_text(encoding='utf-8', errors='replace')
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


def scan_theme(theme_dir, skills_root):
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
    by_id, alias_to_id = load_skill_baselines(skills_root) if skills_root.is_dir() else ({}, {})
    scanned_files = 0

    for root, dirs, files in os.walk(theme_dir):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith('.'))
        for fname in sorted(files):
            ext = Path(fname).suffix.lower()
            if ext not in SCAN_EXTENSIONS:
                continue
            fpath = Path(root) / fname
            scanned_files += 1
            rel_path = fpath.relative_to(theme_dir).as_posix()
            for item in extract_stamps_from_file(fpath, rel_path):
                kv = item['fields']
                loc = f"{rel_path}:{item['line']}"
                if ext in {'.html', '.htm'} and item['commentStyle'] == 'html-comment':
                    warnings.append(
                        f'{loc}: uses plain HTML comment; prefer <!--/* @halo-contract ... */--> so Thymeleaf strips it at render time'
                    )
                raw_plugin = kv.get('plugin', '').strip()
                raw_surface = kv.get('surface', '').strip()
                raw_contract = kv.get('contract', '').strip()

                if not raw_plugin or not raw_surface or not raw_contract:
                    errors.append(f'{loc}: stamp requires plugin=<id> surface=<s1,s2> contract=<X.Y.Z>')
                    stamps.append({**item, 'status': 'invalid'})
                    continue

                ver_tuple = parse_semver(raw_contract)
                if not ver_tuple:
                    errors.append(f'{loc}: invalid contract="{raw_contract}" (expected exact X.Y.Z, never latest)')
                    stamps.append({**item, 'status': 'invalid'})
                    continue

                surfaces = [s.strip() for s in raw_surface.split(',') if s.strip()]
                canonical_id = alias_to_id.get(raw_plugin)
                if canonical_id and canonical_id != raw_plugin:
                    warnings.append(f'{loc}: plugin="{raw_plugin}" is an alias; use canonical "{canonical_id}"')

                if not canonical_id:
                    if by_id:
                        warnings.append(f'{loc}: plugin="{raw_plugin}" is not in the active shared skill index')
                    stamps.append({
                        'file': rel_path,
                        'line': item['line'],
                        'commentStyle': item['commentStyle'],
                        'plugin': raw_plugin,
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
                if base_tuple and ver_tuple < base_tuple:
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

    summary = {
        'scannedFiles': scanned_files,
        'totalStamps': len(stamps),
        'upToDateCount': sum(1 for s in stamps if s.get('status') == 'up-to-date'),
        'upgradeAvailableCount': len(upgrades),
        'errorCount': len(errors),
        'warningCount': len(warnings),
    }
    overall = 'blocked' if errors else ('upgrade-available' if upgrades else ('warning' if warnings else 'passed'))
    return {
        'status': overall,
        'summary': summary,
        'upgrades': upgrades,
        'stamps': stamps,
        'warnings': warnings,
        'errors': errors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--theme-dir', type=Path, required=True, help='Path to Halo theme repository root')
    parser.add_argument('--skills-root', type=Path, default=Path(__file__).resolve().parents[2],
                        help='Path to skills root containing halo-plugin-* directories')
    args = parser.parse_args()
    result = scan_theme(args.theme_dir.resolve(), args.skills_root.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 2 if result['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
