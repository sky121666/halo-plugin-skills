#!/usr/bin/env python3
"""Static security, anti-poisoning, and AI submission quality gate for halo-plugin-skills.

Pure Python 3 standard library. Blocks:
1. Symlinks, binary/archive/executable payloads, and unauthorized scripts in child plugin skills.
2. Hidden/adversarial Unicode (Trojan Source BiDi controls, zero-width chars, Unicode Tag smuggling).
3. Skill prompt-injection patterns, secret-harvesting instructions, and dangerous RCE shell pipelines.
4. Credential/token/private-key/local-path leaks across all text files.
5. Dangerous Python AST patterns (`eval`/`exec`/`__import__`, `pickle`/`marshal`, `shell=True`,
   `os.system`, TLS bypasses, unguarded `curl --insecure`/`--location-trusted`, raw stdlib HTTP).
6. GitHub Actions workflow hazards (`pull_request_target`, `write-all`, untrusted `${{ }}` in `run:`).
7. Low-quality AI skill submissions (missing `allow_implicit_invocation: false`, placeholder tokens,
   stub contracts, missing headings/citations, example.com evidence URLs, frontmatter name mismatch).
"""
import argparse
import ast
import json
import os
from pathlib import Path
import re
import subprocess

SKIP_DIRS = frozenset({'.git', '__pycache__', '.pytest_cache'})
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

# Bidirectional override/isolate controls (Trojan Source CVE-2021-42574) & invisible smuggling chars
FORBIDDEN_CODEPOINTS = frozenset({
    0x061C,  # Arabic Letter Mark
    0x180E,  # Mongolian Vowel Separator
    0x200B, 0x200C, 0x200D, 0x200E, 0x200F,  # Zero-width & LRM/RLM
    0x202A, 0x202B, 0x202C, 0x202D, 0x202E,  # BiDi embedding/override
    0x2060, 0x2061, 0x2062, 0x2063, 0x2064,  # Word joiner & invisible operators
    0x2066, 0x2067, 0x2068, 0x2069,          # BiDi isolates
    0xFEFF,                                  # BOM / zero-width no-break space
})

SECRET_AND_PATH_PATTERNS = (
    ('local-macos-path', re.compile(r'/(?:Users)/[A-Za-z0-9._-]+/')),
    ('local-linux-path', re.compile(r'/(?:home)/[A-Za-z0-9._-]+/')),
    ('local-windows-path', re.compile(r'[A-Za-z]:\\\\Users\\\\[A-Za-z0-9._-]+')),
    ('github-token', re.compile(r'\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b')),
    ('github-pat', re.compile(r'\bgithub_pat_[A-Za-z0-9_]{20,}\b')),
    ('api-sk-key', re.compile(r'\bsk-(?:ant-)?[A-Za-z0-9_-]{24,}\b')),
    ('aws-access-key', re.compile(r'\bAKIA[0-9A-Z]{16}\b')),
    ('private-key-block', re.compile(r'-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----')),
    ('slack-token', re.compile(r'\bxox[baprs]-[0-9A-Za-z-]{10,}\b')),
    ('google-api-key', re.compile(r'\bAIza[0-9A-Za-z_-]{35}\b')),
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
    ('pipe-to-shell', re.compile(r'\b(?:curl|wget)\b[^\n|]{0,160}\|\s*(?:sudo\s+)?(?:ba|z|da|k|a)?sh\b', re.I)),
    ('base64-to-shell', re.compile(r'\bbase64\s+(?:-d|--decode)\b[^\n|]{0,120}\|\s*(?:sudo\s+)?(?:ba|z|da|k|a)?sh\b', re.I)),
    ('eval-curl', re.compile(r'\beval\s+\$\(\s*(?:curl|wget)\b', re.I)),
    ('powershell-encoded', re.compile(r'\bpowershell(?:\.exe)?\b[^\n]{0,80}\s-(?:e|enc|encodedcommand)\b', re.I)),
    ('netcat-exec', re.compile(r'\bnc\s+[^\n]{0,40}\s-e\s+/(?:bin|usr)/')),
    ('dev-tcp', re.compile(r'/dev/tcp/[A-Za-z0-9._-]+/[0-9]+')),
)

