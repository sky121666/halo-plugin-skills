#!/usr/bin/env python3
"""Detect and optionally create `<haloPluginId>@<version>`, `Halo@<version>`, and optional `v<X.Y.Z>` package tags for merged main commits."""
import argparse
import json
from pathlib import Path
import re
import subprocess

NON_PLUGIN_SKILLS = frozenset({
    'halo-plugin-adaptation-contract',
    'halo-plugin-dev',
    'halo-plugin-skill-creator',
})
SOURCE_PATH_RE = re.compile(r'^skills/(halo-plugin-[^/]+)/SOURCE\.md$')
CORE_SOURCE_PATH = 'skills/halo-core-adaptation-contract/SOURCE.md'
PLUGIN_MANIFEST_PATHS = (
    'plugin.json',
    '.claude-plugin/plugin.json',
    '.codex-plugin/plugin.json',
    '.antigravity-plugin/plugin.json',
)
MARKETPLACE_PATH = '.claude-plugin/marketplace.json'
SAFE_GIT_REF_RE = re.compile(r'^[A-Za-z0-9._/^~@{}-]{1,128}$')
PID_RE = re.compile(r'^[A-Za-z0-9._-]+$')
SEMVER_RE = re.compile(r'^\d+\.\d+\.\d+$')
ZERO_SHA = '0' * 40


def _validate_ref(ref: str, label: str) -> str:
    val = str(ref or '').strip()
    if not val or val.startswith('-') or not SAFE_GIT_REF_RE.fullmatch(val):
        raise ValueError(f'Invalid git ref for {label}: {ref!r}')
    return val


def _git_show(repo_root: Path, ref: str, rel_path: str):
    proc = subprocess.run(
        ['git', 'show', f'{ref}:{rel_path}'],
        cwd=repo_root,
        text=True,
        capture_output=True,
        check=False,
        timeout=15,
    )
    return proc.stdout if proc.returncode == 0 else None


