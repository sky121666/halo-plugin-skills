"""Static rule tables and regex patterns for `scripts/security-and-quality-audit.py`."""
import re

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
PLACEHOLDER_URL_RE = re.compile(r'https?://(?:example\.com|example\.org|your-[a-z0-9.-]+|localhost)\b', re.I)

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
