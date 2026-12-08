#!/usr/bin/env python3
"""Read-only upstream URL inspector and shared release-probe helpers for Halo plugin skills."""
import argparse
import html
from html.parser import HTMLParser
import ipaddress
import json
import os
import re
import subprocess
import threading
import urllib.parse

SEMVER_RE = re.compile(r'^v?(\d+)\.(\d+)\.(\d+)$')
VERSION_TOKEN_RE = re.compile(r'^v?(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]{1,64})?)$')
HEX_SHA_RE = re.compile(r'^[0-9a-f]{40}$')
GITHUB_REPO_RE = re.compile(r'https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)')
GITHUB_UPSTREAM_EXACT_RE = re.compile(r'^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?/?$')
GITHUB_SLUG_PART_RE = re.compile(r'^[A-Za-z0-9_.-]+$')
HALO_STORE_RE = re.compile(r'https://www\.halo\.run/store/apps/(app-[A-Za-z0-9]+)')
RELEASE_SLUG_RE = re.compile(r'(?:^|/)releases/(app-release-[A-Za-z0-9]+)(?:[/?#]|$)')
DEFAULT_MAX_BYTES = 5 * 1024 * 1024  # 5 MiB
STDERR_TAIL_LIMIT = 16 * 1024
CURL_META_PREFIX = '__CURL_META__\t'
REDIRECT_CODES = {301, 302, 303, 307, 308}
IGNORED_GH_REPOS = {
    ('halo-dev', 'halo'),
    ('halo-dev', 'docs'),
    ('halo-dev', 'console'),
    ('halo-dev', 'cli'),
    ('halo-dev', 'dev-skills'),
}

_TITLE_PREFIX_RE = re.compile(r'^应用版本\s*[:：]\s*(.+)$', re.S)
_TITLE_SUFFIX_RE = re.compile(r'\s+-\s+Halo\b.*$', re.I)
_HTML_TAG_BOUNDED_RE = re.compile(r'<[^<>]{1,4096}>')
_TRAILING_PUNCT = '.,;:!?)】）」\'"'
_LABEL_TOKEN_RE = re.compile(
    r'(?<![A-Za-z0-9])(Halo[ \t]*)?(?:应用版本|版本|Version|Release)[ \t]*[:：]?[ \t]*([><=]*)[ \t]*([^\s<>,;；，。)\]]{1,64})',
    re.I,
)
_JAR_STEM_RE = re.compile(r'^([A-Za-z0-9_-]{1,120})-v?(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]{1,64})?)$', re.I)
_JAR_CHAR_SET = frozenset('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-')


def parse_stable_semver(raw):
    """Parse strict X.Y.Z (optional leading v) and reject pre-releases / 2- or 4-part versions."""
    m = SEMVER_RE.fullmatch(str(raw or '').strip())
    if not m:
        return None
    ver_tuple = tuple(int(x) for x in m.groups())
    return '.'.join(str(x) for x in ver_tuple), ver_tuple


def _classify_version_token(raw_ver):
    """Validate an entire version token strictly (rejects 4-part versions like 1.2.3.4)."""
    text = str(raw_ver or '').strip()
    m = VERSION_TOKEN_RE.fullmatch(text)
    if not m:
        return None, None
    token = m.group(1)
    if '-' in token:
        return 'prerelease', token
    parsed = parse_stable_semver(token)
    if not parsed:
        return None, None
    return 'stable', parsed


def _is_disallowed_ip_literal(hostname: str) -> bool:
    try:
        addr = ipaddress.ip_address(hostname.strip('[]'))
    except ValueError:
        return hostname.lower() in {'localhost', 'localhost.localdomain'}
    return not addr.is_global


def _validate_https_url(url, allowed_hosts=None):
    url_str = str(url or '').strip()
    if not url_str or any(ch.isspace() or ord(ch) < 32 for ch in url_str):
        raise ValueError(f'Invalid URL: {url!r}')
    parsed = urllib.parse.urlparse(url_str)
    if parsed.scheme != 'https' or not parsed.hostname:
        raise ValueError(f'Only https:// URLs with a valid host are allowed: {url_str}')
    if parsed.username is not None or parsed.password is not None:
        raise ValueError('Embedded URL credentials are not allowed')
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError(f'Invalid port in URL: {url_str}') from exc
    if port not in (None, 443):
        raise ValueError(f'Non-standard HTTPS port is not allowed: {url_str}')

    host = parsed.hostname.lower()
    if allowed_hosts is not None:
        normalized = {h.lower() for h in allowed_hosts}
        if host not in normalized:
            raise ValueError(f'Host {host!r} is not in allowed hosts {sorted(normalized)}')
    elif _is_disallowed_ip_literal(host):
        raise ValueError(f'Non-global host is not allowed: {host}')
    return url_str, host, port


