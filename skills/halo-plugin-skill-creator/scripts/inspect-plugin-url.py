#!/usr/bin/env python3
"""Read-only upstream URL inspector and shared release-probe facade for Halo plugin skills.

Delegates HTTPS transport to sibling `_http_safe.py` and Halo App Store parsing to sibling
`_halo_store.py`, keeping all historical exports compatible for callers and offline tests.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess


def _load_sibling(module_name: str, filename: str):
    target = Path(__file__).resolve().with_name(filename)
    if not target.is_file():
        raise RuntimeError(f'Missing bundled sibling module: {target}')
    spec = importlib.util.spec_from_file_location(module_name, target)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_http_safe = _load_sibling('halo_skills_http_safe', '_http_safe.py')
_halo_store = _load_sibling('halo_skills_halo_store', '_halo_store.py')

# Backward-compatible re-exports from `_http_safe`
DEFAULT_MAX_BYTES = _http_safe.DEFAULT_MAX_BYTES
STDERR_TAIL_LIMIT = _http_safe.STDERR_TAIL_LIMIT
CURL_META_PREFIX = _http_safe.CURL_META_PREFIX
REDIRECT_CODES = _http_safe.REDIRECT_CODES
_is_disallowed_ip_literal = _http_safe.is_disallowed_ip_literal
_validate_https_url = _http_safe.validate_https_url
_sanitize_curl_value = _http_safe.sanitize_curl_value
_build_curl_config = _http_safe.build_curl_config
_parse_curl_stderr = _http_safe.parse_curl_stderr
http_get = _http_safe.http_get
http_post_json = _http_safe.http_post_json

# Backward-compatible re-exports from `_halo_store`
SEMVER_RE = _halo_store.SEMVER_RE
VERSION_TOKEN_RE = _halo_store.VERSION_TOKEN_RE
HALO_STORE_RE = _halo_store.HALO_STORE_RE
RELEASE_SLUG_RE = _halo_store.RELEASE_SLUG_RE
parse_stable_semver = _halo_store.parse_stable_semver
_classify_version_token = _halo_store.classify_version_token
_iter_jar_filenames = _halo_store.iter_jar_filenames
_extract_title_text = _halo_store.extract_title_text
_flatten_html_text = _halo_store.flatten_html_text
_ReleaseLinkParser = _halo_store.ReleaseLinkParser
_collect_all_release_entries = _halo_store.collect_all_release_entries
extract_halo_store_release_entries = _halo_store.extract_halo_store_release_entries
extract_halo_store_release_slugs = _halo_store.extract_halo_store_release_slugs
extract_halo_store_release_version = _halo_store.extract_halo_store_release_version
parse_halo_store_releases = _halo_store.parse_halo_store_releases

HEX_SHA_RE = re.compile(r'^[0-9a-f]{40}$')
GITHUB_REPO_RE = re.compile(r'https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)')
GITHUB_UPSTREAM_EXACT_RE = re.compile(r'^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$')
GITHUB_SLUG_PART_RE = re.compile(r'^[A-Za-z0-9_.-]+$')
IGNORED_GH_OWNERS = frozenset({
    'user-attachments', 'orgs', 'topics', 'sponsors', 'apps', 'marketplace',
    'settings', 'features', 'security', 'collections', 'events', 'explore',
    'about', 'pricing', 'login', 'signup', 'issues', 'pulls', 'notifications', 'search',
})
IGNORED_GH_REPOS = frozenset({
    ('halo-dev', 'halo'),
    ('halo-dev', 'docs'),
    ('halo-dev', 'console'),
    ('halo-dev', 'cli'),
    ('halo-dev', 'dev-skills'),
})


def get_github_token():
    for key in ('GITHUB_TOKEN', 'GH_TOKEN'):
        val = os.environ.get(key, '').strip()
        if val:
            return val
    try:
        out = subprocess.check_output(['gh', 'auth', 'token'], text=True, stderr=subprocess.DEVNULL, timeout=2.5)
        return out.strip() or None
    except Exception:
        return None


def parse_git_ls_remote_tags(raw_stdout):
    """Parse `git ls-remote --tags` output, preferring peeled commit SHAs and strict X.Y.Z tags."""
    tags = {}
    for line in str(raw_stdout or '').splitlines():
        parts = line.strip().split()
        if len(parts) != 2 or not parts[1].startswith('refs/tags/'):
            continue
        sha, ref = parts
        if not HEX_SHA_RE.fullmatch(sha):
            continue
        peeled = ref.endswith('^{}')
        tname = ref[len('refs/tags/'):-3 if peeled else None]
        parsed = parse_stable_semver(tname)
        if not parsed:
            continue
        ver_str, ver_tuple = parsed
        prev = tags.get(tname)
        if not prev or peeled:
            tags[tname] = {'tag': tname, 'version': ver_str, 'tuple': ver_tuple, 'commit': sha}
    return tags


def _git_env_noninteractive():
    env = os.environ.copy()
    env['GIT_TERMINAL_PROMPT'] = '0'
    return env


def _validate_github_owner_repo(owner, repo):
    owner_clean = str(owner or '').strip()
    repo_clean = str(repo or '').strip().removesuffix('.git')
    if (
        not GITHUB_SLUG_PART_RE.fullmatch(owner_clean)
        or not GITHUB_SLUG_PART_RE.fullmatch(repo_clean)
        or owner_clean in {'.', '..'}
        or repo_clean in {'.', '..'}
        or owner_clean.startswith('-')
        or repo_clean.startswith('-')
    ):
        raise ValueError(f'Invalid GitHub owner/repo: {owner!r}/{repo!r}')
    return owner_clean, repo_clean


def list_github_stable_tags(owner, repo, timeout=15):
    owner_clean, repo_clean = _validate_github_owner_repo(owner, repo)
    upstream = f'https://github.com/{owner_clean}/{repo_clean}'
    raw = subprocess.check_output(
        ['git', 'ls-remote', '--tags', '--', f'{upstream}.git'],
        text=True,
        stderr=subprocess.DEVNULL,
        timeout=timeout,
        env=_git_env_noninteractive(),
    )
    return parse_git_ls_remote_tags(raw)


def resolve_github_tag_commit(owner, repo, tag_name, timeout=15):
    """Resolve a single stable tag's peeled 40-char commit SHA."""
    owner_clean, repo_clean = _validate_github_owner_repo(owner, repo)
    if not parse_stable_semver(tag_name):
        return None
    upstream = f'https://github.com/{owner_clean}/{repo_clean}'
    try:
        raw = subprocess.check_output(
            ['git', 'ls-remote', '--tags', '--', f'{upstream}.git', f'refs/tags/{tag_name}', f'refs/tags/{tag_name}^{{}}'],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=timeout,
            env=_git_env_noninteractive(),
        )
    except Exception:
        return None
    parsed = parse_git_ls_remote_tags(raw)
    entry = parsed.get(tag_name)
    sha = entry['commit'] if entry else None
    return sha if sha and HEX_SHA_RE.fullmatch(sha) else None


