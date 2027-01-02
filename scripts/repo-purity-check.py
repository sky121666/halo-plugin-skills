#!/usr/bin/env python3
"""Open-source repository purity gate: blocks local machine paths, tokens, and oversized files."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path

SKIP_PARTS = {'.git', '__pycache__', '.pytest_cache', '.magpie-plugin'}
SKIP_FILES = {'.magpie-plugin'}
MAX_FILE_BYTES = 512 * 1024  # 512 KiB per file in a pure markdown/python skills repo

FORBIDDEN_PATTERNS = [
    ('local-macos-path', re.compile(r'/(?:Users)/[A-Za-z0-9._-]+/'), ('/Users/',)),
    ('local-linux-path', re.compile(r'/(?:home)/[A-Za-z0-9._-]+/'), ('/home/',)),
    ('local-windows-path', re.compile(r'[A-Za-z]:\\{1,2}Users\\{1,2}[A-Za-z0-9._-]+'), ('Users\\',)),
    ('github-token', re.compile(r'\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b'), ('ghp_', 'gho_', 'ghu_', 'ghs_', 'ghr_')),
    ('github-pat', re.compile(r'\bgithub_pat_[A-Za-z0-9_]{20,}\b'), ('github_pat_',)),
    ('openai-key', re.compile(r'\bsk-[A-Za-z0-9_-]{24,}\b'), ('sk-',)),
]


def check_repo(repo_root: Path):
    root = repo_root.resolve()
    errors = []
    checked_files = 0
    visited = set()

    tracked = set()
    if (root / '.git').exists():
        try:
            raw = subprocess.check_output(['git', 'ls-files', '-z', '--stage'], cwd=root, timeout=15)
            for entry in raw.split(b'\x00'):
                if not entry:
                    continue
                meta, sep, path_b = entry.partition(b'\t')
                if not sep:
                    continue
                mode = meta.split(b' ', 1)[0].decode('ascii', errors='replace')
                rel = path_b.decode('utf-8', errors='replace')
                tracked.add(rel)
                if mode == '120000':
                    errors.append(f'{rel}: tracked Git symlink is disallowed')
                if any(part in SKIP_PARTS for part in rel.split('/')[:-1]):
                    errors.append(f'{rel}: tracked file inside cache directory is disallowed')
        except Exception as exc:
            errors.append(f'git ls-files failed: {exc}')

    def _scan_file(path_str: str, rel: str, *, is_link: bool, stat_fn):
        nonlocal checked_files
        if rel in visited:
            return
        visited.add(rel)
        if is_link:
            errors.append(f'{rel}: symlink is disallowed')
            return
        checked_files += 1
        size = stat_fn().st_size
        if size > MAX_FILE_BYTES:
            errors.append(f'{rel}: file size {size} exceeds {MAX_FILE_BYTES} bytes')
            return
        try:
            with open(path_str, 'rb') as fh:
                text = fh.read().decode('utf-8')
        except (OSError, UnicodeDecodeError):
            errors.append(f'{rel}: binary or non-UTF-8 file is not allowed in skills repository')
            return
        for label, pattern, needles in FORBIDDEN_PATTERNS:
            if any(n in text for n in needles) and pattern.search(text):
                errors.append(f'{rel}: forbidden {label} pattern detected')

    def _walk_dir(dir_str: str, rel_prefix: str):
        with os.scandir(dir_str) as it:
            entries = sorted(it, key=lambda e: e.name)
        subdirs = []
        for entry in entries:
            name = entry.name
            is_link = entry.is_symlink()
            rel = f'{rel_prefix}/{name}' if rel_prefix else name
            if not is_link and entry.is_dir(follow_symlinks=False):
                if name in SKIP_PARTS:
                    continue
                subdirs.append((entry.path, rel))
            elif is_link and os.path.isdir(entry.path):
                if name in SKIP_PARTS:
                    continue
                errors.append(f'{rel}: symlink directory is disallowed')
            else:
                if not is_link and ((not rel_prefix and name == '.git') or name in SKIP_FILES):
                    continue  # Linked worktree control file or local installer metadata, never repository content.
                _scan_file(entry.path, rel, is_link=is_link, stat_fn=lambda e=entry: e.stat(follow_symlinks=False))
        for sub_path, sub_rel in subdirs:
            _walk_dir(sub_path, sub_rel)

    _walk_dir(str(root), '')

    for rel in sorted(tracked - visited):
        fpath = root / rel
        if fpath.exists() or fpath.is_symlink():
            _scan_file(str(fpath), rel, is_link=fpath.is_symlink(), stat_fn=fpath.stat)

    return {
        'status': 'blocked' if errors else 'passed',
        'checkedFiles': checked_files,
        'errors': errors,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo-root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    report = check_repo(args.repo_root.resolve())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if report['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
