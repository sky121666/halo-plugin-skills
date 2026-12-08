#!/usr/bin/env python3
"""Read-only upstream release detector for halo-plugin-skills.

Pure Python 3 standard library (plus system `git` and `curl`), zero repo mutations,
zero secret logging. Always loads the bundled `inspect-plugin-url.py` helper and treats
`--skills-root` strictly as untrusted data.
"""
import argparse
import concurrent.futures
import datetime as dt
import importlib.util
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SKILLS_ROOT = REPO_ROOT / 'skills'
BUNDLED_INSPECTOR_PATH = DEFAULT_SKILLS_ROOT / 'halo-plugin-skill-creator/scripts/inspect-plugin-url.py'
USER_AGENT = 'halo-plugin-skills-release-checker/1.0'
FIELD_RE = re.compile(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', re.M)
INDEX_ROW_RE = re.compile(r'\| `([^`]+)` \| \[(halo-plugin-[^\]]+)\]\(\.\./\.\./[^)]+/SOURCE\.md\)')
HEX_SHA_RE = re.compile(r'^[0-9a-f]{40}$')
STRICT_VERSION_RE = re.compile(r'^\d+\.\d+\.\d+$')
OFFICIAL_DISTRIBUTION_HOSTS = frozenset({'www.halo.run'})
NON_PLUGIN_SKILLS = frozenset({
    'halo-plugin-adaptation-contract',
    'halo-plugin-dev',
    'halo-plugin-skill-creator',
})
DEFAULT_CONCURRENCY = 6
MAX_CONCURRENCY = 32


def load_inspector():
    """Always load the helper bundled with this script; never execute code from `--skills-root`."""
    if not BUNDLED_INSPECTOR_PATH.is_file():
        raise RuntimeError(f'Unable to locate bundled helper: {BUNDLED_INSPECTOR_PATH}')
    spec = importlib.util.spec_from_file_location('inspect_plugin_url', BUNDLED_INSPECTOR_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def parse_source_md(file_path: Path):
    text = file_path.read_text(encoding='utf-8')
    return dict(FIELD_RE.findall(text))


def discover_managed_plugins(skills_root: Path):
    """Discover managed plugin skills, capturing per-plugin discovery errors instead of aborting."""
    entries = []
    discovery_errors = []
    errored_skills = set()

    try:
        children = sorted(skills_root.iterdir(), key=lambda p: p.name)
    except OSError as exc:
        discovery_errors.append({
            'skill': None,
            'pluginId': None,
            'upstream': None,
            'message': f'Failed to enumerate skills directory: {exc}',
        })
        return entries, discovery_errors

    for entry in children:
        if not entry.name.startswith('halo-plugin-') or entry.name in NON_PLUGIN_SKILLS:
            continue
        try:
            if not entry.is_dir():
                continue
            src_path = entry / 'SOURCE.md'
            if not src_path.is_file():
                errored_skills.add(entry.name)
                discovery_errors.append({
                    'skill': entry.name,
                    'pluginId': None,
                    'upstream': None,
                    'message': f'Missing SOURCE.md in {entry.name}',
                })
                continue
            fields = parse_source_md(src_path)
        except (OSError, UnicodeError) as exc:
            errored_skills.add(entry.name)
            discovery_errors.append({
                'skill': entry.name,
                'pluginId': None,
                'upstream': None,
                'message': f'Failed to read SOURCE.md: {exc}',
            })
            continue
        if fields.get('auditScope') != 'halo-plugin':
            errored_skills.add(entry.name)
            discovery_errors.append({
                'skill': entry.name,
                'pluginId': fields.get('haloPluginId'),
                'upstream': fields.get('upstream'),
                'message': f'Unexpected or missing auditScope in SOURCE.md: {fields.get("auditScope")!r}',
            })
            continue
        base_ver = (fields.get('version') or '').strip()
        if not STRICT_VERSION_RE.fullmatch(base_ver):
            errored_skills.add(entry.name)
            discovery_errors.append({
                'skill': entry.name,
                'pluginId': fields.get('haloPluginId'),
                'upstream': fields.get('upstream'),
                'message': f'Missing or invalid baseline version in SOURCE.md: {fields.get("version")!r}',
            })
            continue
        entries.append({
            'skill': entry.name,
            'pluginId': fields.get('haloPluginId'),
            'sourceKind': fields.get('sourceKind'),
            'baselineVersion': base_ver,
            'baselineCommit': _valid_sha(fields.get('sourceCommit')),
            'recordedLatestVersion': fields.get('latestVersion'),
            'sourceRef': fields.get('sourceRef') or None,
            'upstream': fields.get('upstream'),
            'releaseHistory': fields.get('releaseHistory') or None,
        })

    # When the managed router index exists, ensure no indexed skill silently vanished.
    index_path = skills_root / 'halo-plugin-adaptation-contract/references/plugin-skill-index.md'
    try:
        index_exists = index_path.exists()
    except OSError as exc:
        index_exists = False
        discovery_errors.append({
            'skill': 'halo-plugin-adaptation-contract',
            'pluginId': None,
            'upstream': None,
            'message': f'Failed to stat plugin-skill-index.md: {exc}',
        })
    if index_exists:
        try:
            index_text = index_path.read_text(encoding='utf-8')
        except (OSError, UnicodeError) as exc:
            discovery_errors.append({
                'skill': 'halo-plugin-adaptation-contract',
                'pluginId': None,
                'upstream': None,
                'message': f'Failed to read plugin-skill-index.md: {exc}',
            })
        else:
            discovered_names = {e['skill'] for e in entries}
            for pid, sname in INDEX_ROW_RE.findall(index_text):
                if sname not in discovered_names and sname not in errored_skills:
                    errored_skills.add(sname)
                    discovery_errors.append({
                        'skill': sname,
                        'pluginId': pid,
                        'upstream': None,
                        'message': f'Skill {sname} is listed in plugin-skill-index.md but missing from {skills_root.name}/',
                    })

    return entries, discovery_errors


def _valid_sha(sha):
    return sha if isinstance(sha, str) and HEX_SHA_RE.fullmatch(sha) else None


def check_github_plugin(item, inspector, gh_token=None):
    upstream = str(item.get('upstream') or '').strip()
    m = inspector.GITHUB_UPSTREAM_EXACT_RE.fullmatch(upstream)
    if not m:
        raise ValueError(f'Unsupported GitHub upstream URL: {upstream}')
    owner, repo = m.group(1), m.group(2)

    base_ver = str(item.get('baselineVersion') or '').strip()
    base_parsed = inspector.parse_stable_semver(base_ver) if STRICT_VERSION_RE.fullmatch(base_ver) else None
    if not base_parsed:
        raise ValueError(f'Missing or invalid baselineVersion for {item.get("skill")}: {item.get("baselineVersion")!r}')
    old_ref = item.get('sourceRef') or f'v{base_ver}'

    # 1. Primary tag & peeled commit discovery via `git ls-remote` (rate-limit-free)
    tags = inspector.list_github_stable_tags(owner, repo)
    best = (
        max(
            tags.values(),
            key=lambda x: (x['tuple'], x['tag'] == old_ref, x['tag'].startswith('v'), x['tag']),
        )
        if tags
        else None
    )

    # 2. Optional GitHub Releases latest lookup (network/API failure is non-fatal)
    rel_data = None
    try:
        code, body = inspector.http_get(
            f'https://api.github.com/repos/{owner}/{repo}/releases/latest',
            gh_token=gh_token,
            accept='application/vnd.github+json',
            timeout=12,
            user_agent=USER_AGENT,
            allowed_hosts={'api.github.com'},
        )
        if code == 200:
            parsed_json = json.loads(body)
            if isinstance(parsed_json, dict):
                rel_data = parsed_json
    except Exception:
        rel_data = None

    release_url = None
    if rel_data and not rel_data.get('draft') and not rel_data.get('prerelease') and rel_data.get('tag_name'):
        rel_tag = str(rel_data['tag_name']).strip()
        rel_parsed = inspector.parse_stable_semver(rel_tag)
        if rel_parsed and (best is None or rel_parsed[1] >= best['tuple']):
            # Keep the advertised tag's own ref, peeled commit SHA, and release notes URL paired together.
            matched_tag = tags.get(rel_tag)
            commit = _valid_sha(matched_tag['commit']) if matched_tag else None
            if not commit:
                commit = _valid_sha(inspector.resolve_github_tag_commit(owner, repo, rel_tag))
            if not commit:
                raise RuntimeError(
                    f'Unable to resolve 40-char commit SHA for advertised release tag {rel_tag} on {owner}/{repo}'
                )
            best = {
                'tag': rel_tag,
                'version': rel_parsed[0],
                'tuple': rel_parsed[1],
                'commit': commit,
            }
            release_url = rel_data.get('html_url') or None

    if not best:
        raise RuntimeError(f'No stable X.Y.Z tag found on {owner}/{repo}')
    if not _valid_sha(best.get('commit')):
        raise RuntimeError(f'Missing valid 40-char commit SHA for tag {best["tag"]} on {owner}/{repo}')

    baseline_commit = _valid_sha(item.get('baselineCommit') or item.get('sourceCommit'))
    rec_raw = str(item.get('recordedLatestVersion') or '').strip()
    rec_parsed = inspector.parse_stable_semver(rec_raw) if STRICT_VERSION_RE.fullmatch(rec_raw) else None
    high_water_tuple = max(base_parsed[1], rec_parsed[1]) if rec_parsed else base_parsed[1]
    high_water_ver = rec_parsed[0] if (rec_parsed and rec_parsed[1] > base_parsed[1]) else base_ver
    if best['tuple'] < high_water_tuple:
        raise RuntimeError(
            f'Upstream version regression for {owner}/{repo}: '
            f'latest tag {best["version"]} ({best["tag"]}) is lower than recorded version {high_water_ver} '
            '(possible retracted release)'
        )
    if baseline_commit:
        base_tag_info = tags.get(old_ref) if tags else None
        if base_tag_info is not None and base_tag_info.get('commit') != baseline_commit:
            raise RuntimeError(
                f'Tag commit SHA drift for {owner}/{repo} {old_ref} ({base_ver}): '
                f'upstream {str(base_tag_info.get("commit"))[:12]} != baseline {baseline_commit[:12]}'
            )
        if best['tuple'] == base_parsed[1] and best['commit'] != baseline_commit:
            raise RuntimeError(
                f'Tag commit SHA drift for {owner}/{repo} {best["tag"]} ({best["version"]}): '
                f'upstream {best["commit"][:12]} != baseline {baseline_commit[:12]}'
            )
    has_update = best['tuple'] > base_parsed[1]

    return {
        'skill': item['skill'],
        'pluginId': item['pluginId'],
        'sourceKind': item['sourceKind'],
        'baselineVersion': base_ver,
        'baselineCommit': baseline_commit,
        'recordedLatestVersion': item.get('recordedLatestVersion'),
        'upstreamVersion': best['version'],
        'upstreamRef': best['tag'],
        'upstreamCommit': best['commit'],
        'hasUpdate': has_update,
        'compareUrl': f'https://github.com/{owner}/{repo}/compare/{old_ref}...{best["tag"]}' if has_update else None,
        'releaseUrl': release_url or f'https://github.com/{owner}/{repo}/releases/tag/{best["tag"]}',
    }


def check_official_distribution_plugin(item, inspector):
    upstream = str(item.get('upstream') or '').strip()
    url = str(item.get('releaseHistory') or f'{upstream.rstrip("/")}/releases').strip()

    def _fetch(target_url):
        return inspector.http_get(
            target_url,
            accept='text/html,application/xhtml+xml',
            timeout=12,
            user_agent=USER_AGENT,
            allowed_hosts=OFFICIAL_DISTRIBUTION_HOSTS,
        )

    base_ver = str(item.get('baselineVersion') or '').strip()
    base_parsed = inspector.parse_stable_semver(base_ver) if STRICT_VERSION_RE.fullmatch(base_ver) else None
    if not base_parsed:
        raise ValueError(f'Missing or invalid baselineVersion for {item.get("skill")}: {item.get("baselineVersion")!r}')

    _, releases_html = _fetch(url)
    best = inspector.parse_halo_store_releases(
        url,
        releases_html,
        _fetch,
        plugin_id=item.get('pluginId'),
    )
    rec_raw = str(item.get('recordedLatestVersion') or '').strip()
    rec_parsed = inspector.parse_stable_semver(rec_raw) if STRICT_VERSION_RE.fullmatch(rec_raw) else None
    high_water_tuple = max(base_parsed[1], rec_parsed[1]) if rec_parsed else base_parsed[1]
    high_water_ver = rec_parsed[0] if (rec_parsed and rec_parsed[1] > base_parsed[1]) else base_ver
    if best['tuple'] < high_water_tuple:
        raise RuntimeError(
            f'Upstream version regression at {url}: '
            f'latest Halo Store release {best["version"]} is lower than recorded version {high_water_ver} '
            '(possible retracted release)'
        )
    has_update = best['tuple'] > base_parsed[1]

    return {
        'skill': item['skill'],
        'pluginId': item['pluginId'],
        'sourceKind': item['sourceKind'],
        'baselineVersion': base_ver,
        'recordedLatestVersion': item.get('recordedLatestVersion'),
        'upstreamVersion': best['version'],
        'upstreamRef': best['version'],
        'upstreamCommit': None,
        'hasUpdate': has_update,
        'compareUrl': None,
        'releaseUrl': best['releaseUrl'],
    }


def check_all(skills_root: Path, inspector=None, gh_token=None, concurrency: int = DEFAULT_CONCURRENCY):
    if inspector is None:
        inspector = load_inspector()
    if gh_token is None:
        gh_token = inspector.get_github_token()

    entries, discovery_errors = discover_managed_plugins(skills_root)
    if not entries and not discovery_errors:
        discovery_errors.append({
            'skill': None,
            'pluginId': None,
            'upstream': None,
            'message': f'No managed halo-plugin-* skills found in {skills_root}',
        })

    max_workers = max(1, min(int(concurrency), MAX_CONCURRENCY, len(entries) or 1))

    def _run_one(item):
        try:
            kind = item.get('sourceKind')
            if kind == 'github':
                return True, check_github_plugin(item, inspector, gh_token=gh_token)
            if kind == 'official-distribution':
                return True, check_official_distribution_plugin(item, inspector)
            raise ValueError(f'Unsupported sourceKind: {kind}')
        except Exception as exc:
            return False, {
                'skill': item['skill'],
                'pluginId': item.get('pluginId'),
                'upstream': item.get('upstream'),
                'message': str(exc),
            }

    settled = []
    if entries:
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
            settled = list(pool.map(_run_one, entries))

    results = sorted((val for ok, val in settled if ok), key=lambda r: r['skill'])
    errors = sorted(
        discovery_errors + [val for ok, val in settled if not ok],
        key=lambda e: (e.get('skill') or '', e.get('message') or ''),
    )
    updates = [r for r in results if r['hasUpdate']]
    plugin_error_skills = {
        e['skill'] for e in discovery_errors
        if e.get('skill') and e['skill'] not in NON_PLUGIN_SKILLS
    }

    checked_at = dt.datetime.now(dt.timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')
    return {
        'checkedAt': checked_at,
        'skillsRoot': str(skills_root),
        'totalPlugins': len(entries) + len(plugin_error_skills),
        'upToDateCount': len(results) - len(updates),
        'updatesCount': len(updates),
        'errorCount': len(errors),
        'updates': updates,
        'errors': errors,
        'plugins': results,
    }


def _positive_concurrency(raw: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f'invalid integer: {raw}') from exc
    if not (1 <= value <= MAX_CONCURRENCY):
        raise argparse.ArgumentTypeError(f'must be between 1 and {MAX_CONCURRENCY}')
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Read-only detector comparing managed Halo plugin skill baselines against upstream stable releases.',
        epilog=(
            'Environment: GITHUB_TOKEN / GH_TOKEN (optional, falls back to `gh auth token`). '
            'Exit codes: 0 = no errors, 1 = one or more detection/discovery errors, 2 = invalid args or missing skills root.'
        ),
    )
    parser.add_argument(
        '--skills-root',
        type=Path,
        default=DEFAULT_SKILLS_ROOT,
        help='Directory containing halo-plugin-* skills (default: ./skills)',
    )
    parser.add_argument(
        '--concurrency',
        type=_positive_concurrency,
        default=DEFAULT_CONCURRENCY,
        help=f'Max parallel upstream checks, 1-{MAX_CONCURRENCY} (default: {DEFAULT_CONCURRENCY})',
    )
    args = parser.parse_args(argv)
    skills_root = args.skills_root.resolve()
    if not skills_root.is_dir():
        print(json.dumps({'status': 'blocked', 'error': f'skillsRoot not found: {skills_root}'}, ensure_ascii=False), file=sys.stderr)
        return 2

    report = check_all(skills_root, concurrency=args.concurrency)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report['errorCount'] > 0 else 0


if __name__ == '__main__':
    raise SystemExit(main())
