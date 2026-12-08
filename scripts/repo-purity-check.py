#!/usr/bin/env python3
"""Open-source repository purity gate: blocks local machine paths, tokens, and oversized files."""
import argparse
import json
import re
from pathlib import Path

SKIP_PARTS = {'.git', '__pycache__', '.pytest_cache'}
MAX_FILE_BYTES = 512 * 1024  # 512 KiB per file in a pure markdown/python skills repo

FORBIDDEN_PATTERNS = [
    ('local-macos-path', re.compile(r'/(?:Users)/[A-Za-z0-9._-]+/')),
    ('local-linux-path', re.compile(r'/(?:home)/[A-Za-z0-9._-]+/')),
    ('local-windows-path', re.compile(r'[A-Za-z]:\\\\Users\\\\[A-Za-z0-9._-]+')),
    ('github-token', re.compile(r'\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b')),
    ('github-pat', re.compile(r'\bgithub_pat_[A-Za-z0-9_]{20,}\b')),
    ('openai-key', re.compile(r'\bsk-[A-Za-z0-9_-]{24,}\b')),
]


def check_repo(repo_root: Path):
    errors = []
    checked_files = 0
    for path in sorted(repo_root.rglob('*')):
        if not path.is_file() or any(part in SKIP_PARTS for part in path.parts):
            continue
        checked_files += 1
        rel = path.relative_to(repo_root).as_posix()
        size = path.stat().st_size
        if size > MAX_FILE_BYTES:
            errors.append(f'{rel}: file size {size} exceeds {MAX_FILE_BYTES} bytes')
            continue
        try:
            text = path.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            errors.append(f'{rel}: binary or non-UTF-8 file is not allowed in skills repository')
            continue
        for label, pattern in FORBIDDEN_PATTERNS:
            if pattern.search(text):
                errors.append(f'{rel}: forbidden {label} pattern detected')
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
