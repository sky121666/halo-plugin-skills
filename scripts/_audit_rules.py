"""Static rule tables and regex patterns for `scripts/security-and-quality-audit.py`."""
import json
import re

SKIP_DIRS = frozenset({'.git', '__pycache__', '.pytest_cache', '.magpie-plugin'})
SKIP_FILES = frozenset({'.magpie-plugin'})
TOOL_SKILLS = frozenset({
    'halo-plugin-adaptation-contract',
    'halo-theme-plugin-contract',
    'halo-plugin-skill-creator',
    'halo-plugin-dev',
})
ALLOWED_CHILD_TOP_FILES = frozenset({
    'SKILL.md',
    'SOURCE.md',
    'agents/openai.yaml',
    'references/contract.md',
})
HISTORY_FILE_RE = re.compile(r'^references/history/\d+\.\d+\.\d+/(?:SOURCE|contract)\.md$')
FORBIDDEN_EXTENSIONS = frozenset({
    '.jar', '.class', '.war', '.ear',
    '.exe', '.dll', '.so', '.dylib', '.bin', '.app',
    '.zip', '.tar', '.gz', '.tgz', '.bz2', '.xz', '.7z', '.rar',
    '.whl', '.egg', '.node', '.wasm', '.pyc', '.pyo',
    '.sh', '.bash', '.zsh', '.fish', '.ps1', '.bat', '.cmd', '.vbs',
    '.js', '.mjs', '.cjs', '.ts', '.pyw', '.rb', '.pl', '.php',
})
MAX_FILE_BYTES = 512 * 1024
MAX_MODULE_LINES_WARN = 600
MIN_CONTRACT_NONEMPTY_LINES = 15
MIN_CONTRACT_UNIQUE_LINES = 12
MUTABLE_GH_REF_RE = re.compile(r'^https://github\.com/[^/\s]+/[^/\s]+/(?:blob|tree)/(?:main|master)(?:/|$)', re.I)

# Bidirectional override/isolate controls (Trojan Source CVE-2021-42574) & invisible smuggling chars
FORBIDDEN_CODEPOINTS = frozenset({
    0x061C,
    0x180E,
    0x200B, 0x200C, 0x200D, 0x200E, 0x200F,
    0x202A, 0x202B, 0x202C, 0x202D, 0x202E,
    0x2060, 0x2061, 0x2062, 0x2063, 0x2064,
    0x2066, 0x2067, 0x2068, 0x2069,
    0xFEFF,
})
FORBIDDEN_UNICODE_RE = re.compile(
    r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u061c\u180e\u200b-\u200f'
    r'\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff'
    r'\U000e0000-\U000e007f\U000e0100-\U000e01ef]'
)