COMMENT_SUSPICIOUS_RE = re.compile(
    r'(?:https?://|\b(?:curl|wget|bash|python3?|sh|eval|exec|ignore|override|system|secret|token|password|upload|exfiltrate)\b|忽略|无视|执行|密钥|上传)',
    re.I,
)
SAFE_HTML_COMMENTS = frozenset({
    '<!-- halo-plugin-skills-bot -->',
})

CONTRACT_PLACEHOLDER_PATTERNS = (
    ('todo-marker', re.compile(r'\b(?:TODO|FIXME|TBD|PLACEHOLDER):')),
    ('todo-angle', re.compile(r'<\s*TODO\s*>', re.I)),
    ('zh-placeholder', re.compile(r'待补充|填写经核实的')),
    ('lorem-ipsum', re.compile(r'\blorem\s+ipsum\b', re.I)),
)
PLACEHOLDER_URL_RE = re.compile(r'https?://(?:example\.com|example\.org|your-[a-z0-9.-]+|localhost)\b', re.I)

UNTRUSTED_GHA_EXPR_RE = re.compile(
    r'\$\{\{\s*(?:github\.head_ref|github\.event\.(?:issue\.(?:title|body)|comment\.body|review\.body|discussion\.(?:title|body)|pull_request\.(?:title|body|head\.ref)|head_commit\.message|commits\[[^\]]+\]\.message))\s*\}\}'
)
SAFE_GIT_REF_RE = re.compile(r'^[A-Za-z0-9._/^~@{}][A-Za-z0-9._/^~@{}-]{0,127}$')

DANGEROUS_BUILTINS = frozenset({'eval', 'exec', 'compile', '__import__', 'breakpoint'})
DANGEROUS_MODULE_ATTRS = frozenset({
    ('builtins', 'eval'), ('builtins', 'exec'), ('builtins', 'compile'), ('builtins', '__import__'),
    ('importlib', 'import_module'),
    ('os', 'system'),
    ('os', 'popen'),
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
    ('urllib.request', 'urlopen'),
    ('urllib.request', 'urlretrieve'),
    ('http.client', 'HTTPConnection'),
    ('http.client', 'HTTPSConnection'),
    ('socket', 'create_connection'),
    ('socket', 'socket'),
})
SUBPROCESS_FUNCS = frozenset({'run', 'Popen', 'call', 'check_call', 'check_output', 'getoutput', 'getstatusoutput'})
UNSAFE_CURL_FLAGS = frozenset({'-k', '--insecure', '--location-trusted'})
FIELD_RE = re.compile(r'^([A-Za-z][A-Za-z0-9]*):[ \t]*([^\r\n]*?)[ \t]*$', re.M)


def _scan_unicode(rel: str, text: str, errors: list):
    for idx, ch in enumerate(text):
        cp = ord(ch)
        if cp in FORBIDDEN_CODEPOINTS or (0xE0000 <= cp <= 0xE007F):
            line_no = text.count('\n', 0, idx) + 1
            errors.append(f'{rel}:{line_no}: forbidden invisible/BiDi Unicode character U+{cp:04X}')
            return
        if (cp < 0x20 and ch not in ('\t', '\n', '\r')) or cp == 0x7F:
            line_no = text.count('\n', 0, idx) + 1
            errors.append(f'{rel}:{line_no}: forbidden control character U+{cp:04X}')
            return


