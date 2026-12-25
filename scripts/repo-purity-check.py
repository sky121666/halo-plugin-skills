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
    ('local-macos-path', re.compile(r'/(?:Users)/[A-Za-z0-9._-]+/')),
    ('local-linux-path', re.compile(r'/(?:home)/[A-Za-z0-9._-]+/')),
    ('local-windows-path', re.compile(r'[A-Za-z]:\\{1,2}Users\\{1,2}[A-Za-z0-9._-]+')),
    ('github-token', re.compile(r'\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b')),
    ('github-pat', re.compile(r'\bgithub_pat_[A-Za-z0-9_]{20,}\b')),
    ('openai-key', re.compile(r'\bsk-[A-Za-z0-9_-]{24,}\b')),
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

    def _scan_file(path: Path, rel: str):
        nonlocal checked_files
        if rel in visited:
            return
        visited.add(rel)
        if path.is_symlink():
            errors.append(f'{rel}: symlink is disallowed')
            return
        checked_files += 1
        size = path.stat().st_size
        if size > MAX_FILE_BYTES:
            errors.append(f'{rel}: file size {size} exceeds {MAX_FILE_BYTES} bytes')
            return
        try:
            text = path.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            errors.append(f'{rel}: binary or non-UTF-8 file is not allowed in skills repository')
            return
        for label, pattern in FORBIDDEN_PATTERNS:
            if pattern.search(text):
                errors.append(f'{rel}: forbidden {label} pattern detected')

    for cur_root, dirnames, filenames in os.walk(root, followlinks=False):
        cur_path = Path(cur_root)
        kept = []
        for d in sorted(dirnames):
            if d in SKIP_PARTS:
                continue
            dpath = cur_path / d
            if dpath.is_symlink():
                errors.append(f'{dpath.relative_to(root).as_posix()}: symlink directory is disallowed')
                continue
            kept.append(d)
        dirnames[:] = kept
        for fname in sorted(filenames):
            fpath = cur_path / fname
            if (fpath == root / '.git' or fname in SKIP_FILES) and not fpath.is_symlink():
                continue  # Linked worktree control file or local installer metadata, never repository content.
            _scan_file(fpath, fpath.relative_to(root).as_posix())

    for rel in sorted(tracked - visited):
        fpath = root / rel
        if fpath.exists() or fpath.is_symlink():
            _scan_file(fpath, rel)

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
