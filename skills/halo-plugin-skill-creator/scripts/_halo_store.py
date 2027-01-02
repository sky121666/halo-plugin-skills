"""Linear-time Halo App Store release listing, pagination, and version parsers (stdlib only)."""
import html
from html.parser import HTMLParser
import re
import urllib.parse

SEMVER_RE = re.compile(r'^v?(\d+)\.(\d+)\.(\d+)$')
VERSION_TOKEN_RE = re.compile(r'^v?(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]{1,64})?)$')
HALO_STORE_RE = re.compile(r'https://www\.halo\.run/store/apps/(app-[A-Za-z0-9]+)')
RELEASE_SLUG_RE = re.compile(r'(?:^|/)releases/(app-release-[A-Za-z0-9]+)(?:[/?#]|$)')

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
_APP_RELEASE_SLUG_RE = re.compile(r'^app-release-[A-Za-z0-9]+$')
_VERSION_LABEL_PREFIX_RE = re.compile(r'^(?:版本号|版本名称|版本)\s*[:：]\s*(.+)$')
_HEADER_VER_PREFIX_RE = re.compile(r'^版本号\s*[:：]\s*(.+)$')
_JAR_ATTR_KEYS = frozenset(('href', 'aria-label', 'title', 'download'))


def parse_stable_semver(raw):
    """Parse strict X.Y.Z (optional leading v) and reject pre-releases / 2- or 4-part versions."""
    m = SEMVER_RE.fullmatch(str(raw or '').strip())
    if not m:
        return None
    ver_tuple = tuple(int(x) for x in m.groups())
    return '.'.join(str(x) for x in ver_tuple), ver_tuple


def classify_version_token(raw_ver):
    """Validate an entire version token strictly (rejects 4-part versions like 1.2.3.4)."""
    text = str(raw_ver or '').strip()
    m = VERSION_TOKEN_RE.fullmatch(text)
    if not m:
        return None, None
    token = m.group(1)
    if '-' in token:
        return 'prerelease', token
    return 'stable', parse_stable_semver(token)


def iter_jar_filenames(raw_html: str):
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


def extract_title_text(raw_html: str):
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


def flatten_html_text(raw_html: str) -> str:
    """Linear-time bounded tag stripper (cannot scan quadratically on unclosed `<`)."""
    stripped = _HTML_TAG_BOUNDED_RE.sub(' ', str(raw_html or ''))
    return html.unescape(' '.join(stripped.split()))


class ReleaseLinkParser(HTMLParser):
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
                if _APP_RELEASE_SLUG_RE.fullmatch(slug):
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
        m = _VERSION_LABEL_PREFIX_RE.match(cleaned)
        candidate = (m.group(1).strip() if m else cleaned).rstrip(_TRAILING_PUNCT)
        return classify_version_token(candidate)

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