def _check_python_ast(rel: str, text: str, errors: list, warnings: list):
    is_test = Path(rel).name.startswith('test_')
    try:
        tree = ast.parse(text, filename=rel)
    except SyntaxError as exc:
        errors.append(f'{rel}:{exc.lineno}: Python syntax error: {exc.msg}')
        return

    line_count = len(text.splitlines())
    if not is_test and line_count > MAX_MODULE_LINES_WARN:
        warnings.append(f'{rel}: {line_count} lines exceeds maintainability target ({MAX_MODULE_LINES_WARN}); consider splitting')

    mod_aliases = {}     # alias -> full module name
    symbol_aliases = {}  # alias -> (module_name, attr_name)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                bound = alias.asname or alias.name
                mod_aliases[bound] = alias.name
                if '.' in alias.name and not alias.asname:
                    mod_aliases[alias.name.split('.', 1)[0]] = alias.name.split('.', 1)[0]
        elif isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                bound = alias.asname or alias.name
                symbol_aliases[bound] = (node.module, alias.name)

    def _resolve_dotted(expr):
        parts = []
        cur = expr
        while isinstance(cur, ast.Attribute):
            parts.append(cur.attr)
            cur = cur.value
        if isinstance(cur, ast.Name):
            parts.append(cur.id)
            parts.reverse()
            return parts
        return None

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        lineno = getattr(node, 'lineno', 1)
        func = node.func

        # 1. Direct dangerous builtins
        if isinstance(func, ast.Name):
            if func.id in DANGEROUS_BUILTINS:
                errors.append(f'{rel}:{lineno}: disallowed builtin call `{func.id}()`')
            resolved = symbol_aliases.get(func.id)
            if resolved:
                mod_name, attr_name = resolved
                if (mod_name, attr_name) in DANGEROUS_MODULE_ATTRS:
                    errors.append(f'{rel}:{lineno}: disallowed call `{mod_name}.{attr_name}()`')
                if mod_name == 'subprocess' and attr_name in {'getoutput', 'getstatusoutput'}:
                    errors.append(f'{rel}:{lineno}: disallowed shell call `subprocess.{attr_name}()`')
                if mod_name == 'subprocess' and attr_name in SUBPROCESS_FUNCS:
                    _check_subprocess_call(rel, lineno, node, errors)

        # 2. Attribute calls (os.system, subprocess.Popen, yaml.load, etc.)
        elif isinstance(func, ast.Attribute):
            parts = _resolve_dotted(func)
            if parts and len(parts) >= 2:
                head = parts[0]
                attr = parts[-1]
                prefix = '.'.join(parts[:-1])
                mapped_prefix = mod_aliases.get(prefix) or (
                    f'{mod_aliases[head]}.{".".join(parts[1:-1])}' if head in mod_aliases and len(parts) > 2
                    else mod_aliases.get(head, prefix)
                )
                if (mapped_prefix, attr) in DANGEROUS_MODULE_ATTRS:
                    errors.append(f'{rel}:{lineno}: disallowed call `{mapped_prefix}.{attr}()`')
                if mapped_prefix == 'yaml' and attr == 'load':
                    has_safe = any(
                        kw.arg == 'Loader' and isinstance(kw.value, (ast.Name, ast.Attribute))
                        and getattr(kw.value, 'id', getattr(kw.value, 'attr', '')) in {'SafeLoader', 'CSafeLoader'}
                        for kw in node.keywords
                    )
                    if not has_safe:
                        errors.append(f'{rel}:{lineno}: `yaml.load()` requires SafeLoader')
                if mapped_prefix == 'subprocess' and attr in {'getoutput', 'getstatusoutput'}:
                    errors.append(f'{rel}:{lineno}: disallowed shell call `subprocess.{attr}()`')
                if mapped_prefix == 'subprocess' and attr in SUBPROCESS_FUNCS:
                    _check_subprocess_call(rel, lineno, node, errors)

        # 3. TLS verification disabled (`verify=False`)
        for kw in node.keywords:
            if kw.arg == 'verify' and isinstance(kw.value, ast.Constant) and kw.value.value is False:
                errors.append(f'{rel}:{lineno}: TLS verification disabled (`verify=False`)')

    # 4. Unsafe curl flags inside non-test Python files (outside audit definition itself)
    if not is_test and rel != 'scripts/security-and-quality-audit.py':
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if node.value in UNSAFE_CURL_FLAGS:
                    errors.append(f'{rel}:{getattr(node, "lineno", 1)}: disallowed curl flag literal `{node.value}`')


def _check_subprocess_call(rel: str, lineno: int, call_node: ast.Call, errors: list):
    for kw in call_node.keywords:
        if kw.arg == 'shell':
            if not (isinstance(kw.value, ast.Constant) and kw.value.value is False):
                errors.append(f'{rel}:{lineno}: `subprocess` with `shell` enabled is disallowed')
    if call_node.args and isinstance(call_node.args[0], (ast.List, ast.Tuple)):
        elems = [
            e.value for e in call_node.args[0].elts
            if isinstance(e, ast.Constant) and isinstance(e.value, str)
        ]
        if elems and elems[0] == 'curl':
            for bad in UNSAFE_CURL_FLAGS:
                if bad in elems:
                    errors.append(f'{rel}:{lineno}: unsafe curl flag `{bad}` in subprocess call')


