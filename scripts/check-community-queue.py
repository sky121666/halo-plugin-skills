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

    _, issues_raw = http_safe.http_get(
        f'https://api.github.com/repos/{slug}/issues?state=open&per_page=100',
        gh_token=gh_token,
        accept='application/vnd.github+json',
        allowed_hosts={'api.github.com'},
        timeout=timeout,
    )
    _, pulls_raw = http_safe.http_get(
        f'https://api.github.com/repos/{slug}/pulls?state=open&per_page=100',
        gh_token=gh_token,
        accept='application/vnd.github+json',
        allowed_hosts={'api.github.com'},
        timeout=timeout,
    )

    issues_data = json.loads(issues_raw)
    pulls_data = json.loads(pulls_raw)
    if not isinstance(issues_data, list) or not isinstance(pulls_data, list):
        raise RuntimeError('Unexpected GitHub API response format (expected list)')

    contract_updates = []
    approved_issues = []
    pending_plugin_requests = []
    other_issues = []
    for raw in issues_data:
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
    for raw in pulls_data:
        if not isinstance(raw, dict):
            continue
        pr = _summarize_pr(raw)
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
    except Exception as exc:
        print(json.dumps({'status': 'error', 'repo': slug, 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1

    if args.markdown:
        print(format_markdown(report))
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