class _ReleaseDetailSectionParser(HTMLParser):
    """Linear-time parser isolating `<section aria-label="应用版本详情">` and excluding `.markdown-body`."""

    def __init__(self, release_slug=None):
        super().__init__(convert_charrefs=True)
        self.release_slug = release_slug
        self.found = False
        self._section_depth = 0
        self._header_depth = 0
        self._md_tag = None
        self._md_depth = 0
        self.has_explicit_version = False
        self.explicit_version_raw = None
        self.text_parts = []
        self.attr_parts = []
        self.page_text_parts = []
        self.page_attr_parts = []

    def handle_starttag(self, tag, attrs):
        t = tag.lower()
        if not attrs:
            if self._md_depth > 0 and t == self._md_tag:
                self._md_depth += 1
            if self._section_depth > 0:
                if t == 'section':
                    self._section_depth += 1
                elif t == 'header':
                    self._header_depth += 1
            return

        cls = ''
        aria_raw = ''
        href_raw = ''
        jar_vals = []
        md_zero = self._md_depth == 0
        for k, v in attrs:
            if not v:
                continue
            if k == 'class':
                cls = v
            elif k == 'aria-label':
                aria_raw = v
                if md_zero and ('.jar' in v or '.JAR' in v or '.jar' in v.lower()):
                    jar_vals.append(v)
            elif k == 'href':
                href_raw = v
                if md_zero and ('.jar' in v or '.JAR' in v or '.jar' in v.lower()):
                    jar_vals.append(v)
            elif md_zero and k in _JAR_ATTR_KEYS and ('.jar' in v or '.JAR' in v or '.jar' in v.lower()):
                jar_vals.append(v)

        if self._md_depth > 0:
            if t == self._md_tag:
                self._md_depth += 1
        elif cls and 'markdown-body' in cls.split():
            self._md_tag = t
            self._md_depth = 1

        if self._section_depth == 0:
            if not self.found and t == 'section' and aria_raw.strip() == '应用版本详情':
                self._section_depth = 1
                self.found = True
                return
            if self._md_depth == 0 and jar_vals:
                self.page_attr_parts.extend(jar_vals)
            return

        if t == 'section':
            self._section_depth += 1
        elif t == 'header':
            self._header_depth += 1
        if self._md_depth == 0 and jar_vals:
            self.attr_parts.extend(jar_vals)
        if t == 'a' and self._header_depth > 0 and self._md_depth == 0 and not self.has_explicit_version and aria_raw:
            aria = ' '.join(aria_raw.split())
            if aria.startswith('版本号'):
                m_slug = RELEASE_SLUG_RE.search(href_raw)
                if self.release_slug is None or (m_slug and m_slug.group(1) == self.release_slug):
                    m = _HEADER_VER_PREFIX_RE.match(aria)
                    if m:
                        self.has_explicit_version = True
                        self.explicit_version_raw = m.group(1).strip()

    def handle_data(self, data):
        if self._md_depth == 0 and data:
            if self._section_depth > 0:
                self.text_parts.append(data)
            else:
                self.page_text_parts.append(data)

    def handle_endtag(self, tag):
        t = tag.lower()
        if self._md_depth > 0 and t == self._md_tag:
            self._md_depth -= 1
            if self._md_depth == 0:
                self._md_tag = None
        if self._section_depth == 0:
            return
        if t == 'section':
            self._section_depth -= 1
        elif t == 'header' and self._header_depth > 0:
            self._header_depth -= 1


def extract_halo_store_release_version_info(page_html, plugin_id=None, release_slug=None):
    """Return `(kind, value, explicit_non_semver)` for a Halo Store release detail page.

    Priority order (never leaks the app-level sidebar or `.markdown-body` release notes onto
    version fallback, and never fabricates a version from an unmatched generic dependency JAR):
    0. Authoritative release header `aria-label="版本号: ..."` inside `<section aria-label="应用版本详情">`
    1. Release-specific `<title>` ("应用版本：... X.Y.Z - Halo")
    2. Exact `plugin_id`-matched `.jar` asset (outside `.markdown-body` when detail section exists)
    3. Explicit labeled version ("应用版本"/"版本"/"Version"/"Release"), excluding "Halo 版本" and
       comparisons (outside `.markdown-body` when detail section exists)
    """
    raw_html = str(page_html or '')
    detail_parser = _ReleaseDetailSectionParser(release_slug=release_slug)
    detail_parser.feed(raw_html)
    detail_parser.close()

    if detail_parser.has_explicit_version:
        kind, val = classify_version_token(detail_parser.explicit_version_raw.rstrip(_TRAILING_PUNCT))
        return kind, val, (kind is None)

    title_text = extract_title_text(raw_html)
    if title_text:
        pref_m = _TITLE_PREFIX_RE.match(title_text)
        if pref_m:
            head = _TITLE_SUFFIX_RE.sub('', pref_m.group(1)).strip()
            parts = head.split()
            if parts:
                kind, val = classify_version_token(parts[-1].rstrip(_TRAILING_PUNCT))
                if kind is not None:
                    return kind, val, False

    scoped_text = detail_parser.text_parts if detail_parser.found else detail_parser.page_text_parts
    scoped_attrs = detail_parser.attr_parts if detail_parser.found else detail_parser.page_attr_parts
    jar_source = ' '.join(scoped_text + scoped_attrs)
    if plugin_id:
        target = plugin_id.strip().lower()
        for name, ver in iter_jar_filenames(jar_source):
            if name.lower() == target:
                kind, val = classify_version_token(ver)
                return kind, val, False

    text_flat = re.sub(r'\s+', ' ', ' '.join(scoped_text))
    for m in _LABEL_TOKEN_RE.finditer(text_flat):
        halo_prefix, cmp_ops, raw_tok = m.group(1), m.group(2), m.group(3)
        if halo_prefix or cmp_ops or raw_tok.startswith(('>', '<', '=')):
            continue
        ver_start = m.start(3)
        near_prefix = text_flat[max(0, ver_start - 4):ver_start]
        if any(op in near_prefix for op in ('>', '<', '=')):
            continue
        kind, val = classify_version_token(raw_tok.rstrip(_TRAILING_PUNCT))
        if kind is not None:
            return kind, val, False

    return None, None, False


