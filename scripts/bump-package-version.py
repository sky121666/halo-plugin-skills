#!/usr/bin/env python3
"""Inspect or bump synchronized X.Y.Z versions across root plugin.json, .claude-plugin, .codex-plugin and .antigravity-plugin manifests."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
SEMVER_RE = re.compile(r'^(\d+)\.(\d+)\.(\d+)$')
SAFE_GIT_REF_RE = re.compile(r'^[A-Za-z0-9._/^~@{}][A-Za-z0-9._/^~@{}-]{0,127}$')
ZERO_SHA = '0' * 40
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


def _collect_manifest_slots(read_fn, *, at_ref: str = ''):
    """Read and validate X.Y.Z version slots across plugin and marketplace manifests."""
    slots, errors = {}, []
    suffix = f' at {at_ref}' if at_ref else ''

    def _record(rel: str, slot: str, ver):
        slots[f'{rel}#{slot}'] = ver
        if not isinstance(ver, str) or not SEMVER_RE.fullmatch(ver):
            errors.append(f'{rel}: invalid {slot}{suffix}: {ver!r}' if at_ref else f'{rel}: invalid {slot} {ver!r}')

    for rel in (*PLUGIN_MANIFEST_PATHS, MARKETPLACE_PATH):
        try:
            raw = read_fn(rel)
        except (OSError, UnicodeError) as exc:
            errors.append(f'{rel}: unreadable or invalid JSON ({exc})')
            continue
        if raw is None:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f'{rel}: invalid JSON{suffix} ({exc.msg})' if at_ref else f'{rel}: unreadable or invalid JSON ({exc})')
            continue
        if rel != MARKETPLACE_PATH:
            _record(rel, 'version', data.get('version') if isinstance(data, dict) else None)
        elif isinstance(data, dict):
            meta = data.get('metadata')
            if isinstance(meta, dict) and 'version' in meta:
                _record(rel, 'metadata.version', meta.get('version'))
            for idx, entry in enumerate(data.get('plugins') if isinstance(data.get('plugins'), list) else ()):
                if isinstance(entry, dict) and 'version' in entry:
                    _record(rel, f'plugins[{idx}].version', entry.get('version'))
    return slots, errors


def inspect_package_versions(repo_root: Path) -> dict:
    """Read and validate versions across all present plugin and marketplace manifests."""
    root = repo_root.resolve()
    slots, errors = _collect_manifest_slots(
        lambda rel: (root / rel).read_text(encoding='utf-8') if (root / rel).is_file() else None
    )
    if not slots and not errors:
        errors.append('No plugin manifests found')
    unique_versions = {v for v in slots.values() if isinstance(v, str)}
    if len(unique_versions) > 1:
        errors.append(f'Manifest versions disagree: {slots}')

    consistent = not errors and len(unique_versions) == 1
    return {
        'status': 'passed' if consistent else 'blocked',
        'consistent': consistent,
        'currentVersion': next(iter(unique_versions)) if consistent else None,
        'slots': slots,
        'errors': errors,
    }


def _git_read_blobs(repo_root: Path, specs: list[str]) -> dict[str, str | None]:
    """Read multiple `<ref>:<path>` blobs in a single `git cat-file --batch` subprocess."""
    if not specs:
        return {}
    unique_specs = list(dict.fromkeys(specs))
    req = ('\n'.join(unique_specs) + '\n').encode('utf-8')
    proc = subprocess.run(
        ['git', 'cat-file', '--batch'],
        input=req,
        cwd=repo_root,
        capture_output=True,
        check=False,
        timeout=15,
    )
    if proc.returncode != 0:
        return {spec: None for spec in unique_specs}
    raw = proc.stdout
    out: dict[str, str | None] = {}
    pos, total = 0, len(raw)
    for spec in unique_specs:
        if pos >= total:
            out[spec] = None
            continue
        nl = raw.find(b'\n', pos)
        if nl == -1:
            out[spec] = None
            break
        header = raw[pos:nl].decode('utf-8', errors='replace')
        pos = nl + 1
        if header.endswith(' missing'):
            out[spec] = None
            continue
        parts = header.rsplit(' ', 2)
        if len(parts) != 3 or not parts[2].isdigit():
            out[spec] = None
            break
        obj_type, size = parts[1], int(parts[2])
        blob = raw[pos:pos + size]
        pos += size + 1  # skip trailing LF emitted by git cat-file --batch
        out[spec] = blob.decode('utf-8', errors='replace') if obj_type == 'blob' else None
    return out


def _git_show_text(repo_root: Path, ref: str, rel_path: str):
    return _git_read_blobs(repo_root, [f'{ref}:{rel_path}']).get(f'{ref}:{rel_path}')


def _inspect_package_version_at_ref(repo_root: Path, ref: str, *, preloaded_blobs: dict | None = None):
    """Read and validate synchronized X.Y.Z version across plugin and marketplace manifests at a Git ref."""
    rels = (*PLUGIN_MANIFEST_PATHS, MARKETPLACE_PATH)
    blobs = preloaded_blobs if preloaded_blobs is not None else _git_read_blobs(repo_root, [f'{ref}:{rel}' for rel in rels])
    slots, errors = _collect_manifest_slots(lambda rel: blobs.get(f'{ref}:{rel}'), at_ref=ref)
    if not slots and not errors:
        return None, []
    unique = {v for v in slots.values() if isinstance(v, str)}
    if len(unique) > 1:
        errors.append(f'Manifest versions disagree at {ref}: {slots}')
    return (None, errors) if errors else (next(iter(unique)), [])


def check_bump_against_base(repo_root: Path, diff_base: str, current_version: str) -> dict:
    """Require package version to increment whenever files under skills/ change relative to diff_base."""
    root = repo_root.resolve()
    raw_base = str(diff_base or '').strip()
    if not raw_base or raw_base.startswith('-') or not SAFE_GIT_REF_RE.fullmatch(raw_base):
        return {
            'diffBase': raw_base,
            'baseCommit': None,
            'baseVersion': None,
            'changedSkillFiles': [],
            'bumpRequired': False,
            'errors': [f'Invalid git ref for --diff-base: {diff_base!r}'],
        }

    try:
        base_commit = subprocess.check_output(
            ['git', 'rev-parse', '--verify', f'{raw_base}^{{commit}}'],
            cwd=root,
            text=True,
            stderr=subprocess.PIPE,
            timeout=15,
        ).strip()
        diff_out = subprocess.check_output(
            ['git', 'diff', '--name-only', base_commit, '--', 'skills/'],
            cwd=root,
            text=True,
            stderr=subprocess.PIPE,
            timeout=15,
        )
        untracked_out = subprocess.check_output(
            ['git', 'ls-files', '--others', '--exclude-standard', '--', 'skills/'],
            cwd=root,
            text=True,
            stderr=subprocess.PIPE,
            timeout=15,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {
            'diffBase': raw_base,
            'baseCommit': None,
            'baseVersion': None,
            'changedSkillFiles': [],
            'bumpRequired': False,
            'errors': [f'Cannot compare package version against {raw_base}: {exc}'],
        }

    changed_skill_files = sorted({
        line.strip() for line in (diff_out.splitlines() + untracked_out.splitlines()) if line.strip()
    })
    base_version, base_errors = _inspect_package_version_at_ref(root, base_commit)
    errors = list(base_errors)

    cur_tuple = _parse_semver(current_version)
    base_tuple = _parse_semver(base_version) if base_version else None
    if cur_tuple and base_tuple:
        if cur_tuple < base_tuple:
            errors.append(
                f'Package version regressed relative to {raw_base} ({current_version} < {base_version})'
            )
        elif changed_skill_files and cur_tuple <= base_tuple:
            errors.append(
                f'skills/ changed relative to {raw_base} ({len(changed_skill_files)} file(s)) without bumping '
                f"package version ({current_version} <= {base_version}); run 'python3 scripts/bump-package-version.py --bump patch'"
            )

    return {
        'diffBase': raw_base,
        'baseCommit': base_commit,
        'baseVersion': base_version,
        'changedSkillFiles': changed_skill_files,
        'bumpRequired': bool(changed_skill_files),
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
    parser.add_argument('--diff-base', default='', help='With --check, require version bump when skills/ changes relative to this Git ref')
    parser.add_argument('--dry-run', action='store_true', help='Compute changes without writing files')
    parser.add_argument('--force', action='store_true', help='Allow bump/set across drifted or equal/lower versions')
    args = parser.parse_args(argv)

    diff_base = str(args.diff_base or '').strip()
    if diff_base and not args.check:
        parser.error('--diff-base can only be used with --check')

    if args.check:
        report = inspect_package_versions(args.repo_root)
        if report['consistent'] and diff_base and diff_base != ZERO_SHA:
            diff_check = check_bump_against_base(args.repo_root, diff_base, report['currentVersion'])
            report['diffCheck'] = diff_check
            if diff_check['errors']:
                report['errors'].extend(diff_check['errors'])
                report['status'] = 'blocked'
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2 if report['errors'] else 0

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