def suggest_slug(repo_or_id):
    s = repo_or_id.strip()
    s = re.sub(r'^(?:halo-plugin-|plugin-|Plugin)', '', s)
    s = re.sub(r'([a-z0-9])([A-Z])', r'\1-\2', s).lower()
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s or 'custom'


def is_test_path(path: str) -> bool:
    low = path.replace('\\', '/').lower()
    parts = [seg for seg in low.split('/') if seg]
    if any(seg in {'__test__', '__tests__', 'tests'} for seg in parts):
        return True
    if '/src/test/' in f'/{low}':
        return True
    fname = parts[-1] if parts else ''
    return bool(
        re.search(r'(?:\.(?:test|spec)\.[a-z0-9]+|(?:tests?)\.(?:java|kt)|_test\.py)$', fname)
        or fname.startswith('test_') and fname.endswith('.py')
    )


def _strip_yaml_scalar(raw: str):
    val = raw.strip()
    if not val or val.startswith('#'):
        return None
    if val[0] in ('"', "'"):
        quote = val[0]
        end = val.find(quote, 1)
        if end != -1:
            inner = val[1:end].strip()
            return inner or None
        return val[1:].strip() or None
    if ' #' in val:
        val = val.split(' #', 1)[0].rstrip()
    elif '\t#' in val:
        val = val.split('\t#', 1)[0].rstrip()
    return val or None


