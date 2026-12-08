#!/usr/bin/env python3
"""Read-only upstream URL inspector for onboarding a new Halo plugin skill."""
import argparse
import html
import json
import os
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request

SEMVER_RE = re.compile(r'^v?(\d+)\.(\d+)\.(\d+)$')
GITHUB_REPO_RE = re.compile(r'https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)')
HALO_STORE_RE = re.compile(r'https://www\.halo\.run/store/apps/(app-[A-Za-z0-9]+)')
IGNORED_GH_REPOS = {
    ('halo-dev', 'halo'),
    ('halo-dev', 'docs'),
    ('halo-dev', 'console'),
    ('halo-dev', 'cli'),
    ('halo-dev', 'dev-skills'),
}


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


def http_get(url, gh_token=None, accept='text/html,application/json;q=0.9,*/*;q=0.8'):
    cmd = [
        'curl', '-fsSL', '--max-time', '15',
        '-H', 'User-Agent: halo-plugin-skill-creator/1.0',
        '-H', f'Accept: {accept}',
    ]
    if gh_token and urllib.parse.urlparse(url).netloc == 'api.github.com':
        cmd += ['-H', f'Authorization: Bearer {gh_token}']
    cmd.append(url)
    out = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=18)
    return 200, out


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


def parse_plugin_yaml(yaml_text):
    name_m = re.search(r'^metadata:\s*(?:\n(?:[ \t]+.*|\s*))*?\n[ \t]+name:\s*["\']?([^"\'\s#]+)', yaml_text, re.M)
    req_m = re.search(r'^\s*requires:\s*["\']?([^"\'\r\n#]+?)["\']?\s*$', yaml_text, re.M)
    disp_m = re.search(r'^\s*displayName:\s*["\']?([^"\'\r\n]+?)["\']?\s*$', yaml_text, re.M)
    return {
        'haloPluginId': name_m.group(1).strip() if name_m else None,
        'requiresHalo': req_m.group(1).strip() if req_m else None,
        'displayName': disp_m.group(1).strip() if disp_m else None,
    }