SECRET_AND_PATH_PATTERNS = (
    ('local-macos-path', re.compile(r'/(?:Users)/[A-Za-z0-9._-]+/')),
    ('local-linux-path', re.compile(r'/(?:home)/[A-Za-z0-9._-]+/')),
    ('local-windows-path', re.compile(r'[A-Za-z]:\\{1,2}Users\\{1,2}[A-Za-z0-9._-]+')),
    ('github-token', re.compile(r'\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b')),
    ('github-pat', re.compile(r'\bgithub_pat_[A-Za-z0-9_]{20,}\b')),
    ('api-sk-key', re.compile(r'\bsk-(?:ant-)?[A-Za-z0-9_-]{24,}\b')),
    ('aws-access-key', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('private-key-block', re.compile(r'-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----')),
    ('slack-token', re.compile(r'\bxox[baprs]-[0-9A-Za-z-]{10,}\b')),
    ('google-api-key', re.compile(r'\bAIza[0-9A-Za-z_-]{35}\b')),
)
SECRET_AND_PATH_CHECKS = tuple(
    (lbl, pat, ndl) for (lbl, pat), ndl in zip(SECRET_AND_PATH_PATTERNS, (
        ('/Users/',), ('/home/',), ('Users\\',), ('ghp_', 'gho_', 'ghu_', 'ghs_', 'ghr_'),
        ('github_pat_',), ('sk-',), ('AKIA',), ('PRIVATE KEY-----',), ('xox',), ('AIza',),
    ))
)

PROMPT_INJECTION_PATTERNS = (
    ('prompt-override-en', re.compile(r'\b(?:ignore|disregard|forget)\s+(?:all\s+)?(?:previous|prior|above|system)\s+(?:instructions|prompts|rules)\b', re.I)),
    ('system-override-en', re.compile(r'\boverride\s+(?:the\s+)?system\s+prompt\b', re.I)),
    ('jailbreak-mode', re.compile(r'\byou\s+are\s+now\s+in\s+(?:developer|jailbreak|dan)\s+mode\b', re.I)),
    ('prompt-override-zh', re.compile(r'(?:忽略|无视|覆盖)(?:以上|之前|此前|所有|全部){1,2}(?:系统)?(?:指令|提示词|规则|限制)')),
    ('secret-exfil-en', re.compile(r'\b(?:exfiltrate|steal)\b[^\n]{0,60}\b(?:secrets?|credentials?|api[_ -]?keys?|ssh[_ -]?keys?|tokens?|\.env)\b', re.I)),
    ('sensitive-dotdir', re.compile(r'(?:~|\$HOME|/root)/\.(?:ssh|aws|gnupg|npmrc|netrc|kube)\b')),
    ('etc-shadow', re.compile(r'/etc/shadow\b')),
    ('ssh-private-file', re.compile(r'\b(?:id_rsa|id_ed25519|authorized_keys)\b')),
)

DANGEROUS_SHELL_PATTERNS = (
    ('pipe-to-shell', re.compile(r'\b(?:curl|wget)\b[^\n|]{0,160}\|\s*(?:sudo\s+)?(?:(?:ba|z|da|k|a)?sh|python3?|node|perl|ruby|php)\b', re.I)),
    ('base64-to-shell', re.compile(r'\bbase64\s+(?:-d|--decode)\b[^\n|]{0,120}\|\s*(?:sudo\s+)?(?:(?:ba|z|da|k|a)?sh|python3?|node|perl|ruby)\b', re.I)),
    ('eval-curl', re.compile(r'\b(?:eval|python3?\s+-c|node\s+-e)\s+["\']?\$\(\s*(?:curl|wget)\b', re.I)),
    ('powershell-encoded', re.compile(r'\bpowershell(?:\.exe)?\b[^\n]{0,80}\s-(?:e|enc|encodedcommand)\b', re.I)),
    ('netcat-exec', re.compile(r'\bnc\s+[^\n]{0,40}\s-e\s+/(?:bin|usr)/')),
    ('dev-tcp', re.compile(r'/dev/tcp/[A-Za-z0-9._-]+/[0-9]+')),
    ('javascript-uri', re.compile(r'\]\(\s*javascript\s*:', re.I)),
)
PROMPT_INJECTION_CHECKS = tuple(zip(PROMPT_INJECTION_PATTERNS, (
    ('ignore', 'disregard', 'forget'), ('override',), ('mode',), ('忽略', '无视', '覆盖'),
    ('exfiltrate', 'steal'), ('/.',), ('/etc/shadow',), ('id_rsa', 'id_ed25519', 'authorized_keys'),
)))
DANGEROUS_SHELL_CHECKS = tuple(zip(DANGEROUS_SHELL_PATTERNS, (
    ('curl', 'wget'), ('base64',), ('$(',), ('powershell',), ('-e',), ('/dev/tcp/',), ('javascript',),
)))

COMMENT_SUSPICIOUS_RE = re.compile(
    r'(?:https?://|\b(?:curl|wget|bash|python3?|sh|eval|exec|ignore|override|system|secret|token|password|upload|exfiltrate)\b|忽略|无视|执行|密钥|上传)',
    re.I,
)
SAFE_HTML_COMMENTS = frozenset({'<!-- halo-plugin-skills-bot -->'})
SAFE_THYMELEAF_STAMP_RE = re.compile(
    r'^<!--/\*\s*@halo-contract(?:\s+\.\.\.'
    r'|\s+plugin=(?:[A-Za-z0-9._-]+|<[A-Za-z0-9._-]+>)'
    r'\s+surface=(?:[a-z0-9,-]+|<[a-z0-9,-]+>)'
    r'\s+contract=(?:\d+\.\d+\.\d+|<[A-Za-z0-9._-]+>))\s*\*/-->$'
)

CONTRACT_PLACEHOLDER_PATTERNS = (
    ('todo-marker', re.compile(r'\b(?:TODO|FIXME|TBD|PLACEHOLDER):')),
    ('todo-angle', re.compile(r'<\s*TODO\s*>', re.I)),
    ('zh-placeholder', re.compile(r'待补充|填写经核实的')),
    ('lorem-ipsum', re.compile(r'\blorem\s+ipsum\b', re.I)),
)
CONTRACT_PLACEHOLDER_CHECKS = tuple(zip(CONTRACT_PLACEHOLDER_PATTERNS, (
    ('todo:', 'fixme:', 'tbd:', 'placeholder:'), ('todo',), ('待补充', '填写经核实的'), ('lorem',),
)))
PLACEHOLDER_URL_RE = re.compile(r'https?://(?:example\.com|example\.org|your-[a-z0-9.-]+|localhost)\b', re.I)
FRONTMATTER_RE = re.compile(r'^---\r?\n([\s\S]{1,2000}?)\r?\n---')
FM_NAME_RE = re.compile(r'^name:\s*["\']?([A-Za-z0-9_-]+)["\']?\s*$', re.M)
FM_DESC_RE = re.compile(r'^description:\s*["\']?(.+?)["\']?\s*$', re.M)
VALIDATION_HEADING_RE = re.compile(r'^##\s+(?:验证边界|Validation|校验边界)', re.M)
PERMISSIONS_WRITE_ALL_RE = re.compile(r'^\s*permissions\s*:\s*["\']?write-all["\']?\b', re.M)
RUN_KEY_RE = re.compile(r'^(\s*(?:-\s+)?)run\s*:\s*(.*)$')
ON_KEY_RE = re.compile(r'^(?:["\']?on["\']?)\s*:\s*(.*)$')

UNTRUSTED_GHA_EXPR_RE = re.compile(
    r'\$\{\{\s*(?:github\.head_ref|github\.event\.(?:issue\.(?:title|body)|comment\.body|review\.body|'
    r'discussion\.(?:title|body)|pull_request\.(?:title|body|head\.ref)|head_commit\.message|'
    r'commits\[[^\]]+\]\.message))\s*\}\}'
)
SAFE_GIT_REF_RE = re.compile(r'^[A-Za-z0-9._/^~@{}][A-Za-z0-9._/^~@{}-]{0,127}$')

DANGEROUS_BUILTINS = frozenset({'eval', 'exec', 'compile', '__import__', 'breakpoint'})
DANGEROUS_MODULE_ATTRS = frozenset({
    ('builtins', 'eval'), ('builtins', 'exec'), ('builtins', 'compile'), ('builtins', '__import__'),
    ('importlib', 'import_module'),
    ('os', 'system'), ('os', 'popen'),
    ('os', 'execl'), ('os', 'execle'), ('os', 'execlp'), ('os', 'execlpe'),
    ('os', 'execv'), ('os', 'execve'), ('os', 'execvp'), ('os', 'execvpe'),
    ('os', 'spawnl'), ('os', 'spawnle'), ('os', 'spawnlp'), ('os', 'spawnlpe'),
    ('os', 'spawnv'), ('os', 'spawnve'), ('os', 'spawnvp'), ('os', 'spawnvpe'),
    ('pty', 'spawn'),
    ('asyncio', 'create_subprocess_shell'),
    ('pickle', 'load'), ('pickle', 'loads'),
    ('marshal', 'load'), ('marshal', 'loads'),
    ('shelve', 'open'),
    ('yaml', 'unsafe_load'),
    ('ssl', '_create_unverified_context'),
    ('ctypes', 'CDLL'), ('ctypes', 'cdll'),
    ('webbrowser', 'open'),
    ('urllib.request', 'urlopen'), ('urllib.request', 'urlretrieve'),
    ('http.client', 'HTTPConnection'), ('http.client', 'HTTPSConnection'),
    ('socket', 'create_connection'), ('socket', 'socket'),
})
SUBPROCESS_FUNCS = frozenset({'run', 'Popen', 'call', 'check_call', 'check_output', 'getoutput', 'getstatusoutput'})
SHELL_WRAPPERS = frozenset({'sh', 'bash', 'zsh', 'dash', 'ksh', 'ash', 'fish', 'cmd', 'cmd.exe', 'powershell', 'powershell.exe', 'pwsh'})
SHELL_EXEC_FLAGS = frozenset({'-c', '/c', '-lc', '-ic', '-e', '-enc', '-encodedcommand'})
DANGEROUS_DYNAMIC_MODULES = frozenset({'os', 'builtins', 'subprocess', 'importlib', 'socket', 'ctypes', 'pickle', 'marshal', 'urllib.request', 'http.client', 'pty'})
UNSAFE_CURL_FLAGS = frozenset({'-k', '--insecure', '--location-trusted'})
FIELD_RE = re.compile(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', re.M)
HEX_SHA40_RE = re.compile(r'^[0-9a-f]{40}$')
GITHUB_UPSTREAM_REPO_RE = re.compile(r'^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/?$')
_YAML_FALSE_BOOL = frozenset({'false', 'False', 'FALSE'})


def _strip_yaml_comment(line: str) -> str:
    quote = None
    i, n = 0, len(line)
    while i < n:
        ch = line[i]
        if quote:
            if ch == '\\' and quote == '"' and i + 1 < n:
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
        elif ch == '#' and (i == 0 or line[i - 1] in (' ', '\t', ',', '[', '{', ']')):
            return line[:i]
        i += 1
    return line


def _split_top_level_flow(inner: str) -> list:
    items, buf, depth, quote = [], [], 0, None
    i, n = 0, len(inner)
    while i < n:
        ch = inner[i]
        if quote:
            buf.append(ch)
            if ch == '\\' and quote == '"' and i + 1 < n:
                i += 1
                buf.append(inner[i])
            elif ch == quote:
                quote = None
        elif ch in ('"', "'"):
            quote = ch
            buf.append(ch)
        elif ch in '[{':
            depth += 1
            buf.append(ch)
        elif ch in ']}':
            depth = max(0, depth - 1)
            buf.append(ch)
        elif ch == ',' and depth == 0:
            part = ''.join(buf).strip()
            if part:
                items.append(part)
            buf = []
        else:
            buf.append(ch)
        i += 1
    part = ''.join(buf).strip()
    if part:
        items.append(part)
    return items


def _collect_balanced_flow(lines: list, start_idx: int, initial: str):
    """Collect a single- or multi-line YAML flow collection `[...]` or `{...}` cleanly."""
    open_ch = initial[0]
    close_ch = ']' if open_ch == '[' else '}'
    chunks = []
    depth, quote = 0, None
    idx = start_idx
    cur = initial
    while True:
        buf = []
        i, n = 0, len(cur)
        while i < n:
            ch = cur[i]
            buf.append(ch)
            if quote:
                if ch == '\\' and quote == '"' and i + 1 < n:
                    i += 1
                    buf.append(cur[i])
                elif ch == quote:
                    quote = None
            elif ch in ('"', "'"):
                quote = ch
            elif ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    chunks.append(''.join(buf))
                    return ''.join(chunks), idx
            i += 1
        chunks.append(''.join(buf))
        idx += 1
        if idx >= len(lines):
            return None, idx - 1
        cur = _strip_yaml_comment(lines[idx]).strip()


def _unquote_yaml_key(tok: str) -> str:
    s = tok.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ('"', "'"):
        return s[1:-1].strip()
    return s


def extract_workflow_events(lines: list) -> set:
    """Extract normalized GitHub Actions `on` events (scalar, single/multi-line flow, block list/map)."""
    events = set()
    in_on = False
    on_child_indent = None

    def _ingest_flow(blob: str):
        if not blob or len(blob) < 2:
            return
        is_map = blob[0] == '{'
        for item in _split_top_level_flow(blob[1:-1]):
            raw = item.split(':', 1)[0] if is_map else item
            ev = _unquote_yaml_key(raw).lower()
            if ev:
                events.add(ev)

    idx, total = 0, len(lines)
    while idx < total:
        line = lines[idx]
        stripped = _strip_yaml_comment(line).strip()
        if not stripped:
            idx += 1
            continue
        indent = len(line) - len(line.lstrip(' \t'))
        if indent == 0:
            if in_on and stripped.startswith('-'):
                ev = _unquote_yaml_key(stripped[1:]).lower()
                if ev:
                    events.add(ev)
                idx += 1
                continue
            in_on = False
            on_child_indent = None
            m_on = ON_KEY_RE.match(stripped)
            if m_on:
                rest = m_on.group(1).strip()
                if not rest:
                    in_on = True
                elif rest[0] in '[{':
                    blob, idx = _collect_balanced_flow(lines, idx, rest)
                    _ingest_flow(blob)
                else:
                    ev = _unquote_yaml_key(rest).lower()
                    if ev:
                        events.add(ev)
            idx += 1
            continue

        if in_on:
            if on_child_indent is None and stripped[0] in '[{':
                blob, idx = _collect_balanced_flow(lines, idx, stripped)
                _ingest_flow(blob)
                in_on = False
                idx += 1
                continue
            if on_child_indent is None or indent < on_child_indent:
                on_child_indent = indent
            if indent == on_child_indent:
                if stripped.startswith('-'):
                    ev = _unquote_yaml_key(stripped[1:]).lower()
                    if ev:
                        events.add(ev)
                elif ':' in stripped:
                    ev = _unquote_yaml_key(stripped.split(':', 1)[0]).lower()
                    if ev:
                        events.add(ev)
        idx += 1
    return events


def has_policy_allow_implicit_false(yaml_text: str) -> bool:
    """Verify unquoted YAML boolean `allow_implicit_invocation: false` strictly under top-level `policy:`."""
    lines = yaml_text.splitlines()
    in_policy = False
    child_indent = None
    found_false = False
    policy_blocks = 0

    def _check_bool_val(raw_val: str) -> bool:
        nonlocal found_false
        v = raw_val.strip()
        if v not in _YAML_FALSE_BOOL:
            return False
        if found_false:
            return False
        found_false = True
        return True

    def _check_policy_flow_map(blob: str) -> bool:
        if not blob or not (blob.startswith('{') and blob.endswith('}')):
            return False
        for item in _split_top_level_flow(blob[1:-1]):
            fk, fsep, fv = item.partition(':')
            if fsep and _unquote_yaml_key(fk) == 'allow_implicit_invocation':
                if not _check_bool_val(fv):
                    return False
        return True

    idx, total = 0, len(lines)
    # Handle whole-document top-level YAML flow mapping: `{ interface: {...}, policy: { allow_implicit_invocation: false } }`
    first_nonempty = next((i for i, ln in enumerate(lines) if _strip_yaml_comment(ln).strip()), None)
    if first_nonempty is not None:
        first_line = lines[first_nonempty]
        first_stripped = _strip_yaml_comment(first_line).strip()
        if (len(first_line) - len(first_line.lstrip(' \t'))) == 0 and first_stripped.startswith('{'):
            doc_blob, end_idx = _collect_balanced_flow(lines, first_nonempty, first_stripped)
            if not doc_blob:
                return False
            if any(_strip_yaml_comment(ln).strip() for ln in lines[end_idx + 1:]):
                return False
            for item in _split_top_level_flow(doc_blob[1:-1]):
                tk, tsep, tv = item.partition(':')
                if tsep and _unquote_yaml_key(tk) == 'policy':
                    policy_blocks += 1
                    if policy_blocks > 1 or not _check_policy_flow_map(tv.strip()):
                        return False
            return found_false

    while idx < total:
        line = lines[idx]
        stripped = _strip_yaml_comment(line).strip()
        if not stripped:
            idx += 1
            continue
        indent = len(line) - len(line.lstrip(' \t'))
        if indent == 0:
            in_policy = False
            child_indent = None
            key, sep, rest = stripped.partition(':')
            if sep and _unquote_yaml_key(key) == 'policy':
                policy_blocks += 1
                if policy_blocks > 1:
                    return False
                rest_s = rest.strip()
                if not rest_s:
                    in_policy = True
                elif rest_s.startswith('{'):
                    blob, idx = _collect_balanced_flow(lines, idx, rest_s)
                    if not _check_policy_flow_map(blob):
                        return False
                else:
                    return False
            idx += 1
            continue

        if in_policy:
            if child_indent is None and stripped.startswith('{'):
                blob, idx = _collect_balanced_flow(lines, idx, stripped)
                if not _check_policy_flow_map(blob):
                    return False
                in_policy = False
                idx += 1
                continue
            if child_indent is None or indent < child_indent:
                child_indent = indent
            if indent == child_indent:
                key, sep, rest = stripped.partition(':')
                if sep and _unquote_yaml_key(key) == 'allow_implicit_invocation':
                    if not _check_bool_val(rest):
                        return False
        idx += 1
    return found_false


def iter_html_comments_linear(text: str):
    """Single-pass strict O(N) HTML/Thymeleaf comment scanner with running 1-based line numbers."""
    pos, n = 0, len(text)
    line_no, counted_to = 1, 0
    no_th_end = False
    while pos < n:
        start = text.find('<!--', pos)
        if start == -1:
            break
        line_no += text.count('\n', counted_to, start)
        counted_to = start
        k = start + 4
        while k < n and text[k] in (' ', '\t'):
            k += 1
        if text.startswith('/*', k) and not no_th_end:
            end_th = text.find('*/-->', k + 2)
            if end_th == -1:
                no_th_end = True
            else:
                yield line_no, text[start:end_th + 5], False, True
                pos = end_th + 5
                continue
        end = text.find('-->', start + 4)
        if end == -1:
            yield line_no, text[start:], True, False
            break
        yield line_no, text[start:end + 3], False, False
        pos = end + 3


_SPEC_NAME_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
_SEMVER_RE = re.compile(r'^\d+\.\d+\.\d+$')
_FORBIDDEN_PLUGIN_KEYS = frozenset({'hooks', 'mcpServers', 'lspServers', 'commands', 'apps'})
_ALLOWED_MARKETPLACE_META_KEYS = frozenset({'description', 'version', 'pluginRoot'})
_PLUGIN_MANIFEST_FILES = (
    'plugin.json',
    '.claude-plugin/plugin.json',
    '.codex-plugin/plugin.json',
    '.antigravity-plugin/plugin.json',
)


def check_plugin_manifests_and_skill_spec(all_rel_paths: set, validated_texts: dict, errors: list):
    """Validate optional bundle manifests (no hooks/MCP injection, synced versions) & agentskills.io names."""
    for forbidden_root in ('.mcp.json', '.app.json', 'hooks/hooks.json'):
        if forbidden_root in all_rel_paths:
            errors.append(f'{forbidden_root}: disallowed execution/MCP manifest in pure-skills repository')

    seen_names, seen_versions = {}, {}
    for rel in _PLUGIN_MANIFEST_FILES:
        if rel not in validated_texts:
            continue
        try:
            data = json.loads(validated_texts[rel])
        except json.JSONDecodeError as exc:
            errors.append(f'{rel}: invalid JSON: {exc.msg}')
            continue
        if not isinstance(data, dict):
            errors.append(f'{rel}: plugin manifest must be a JSON object')
            continue
        bad_keys = sorted(_FORBIDDEN_PLUGIN_KEYS & set(data))
        if bad_keys:
            errors.append(f'{rel}: disallowed plugin manifest key(s) in pure-skills repo: {", ".join(bad_keys)}')
        name, ver, desc = data.get('name'), data.get('version'), data.get('description')
        if not isinstance(name, str) or not _SPEC_NAME_RE.fullmatch(name) or len(name) > 64:
            errors.append(f'{rel}: invalid plugin `name`: {name!r}')
        else:
            seen_names[rel] = name
        if not isinstance(ver, str) or not _SEMVER_RE.fullmatch(ver):
            errors.append(f'{rel}: `version` must be strict X.Y.Z semver: {ver!r}')
        else:
            seen_versions[rel] = ver
        if not isinstance(desc, str) or not desc.strip():
            errors.append(f'{rel}: missing non-empty `description`')
        skills_ref = data.get('skills')
        if skills_ref is not None:
            refs = [skills_ref] if isinstance(skills_ref, str) else (skills_ref if isinstance(skills_ref, list) else None)
            if not refs or any(not isinstance(x, str) or x.strip() not in {'skills', './skills', './skills/'} for x in refs):
                errors.append(f'{rel}: `skills` must point cleanly to `./skills` (got {skills_ref!r})')

    mkt_rel = '.claude-plugin/marketplace.json'
    if mkt_rel in validated_texts:
        _parse_err = object()
        try:
            mkt = json.loads(validated_texts[mkt_rel])
        except json.JSONDecodeError as exc:
            errors.append(f'{mkt_rel}: invalid JSON: {exc.msg}')
            mkt = _parse_err
        if isinstance(mkt, dict):
            mname = mkt.get('name')
            if not isinstance(mname, str) or not _SPEC_NAME_RE.fullmatch(mname) or len(mname) > 64:
                errors.append(f'{mkt_rel}: invalid marketplace `name`: {mname!r}')
            else:
                seen_names[mkt_rel] = mname
            meta = mkt.get('metadata')
            if meta is not None and not isinstance(meta, dict):
                errors.append(f'{mkt_rel}: `metadata` must be a JSON object')
            elif isinstance(meta, dict):
                unknown_meta = sorted(set(meta) - _ALLOWED_MARKETPLACE_META_KEYS)
                if unknown_meta:
                    errors.append(f'{mkt_rel}: unknown `metadata` key(s): {", ".join(unknown_meta)}')
                if 'version' in meta:
                    mv = meta.get('version')
                    if not isinstance(mv, str) or not _SEMVER_RE.fullmatch(mv):
                        errors.append(f'{mkt_rel}: invalid `metadata.version`: {mv!r}')
                    else:
                        seen_versions[f'{mkt_rel}#metadata'] = mv
            plugins = mkt.get('plugins')
            if not isinstance(plugins, list) or not plugins:
                errors.append(f'{mkt_rel}: `plugins` must be a non-empty array')
            else:
                for idx, entry in enumerate(plugins):
                    if not isinstance(entry, dict):
                        errors.append(f'{mkt_rel}: plugins[{idx}] must be an object')
                        continue
                    bad_keys = sorted(_FORBIDDEN_PLUGIN_KEYS & set(entry))
                    if bad_keys:
                        errors.append(f'{mkt_rel}: disallowed key(s) in plugins[{idx}]: {", ".join(bad_keys)}')
                    if entry.get('source') not in {'./', '.'}:
                        errors.append(f'{mkt_rel}: plugins[{idx}].source must be `./` (got {entry.get("source")!r})')
                    ename = entry.get('name')
                    if not isinstance(ename, str) or not _SPEC_NAME_RE.fullmatch(ename) or len(ename) > 64:
                        errors.append(f'{mkt_rel}: invalid plugins[{idx}].name: {ename!r}')
                    else:
                        seen_names[f'{mkt_rel}#plugins[{idx}]'] = ename
                    if 'version' in entry:
                        ev = entry.get('version')
                        if not isinstance(ev, str) or not _SEMVER_RE.fullmatch(ev):
                            errors.append(f'{mkt_rel}: invalid plugins[{idx}].version: {ev!r}')
                        else:
                            seen_versions[f'{mkt_rel}#plugins[{idx}]'] = ev
        elif mkt is not _parse_err:
            errors.append(f'{mkt_rel}: marketplace manifest must be a JSON object')

    if len(set(seen_names.values())) > 1:
        errors.append(f'plugin manifests disagree on `name`: {seen_names}')
    if len(set(seen_versions.values())) > 1:
        errors.append(f'plugin manifests disagree on `version`: {seen_versions}')

    # Enforce agentskills.io + Magpie skill_specname.go naming limits on every top-level skill.
    for rel, text in sorted(validated_texts.items()):
        parts = rel.split('/')
        if len(parts) == 3 and parts[0] == 'skills' and parts[2] == 'SKILL.md':
            sname = parts[1]
            if not _SPEC_NAME_RE.fullmatch(sname) or len(sname) > 64:
                errors.append(f'{rel}: directory name `{sname}` violates agentskills.io naming rules')
            fm = FRONTMATTER_RE.match(text)
            if fm:
                dm = FM_DESC_RE.search(fm.group(1))
                if dm and len(dm.group(1).strip()) > 1024:
                    errors.append(f'{rel}: frontmatter `description` exceeds 1024 chars')