def parse_plugin_yaml(yaml_text):
    """Linear-time line-by-line parser for Halo `plugin.yaml` metadata/spec fields."""
    plugin_id = None
    requires_halo = None
    display_name = None
    fallback_requires = None
    fallback_display = None

    section = None
    metadata_child_indent = None
    spec_child_indent = None
    for line in str(yaml_text or '').splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            continue
        indent = len(line) - len(line.lstrip(' \t'))
        if indent == 0:
            metadata_child_indent = None
            spec_child_indent = None
            key_part, sep, rest = stripped.partition(':')
            if sep and re.fullmatch(r'[A-Za-z0-9_-]+', key_part):
                rest_clean = rest.strip()
                section = key_part if (not rest_clean or rest_clean.startswith('#')) else None
            else:
                section = None
            continue

        # Record direct child indentation BEFORE checking scalar value so mapping keys
        # like `metadata.annotations:` (empty scalar) set the true child indent.
        if section == 'metadata':
            if metadata_child_indent is None or indent < metadata_child_indent:
                metadata_child_indent = indent
        elif section == 'spec':
            if spec_child_indent is None or indent < spec_child_indent:
                spec_child_indent = indent

        key_part, sep, rest = stripped.partition(':')
        if not sep:
            continue
        key = key_part.strip()
        val = _strip_yaml_scalar(rest)
        if val is None:
            continue

        if section == 'metadata':
            if indent == metadata_child_indent and key == 'name' and plugin_id is None:
                plugin_id = val.split()[0]
        elif section == 'spec':
            if indent == spec_child_indent:
                if key == 'requires' and requires_halo is None:
                    requires_halo = val
                elif key == 'displayName' and display_name is None:
                    display_name = val
        else:
            if key == 'requires' and fallback_requires is None:
                fallback_requires = val
            elif key == 'displayName' and fallback_display is None:
                fallback_display = val

    return {
        'haloPluginId': plugin_id,
        'requiresHalo': requires_halo or fallback_requires,
        'displayName': display_name or fallback_display,
    }


def inspect_github(owner, repo, gh_token):
    owner, repo = _validate_github_owner_repo(owner, repo)
    upstream = f'https://github.com/{owner}/{repo}'
    tags = list_github_stable_tags(owner, repo)
    if not tags:
        raise RuntimeError(f'No stable X.Y.Z git tag found in {upstream}')

    best = max(tags.values(), key=lambda x: (x['tuple'], x['tag'].startswith('v'), x['tag']))
    commit = best['commit']

    manifest_path = None
    manifest_info = {}
    for candidate in ('src/main/resources/plugin.yaml', 'plugin.yaml', 'app/src/main/resources/plugin.yaml'):
        try:
            code, body = http_get(
                f'https://raw.githubusercontent.com/{owner}/{repo}/{commit}/{candidate}',
                allowed_hosts={'raw.githubusercontent.com'},
            )
            if code == 200 and 'kind: Plugin' in body:
                manifest_path = candidate
                manifest_info = parse_plugin_yaml(body)
                break
        except Exception:
            continue

    tree_highlights = {
        'docs': [],
        'finders': [],
        'routers': [],
        'processors': [],
        'templates': [],
        'stylesAndWidgets': [],
        'settings': [],
    }
    try:
        code, tree_body = http_get(
            f'https://api.github.com/repos/{owner}/{repo}/git/trees/{commit}?recursive=1',
            gh_token=gh_token,
            accept='application/vnd.github+json',
            allowed_hosts={'api.github.com'},
        )
        if code == 200:
            tree = json.loads(tree_body).get('tree', [])
            for node in tree:
                if node.get('type') != 'blob':
                    continue
                p = node.get('path', '')
                if is_test_path(p):
                    continue
                low = p.lower()
                if low in {'readme.md', 'readme_zh.md'} or low.startswith(('dev/', 'docs/')) and low.endswith('.md'):
                    tree_highlights['docs'].append(p)
                elif 'finder' in low and low.endswith(('.java', '.kt')):
                    tree_highlights['finders'].append(p)
                elif ('router' in low or 'controller' in low or 'endpoint' in low) and low.endswith(('.java', '.kt')):
                    tree_highlights['routers'].append(p)
                elif any(k in low for k in ('processor', 'contenthandler', 'injector', 'dialect')) and low.endswith(('.java', '.kt')):
                    tree_highlights['processors'].append(p)
                elif low.endswith('.html') and ('template' in low or 'resources/' in low):
                    tree_highlights['templates'].append(p)
                elif low.endswith(('settings.yaml', 'plugin.yaml', 'reverseproxy.yaml', 'extensions.yaml', 'ext-definitions.yaml')):
                    tree_highlights['settings'].append(p)
                elif low.endswith(('.css', '.scss', '.ts', '.vue', '.js')) and not low.startswith(('console/', 'ui/src/views')):
                    if len(tree_highlights['stylesAndWidgets']) < 25:
                        tree_highlights['stylesAndWidgets'].append(p)
    except Exception:
        pass

    candidate_surfaces = []
    if tree_highlights['routers']:
        candidate_surfaces.append('route')
    if tree_highlights['templates']:
        candidate_surfaces.append('template')
    if tree_highlights['finders']:
        candidate_surfaces.append('finder')
    proc_lows = [p.lower() for p in tree_highlights['processors']]
    if any(k in pl for pl in proc_lows for k in ('tagprocessor', 'dialect')):
        candidate_surfaces.append('template-tag')
    if any(k in pl for pl in proc_lows for k in ('headprocessor', 'footerprocessor', 'trackerprocessor', 'injector', 'contenthandler')):
        candidate_surfaces.append('script-injection')

    doc_rel = (
        next((d for d in tree_highlights['docs'] if 'theme' in d.lower()), None)
        or next((d for d in tree_highlights['docs'] if d.startswith('dev/')), None)
        or ('README.md' if 'README.md' in tree_highlights['docs'] else (tree_highlights['docs'][0] if tree_highlights['docs'] else 'README.md'))
    )
    manifest_pid = manifest_info.get('haloPluginId')
    pid = manifest_pid or repo
    pid_verified = bool(manifest_path and manifest_pid)
    slug = suggest_slug(repo if repo != pid else pid)
    aliases = sorted({pid, repo}, key=lambda x: (x != pid, x))
    manifest_url = (
        f'{upstream}/blob/{commit}/{manifest_path}'
        if manifest_path
        else None
    )

    result = {
        'sourceKind': 'github',
        'upstream': upstream,
        'suggestedSkillName': f'halo-plugin-{slug}',
        'suggestedSlug': slug,
        'haloPluginId': pid,
        'haloPluginAliases': aliases,
        'pluginIdSource': 'plugin-yaml' if pid_verified else 'github-repo-name',
        'pluginIdNeedsVerification': not pid_verified,
        'displayName': manifest_info.get('displayName'),
        'version': best['version'],
        'sourceRef': best['tag'],
        'sourceCommit': commit,
        'requiresHalo': manifest_info.get('requiresHalo'),
        'manifestUrl': manifest_url,
        'documentationUrl': f'{upstream}/blob/{commit}/{doc_rel}',
        'releaseNotesUrl': f'{upstream}/releases/tag/{best["tag"]}',
        'releaseHistoryUrl': f'{upstream}/releases',
        'candidateSurfaces': candidate_surfaces,
        'keyFilesToReview': tree_highlights,
    }
    return result