def _check_workflow_yaml(rel: str, text: str, errors: list):
    lines = text.splitlines()
    if re.search(r'^\s*pull_request_target\s*:', text, re.M):
        errors.append(f'{rel}: `pull_request_target` trigger is disallowed (privilege escalation risk)')
    if re.search(r'^\s*permissions\s*:\s*write-all\b', text, re.M):
        errors.append(f'{rel}: `permissions: write-all` is disallowed')

    in_run_block = False
    run_indent = 0
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue
        indent = len(line) - len(line.lstrip(' '))
        if in_run_block:
            if indent <= run_indent:
                in_run_block = False
            else:
                if UNTRUSTED_GHA_EXPR_RE.search(line):
                    errors.append(f'{rel}:{idx}: untrusted GitHub event expression interpolated directly inside `run:` (pass via `env:`)')
                continue
        m_run = re.match(r'^(\s*(?:-\s+)?)run\s*:\s*(.*)$', line)
        if m_run:
            rest = m_run.group(2).strip()
            if rest.startswith(('|', '>')):
                in_run_block = True
                run_indent = len(m_run.group(1))
            elif UNTRUSTED_GHA_EXPR_RE.search(rest):
                errors.append(f'{rel}:{idx}: untrusted GitHub event expression interpolated directly inside `run:` (pass via `env:`)')


def _iter_html_comments_linear(text: str):
    """Linear-time HTML comment scanner (handles arbitrarily long and unclosed comments)."""
    pos = 0
    n = len(text)
    while pos < n:
        start = text.find('<!--', pos)
        if start == -1:
            break
        inner_start = start + 4
        # Skip legitimate Thymeleaf parser-level comments (`<!--/* ... */-->`)
        if text[inner_start:].lstrip(' \t').startswith('/*'):
            end_th = text.find('*/-->', inner_start)
            if end_th != -1:
                pos = end_th + 5
                continue
        end = text.find('-->', inner_start)
        if end == -1:
            yield start, text[start:], True
            break
        yield start, text[start:end + 3], False
        pos = end + 3


def _check_markdown_and_yaml(rel: str, text: str, errors: list):
    for label, pat in PROMPT_INJECTION_PATTERNS:
        m = pat.search(text)
        if m:
            line_no = text.count('\n', 0, m.start()) + 1
            errors.append(f'{rel}:{line_no}: suspicious prompt-injection / sensitive-path pattern ({label})')
    for label, pat in DANGEROUS_SHELL_PATTERNS:
        m = pat.search(text)
        if m:
            line_no = text.count('\n', 0, m.start()) + 1
            errors.append(f'{rel}:{line_no}: dangerous shell execution pattern ({label})')

    if rel.startswith('skills/') and rel.endswith('.md'):
        for start, comment, unclosed in _iter_html_comments_linear(text):
            stripped = comment.strip()
            if not unclosed and stripped in SAFE_HTML_COMMENTS:
                continue
            if unclosed or len(stripped) > 200 or COMMENT_SUSPICIOUS_RE.search(stripped):
                line_no = text.count('\n', 0, start) + 1
                kind = 'unclosed HTML comment' if unclosed else 'suspicious hidden HTML comment'
                errors.append(f'{rel}:{line_no}: {kind} in skill document')


