#!/usr/bin/env python3
"""Read-only Halo core release detector and plugin compatibility report.

The detector observes the community Halo repository and the official Halo release
page. It never changes a running Halo instance. The official CLI is intentionally
not used as a core upgrader because it has no core/server upgrade command.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
DEFAULT_SKILLS_ROOT = REPO_ROOT / 'skills'
CORE_SKILL = 'halo-core-adaptation-contract'
CORE_SOURCE_REL = f'{CORE_SKILL}/SOURCE.md'
COMMUNITY_REPO_URL = 'https://github.com/halo-dev/halo.git'
COMMUNITY_RELEASE_URL = 'https://github.com/halo-dev/halo/releases'
OFFICIAL_RELEASE_URL = 'https://releases.halo.run/'
RELEASE_HOST = 'releases.halo.run'
SEMVER_RE = re.compile(r'(?<![0-9])v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?![0-9])')
TAG_RE = re.compile(r'^v?(\d+)\.(\d+)\.(\d+)$')
SHA_RE = re.compile(r'^[0-9a-f]{40}$')
PLUGIN_DIR_RE = re.compile(r'^halo-plugin-[a-z0-9][a-z0-9-]*$')
EXCLUDED_PLUGIN_SKILLS = frozenset({
    'halo-plugin-adaptation-contract',
    'halo-plugin-dev',
    'halo-plugin-skill-creator',
})


def _load_http_safe():
    path = DEFAULT_SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/_http_safe.py'
    if not path.is_file():
        raise RuntimeError(f'Unable to locate shared HTTPS transport: {path}')
    spec = importlib.util.spec_from_file_location('halo_core_http_safe', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_fields(text: str) -> dict[str, str]:
    """Parse the repository's simple `key: value` source metadata format."""
    return {
        key: value.strip()
        for key, value in re.findall(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*)$', text or '', re.M)
    }


def parse_version(value: str):
    match = SEMVER_RE.search(str(value or '').strip())
    if not match:
        return None
    return tuple(int(match.group(index)) for index in range(1, 4))


def parse_stable_version(value: str):
    match = TAG_RE.fullmatch(str(value or '').strip())
    if not match:
        return None
    return tuple(int(match.group(index)) for index in range(1, 4))


def format_version(version) -> str:
    return '.'.join(str(part) for part in version)


def parse_git_tags(raw: str) -> list[dict]:
    """Return stable tags and peeled commits from `git ls-remote` output."""
    tags: dict[str, dict] = {}
    for line in str(raw or '').splitlines():
        parts = line.strip().split('\t', 1)
        if len(parts) != 2 or not SHA_RE.fullmatch(parts[0]):
            continue
        sha, ref = parts
        if not ref.startswith('refs/tags/'):
            continue
        peeled = ref.endswith('^{}')
        tag = ref[len('refs/tags/'):].removesuffix('^{}')
        version = parse_stable_version(tag)
        if version is None:
            continue
        entry = tags.setdefault(tag, {'tag': tag, 'version': version, 'commit': None})
        if peeled or not entry['commit']:
            entry['commit'] = sha
    return sorted((entry for entry in tags.values() if entry.get('commit')), key=lambda item: item['version'])


def fetch_community_release(*, timeout: int = 20, git_runner=None) -> dict:
    """Find the newest stable community release without relying on GitHub API rate limits."""
    runner = git_runner or subprocess.run
    proc = runner(
        ['git', 'ls-remote', '--tags', '--', COMMUNITY_REPO_URL],
        text=True,
        capture_output=True,
        check=False,
        timeout=timeout,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or '').strip() or f'git ls-remote exited {proc.returncode}'
        raise RuntimeError(f'Unable to inspect community Halo releases: {detail}')
    tags = parse_git_tags(proc.stdout)
    if not tags:
        raise RuntimeError('No stable community Halo release tags found')
    latest = tags[-1]
    return {
        'edition': 'community',
        'sourceKind': 'github',
        'version': format_version(latest['version']),
        'sourceRef': latest['tag'],
        'sourceCommit': latest['commit'],
        'releaseUrl': f'{COMMUNITY_RELEASE_URL}/tag/{latest["tag"]}',
        'upstream': COMMUNITY_REPO_URL.removesuffix('.git'),
    }


def extract_official_stable_versions(html: str) -> list[dict]:
    """Parse the official Nuxt release table while ignoring beta/rc rows and unrelated text."""
    candidates = []
    row_pattern = re.compile(
        r'<div[^>]*class="[^"]*font-semibold[^\"]*"[^>]*>\s*(v?\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)\s*</div>'
        r'(?P<row>.*?)(?=</tr>)',
        re.I | re.S,
    )
    for match in row_pattern.finditer(str(html or '')):
        raw = match.group(1)
        version = parse_version(raw)
        if not version or '-' in raw:
            continue
        row = match.group('row')
        if '付费版' not in row:
            continue
        candidates.append({'version': format_version(version), 'releaseUrl': OFFICIAL_RELEASE_URL})
    unique = {}
    for item in candidates:
        unique[item['version']] = item
    return sorted(unique.values(), key=lambda item: parse_version(item['version']))