def inspect_github(owner, repo, gh_token):
    repo = repo.removesuffix('.git')
    upstream = f'https://github.com/{owner}/{repo}'
    raw = subprocess.check_output(
        ['git', 'ls-remote', '--tags', f'{upstream}.git'],
        text=True,
        timeout=15,
    )
    tags = {}
    for line in raw.splitlines():
        parts = line.strip().split()
        if len(parts) != 2 or not parts[1].startswith('refs/tags/'):
            continue
        sha, ref = parts
        peeled = ref.endswith('^{}')
        tname = ref[len('refs/tags/'):-3 if peeled else None]
        m = SEMVER_RE.fullmatch(tname)
        if not m:
            continue
        ver_tuple = tuple(int(x) for x in m.groups())
        ver_str = '.'.join(str(x) for x in ver_tuple)
        prev = tags.get(tname)
        if not prev or peeled:
            tags[tname] = {'tag': tname, 'version': ver_str, 'tuple': ver_tuple, 'commit': sha}

    if not tags:
        raise RuntimeError(f'No stable X.Y.Z git tag found in {upstream}')

    best = max(tags.values(), key=lambda x: x['tuple'])
    commit = best['commit']

    manifest_path = None
    manifest_info = {}
    for candidate in ('src/main/resources/plugin.yaml', 'plugin.yaml', 'app/src/main/resources/plugin.yaml'):
        try:
            code, body = http_get(f'https://raw.githubusercontent.com/{owner}/{repo}/{commit}/{candidate}')
            if code == 200 and 'kind: Plugin' in body:
                manifest_path = candidate
                manifest_info = parse_plugin_yaml(body)
                break
        except Exception:
            continue

    tree_highlights = {'docs': [], 'finders': [], 'routers': [], 'templates': [], 'stylesAndWidgets': [], 'settings': []}
    try:
        code, tree_body = http_get(
            f'https://api.github.com/repos/{owner}/{repo}/git/trees/{commit}?recursive=1',
            gh_token=gh_token,
            accept='application/vnd.github+json',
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
                elif low.endswith('.html') and ('template' in low or 'resources/' in low):
                    tree_highlights['templates'].append(p)
                elif low.endswith(('settings.yaml', 'plugin.yaml')):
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

    doc_rel = (
        next((d for d in tree_highlights['docs'] if 'theme' in d.lower()), None)
        or next((d for d in tree_highlights['docs'] if d.startswith('dev/')), None)
        or ('README.md' if 'README.md' in tree_highlights['docs'] else (tree_highlights['docs'][0] if tree_highlights['docs'] else 'README.md'))
    )
    pid = manifest_info.get('haloPluginId') or repo
    slug = suggest_slug(repo if repo != pid else pid)
    aliases = sorted({pid, repo}, key=lambda x: (x != pid, x))
    manifest_url = (
        f'{upstream}/blob/{commit}/{manifest_path}'
        if manifest_path
        else f'{upstream}/tree/{commit}'
    )

    return {
        'sourceKind': 'github',
        'upstream': upstream,
        'suggestedSkillName': f'halo-plugin-{slug}',
        'suggestedSlug': slug,
        'haloPluginId': pid,
        'haloPluginAliases': aliases,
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


def inspect_halo_store(app_id, gh_token):
    store_url = f'https://www.halo.run/store/apps/{app_id}'
    _, store_html = http_get(store_url)

    # Check Halo Store's explicit <repo-stats ... repo-url="https://github.com/..."> attribute
    repo_attr = re.search(r'repo-url="https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)"', store_html)
    if repo_attr:
        owner, repo = repo_attr.group(1), repo_attr.group(2).removesuffix('.git')
        if (owner, repo) not in IGNORED_GH_REPOS:
            gh_result = inspect_github(owner, repo, gh_token)
            gh_result['discoveredViaHaloStore'] = store_url
            return gh_result

    releases_url = f'{store_url}/releases'
    _, rel_html = http_get(releases_url)
    slugs = list(dict.fromkeys(re.findall(rf'/store/apps/{re.escape(app_id)}/releases/(app-release-[A-Za-z0-9]+)', rel_html)))
    latest_release_url = f'{store_url}/releases/{slugs[0]}' if slugs else releases_url
    detail_html = http_get(latest_release_url)[1] if slugs else rel_html
    text_flat = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', detail_html)))

    ver_m = re.search(r'(?:应用版本|版本)\s*[:：]?\s*[^\d]{0,20}?(\d+\.\d+\.\d+)', text_flat)
    req_m = re.search(r'(?:Halo\s*版本|requires)?\s*(>=\s*\d+\.\d+\.\d+)', text_flat)
    jar_m = re.search(r'([A-Za-z0-9_-]+)-\d+\.\d+\.\d+\.jar', detail_html)
    docs_m = re.search(r'https://www\.halo\.run/docs/[A-Za-z0-9/_-]+', store_html)

    inferred_id = jar_m.group(1) if jar_m else app_id
    slug = suggest_slug(inferred_id)
    return {
        'sourceKind': 'official-distribution',
        'upstream': store_url,
        'suggestedSkillName': f'halo-plugin-{slug}',
        'suggestedSlug': slug,
        'haloPluginId': inferred_id,
        'haloPluginAliases': [inferred_id],
        'version': ver_m.group(1) if ver_m else None,
        'requiresHalo': req_m.group(1).replace(' ', '') if req_m else None,
        'documentationUrl': docs_m.group(0) if docs_m else store_url,
        'requirementsEvidenceUrl': latest_release_url,
        'releaseNotesUrl': latest_release_url,
        'releaseHistoryUrl': releases_url,
        'note': 'No public GitHub repository linked on Halo Store page; inspect official documentation and release notes.',
    }


def inspect_url(url):
    gh_token = get_github_token()
    m_gh = GITHUB_REPO_RE.search(url)
    if m_gh:
        return inspect_github(m_gh.group(1), m_gh.group(2), gh_token)
    m_store = HALO_STORE_RE.search(url)
    if m_store:
        return inspect_halo_store(m_store.group(1), gh_token)

    # Generic docs URL: fetch page to discover linked GitHub repo or Halo Store app
    _, html = http_get(url)
    for owner, repo in GITHUB_REPO_RE.findall(html):
        repo_clean = repo.removesuffix('.git')
        if (owner, repo_clean) not in IGNORED_GH_REPOS:
            res = inspect_github(owner, repo_clean, gh_token)
            res['discoveredFromDocsUrl'] = url
            return res
    m_store2 = HALO_STORE_RE.search(html)
    if m_store2:
        res = inspect_halo_store(m_store2.group(1), gh_token)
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
    main()