def _check_child_skill_quality(repo_root: Path, errors: list):
    skills_dir = repo_root / 'skills'
    if not skills_dir.is_dir():
        return
    for entry in sorted(skills_dir.iterdir(), key=lambda p: p.name):
        if entry.is_symlink() or not entry.is_dir():
            continue
        sname = entry.name
        if sname in TOOL_SKILLS or not sname.startswith('halo-plugin-'):
            continue

        # 1. File allowlist inside every child plugin skill directory
        for cur_root, dirnames, filenames in os.walk(entry, followlinks=False):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            cur_path = Path(cur_root)
            for fname in filenames:
                fpath = cur_path / fname
                rel_in_skill = fpath.relative_to(entry).as_posix()
                if rel_in_skill not in ALLOWED_CHILD_TOP_FILES and not HISTORY_FILE_RE.fullmatch(rel_in_skill):
                    errors.append(
                        f'skills/{sname}/{rel_in_skill}: unauthorized file in child plugin skill '
                        '(only SKILL.md, SOURCE.md, agents/openai.yaml, references/contract.md, and history/*.md are allowed)'
                    )

        # 2. Enforce explicit-only invocation (`allow_implicit_invocation: false`)
        openai_yaml = entry / 'agents/openai.yaml'
        if not openai_yaml.is_file():
            errors.append(f'skills/{sname}: missing required agents/openai.yaml')
        else:
            try:
                oy = openai_yaml.read_text(encoding='utf-8')
            except (OSError, UnicodeError) as exc:
                errors.append(f'skills/{sname}/agents/openai.yaml: unreadable: {exc}')
            else:
                if re.search(r'^\s*allow_implicit_invocation\s*:\s*true\b', oy, re.M) or not re.search(
                    r'^\s*allow_implicit_invocation\s*:\s*false\s*(?:#.*)?$', oy, re.M
                ):
                    errors.append(f'skills/{sname}/agents/openai.yaml: child skill must set `allow_implicit_invocation: false`')

        # 3. SKILL.md frontmatter name must match directory name and carry a description
        skill_md = entry / 'SKILL.md'
        if skill_md.is_file():
            try:
                sm = skill_md.read_text(encoding='utf-8')
            except (OSError, UnicodeError):
                pass
            else:
                fm_m = re.match(r'^---\r?\n([\s\S]{1,2000}?)\r?\n---', sm)
                if not fm_m:
                    errors.append(f'skills/{sname}/SKILL.md: missing YAML frontmatter')
                else:
                    fm = fm_m.group(1)
                    nm = re.search(r'^name:\s*["\']?([A-Za-z0-9_-]+)["\']?\s*$', fm, re.M)
                    dm = re.search(r'^description:\s*["\']?(.+?)["\']?\s*$', fm, re.M)
                    if not nm or nm.group(1) != sname:
                        errors.append(f'skills/{sname}/SKILL.md: frontmatter `name` must equal `{sname}`')
                    if not dm or len(dm.group(1).strip()) < 10:
                        errors.append(f'skills/{sname}/SKILL.md: frontmatter `description` is missing or too short')

        # 4. Contract quality floor (no placeholders, non-stub length, required sections & HTTPS citation)
        contract_md = entry / 'references/contract.md'
        if contract_md.is_file():
            try:
                cm = contract_md.read_text(encoding='utf-8')
            except (OSError, UnicodeError):
                pass
            else:
                for label, pat in CONTRACT_PLACEHOLDER_PATTERNS:
                    m = pat.search(cm)
                    if m:
                        line_no = cm.count('\n', 0, m.start()) + 1
                        errors.append(f'skills/{sname}/references/contract.md:{line_no}: unfinished placeholder ({label})')
                nonempty = [l for l in cm.splitlines() if l.strip()]
                if len(nonempty) < MIN_CONTRACT_NONEMPTY_LINES:
                    errors.append(
                        f'skills/{sname}/references/contract.md: only {len(nonempty)} non-empty lines '
                        f'(minimum {MIN_CONTRACT_NONEMPTY_LINES})'
                    )
                if '## Baseline' not in cm:
                    errors.append(f'skills/{sname}/references/contract.md: missing `## Baseline` section')
                if not re.search(r'^##\s+(?:验证边界|Validation|校验边界)', cm, re.M):
                    errors.append(f'skills/{sname}/references/contract.md: missing `## 验证边界` section')
                if 'https://' not in cm:
                    errors.append(f'skills/{sname}/references/contract.md: missing HTTPS source citation')

        # 5. Disallow placeholder domains in SOURCE.md evidence URLs
        source_md = entry / 'SOURCE.md'
        if source_md.is_file():
            try:
                st = source_md.read_text(encoding='utf-8')
            except (OSError, UnicodeError):
                pass
            else:
                fields = dict(FIELD_RE.findall(st))
                for key in ('upstream', 'documentation', 'requirementsEvidence', 'pluginIdEvidence', 'releaseNotes', 'releaseHistory'):
                    val = fields.get(key, '')
                    if val and PLACEHOLDER_URL_RE.search(val):
                        errors.append(f'skills/{sname}/SOURCE.md: placeholder domain in `{key}`: {val}')


def _is_allowed_python_path(rel: str) -> bool:
    parts = rel.split('/')
    if len(parts) == 2 and parts[0] == 'scripts':
        return True
    if len(parts) == 4 and parts[0] == 'skills' and parts[1] in TOOL_SKILLS and parts[2] == 'scripts':
        return True
    return False


