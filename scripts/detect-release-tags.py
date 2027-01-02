#!/usr/bin/env python3
"""Detect and optionally create `<haloPluginId>@<version>`, `Halo@<version>`, and optional `v<X.Y.Z>` package tags for merged main commits."""
import argparse
import importlib.util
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
SAFE_GIT_REF_RE = re.compile(r'^[A-Za-z0-9._/^~@{}-]{1,128}$')
PID_RE = re.compile(r'^[A-Za-z0-9._-]+$')
SEMVER_RE = re.compile(r'^\d+\.\d+\.\d+$')
FIELD_LINE_RE = re.compile(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', re.M)
ZERO_SHA = '0' * 40


def _load_bumper():
    spec = importlib.util.spec_from_file_location(
        'bump_package_version', Path(__file__).resolve().with_name('bump-package-version.py')
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_BUMPER = _load_bumper()
_git_show = _BUMPER._git_show_text
_git_read_blobs = _BUMPER._git_read_blobs
_inspect_package_version_at_ref = _BUMPER._inspect_package_version_at_ref
_MANIFEST_RELS = (*_BUMPER.PLUGIN_MANIFEST_PATHS, _BUMPER.MARKETPLACE_PATH)


def _validate_ref(ref: str, label: str) -> str:
    val = str(ref or '').strip()
    if not val or val.startswith('-') or not SAFE_GIT_REF_RE.fullmatch(val):
        raise ValueError(f'Invalid git ref for {label}: {ref!r}')
    return val


def _parse_fields(text: str) -> dict:
    return dict(FIELD_LINE_RE.findall(text or ''))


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

    matched_rel = []
    for line in sorted(set(raw_paths.splitlines())):
        rel = line.strip()
        m = SOURCE_PATH_RE.fullmatch(rel)
        is_core = rel == CORE_SOURCE_PATH
        if not m and not is_core:
            continue
        if m and m.group(1) in NON_PLUGIN_SKILLS:
            continue
        matched_rel.append((rel, m.group(1) if m else 'halo-core-adaptation-contract', is_core))

    blob_specs = []
    for rel, _, _ in matched_rel:
        blob_specs.append(f'{after_ref}:{rel}')
        if base_ref:
            blob_specs.append(f'{base_ref}:{rel}')
    if include_package_tag:
        for rel in _MANIFEST_RELS:
            blob_specs.append(f'{after_ref}:{rel}')
            if base_ref:
                blob_specs.append(f'{base_ref}:{rel}')
    blobs = _git_read_blobs(root, blob_specs) if blob_specs else {}

    pending_records = []
    for rel, skill, is_core in matched_rel:
        new_text = blobs.get(f'{after_ref}:{rel}')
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
            old_text = blobs.get(f'{base_ref}:{rel}')
            if old_text is not None:
                old_ver = _parse_fields(old_text).get('version', '').strip() or None
                if old_ver == ver:
                    continue

        record = {
            'skill': skill,
            'pluginId': pid,
            'oldVersion': old_ver,
            'version': ver,
            'tag': f'{pid}@{ver}',
        }
        if is_core:
            record['product'] = pid
            record['edition'] = new_fields.get('edition', '')
        pending_records.append(record)

    pkg_info = None
    if include_package_tag:
        pkg_ver, pkg_errors = _inspect_package_version_at_ref(root, after_ref, preloaded_blobs=blobs)
        if pkg_errors:
            raise ValueError('; '.join(pkg_errors))
        if pkg_ver:
            old_pkg_ver = None
            if base_ref:
                old_pkg_ver, _ = _inspect_package_version_at_ref(root, base_ref, preloaded_blobs=blobs)
            pkg_info = (pkg_ver, old_pkg_ver, f'v{pkg_ver}')

    existing_tags = set()
    if pending_records or pkg_info is not None:
        raw_tags = subprocess.check_output(['git', 'tag', '-l'], cwd=root, text=True, timeout=15)
        existing_tags = {t.strip() for t in raw_tags.splitlines() if t.strip()}

    candidates = [{**rec, 'alreadyExists': rec['tag'] in existing_tags} for rec in pending_records]
    if pkg_info is not None:
        pkg_ver, old_pkg_ver, pkg_tag = pkg_info
        pkg_exists = pkg_tag in existing_tags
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
