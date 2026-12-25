#!/usr/bin/env python3
"""Inspect or bump synchronized X.Y.Z versions across root plugin.json, .claude-plugin, .codex-plugin and .antigravity-plugin manifests."""
import argparse
import json
from pathlib import Path
import re
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
SEMVER_RE = re.compile(r'^(\d+)\.(\d+)\.(\d+)$')
PLUGIN_MANIFEST_PATHS = (
    'plugin.json',
    '.claude-plugin/plugin.json',
    '.codex-plugin/plugin.json',
    '.antigravity-plugin/plugin.json',
)
MARKETPLACE_PATH = '.claude-plugin/marketplace.json'


def _parse_semver(ver):
    m = SEMVER_RE.fullmatch(str(ver or '').strip())
    return tuple(int(x) for x in m.groups()) if m else None


def inspect_package_versions(repo_root: Path) -> dict:
    """Read and validate versions across all present plugin and marketplace manifests."""
    root = repo_root.resolve()
    slots = {}
    errors = []

    for rel in PLUGIN_MANIFEST_PATHS:
        path = root / rel
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f'{rel}: unreadable or invalid JSON ({exc})')
            continue
        ver = data.get('version') if isinstance(data, dict) else None
        slots[f'{rel}#version'] = ver
        if not isinstance(ver, str) or not SEMVER_RE.fullmatch(ver):
            errors.append(f'{rel}: invalid version {ver!r}')

    mkt_path = root / MARKETPLACE_PATH
    if mkt_path.is_file():
        try:
            mkt = json.loads(mkt_path.read_text(encoding='utf-8'))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f'{MARKETPLACE_PATH}: unreadable or invalid JSON ({exc})')
            mkt = None
        if isinstance(mkt, dict):
            meta = mkt.get('metadata')
            if isinstance(meta, dict) and 'version' in meta:
                mv = meta.get('version')
                slots[f'{MARKETPLACE_PATH}#metadata.version'] = mv
                if not isinstance(mv, str) or not SEMVER_RE.fullmatch(mv):
                    errors.append(f'{MARKETPLACE_PATH}: invalid metadata.version {mv!r}')
            plugins = mkt.get('plugins')
            if isinstance(plugins, list):
                for idx, entry in enumerate(plugins):
                    if isinstance(entry, dict) and 'version' in entry:
                        ev = entry.get('version')
                        slots[f'{MARKETPLACE_PATH}#plugins[{idx}].version'] = ev
                        if not isinstance(ev, str) or not SEMVER_RE.fullmatch(ev):
                            errors.append(f'{MARKETPLACE_PATH}: invalid plugins[{idx}].version {ev!r}')

    if not slots and not errors:
        errors.append('No plugin manifests found')
    unique_versions = set(slots.values())
    if len(unique_versions) > 1:
        errors.append(f'Manifest versions disagree: {slots}')

    consistent = not errors and len(unique_versions) == 1
    current = next(iter(unique_versions)) if consistent else None
    return {
        'status': 'passed' if consistent else 'blocked',
        'consistent': consistent,
        'currentVersion': current,
        'slots': slots,
        'errors': errors,
    }


def compute_next_version(current: str, bump: str) -> str:
    parsed = _parse_semver(current)
    if not parsed:
        raise ValueError(f'Invalid current semver: {current!r}')
    major, minor, patch = parsed
    if bump == 'patch':
        return f'{major}.{minor}.{patch + 1}'
    if bump == 'minor':
        return f'{major}.{minor + 1}.0'
    if bump == 'major':
        return f'{major + 1}.0.0'
    raise ValueError(f'Unsupported bump kind: {bump!r}')


def update_package_versions(
    repo_root: Path,
    target_version: str,
    *,
    dry_run: bool = False,
    force: bool = False,
) -> dict:
    """Atomically update versions across all present plugin and marketplace manifests."""
    root = repo_root.resolve()
    target = str(target_version or '').strip()
    target_tuple = _parse_semver(target)
    if not target_tuple:
        raise ValueError(f'Target version must be strict X.Y.Z: {target_version!r}')

    info = inspect_package_versions(root)
    if not info['consistent'] and not force:
        raise ValueError('; '.join(info['errors']))
    prev_ver = info['currentVersion']
    if prev_ver and not force:
        prev_tuple = _parse_semver(prev_ver)
        if prev_tuple and target_tuple <= prev_tuple:
            raise ValueError(f'Target version {target} must be greater than current {prev_ver} (pass --force to override)')

    pending_writes = []
    for rel in PLUGIN_MANIFEST_PATHS:
        path = root / rel
        if not path.is_file():
            continue
        data = json.loads(path.read_text(encoding='utf-8'))
        data['version'] = target
        pending_writes.append((rel, path, json.dumps(data, ensure_ascii=False, indent=2) + '\n'))

    mkt_path = root / MARKETPLACE_PATH
    if mkt_path.is_file():
        mkt = json.loads(mkt_path.read_text(encoding='utf-8'))
        if isinstance(mkt.get('metadata'), dict):
            mkt['metadata']['version'] = target
        if isinstance(mkt.get('plugins'), list):
            for entry in mkt['plugins']:
                if isinstance(entry, dict) and 'version' in entry:
                    entry['version'] = target
        pending_writes.append((MARKETPLACE_PATH, mkt_path, json.dumps(mkt, ensure_ascii=False, indent=2) + '\n'))

    if not dry_run:
        for _, path, text in pending_writes:
            path.write_text(text, encoding='utf-8')

    add_targets = []
    for rel, _, _ in pending_writes:
        top = rel.split('/', 1)[0]
        if top not in add_targets:
            add_targets.append(top)

    return {
        'status': 'dry-run' if dry_run else 'updated',
        'previousVersion': prev_ver,
        'version': target,
        'dryRun': dry_run,
        'updatedFiles': [rel for rel, _, _ in pending_writes],
        'suggestedCommands': [
            f'git add {" ".join(add_targets) if add_targets else ".claude-plugin .codex-plugin"}',
            f'git commit -m "chore(packaging): 发布 v{target}"',
            f'git tag -a v{target} -m "v{target}"',
        ],
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo-root', type=Path, default=REPO_ROOT)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check', action='store_true', help='Verify manifest version consistency')
    mode.add_argument('--bump', choices=['patch', 'minor', 'major'], help='Increment semver part')
    mode.add_argument('--version', help='Explicit target X.Y.Z version')
    parser.add_argument('--dry-run', action='store_true', help='Compute changes without writing files')
    parser.add_argument('--force', action='store_true', help='Allow bump/set across drifted or equal/lower versions')
    args = parser.parse_args(argv)

    if args.check:
        report = inspect_package_versions(args.repo_root)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report['consistent'] else 2

    if args.bump:
        info = inspect_package_versions(args.repo_root)
        if not info['consistent']:
            print(json.dumps({'status': 'blocked', 'errors': info['errors']}, ensure_ascii=False, indent=2), file=sys.stderr)
            return 2
        target_ver = compute_next_version(info['currentVersion'], args.bump)
    else:
        target_ver = args.version

    try:
        report = update_package_versions(args.repo_root, target_ver, dry_run=args.dry_run, force=args.force)
    except ValueError as exc:
        print(json.dumps({'status': 'blocked', 'error': str(exc)}, ensure_ascii=False, indent=2), file=sys.stderr)
        return 2

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