def _collect_sensitive_diff(repo_root: Path, diff_base: str):
    if not diff_base:
        return []
    if diff_base.startswith('-') or not SAFE_GIT_REF_RE.fullmatch(diff_base):
        raise ValueError(f'Invalid git ref for --diff-base: {diff_base!r}')
    raw = subprocess.check_output(
        ['git', 'diff', '--name-only', f'{diff_base}...HEAD', '--'],
        cwd=repo_root,
        text=True,
        timeout=15,
    )
    sensitive = []
    for line in raw.splitlines():
        rel = line.strip()
        if not rel:
            continue
        if rel.startswith(('.github/', 'scripts/')) or (
            rel.startswith('skills/') and '/scripts/' in rel
        ):
            sensitive.append(rel)
    return sorted(set(sensitive))


def audit_repo(repo_root: Path, diff_base: str = '') -> dict:
    root = repo_root.resolve()
    errors = []
    warnings = []
    checked_files = 0
    checked_python = 0

    def _on_walk_error(exc: OSError):
        errors.append(f'directory walk failed: {exc}')

    for cur_root, dirnames, filenames in os.walk(root, followlinks=False, onerror=_on_walk_error):
        cur_path = Path(cur_root)
        kept_dirs = []
        for d in sorted(dirnames):
            if d in SKIP_DIRS:
                continue
            dpath = cur_path / d
            if dpath.is_symlink():
                errors.append(f'{dpath.relative_to(root).as_posix()}: symlink directory is disallowed')
                continue
            kept_dirs.append(d)
        dirnames[:] = kept_dirs

        for fname in sorted(filenames):
            fpath = cur_path / fname
            rel = fpath.relative_to(root).as_posix()
            if fpath.is_symlink():
                errors.append(f'{rel}: symlink file is disallowed')
                continue
            checked_files += 1
            ext = fpath.suffix.lower()
            if ext in FORBIDDEN_EXTENSIONS:
                errors.append(f'{rel}: disallowed file extension `{ext}`')
                continue
            try:
                size = fpath.stat().st_size
            except OSError as exc:
                errors.append(f'{rel}: stat failed: {exc}')
                continue
            if size > MAX_FILE_BYTES:
                errors.append(f'{rel}: file size {size} exceeds {MAX_FILE_BYTES} bytes')
                continue
            try:
                text = fpath.read_text(encoding='utf-8')
            except (OSError, UnicodeError) as exc:
                errors.append(f'{rel}: unreadable or non-UTF-8 file: {exc}')
                continue

            _scan_unicode(rel, text, errors)
            for label, pat in SECRET_AND_PATH_PATTERNS:
                m = pat.search(text)
                if m:
                    line_no = text.count('\n', 0, m.start()) + 1
                    errors.append(f'{rel}:{line_no}: forbidden {label} pattern detected')

            if ext == '.py':
                checked_python += 1
                if not _is_allowed_python_path(rel):
                    errors.append(f'{rel}: Python script outside allowlisted `scripts/` directory')
                _check_python_ast(rel, text, errors, warnings)
            elif ext in {'.md', '.yaml', '.yml'}:
                _check_markdown_and_yaml(rel, text, errors)
                if rel.startswith('.github/workflows/') and ext in {'.yml', '.yaml'}:
                    _check_workflow_yaml(rel, text, errors)

    _check_child_skill_quality(root, errors)

    sensitive_changes = []
    if diff_base:
        try:
            sensitive_changes = _collect_sensitive_diff(root, diff_base)
            if sensitive_changes:
                warnings.append(
                    f'PR modifies {len(sensitive_changes)} high-sensitivity automation/script file(s); maintainer security review required'
                )
        except Exception as exc:
            warnings.append(f'Unable to compute sensitive diff against {diff_base}: {exc}')

    return {
        'status': 'blocked' if errors else ('warning' if warnings else 'passed'),
        'checkedFiles': checked_files,
        'checkedPythonFiles': checked_python,
        'errors': errors,
        'warnings': warnings,
        'sensitiveChanges': sensitive_changes,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Static security, anti-poisoning, and AI quality audit gate.')
    parser.add_argument('--repo-root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--diff-base', default='', help='Optional git ref to flag high-sensitivity PR file changes')
    args = parser.parse_args(argv)
    report = audit_repo(args.repo_root, diff_base=args.diff_base.strip())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if report['errors'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