def extract_halo_store_release_version(page_html, plugin_id=None, release_slug=None):
    """Extract `(kind, value)` release version from a Halo Store release detail page."""
    kind, val, _ = extract_halo_store_release_version_info(
        page_html, plugin_id=plugin_id, release_slug=release_slug
    )
    return kind, val


def collect_all_release_entries(start_url, first_page_html, fetch_fn, app_id=None, max_pages=10):
    """Collect release link entries across all paginated Halo Store listing pages up to `max_pages`."""
    page_limit = max(1, int(max_pages))
    order = []
    merged = {}
    discovered_pages = {}
    visited_nums = {1}
    pages_fetched = 1

    def _ingest(page_html, page_url):
        parser = ReleaseLinkParser(app_id=app_id, page_url=page_url)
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
    """Resolve the highest stable Halo Store release across all listing pages + detail verification."""
    m_app = HALO_STORE_RE.search(str(store_or_releases_url or ''))
    app_id = m_app.group(1) if m_app else None
    base_store_url = f'https://www.halo.run/store/apps/{app_id}' if app_id else str(store_or_releases_url).rstrip('/')
    start_url = str(store_or_releases_url)
    entries = collect_all_release_entries(start_url, releases_html, fetch_fn, app_id=app_id, max_pages=max_pages)

    stable_candidates = []
    seen_prereleases = []
    unverified_higher = []    # (listed_ver, listed_tuple, detail_url, reason)
    unverified_unranked = []  # (detail_url, reason)

    def _verify_entry(entry):
        detail_url = f'{base_store_url}/releases/{entry["slug"]}'
        _, detail_html = fetch_fn(detail_url)
        kind, value, explicit_non_semver = extract_halo_store_release_version_info(
            detail_html, plugin_id=plugin_id, release_slug=entry['slug']
        )
        if kind == 'stable':
            ver_str, ver_tuple = value
            if entry['kind'] == 'stable' and ver_tuple != entry['value'][1]:
                # Require agreement between a ranked listing and its detail page; never silently shift version.
                unverified_higher.append((
                    entry['value'][0],
                    max(entry['value'][1], ver_tuple),
                    detail_url,
                    f'listing advertised {entry["value"][0]} but detail page reported {ver_str}',
                ))
                return
            stable_candidates.append({
                'version': ver_str,
                'tuple': ver_tuple,
                'releaseUrl': detail_url,
                'detailHtml': detail_html,
            })
        elif kind == 'prerelease':
            seen_prereleases.append(value)
            if entry['kind'] == 'stable':
                unverified_higher.append((
                    entry['value'][0],
                    entry['value'][1],
                    detail_url,
                    f'listing advertised stable {entry["value"][0]} but detail page reported pre-release {value}',
                ))
        elif entry['kind'] == 'stable':
            unverified_higher.append((
                entry['value'][0],
                entry['value'][1],
                detail_url,
                'detail page version could not be parsed',
            ))
        elif not explicit_non_semver:
            unverified_unranked.append((detail_url, 'unranked release detail page version could not be parsed'))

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
            lver, _, durl, reason = max(unverified_higher, key=lambda x: x[1])
            raise RuntimeError(f'Unverified Halo Store release {lver} ({durl}): {reason}')
        if unverified_unranked:
            durl, reason = unverified_unranked[0]
            raise RuntimeError(f'Incomplete Halo Store release coverage at {durl}: {reason}')
        if seen_prereleases:
            raise RuntimeError(
                f'Only pre-release versions found ({", ".join(seen_prereleases[:3])}) at {store_or_releases_url}'
            )
        raise RuntimeError(f'Could not parse stable release version from {store_or_releases_url}')

    best = max(stable_candidates, key=lambda c: c['tuple'])
    blocking = [item for item in unverified_higher if item[1] >= best['tuple']]
    if blocking:
        lver, _, durl, reason = max(blocking, key=lambda x: x[1])
        raise RuntimeError(
            f'Unverified Halo Store release {lver} ({durl}): {reason}; '
            f'refusing to report version {best["version"]}'
        )
    if unverified_unranked:
        durl, reason = unverified_unranked[0]
        raise RuntimeError(
            f'Incomplete Halo Store release coverage at {durl}: {reason}; '
            f'refusing to report version {best["version"]}'
        )
    return best
