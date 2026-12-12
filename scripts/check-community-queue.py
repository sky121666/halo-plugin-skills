#!/usr/bin/env python3
"""Read-only scanner for pending community Issues and open Draft/Sync PRs."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
SAFE_SLUG_RE = re.compile(r'^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$')
ORIGIN_HTTPS_RE = re.compile(r'^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$')
ORIGIN_SSH_RE = re.compile(r'^git@github\.com:([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?$')


def _load_http_safe():
    target = REPO_ROOT / 'skills/halo-plugin-skill-creator/scripts/_http_safe.py'
    spec = importlib.util.spec_from_file_location('halo_skills_http_safe', target)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _get_github_token():
    for key in ('GITHUB_TOKEN', 'GH_TOKEN'):
        val = os.environ.get(key, '').strip()
        if val:
            return val
    try:
        out = subprocess.check_output(['gh', 'auth', 'token'], text=True, stderr=subprocess.DEVNULL, timeout=2.5)
        return out.strip() or None
    except Exception:
        return None


def infer_github_repo(repo_root: Path) -> str | None:
    """Infer `owner/repo` from local git `origin` remote URL without hardcoding."""
    try:
        remote = subprocess.check_output(
            ['git', 'remote', 'get-url', 'origin'],
            cwd=repo_root.resolve(),
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        ).strip()
    except Exception:
        return None
    for pat in (ORIGIN_HTTPS_RE, ORIGIN_SSH_RE):
        m = pat.fullmatch(remote)
        if m:
            slug = f'{m.group(1)}/{m.group(2).removesuffix(".git")}'
            return slug if SAFE_SLUG_RE.fullmatch(slug) else None
    return None


def _summarize_issue(item: dict) -> dict:
    labels = [
        str(lbl.get('name'))
        for lbl in (item.get('labels') or [])
        if isinstance(lbl, dict) and lbl.get('name')
    ]
    return {
        'number': item.get('number'),
        'title': str(item.get('title') or ''),
        'labels': labels,
        'url': str(item.get('html_url') or ''),
        'updatedAt': str(item.get('updated_at') or ''),
    }


def _summarize_pr(item: dict) -> dict:
    head = item.get('head') if isinstance(item.get('head'), dict) else {}
    user = item.get('user') if isinstance(item.get('user'), dict) else {}
    return {
        'number': item.get('number'),
        'title': str(item.get('title') or ''),
        'headRef': str(head.get('ref') or ''),
        'draft': bool(item.get('draft')),
        'author': str(user.get('login') or ''),
        'url': str(item.get('html_url') or ''),
        'updatedAt': str(item.get('updated_at') or ''),
    }


SYNC_TARGET = re.compile(r'[\w.-]+@\d+\.\d+\.\d+', re.ASCII)
SYNC_MARKER = re.compile(r'<!--\s*halo-contract-update:\s*([\w.-]+@\d+\.\d+\.\d+)\s*-->', re.ASCII)
SYNC_TITLE = re.compile(
    r'docs\(plugin\):\s*(?:同步|更新)\s+([\w.-]+)\s+'
    r'(?:v?\d+\.\d+\.\d+\s*(?:->|→)\s*)?v?(\d+\.\d+\.\d+)\s+适配契约',
    re.ASCII,
)


def _sync_targets(raw, slug):
    # A fork or a PR into another branch must never suppress a maintenance update.
    repo = ((raw.get('head') or {}).get('repo') or {}).get('full_name') or ''
    if (repo.casefold() != slug.casefold() or (raw.get('base') or {}).get('ref') != 'main'
            or raw.get('state', 'open') != 'open'):
        return []
    keys = set(SYNC_MARKER.findall(raw.get('body') or ''))
    match = SYNC_TITLE.fullmatch((raw.get('title') or '').strip())
    if match:
        keys.add('@'.join(match.groups()))
    return sorted(keys)


def sync_plan(report, targets):
    pending, existing = [], {}
    for key in dict.fromkeys(targets):
        if not SYNC_TARGET.fullmatch(key):
            raise ValueError(f'Expected PluginId@X.Y.Z, received {key!r}')
        if key in report['openSyncs']:
            existing[key] = report['openSyncs'][key]
        else:
            pending.append(key)
    return {'pending': pending, 'alreadyOpen': existing}


def fetch_community_queue(
    repo_slug: str,
    *,
    http_safe=None,
    gh_token: str | None = None,
    timeout: int = 15,
) -> dict:
    """Query GitHub open Issues and PRs and classify actionable maintenance items."""
    slug = str(repo_slug or '').strip()
    if not SAFE_SLUG_RE.fullmatch(slug):
        raise ValueError(f'Invalid GitHub repository slug: {repo_slug!r}')
    if http_safe is None:
        http_safe = _load_http_safe()
    if gh_token is None:
        gh_token = _get_github_token()

    def pages(resource):
        for page in range(1, 101):
            _, data = http_safe.http_get(
                f'https://api.github.com/repos/{slug}/{resource}?state=open&per_page=100&page={page}',
                gh_token=gh_token, accept='application/vnd.github+json',
                allowed_hosts={'api.github.com'}, timeout=timeout,
            )
            batch = json.loads(data)
            if not isinstance(batch, list):
                raise RuntimeError('Unexpected GitHub API response format (expected list)')
            yield from batch
            if len(batch) < 100:
                return
        raise RuntimeError('Incomplete GitHub queue: pagination limit reached')

    contract_updates = []
    approved_issues = []
    pending_plugin_requests = []
    other_issues = []
    for raw in pages('issues'):
        if not isinstance(raw, dict) or 'pull_request' in raw:
            continue
        summary = _summarize_issue(raw)
        label_set = set(summary['labels'])
        if 'approved' in label_set:
            approved_issues.append(summary)
        elif 'contract-update' in label_set:
            contract_updates.append(summary)
        elif 'plugin-request' in label_set:
            pending_plugin_requests.append(summary)
        else:
            other_issues.append(summary)

    bot_draft_prs = []
    other_open_prs = []
    open_syncs = {}
    for raw in pages('pulls'):
        if not isinstance(raw, dict):
            continue
        pr = _summarize_pr(raw)
        for key in _sync_targets(raw, slug):
            entry = {'number': pr['number'], 'url': pr['url']}
            matches = open_syncs.setdefault(key, [])
            if entry not in matches:
                matches.append(entry)
        is_bot = pr['headRef'].startswith('bot/') or pr['author'] == 'github-actions[bot]'
        if pr['draft'] and is_bot:
            bot_draft_prs.append(pr)
        else:
            other_open_prs.append(pr)

    actionable_count = (
        len(contract_updates)
        + len(approved_issues)
        + len(pending_plugin_requests)
        + len(bot_draft_prs)
        + len(other_open_prs)
    )
    return {
        'repo': slug,
        'openSyncs': open_syncs,
        'actionableCount': actionable_count,
        'contractUpdates': contract_updates,
        'approvedIssues': approved_issues,
        'pendingPluginRequests': pending_plugin_requests,
        'otherIssues': other_issues,
        'botDraftPrs': bot_draft_prs,
        'otherOpenPrs': other_open_prs,
    }


def format_markdown(report: dict) -> str:
    lines = [
        f'### 社区待处理队列（`{report["repo"]}`）',
        '',
        (
            f'待关注项：**{report["actionableCount"]}** '
            f'（追更/纠偏 Issue: {len(report["contractUpdates"])} · '
            f'已批准待办: {len(report["approvedIssues"])} · '
            f'待审新插件: {len(report["pendingPluginRequests"])} · '
            f'机器人 Draft PR: {len(report["botDraftPrs"])} · '
            f'其他 PR: {len(report["otherOpenPrs"])}）'
        ),
    ]
    sections = (
        ('追更 / 契约纠偏 Issue (`contract-update`)', report['contractUpdates'], lambda x: f'- #{x["number"]} {x["title"]} ({x["url"]})'),
        ('已批准 Issue (`approved`)', report['approvedIssues'], lambda x: f'- #{x["number"]} {x["title"]} ({x["url"]})'),
        ('待审新插件申请 (`plugin-request`)', report['pendingPluginRequests'], lambda x: f'- #{x["number"]} {x["title"]} ({x["url"]})'),
        ('机器人 Draft PR (`bot/*`)', report['botDraftPrs'], lambda x: f'- #{x["number"]} {x["title"]} [`{x["headRef"]}`] ({x["url"]})'),
        ('其他开放 PR', report['otherOpenPrs'], lambda x: f'- #{x["number"]} {x["title"]} [`{x["headRef"]}`] ({x["url"]})'),
    )
    for heading, items, fmt in sections:
        if items:
            lines += ['', f'**{heading}**']
            lines.extend(fmt(item) for item in items)
    return '\n'.join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo-root', type=Path, default=REPO_ROOT)
    parser.add_argument('--repo', default='', help='GitHub owner/repo slug (inferred from origin if omitted)')
    parser.add_argument('--timeout', type=int, default=15)
    parser.add_argument('--target', action='append', help='Filter sync plan by PluginId@X.Y.Z (repeatable)')
    parser.add_argument('--markdown', action='store_true', help='Print Markdown summary instead of JSON')
    args = parser.parse_args(argv)

    if args.timeout <= 0:
        print(json.dumps({'status': 'blocked', 'error': '--timeout must be positive'}), file=sys.stderr)
        return 2

    slug = args.repo.strip() or infer_github_repo(args.repo_root)
    if not slug or not SAFE_SLUG_RE.fullmatch(slug):
        print(json.dumps({'status': 'blocked', 'error': f'Invalid or unresolvable GitHub repo: {slug!r}'}), file=sys.stderr)
        return 2

    try:
        report = fetch_community_queue(slug, timeout=args.timeout)
        if args.target:
            report['syncPlan'] = sync_plan(report, args.target)
    except Exception as exc:
        print(json.dumps({'status': 'error', 'repo': slug, 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1

    if args.markdown:
        print(format_markdown(report))
        if args.target:
            print(json.dumps(report['syncPlan'], ensure_ascii=False))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