def _sanitize_curl_value(value, label='value'):
    text = str(value)
    if any(ch in text for ch in ('\r', '\n', '\x00')):
        raise ValueError(f'Invalid control character in curl {label}')
    return text.replace('\\', '\\\\').replace('"', '\\"')


def _build_curl_config(
    url,
    gh_token=None,
    accept='text/html,application/json;q=0.9,*/*;q=0.8',
    user_agent='halo-plugin-skill-creator/1.0',
    allowed_hosts=None,
):
    url_str, host, port = _validate_https_url(url, allowed_hosts=allowed_hosts)
    lines = [
        f'url = "{_sanitize_curl_value(url_str, "url")}"',
        f'header = "User-Agent: {_sanitize_curl_value(user_agent, "user-agent")}"',
        f'header = "Accept: {_sanitize_curl_value(accept, "accept")}"',
    ]
    is_gh_api = host == 'api.github.com' and port in (None, 443)
    if gh_token and is_gh_api:
        clean_tok = str(gh_token).strip()
        if clean_tok:
            lines.append(f'header = "Authorization: Bearer {_sanitize_curl_value(clean_tok, "token")}"')
    return '\n'.join(lines) + '\n'


def _parse_curl_stderr(stderr_text: str):
    """Extract the trailing __CURL_META__ line while returning remaining diagnostics."""
    lines = stderr_text.splitlines()
    for idx in range(len(lines) - 1, -1, -1):
        line = lines[idx]
        if line.startswith(CURL_META_PREFIX):
            parts = line.split('\t', 2)
            if len(parts) == 3 and parts[1].isdigit():
                code = int(parts[1])
                redirect_url = parts[2].strip()
                diag = '\n'.join(lines[:idx] + lines[idx + 1:]).strip()
                return code, redirect_url, diag
    return None, '', stderr_text.strip()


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