def inspect_halo_store(app_id, gh_token, allow_incomplete=False):
    store_url = f'https://www.halo.run/store/apps/{app_id}'

    def _fetch_store(target_url):
        return http_get(target_url, allowed_hosts={'www.halo.run'})

    _, store_html = _fetch_store(store_url)

    # If the linked repo lacks a fixed stable X.Y.Z tag (or is temporarily unresolvable),
    # fall back to Halo Store official-distribution metadata instead of failing triage.
    linked_github_repo = None
    github_fallback_reason = None
    repo_attr = re.search(
        r'repo-url=["\']https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?["\']',
        store_html,
    )
    if repo_attr:
        raw_owner, raw_repo = repo_attr.group(1), repo_attr.group(2).removesuffix('.git')
        if raw_owner.lower() not in IGNORED_GH_OWNERS and (raw_owner.lower(), raw_repo.lower()) not in IGNORED_GH_REPOS:
            try:
                owner, repo = _validate_github_owner_repo(raw_owner, raw_repo)
                linked_github_repo = f'https://github.com/{owner}/{repo}'
                gh_result = inspect_github(owner, repo, gh_token)
                gh_result['discoveredViaHaloStore'] = store_url
                return gh_result
            except (RuntimeError, ValueError, subprocess.SubprocessError, OSError) as exc:
                github_fallback_reason = str(exc)

    releases_url = f'{store_url}/releases'
    _, rel_html = _fetch_store(releases_url)
    best_rel = None
    release_parse_error = None
    try:
        best_rel = parse_halo_store_releases(releases_url, rel_html, _fetch_store)
    except RuntimeError as exc:
        if not allow_incomplete:
            raise
        best_rel = None
        release_parse_error = str(exc)

    latest_release_url = best_rel['releaseUrl'] if best_rel else releases_url
    detail_html = best_rel['detailHtml'] if best_rel else rel_html
    text_flat = _flatten_html_text(detail_html)

    req_m = re.search(r'(?:Halo\s*版本|requires)\s*[:：]?\s*(>=\s*\d+\.\d+\.\d+)', text_flat, re.I)
    if not req_m:
        req_m = re.search(r'(>=\s*\d+\.\d+\.\d+)', text_flat)

    def _is_plugin_jar(name: str) -> bool:
        low = name.lower()
        return low != 'halo' and not low.startswith('halo-core')

    if best_rel is not None:
        jar_names = [
            name for name, ver in _iter_jar_filenames(detail_html)
            if _is_plugin_jar(name) and ver.lstrip('vV') == best_rel['version']
        ]
    else:
        jar_names = []
    docs_m = re.search(r'https://www\.halo\.run/docs/[A-Za-z0-9/_-]+', store_html)

    if jar_names:
        inferred_id = jar_names[0]
        plugin_id_source = 'jar-filename'
    else:
        inferred_id = app_id
        plugin_id_source = 'halo-store-app-id'
    slug = suggest_slug(inferred_id)

    if linked_github_repo:
        note = (
            f'Linked GitHub repository ({linked_github_repo}) did not yield a fixed stable X.Y.Z tag '
            f'({github_fallback_reason}); fell back to Halo Store official-distribution probing. '
            'Verify the real metadata.name (haloPluginId) from the release package plugin.yaml before scaffolding '
            '(JAR filename prefixes may differ from metadata.name).'
        )
    else:
        note = (
            'No public GitHub repository linked on Halo Store page; inspect official documentation and release notes. '
            'Verify the real metadata.name (haloPluginId) before scaffolding.'
        )

    result = {
        'sourceKind': 'official-distribution',
        'upstream': store_url,
        'suggestedSkillName': f'halo-plugin-{slug}',
        'suggestedSlug': slug,
        'haloPluginId': inferred_id,
        'haloPluginAliases': [inferred_id],
        'pluginIdSource': plugin_id_source,
        'pluginIdNeedsVerification': True,
        'version': best_rel['version'] if best_rel else None,
        'requiresHalo': req_m.group(1).replace(' ', '') if req_m else None,
        'documentationUrl': docs_m.group(0) if docs_m else store_url,
        'requirementsEvidenceUrl': latest_release_url,
        'releaseNotesUrl': latest_release_url,
        'releaseHistoryUrl': releases_url,
        'note': note,
    }
    if linked_github_repo:
        result['linkedGithubRepo'] = linked_github_repo
    if github_fallback_reason:
        result['fallbackReason'] = github_fallback_reason
    if release_parse_error:
        result['releaseParseError'] = release_parse_error
    return result