def fetch_official_release(*, http_safe=None, timeout: int = 20) -> dict:
    http = http_safe or _load_http_safe()
    code, body = http.http_get(
        OFFICIAL_RELEASE_URL,
        timeout=timeout,
        allowed_hosts={RELEASE_HOST},
        user_agent='halo-plugin-skills-core-detector/1.0',
    )
    if code != 200:
        raise RuntimeError(f'Official Halo release page returned HTTP {code}')
    versions = extract_official_stable_versions(body)
    if not versions:
        raise RuntimeError('Could not parse a stable official Halo release from releases.halo.run')
    latest = versions[-1]
    return {
        'edition': 'official-distribution',
        'sourceKind': 'official-distribution',
        'version': latest['version'],
        'releaseUrl': latest['releaseUrl'],
        'upstream': OFFICIAL_RELEASE_URL,
        'requiresManualReview': True,
    }


def read_core_baseline(skills_root: Path) -> dict:
    path = skills_root / CORE_SOURCE_REL
    if not path.is_file():
        raise RuntimeError(f'Core SOURCE.md not found: {path}')
    fields = parse_fields(path.read_text(encoding='utf-8'))
    baseline = parse_stable_version(fields.get('version'))
    if not baseline:
        raise RuntimeError(f'Core SOURCE.md has invalid version: {path}')
    if fields.get('auditScope') != 'halo-core':
        raise RuntimeError(f'Core SOURCE.md must declare auditScope: halo-core: {path}')
    recorded_raw = str(fields.get('latestVersion') or '').strip()
    recorded = parse_stable_version(recorded_raw) if recorded_raw else None
    if recorded_raw and not recorded:
        raise RuntimeError(f'Core SOURCE.md has invalid latestVersion: {path}')
    high_water = max(baseline, recorded) if recorded else baseline
    return {
        'path': str(path),
        'fields': fields,
        'version': format_version(baseline),
        'versionTuple': baseline,
        'recordedLatestVersion': format_version(recorded) if recorded else None,
        'recordedLatestVersionTuple': recorded,
        'highWaterVersion': format_version(high_water),
        'highWaterVersionTuple': high_water,
    }


def parse_halo_requirement(requirement: str):
    """Return lower and upper bounds from a simple Halo requirement expression."""
    text = str(requirement or '').strip()
    if not text:
        return None
    lower_bounds = []
    upper_bounds = []
    for match in re.finditer(r'(?P<op>\^|~|>=|<=|>|<|=)?\s*(\d+\.\d+\.\d+)', text):
        version = tuple(int(part) for part in match.group(2).split('.'))
        op = match.group('op') or '='
        if op in {'<', '<='}:
            upper_bounds.append((version, op == '<='))
        elif op == '=':
            lower_bounds.append((version, True))
            upper_bounds.append((version, True))
        elif op == '^':
            lower_bounds.append((version, True))
            if version[0] > 0:
                upper_bounds.append(((version[0] + 1, 0, 0), False))
            elif version[1] > 0:
                upper_bounds.append(((0, version[1] + 1, 0), False))
            else:
                upper_bounds.append(((0, 0, version[2] + 1), False))
        elif op == '~':
            lower_bounds.append((version, True))
            upper_bounds.append(((version[0], version[1] + 1, 0), False))
        else:
            lower_bounds.append((version, op != '>'))
    if not lower_bounds and not upper_bounds:
        return None
    minimum, minimum_inclusive = max(lower_bounds, key=lambda item: (item[0], not item[1])) if lower_bounds else (None, True)
    maximum, maximum_inclusive = min(upper_bounds, key=lambda item: (item[0], item[1])) if upper_bounds else (None, True)
    return {
        'minimum': minimum,
        'minimumInclusive': minimum_inclusive,
        'maximum': maximum,
        'maximumInclusive': maximum_inclusive,
    }