def _parse_fields(text: str) -> dict:
    return dict(re.findall(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', text or '', re.M))


def _resolve_base_ref(repo_root: Path, before: str, after: str):
    raw_before = str(before or '').strip()
    if raw_before and raw_before != ZERO_SHA:
        return _validate_ref(raw_before, 'before')
    proc = subprocess.run(
        ['git', 'rev-parse', '--verify', '--quiet', '--', f'{after}~1'],
        cwd=repo_root,
        text=True,
        capture_output=True,
        check=False,
        timeout=15,
    )
    return proc.stdout.strip() if proc.returncode == 0 and proc.stdout.strip() else None


def _inspect_package_version_at_ref(repo_root: Path, ref: str):
    """Read and validate synchronized X.Y.Z package version across plugin manifests at a Git ref."""
    slots = {}
    errors = []
    for rel in PLUGIN_MANIFEST_PATHS:
        raw = _git_show(repo_root, ref, rel)
        if raw is None:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f'{rel}: invalid JSON ({exc.msg})')
            continue
        ver = data.get('version') if isinstance(data, dict) else None
        slots[f'{rel}#version'] = ver
        if not isinstance(ver, str) or not SEMVER_RE.fullmatch(ver):
            errors.append(f'{rel}: invalid version {ver!r}')

    raw_mkt = _git_show(repo_root, ref, MARKETPLACE_PATH)
    if raw_mkt is not None:
        try:
            mkt = json.loads(raw_mkt)
        except json.JSONDecodeError as exc:
            errors.append(f'{MARKETPLACE_PATH}: invalid JSON ({exc.msg})')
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
        return None, []
    unique = set(slots.values())
    if len(unique) > 1:
        errors.append(f'Manifest versions disagree at {ref}: {slots}')
    if errors:
        return None, errors
    return next(iter(unique)), []


def detect_release_tags(
    repo_root: Path,
    *,
    before: str = '',
    after: str = 'HEAD',
    apply: bool = False,
    include_package_tag: bool = False,
) -> dict:
    root = repo_root.resolve()
    after_ref = _validate_ref(after, 'after')
    base_ref = _resolve_base_ref(root, before, after_ref)

    if base_ref:
        raw_paths = subprocess.check_output(
            ['git', 'diff', '--name-only', '--diff-filter=AM', base_ref, after_ref, '--', 'skills/'],
            cwd=root,
            text=True,
            timeout=15,
        )
    else:
        raw_paths = subprocess.check_output(
            ['git', 'diff-tree', '--no-commit-id', '--name-only', '-r', '--root', '--diff-filter=AM', after_ref, '--', 'skills/'],
            cwd=root,
            text=True,
            timeout=15,
        )

    candidates = []
    for line in sorted(set(raw_paths.splitlines())):
        rel = line.strip()
        m = SOURCE_PATH_RE.fullmatch(rel)
        is_core = rel == CORE_SOURCE_PATH
        if not m and not is_core:
            continue
        if m and m.group(1) in NON_PLUGIN_SKILLS:
            continue
        skill = m.group(1) if m else 'halo-core-adaptation-contract'
        new_text = _git_show(root, after_ref, rel)
        if new_text is None:
            continue
        new_fields = _parse_fields(new_text)
        if new_fields.get('lifecycle') != 'active':
            continue
        if is_core:
            pid = new_fields.get('product', '').strip()
            if new_fields.get('auditScope') != 'halo-core' or pid.lower() != 'halo':
                continue
        else:
            pid = new_fields.get('haloPluginId', '').strip()
        ver = new_fields.get('version', '').strip()
        if not PID_RE.fullmatch(pid) or not SEMVER_RE.fullmatch(ver):
            continue

        old_ver = None
        if base_ref:
            old_text = _git_show(root, base_ref, rel)
            if old_text is not None:
                old_ver = _parse_fields(old_text).get('version', '').strip() or None
                if old_ver == ver:
                    continue

        tag = f'{pid}@{ver}'
        existing = subprocess.check_output(
            ['git', 'tag', '-l', '--', tag],
            cwd=root,
            text=True,
            timeout=15,
        ).strip()
        already_exists = bool(existing)
        record = {
            'skill': skill,
            'pluginId': pid,
            'oldVersion': old_ver,
            'version': ver,
            'tag': tag,
            'alreadyExists': already_exists,
        }
        if is_core:
            record['product'] = pid
            record['edition'] = new_fields.get('edition', '')
        candidates.append(record)

    if include_package_tag:
        pkg_ver, pkg_errors = _inspect_package_version_at_ref(root, after_ref)
        if pkg_errors:
            raise ValueError('; '.join(pkg_errors))
        if pkg_ver:
            old_pkg_ver = None
            if base_ref:
                old_pkg_ver, _ = _inspect_package_version_at_ref(root, base_ref)
            pkg_tag = f'v{pkg_ver}'
            existing_pkg = subprocess.check_output(
                ['git', 'tag', '-l', '--', pkg_tag],
                cwd=root,
                text=True,
                timeout=15,
            ).strip()
            pkg_exists = bool(existing_pkg)
            if not pkg_exists or old_pkg_ver != pkg_ver:
                candidates.append({
                    'kind': 'package',
                    'skill': 'halo-plugin-skills',
                    'pluginId': 'halo-plugin-skills',
                    'oldVersion': old_pkg_ver,
                    'version': pkg_ver,
                    'tag': pkg_tag,
                    'alreadyExists': pkg_exists,
                })

    created = []
    if apply:
        for cand in candidates:
            if cand['alreadyExists']:
                continue
            tag = cand['tag']
            subprocess.check_call(
                ['git', 'tag', '-a', tag, '-m', f'Release {tag}', after_ref],
                cwd=root,
                timeout=15,
            )
            created.append(tag)

    return {
        'before': base_ref,
        'after': after_ref,
        'candidates': candidates,
        'toCreate': [c['tag'] for c in candidates if not c['alreadyExists']],
        'created': created,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo-root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--before', default='', help='Base commit SHA before push (defaults to <after>~1)')
    parser.add_argument('--after', default='HEAD', help='Target commit ref (default: HEAD)')
    parser.add_argument('--apply', action='store_true', help='Create missing annotated Git tags locally')
    parser.add_argument('--include-package-tag', action='store_true', help='Also detect/create synchronized vX.Y.Z package tag from plugin manifests')
    parser.add_argument('--output-file', type=Path, help='Optional file path to save JSON report')
    args = parser.parse_args(argv)

    result = detect_release_tags(
        args.repo_root,
        before=args.before,
        after=args.after,
        apply=args.apply,
        include_package_tag=args.include_package_tag,
    )
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.output_file:
        args.output_file.write_text(payload + '\n', encoding='utf-8')
    print(payload)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