def inspect_url(url, allow_incomplete=False):
    gh_token = get_github_token()
    m_gh = GITHUB_REPO_RE.search(url)
    if m_gh:
        return inspect_github(m_gh.group(1), m_gh.group(2), gh_token)
    m_store = HALO_STORE_RE.search(url)
    if m_store:
        return inspect_halo_store(m_store.group(1), gh_token, allow_incomplete=allow_incomplete)

    # Generic docs URL: pin redirects to the initial HTTPS origin (rejecting non-global IP literals)
    _, page_html = http_get(url)
    seen_gh = set()
    for owner, repo in GITHUB_REPO_RE.findall(page_html):
        repo_clean = repo.rstrip('/').removesuffix('.git')
        key = (owner.lower(), repo_clean.lower())
        if key in seen_gh or key[0] in IGNORED_GH_OWNERS or key in IGNORED_GH_REPOS or key[1] == 'halo-plugin-skills':
            continue
        seen_gh.add(key)
        try:
            res = inspect_github(owner, repo_clean, gh_token)
            res['discoveredFromDocsUrl'] = url
            return res
        except (RuntimeError, ValueError, subprocess.SubprocessError, OSError):
            continue
    m_store2 = HALO_STORE_RE.search(page_html)
    if m_store2:
        res = inspect_halo_store(m_store2.group(1), gh_token, allow_incomplete=allow_incomplete)
        res['discoveredFromDocsUrl'] = url
        return res
    raise RuntimeError(f'Could not locate a GitHub plugin repository or Halo Store app from {url}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True, help='GitHub repo URL, Halo Store app URL, or official plugin docs URL')
    args = parser.parse_args()
    result = inspect_url(args.url.strip())
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    raise SystemExit(main())