def _http_get_single_hop(url_str, config_text, gh_token, max_bytes, timeout):
    cmd = [
        'curl',
        '-q',
        '-sS',
        '--proto', '=https',
        '--max-time', str(int(timeout)),
        '--max-filesize', str(int(max_bytes)),
        '-w', f'%{{stderr}}\n{CURL_META_PREFIX}%{{http_code}}\t%{{redirect_url}}\n',
        '-K', '-',
    ]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    timed_out = threading.Event()
    stderr_tail = bytearray()

    def _kill_on_timeout():
        timed_out.set()
        try:
            proc.kill()
        except OSError:
            pass

    def _drain_stderr(stream):
        try:
            while True:
                chunk = stream.read(4096)
                if not chunk:
                    break
                if len(chunk) >= STDERR_TAIL_LIMIT:
                    stderr_tail[:] = chunk[-STDERR_TAIL_LIMIT:]
                else:
                    stderr_tail.extend(chunk)
                    overflow = len(stderr_tail) - STDERR_TAIL_LIMIT
                    if overflow > 0:
                        del stderr_tail[:overflow]
        except OSError:
            pass

    timer = threading.Timer(timeout + 3, _kill_on_timeout)
    stderr_thread = threading.Thread(target=_drain_stderr, args=(proc.stderr,), daemon=True)
    timer.start()
    stderr_thread.start()
    try:
        assert proc.stdin is not None and proc.stdout is not None and proc.stderr is not None
        try:
            proc.stdin.write(config_text.encode('utf-8'))
        except BrokenPipeError:
            pass
        finally:
            try:
                proc.stdin.close()
            except OSError:
                pass

        chunks = []
        total = 0
        exceeded = False
        while True:
            buf = proc.stdout.read(65536)
            if not buf:
                break
            total += len(buf)
            if total > max_bytes:
                exceeded = True
                try:
                    proc.kill()
                except OSError:
                    pass
                break
            chunks.append(buf)

        returncode = proc.wait()
        stderr_thread.join(timeout=2)
        raw_stderr = bytes(stderr_tail).decode('utf-8', errors='replace')
        http_code, redirect_url, diag = _parse_curl_stderr(raw_stderr)
        if gh_token and diag:
            clean_tok = str(gh_token).strip()
            if clean_tok:
                diag = diag.replace(clean_tok, '[REDACTED]')

        if timed_out.is_set():
            raise RuntimeError(f'Timed out fetching {url_str}')
        if exceeded:
            raise RuntimeError(f'Response exceeds {max_bytes} bytes for {url_str}')
        if returncode != 0:
            detail = f': {diag}' if diag else ''
            raise RuntimeError(f'curl exited {returncode} fetching {url_str}{detail}')
        if http_code is None:
            raise RuntimeError(f'Missing HTTP status metadata fetching {url_str}')
        return http_code, redirect_url, b''.join(chunks).decode('utf-8', errors='replace')
    finally:
        timer.cancel()
        for stream in (proc.stdout, proc.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass


def http_get(
    url,
    gh_token=None,
    accept='text/html,application/json;q=0.9,*/*;q=0.8',
    max_bytes=DEFAULT_MAX_BYTES,
    timeout=15,
    max_redirs=4,
    user_agent='halo-plugin-skill-creator/1.0',
    allowed_hosts=None,
):
    """Fetch an HTTPS resource via `curl -q -K -` with per-hop origin validation.

    Security properties:
    - `-q` is passed first so user `.curlrc` cannot alter redirects, TLS, or tracing.
    - Enforces HTTPS on default port 443 at every hop; pins redirects to `allowed_hosts`
      (or the initial host when `allowed_hosts` is omitted).
    - Never exposes Authorization tokens on the process command line, and attaches
      Authorization strictly on hops targeting `api.github.com`.
    - Drains stderr concurrently in a bounded rolling buffer to prevent pipe deadlocks.
    - Enforces response byte limits both via `--max-filesize` and streaming stdout reads.
    """
    if max_bytes <= 0:
        raise ValueError('max_bytes must be positive')
    if timeout <= 0:
        raise ValueError('timeout must be positive')
    if max_redirs < 0:
        raise ValueError('max_redirs must be non-negative')

    current_url, initial_host, _ = _validate_https_url(url, allowed_hosts=allowed_hosts)
    pinned_hosts = {h.lower() for h in allowed_hosts} if allowed_hosts is not None else {initial_host}

    for hop in range(int(max_redirs) + 1):
        config_text = _build_curl_config(
            current_url,
            gh_token=gh_token,
            accept=accept,
            user_agent=user_agent,
            allowed_hosts=pinned_hosts,
        )
        http_code, redirect_url, body = _http_get_single_hop(
            current_url, config_text, gh_token, max_bytes, timeout
        )
        if http_code in REDIRECT_CODES:
            if hop >= int(max_redirs):
                raise RuntimeError(f'Too many redirects (>{max_redirs}) fetching {url}')
            if not redirect_url:
                raise RuntimeError(f'Redirect HTTP {http_code} without Location fetching {current_url}')
            next_url = urllib.parse.urljoin(current_url, redirect_url)
            current_url, _, _ = _validate_https_url(next_url, allowed_hosts=pinned_hosts)
            continue
        if 200 <= http_code < 300:
            return http_code, body
        raise RuntimeError(f'HTTP {http_code} fetching {current_url}')

    raise RuntimeError(f'Too many redirects (>{max_redirs}) fetching {url}')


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


def _iter_jar_filenames(raw_html: str):
    """Linear-time bounded extraction of `<name>-<version>.jar` tokens (avoids ReDoS)."""
    text = str(raw_html or '')
    low = text.lower()
    pos = 0
    seen = set()
    while True:
        idx = low.find('.jar', pos)
        if idx == -1:
            break
        pos = idx + 4
        if pos < len(text) and (text[pos].isalnum() or text[pos] == '_'):
            continue
        start = idx
        limit = max(0, idx - 190)
        while start > limit and text[start - 1] in _JAR_CHAR_SET:
            start -= 1
        stem = text[start:idx]
        if not stem or stem in seen:
            continue
        m = _JAR_STEM_RE.fullmatch(stem)
        if m:
            seen.add(stem)
            yield m.group(1), m.group(2)


def _extract_title_text(raw_html: str):
    """Linear-time bounded `<title>...</title>` extractor safe against malformed HTML."""
    text = str(raw_html or '')
    low = text.lower()
    pos = 0
    n = len(text)
    while pos < n:
        start = low.find('<title', pos)
        if start == -1:
            return None
        after = start + 6
        if after < n and text[after] not in ('>', ' ', '\t', '\r', '\n', '/'):
            pos = after
            continue
        gt = text.find('>', after, min(n, after + 256))
        if gt == -1:
            pos = after
            continue
        end = low.find('</title>', gt + 1, min(n, gt + 1 + 512))
        if end == -1:
            pos = gt + 1
            continue
        inner = text[gt + 1:end]
        if '<' in inner:
            pos = gt + 1
            continue
        return ' '.join(html.unescape(inner).split())
    return None


def _flatten_html_text(raw_html: str) -> str:
    """Linear-time bounded tag stripper (cannot scan quadratically on unclosed `<`)."""
    stripped = _HTML_TAG_BOUNDED_RE.sub(' ', str(raw_html or ''))
    return html.unescape(re.sub(r'\s+', ' ', stripped))


class _ReleaseLinkParser(HTMLParser):
    """Linear-time HTML parser collecting `app-release-*` links and pagination URLs."""

    def __init__(self, app_id=None, page_url=None):
        super().__init__(convert_charrefs=True)
        self.app_id = app_id
        self.page_url = page_url or (f'https://www.halo.run/store/apps/{app_id}/releases' if app_id else '')
        self.expected_path = f'/store/apps/{app_id}/releases' if app_id else urllib.parse.urlparse(self.page_url).path
        self.order = []
        self.entries = {}  # slug -> {'priority': int, 'kind': str|None, 'value': any}
        self.page_links = {}  # page_num (int) -> resolved_url
        self._cur_slug = None
        self._cur_aria = ''
        self._cur_text = []

    def _record_pagination(self, href: str, rel: str, aria: str):
        if not href or not self.page_url:
            return
        if '?' not in href and 'next' not in rel.lower() and '下一页' not in aria:
            return
        resolved = urllib.parse.urljoin(self.page_url, href)
        parsed = urllib.parse.urlparse(resolved)
        if parsed.scheme != 'https' or (parsed.hostname or '').lower() != 'www.halo.run':
            return
        if parsed.path.rstrip('/') != self.expected_path.rstrip('/'):
            return
        qs = urllib.parse.parse_qs(parsed.query, keep_blank_values=False)
        page_vals = qs.get('page')
        if not page_vals or not page_vals[0].isdigit():
            return
        page_num = int(page_vals[0])
        if page_num > 1 and page_num not in self.page_links:
            clean_url = urllib.parse.urlunparse((parsed.scheme, parsed.netloc, parsed.path, '', parsed.query, ''))
            self.page_links[page_num] = clean_url

    def _match_slug(self, href: str):
        if not href:
            return None
        if self.app_id:
            prefix = f'/store/apps/{self.app_id}/releases/'
            if prefix in href:
                tail = href.split(prefix, 1)[1]
                slug = tail.split('/', 1)[0].split('?', 1)[0].split('#', 1)[0]
                if re.fullmatch(r'app-release-[A-Za-z0-9]+', slug):
                    return slug
            if '/store/apps/' in href:
                return None
        m = RELEASE_SLUG_RE.search(href)
        return m.group(1) if m else None

    def _record(self, slug: str, priority: int, kind, value):
        if slug not in self.entries:
            self.order.append(slug)
            self.entries[slug] = {'priority': 99, 'kind': None, 'value': None}
        if kind is not None and priority < self.entries[slug]['priority']:
            self.entries[slug] = {'priority': priority, 'kind': kind, 'value': value}

    def _classify_label(self, raw_text: str):
        cleaned = ' '.join(raw_text.split()).strip()
        if not cleaned:
            return None, None
        m = re.match(r'^(?:版本号|版本名称|版本)\s*[:：]\s*(.+)$', cleaned)
        candidate = (m.group(1).strip() if m else cleaned).rstrip(_TRAILING_PUNCT)
        return _classify_version_token(candidate)

    def handle_starttag(self, tag, attrs):
        if tag.lower() != 'a':
            return
        attr_map = dict(attrs)
        href = attr_map.get('href') or ''
        aria = attr_map.get('aria-label') or ''
        rel = attr_map.get('rel') or ''
        self._record_pagination(href, rel, aria)
        slug = self._match_slug(href)
        if not slug:
            return
        self._cur_slug = slug
        self._cur_aria = aria
        self._cur_text = []
        self._record(slug, 99, None, None)

    def handle_data(self, data):
        if self._cur_slug is not None:
            self._cur_text.append(data)

    def handle_endtag(self, tag):
        if tag.lower() != 'a' or self._cur_slug is None:
            return
        slug = self._cur_slug
        aria = self._cur_aria.strip()
        text = ''.join(self._cur_text).strip()
        self._cur_slug = None
        self._cur_aria = ''
        self._cur_text = []

        if aria.startswith('版本号'):
            kind, val = self._classify_label(aria)
            self._record(slug, 1, kind, val)
        if text:
            kind, val = self._classify_label(text)
            self._record(slug, 2, kind, val)
        if aria and not aria.startswith('版本号'):
            kind, val = self._classify_label(aria)
            self._record(slug, 3, kind, val)


def extract_halo_store_release_entries(releases_html, app_id=None, page_url=None):
    """Extract ordered `[{'slug': ..., 'kind': ..., 'value': ...}]` entries from a Halo Store listing."""
    parser = _ReleaseLinkParser(app_id=app_id, page_url=page_url)
    parser.feed(str(releases_html or ''))
    parser.close()
    return [
        {'slug': slug, 'kind': parser.entries[slug]['kind'], 'value': parser.entries[slug]['value']}
        for slug in parser.order
    ]


def extract_halo_store_release_slugs(releases_html, app_id=None):
    """Extract unique Halo Store app-release-* slugs in display order."""
    return [item['slug'] for item in extract_halo_store_release_entries(releases_html, app_id=app_id)]


def extract_halo_store_release_version(page_html, plugin_id=None):
    """Extract release version from a Halo Store release detail page using strict whole-token rules.

    Priority order:
    1. Release-specific `<title>` ("应用版本：... X.Y.Z - Halo")
    2. Exact `plugin_id`-matched `.jar` asset (when `plugin_id` is given)
    3. Explicit labeled version ("应用版本"/"版本"/"Version"/"Release"), excluding "Halo 版本" and comparisons
    4. Generic `.jar` asset fallback (only when `plugin_id` is not given and labels are absent)
    """
    raw_html = str(page_html or '')

    # 1. Release-specific <title>: validate the entire trailing token (rejects 4-part 1.2.3.4)
    title_text = _extract_title_text(raw_html)
    if title_text:
        pref_m = _TITLE_PREFIX_RE.match(title_text)
        if pref_m:
            head = _TITLE_SUFFIX_RE.sub('', pref_m.group(1)).strip()
            parts = head.split()
            if parts:
                kind, val = _classify_version_token(parts[-1].rstrip(_TRAILING_PUNCT))
                if kind is not None:
                    return kind, val

    # 2. Exact plugin_id matching .jar asset
    if plugin_id:
        target = plugin_id.strip().lower()
        for name, ver in _iter_jar_filenames(raw_html):
            if name.lower() == target:
                return _classify_version_token(ver)

    # 3. Explicit labeled plugin version in flattened text (preferred over arbitrary dependency JARs)
    text_flat = _flatten_html_text(raw_html)
    for m in _LABEL_TOKEN_RE.finditer(text_flat):
        halo_prefix, cmp_ops, raw_tok = m.group(1), m.group(2), m.group(3)
        if halo_prefix or cmp_ops or raw_tok.startswith(('>', '<', '=')):
            continue
        ver_start = m.start(3)
        near_prefix = text_flat[max(0, ver_start - 4):ver_start]
        if any(op in near_prefix for op in ('>', '<', '=')):
            continue
        cleaned_tok = raw_tok.rstrip(_TRAILING_PUNCT)
        kind, val = _classify_version_token(cleaned_tok)
        if kind is not None:
            return kind, val

    # 4. Generic .jar asset fallback (only when plugin_id is unknown and no label matched)
    if not plugin_id:
        for name, ver in _iter_jar_filenames(raw_html):
            low_name = name.lower()
            if low_name == 'halo' or low_name.startswith('halo-core'):
                continue
            kind, val = _classify_version_token(ver)
            if kind is not None:
                return kind, val

    return None, None


def _collect_all_release_entries(start_url, first_page_html, fetch_fn, app_id=None, max_pages=10):
    """Collect release link entries across all paginated Halo Store listing pages up to `max_pages`."""
    page_limit = max(1, int(max_pages))
    order = []
    merged = {}  # slug -> {'priority': int, 'kind': ..., 'value': ...}
    discovered_pages = {}  # page_num -> url
    visited_nums = {1}
    pages_fetched = 1

    def _ingest(page_html, page_url):
        parser = _ReleaseLinkParser(app_id=app_id, page_url=page_url)
        parser.feed(str(page_html or ''))
        parser.close()
        for slug in parser.order:
            info = parser.entries[slug]
            if slug not in merged:
                order.append(slug)
                merged[slug] = dict(info)
            elif info['kind'] is not None and info['priority'] < merged[slug]['priority']:
                merged[slug] = dict(info)
        for pnum, purl in parser.page_links.items():
            if pnum not in discovered_pages:
                discovered_pages[pnum] = purl

    _ingest(first_page_html, start_url)

    while True:
        pending = sorted(pnum for pnum in discovered_pages if pnum not in visited_nums)
        if not pending:
            break
        if pages_fetched >= page_limit:
            raise RuntimeError(
                f'Incomplete Halo Store release coverage at {start_url}: '
                f'pagination exceeds max_pages={page_limit} (unvisited page {pending[0]})'
            )
        next_num = pending[0]
        next_url = discovered_pages[next_num]
        visited_nums.add(next_num)
        _, next_html = fetch_fn(next_url)
        pages_fetched += 1
        _ingest(next_html, next_url)

    return [{'slug': slug, 'kind': merged[slug]['kind'], 'value': merged[slug]['value']} for slug in order]


def parse_halo_store_releases(
    store_or_releases_url,
    releases_html,
    fetch_fn,
    plugin_id=None,
    max_detail_checks=5,
    max_pages=10,
):
    """Resolve the highest stable Halo Store release across all listing pages + detail verification.

    - Follows paginated `?page=N` links up to `max_pages` (errors on incomplete pagination).
    - Ranks all listed stable releases by semver descending BEFORE fetching details so backport
      patches on older lines cannot mask a newer minor/major release.
    - Refuses to return a lower version when a higher listed stable release's detail page cannot
      be verified (e.g. unparseable HTML) or when unranked links exceed `max_detail_checks`.
    """
    m_app = HALO_STORE_RE.search(str(store_or_releases_url or ''))
    app_id = m_app.group(1) if m_app else None
    base_store_url = f'https://www.halo.run/store/apps/{app_id}' if app_id else str(store_or_releases_url).rstrip('/')
    start_url = str(store_or_releases_url)
    entries = _collect_all_release_entries(start_url, releases_html, fetch_fn, app_id=app_id, max_pages=max_pages)

    stable_candidates = []
    seen_prereleases = []
    unverified_higher = []  # (ver_str, ver_tuple, detail_url)

    def _verify_entry(entry):
        detail_url = f'{base_store_url}/releases/{entry["slug"]}'
        _, detail_html = fetch_fn(detail_url)
        kind, value = extract_halo_store_release_version(detail_html, plugin_id=plugin_id)
        if kind == 'stable':
            ver_str, ver_tuple = value
            stable_candidates.append({
                'version': ver_str,
                'tuple': ver_tuple,
                'releaseUrl': detail_url,
                'detailHtml': detail_html,
            })
        elif kind == 'prerelease':
            seen_prereleases.append(value)
        elif entry['kind'] == 'stable':
            # Detail page was unparseable (not proven to be a pre-release): do not silently downgrade.
            unverified_higher.append((entry['value'][0], entry['value'][1], detail_url))

    if entries and app_id:
        ranked_stable = sorted(
            (e for e in entries if e['kind'] == 'stable'),
            key=lambda e: e['value'][1],
            reverse=True,
        )
        seen_prereleases.extend(e['value'] for e in entries if e['kind'] == 'prerelease')
        unranked = [e for e in entries if e['kind'] is None]

        budget = max(1, int(max_detail_checks))
        to_fetch = []
        fetched_ranked_count = 0
        if ranked_stable:
            stable_quota = max(1, budget - len(unranked)) if unranked else min(3, budget)
            selected_ranked = ranked_stable[:stable_quota]
            to_fetch.extend(selected_ranked)
            fetched_ranked_count = len(selected_ranked)
        remaining = budget - len(to_fetch)
        if len(unranked) > remaining:
            raise RuntimeError(
                f'Incomplete Halo Store release coverage at {store_or_releases_url}: '
                f'{len(unranked)} unranked release link(s) exceed remaining detail check budget ({remaining})'
            )
        to_fetch.extend(unranked)

        for entry in to_fetch:
            _verify_entry(entry)

        total_fetched = len(to_fetch)
        while fetched_ranked_count < len(ranked_stable) and total_fetched < budget:
            next_entry = ranked_stable[fetched_ranked_count]
            best_so_far = max((c['tuple'] for c in stable_candidates), default=None)
            if best_so_far is not None and best_so_far >= next_entry['value'][1]:
                break
            _verify_entry(next_entry)
            fetched_ranked_count += 1
            total_fetched += 1

        if fetched_ranked_count < len(ranked_stable):
            next_unfetched = ranked_stable[fetched_ranked_count]['value']
            best_so_far = max((c['tuple'] for c in stable_candidates), default=None)
            if best_so_far is None or best_so_far < next_unfetched[1]:
                raise RuntimeError(
                    f'Incomplete Halo Store release coverage at {store_or_releases_url}: '
                    f'unfetched listed release {next_unfetched[0]} may outrank verified candidates '
                    f'(detail check budget={budget})'
                )
    else:
        kind, value = extract_halo_store_release_version(releases_html, plugin_id=plugin_id)
        if kind == 'stable':
            ver_str, ver_tuple = value
            stable_candidates.append({
                'version': ver_str,
                'tuple': ver_tuple,
                'releaseUrl': start_url,
                'detailHtml': releases_html,
            })
        elif kind == 'prerelease':
            seen_prereleases.append(value)

    if not stable_candidates:
        if unverified_higher:
            lver, _, durl = max(unverified_higher, key=lambda x: x[1])
            raise RuntimeError(
                f'Unverified Halo Store release {lver} ({durl}): detail page version could not be parsed'
            )
        if seen_prereleases:
            raise RuntimeError(
                f'Only pre-release versions found ({", ".join(seen_prereleases[:3])}) at {store_or_releases_url}'
            )
        raise RuntimeError(f'Could not parse stable release version from {store_or_releases_url}')

    best = max(stable_candidates, key=lambda c: c['tuple'])
    blocking = [item for item in unverified_higher if item[1] > best['tuple']]
    if blocking:
        lver, _, durl = max(blocking, key=lambda x: x[1])
        raise RuntimeError(
            f'Unverified Halo Store release {lver} ({durl}) could not be parsed on its detail page; '
            f'refusing to report lower version {best["version"]}'
        )
    return best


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
    """Linear-time line-by-line parser for Halo plugin.yaml metadata/spec fields."""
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

    tree_highlights = {'docs': [], 'finders': [], 'routers': [], 'templates': [], 'stylesAndWidgets': [], 'settings': []}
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


def inspect_halo_store(app_id, gh_token, allow_incomplete=False):
    store_url = f'https://www.halo.run/store/apps/{app_id}'

    def _fetch_store(target_url):
        return http_get(target_url, allowed_hosts={'www.halo.run'})

    _, store_html = _fetch_store(store_url)

    # Check Halo Store's explicit <repo-stats ... repo-url="https://github.com/..."> attribute.
    # If the linked repo has no fixed stable X.Y.Z tag (or is temporarily unresolvable),
    # fall back to Halo Store official-distribution metadata instead of failing triage.
    linked_github_repo = None
    github_fallback_reason = None
    repo_attr = re.search(r'repo-url="https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)"', store_html)
    if repo_attr:
        raw_owner, raw_repo = repo_attr.group(1), repo_attr.group(2).removesuffix('.git')
        if (raw_owner, raw_repo) not in IGNORED_GH_REPOS:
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

    # Only infer plugin ID from a .jar whose version matches the resolved release version;
    # never borrow a mismatched-version dependency JAR name (e.g. helper-lib-4.5.6.jar).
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
    for owner, repo in GITHUB_REPO_RE.findall(page_html):
        repo_clean = repo.removesuffix('.git')
        if (owner, repo_clean) not in IGNORED_GH_REPOS:
            res = inspect_github(owner, repo_clean, gh_token)
            res['discoveredFromDocsUrl'] = url
            return res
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