def scan_plugin_compatibility(skills_root: Path, target_version: str) -> dict:
    target = parse_version(target_version)
    if target is None:
        raise ValueError(f'Invalid target Halo version: {target_version}')
    compatible, conflicts, reviews = [], [], []
    for skill_dir in sorted(skills_root.iterdir() if skills_root.is_dir() else []):
        if not skill_dir.is_dir() or not PLUGIN_DIR_RE.fullmatch(skill_dir.name) or skill_dir.name in EXCLUDED_PLUGIN_SKILLS:
            continue
        source_path = skill_dir / 'SOURCE.md'
        if not source_path.is_file():
            reviews.append({'skill': skill_dir.name, 'status': 'review', 'reason': 'SOURCE.md missing'})
            continue
        fields = parse_fields(source_path.read_text(encoding='utf-8'))
        if fields.get('lifecycle') not in ('active', ''):
            continue
        requirement = fields.get('requiresHalo', '')
        parsed_requirement = parse_halo_requirement(requirement)
        minimum = parsed_requirement['minimum'] if parsed_requirement else None
        item = {
            'skill': skill_dir.name,
            'pluginId': fields.get('haloPluginId') or skill_dir.name.removeprefix('halo-plugin-'),
            'requiresHalo': requirement or None,
        }
        if parsed_requirement is None:
            item.update(status='review', reason='requiresHalo is missing or not a supported semver range')
            reviews.append(item)
        elif minimum is not None and (target < minimum or (target == minimum and not parsed_requirement['minimumInclusive'])):
            item.update(status='conflict', minimumHalo=format_version(minimum), reason='plugin requires a newer Halo core')
            conflicts.append(item)
        elif parsed_requirement['maximum'] is not None and (
            target > parsed_requirement['maximum']
            or (target == parsed_requirement['maximum'] and not parsed_requirement['maximumInclusive'])
        ):
            item.update(
                status='conflict',
                maximumHalo=format_version(parsed_requirement['maximum']),
                reason='plugin excludes this Halo core version',
            )
            conflicts.append(item)
        else:
            item['status'] = 'compatible'
            if minimum is not None:
                item['minimumHalo'] = format_version(minimum)
            if parsed_requirement['maximum'] is not None:
                item['maximumHalo'] = format_version(parsed_requirement['maximum'])
            compatible.append(item)
    return {
        'targetVersion': format_version(target),
        'compatible': compatible,
        'conflicts': conflicts,
        'reviews': reviews,
        'compatibleCount': len(compatible),
        'conflictCount': len(conflicts),
        'reviewCount': len(reviews),
    }


def _error(edition: str, upstream: str, message: str) -> dict:
    return {'edition': edition, 'upstream': upstream, 'message': message}


def check_all(skills_root: Path, *, editions=('community', 'official-distribution'), timeout: int = 20, http_safe=None, git_runner=None) -> dict:
    skills_root = Path(skills_root).resolve()
    baseline = read_core_baseline(skills_root)
    updates, errors, releases = [], [], []
    up_to_date_count = 0
    for edition in editions:
        try:
            release = fetch_community_release(timeout=timeout, git_runner=git_runner) if edition == 'community' else fetch_official_release(http_safe=http_safe, timeout=timeout)
            releases.append(release)
            upstream_version = parse_version(release['version'])
            if upstream_version < baseline['highWaterVersionTuple']:
                errors.append(_error(edition, release['upstream'], f'Upstream version {release["version"]} is older than recorded version {baseline["highWaterVersion"]}'))
            elif upstream_version > baseline['versionTuple']:
                update = {
                    'product': 'Halo',
                    'edition': release['edition'],
                    'baselineVersion': baseline['version'],
                    'upstreamVersion': release['version'],
                    'sourceKind': release['sourceKind'],
                    'releaseUrl': release['releaseUrl'],
                    'upstream': release['upstream'],
                    'requiresManualReview': bool(release.get('requiresManualReview')),
                }
                if release.get('sourceRef'):
                    update['sourceRef'] = release['sourceRef']
                if release.get('sourceCommit'):
                    update['sourceCommit'] = release['sourceCommit']
                update['pluginCompatibility'] = scan_plugin_compatibility(skills_root, release['version'])
                updates.append(update)
            else:
                up_to_date_count += 1
        except Exception as exc:
            upstream = COMMUNITY_REPO_URL.removesuffix('.git') if edition == 'community' else OFFICIAL_RELEASE_URL
            errors.append(_error(edition, upstream, str(exc)))
    checked_at = dt.datetime.now(dt.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
    updates.sort(key=lambda item: (item['edition'], item['upstreamVersion']))
    errors.sort(key=lambda item: (item['edition'], item['message']))
    return {
        'checkedAt': checked_at,
        'skillsRoot': str(skills_root),
        'baselineVersion': baseline['version'],
        'editions': list(editions),
        'totalCoreEditions': len(editions),
        'upToDateCount': up_to_date_count,
        'coreUpdatesCount': len(updates),
        'errorCount': len(errors),
        'updates': updates,
        'errors': errors,
        'releases': releases,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--skills-root', type=Path, default=DEFAULT_SKILLS_ROOT)
    parser.add_argument('--edition', choices=('community', 'official', 'all'), default='all')
    parser.add_argument('--timeout', type=int, default=20)
    args = parser.parse_args(argv)
    if args.timeout <= 0:
        parser.error('--timeout must be positive')
    try:
        skills_root = args.skills_root.resolve()
        if not skills_root.is_dir():
            raise RuntimeError(f'skillsRoot not found: {skills_root}')
        editions = ('community',) if args.edition == 'community' else ('official-distribution',) if args.edition == 'official' else ('community', 'official-distribution')
        report = check_all(skills_root, editions=editions, timeout=args.timeout)
    except Exception as exc:
        print(json.dumps({'status': 'blocked', 'error': str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report['errorCount'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
