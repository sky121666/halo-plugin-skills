#!/usr/bin/env python3
"""Static security, anti-poisoning, and AI submission quality gate for halo-plugin-skills.

Pure Python 3 standard library. Rule definitions live in sibling `_audit_rules.py`.
Validates tracked Git entries (including modes and cache paths), enforces a single
size/symlink-checked read pass reused by quality checks, audits Python AST (including
submodule imports), GitHub workflow triggers/expressions, hidden comments, and skill quality.
"""
import argparse
import ast
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess


def _load_rules():
    target = Path(__file__).resolve().with_name('_audit_rules.py')
    spec = importlib.util.spec_from_file_location('halo_skills_audit_rules', target)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


R = _load_rules()
SKIP_DIRS = R.SKIP_DIRS
TOOL_SKILLS = R.TOOL_SKILLS


def _scan_unicode(rel: str, text: str, errors: list):
    for idx, ch in enumerate(text):
        cp = ord(ch)
        if cp in R.FORBIDDEN_CODEPOINTS or (0xE0000 <= cp <= 0xE007F) or (0xE0100 <= cp <= 0xE01EF):
            line_no = text.count('\n', 0, idx) + 1
            errors.append(f'{rel}:{line_no}: forbidden invisible/BiDi Unicode character U+{cp:04X}')
            return
        if (cp < 0x20 and ch not in ('\t', '\n', '\r')) or cp == 0x7F:
            line_no = text.count('\n', 0, idx) + 1
            errors.append(f'{rel}:{line_no}: forbidden control character U+{cp:04X}')
            return


def _resolve_module_prefix(parts: list, mod_aliases: dict) -> str:
    """Resolve the longest imported module/submodule alias prefix for a dotted call path."""
    for split in range(len(parts) - 1, 0, -1):
        head = '.'.join(parts[:split])
        if head in mod_aliases:
            tail = parts[split:-1]
            return '.'.join([mod_aliases[head], *tail]) if tail else mod_aliases[head]
    return '.'.join(parts[:-1])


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
        if elems:
            exe = Path(elems[0]).name.lower()
            rest = elems[1:]
            if exe == 'env' and rest:
                exe, rest = Path(rest[0]).name.lower(), rest[1:]
            if exe in R.SHELL_WRAPPERS and any(f.lower() in R.SHELL_EXEC_FLAGS for f in rest):
                errors.append(f'{rel}:{lineno}: shell wrapper invocation `{exe}` in subprocess is disallowed')
            if exe == 'curl':
                for bad in R.UNSAFE_CURL_FLAGS:
                    if bad in elems:
                        errors.append(f'{rel}:{lineno}: unsafe curl flag `{bad}` in subprocess call')


def _check_python_ast(rel: str, text: str, errors: list, warnings: list):
    is_test = Path(rel).name.startswith('test_')
    try:
        tree = ast.parse(text, filename=rel)
    except SyntaxError as exc:
        errors.append(f'{rel}:{exc.lineno}: Python syntax error: {exc.msg}')
        return

    line_count = len(text.splitlines())
    if not is_test and line_count > R.MAX_MODULE_LINES_WARN:
        warnings.append(f'{rel}: {line_count} lines exceeds maintainability target ({R.MAX_MODULE_LINES_WARN}); consider splitting')

    mod_aliases = {}     # alias -> dotted module name
    symbol_aliases = {}  # alias -> (module_name, attr_name)

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.asname:
                    mod_aliases[alias.asname] = alias.name
                else:
                    mod_aliases[alias.name] = alias.name
                    if '.' in alias.name:
                        top = alias.name.split('.', 1)[0]
                        mod_aliases.setdefault(top, top)
        elif isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                bound = alias.asname or alias.name
                symbol_aliases[bound] = (node.module, alias.name)
                # Also map submodule imports like `from urllib import request as r` -> `urllib.request`
                mod_aliases[bound] = f'{node.module}.{alias.name}'

    def _resolve_dotted(expr):
        parts = []
        while isinstance(expr, ast.Attribute):
            parts.append(expr.attr)
            expr = expr.value
        return [expr.id, *reversed(parts)] if isinstance(expr, ast.Name) else None

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        lineno = getattr(node, 'lineno', 1)
        func = node.func

        if isinstance(func, ast.Name):
            if func.id in R.DANGEROUS_BUILTINS:
                errors.append(f'{rel}:{lineno}: disallowed builtin call `{func.id}()`')
            if func.id == 'getattr' and node.args:
                t_parts = _resolve_dotted(node.args[0])
                t_mod = mod_aliases.get('.'.join(t_parts), '.'.join(t_parts)) if t_parts else ''
                if t_mod in R.DANGEROUS_DYNAMIC_MODULES:
                    errors.append(f'{rel}:{lineno}: dynamic `getattr()` on restricted module `{t_mod}` is disallowed')
            resolved = symbol_aliases.get(func.id)
            if resolved:
                mod_name, attr_name = resolved
                if (mod_name, attr_name) in R.DANGEROUS_MODULE_ATTRS:
                    errors.append(f'{rel}:{lineno}: disallowed call `{mod_name}.{attr_name}()`')
                if mod_name == 'subprocess' and attr_name in {'getoutput', 'getstatusoutput'}:
                    errors.append(f'{rel}:{lineno}: disallowed shell call `subprocess.{attr_name}()`')
                if mod_name == 'subprocess' and attr_name in R.SUBPROCESS_FUNCS:
                    _check_subprocess_call(rel, lineno, node, errors)

        elif isinstance(func, ast.Attribute):
            parts = _resolve_dotted(func)
            if parts and len(parts) >= 2:
                attr = parts[-1]
                mapped_prefix = _resolve_module_prefix(parts, mod_aliases)
                if (mapped_prefix, attr) in R.DANGEROUS_MODULE_ATTRS:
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
                if mapped_prefix == 'subprocess' and attr in R.SUBPROCESS_FUNCS:
                    _check_subprocess_call(rel, lineno, node, errors)

        for kw in node.keywords:
            if kw.arg == 'verify' and isinstance(kw.value, ast.Constant) and kw.value.value is False:
                errors.append(f'{rel}:{lineno}: TLS verification disabled (`verify=False`)')

    if not is_test and rel not in {'scripts/security-and-quality-audit.py', 'scripts/_audit_rules.py'}:
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in R.UNSAFE_CURL_FLAGS:
                errors.append(f'{rel}:{getattr(node, "lineno", 1)}: disallowed curl flag literal `{node.value}`')


def _extract_workflow_events(lines: list) -> set:
    """Extract normalized GitHub Actions `on` trigger event names (scalar, flow list, block list, or map)."""
    events = set()
    in_on = False
    on_child_indent = None

    def _clean_ev(tok: str) -> str:
        return tok.strip().strip('"\'').strip().lower()

    for line in lines:
        no_comment = line.split('#', 1)[0]
        stripped = no_comment.strip()
        if not stripped:
            continue
        indent = len(line) - len(line.lstrip(' \t'))
        if indent == 0:
            in_on = False
            on_child_indent = None
            m_on = re.match(r'^(?:["\']?on["\']?)\s*:\s*(.*)$', stripped)
            if not m_on:
                continue
            rest = m_on.group(1).strip()
            if not rest:
                in_on = True
            elif rest.startswith('[') and rest.endswith(']'):
                for item in rest[1:-1].split(','):
                    ev = _clean_ev(item)
                    if ev:
                        events.add(ev)
            elif rest.startswith('{') and rest.endswith('}'):
                for item in rest[1:-1].split(','):
                    ev = _clean_ev(item.split(':', 1)[0])
                    if ev:
                        events.add(ev)
            else:
                ev = _clean_ev(rest)
                if ev:
                    events.add(ev)
            continue

        if not in_on:
            continue
        if on_child_indent is None or indent < on_child_indent:
            on_child_indent = indent
        if indent != on_child_indent:
            continue
        if stripped.startswith('-'):
            ev = _clean_ev(stripped[1:])
            if ev:
                events.add(ev)
        elif ':' in stripped:
            ev = _clean_ev(stripped.split(':', 1)[0])
            if ev:
                events.add(ev)
    return events


def _check_workflow_yaml(rel: str, text: str, errors: list):
    lines = text.splitlines()
    if 'pull_request_target' in _extract_workflow_events(lines):
        errors.append(f'{rel}: `pull_request_target` trigger is disallowed (privilege escalation risk)')
    if re.search(r'^\s*permissions\s*:\s*["\']?write-all["\']?\b', text, re.M):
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
                if R.UNTRUSTED_GHA_EXPR_RE.search(line):
                    errors.append(f'{rel}:{idx}: untrusted GitHub event expression interpolated directly inside `run:` (pass via `env:`)')
                continue
        m_run = re.match(r'^(\s*(?:-\s+)?)run\s*:\s*(.*)$', line)
        if m_run:
            rest = m_run.group(2).strip()
            if rest.startswith(('|', '>')):
                in_run_block = True
                run_indent = len(m_run.group(1))
            elif R.UNTRUSTED_GHA_EXPR_RE.search(rest):
                errors.append(f'{rel}:{idx}: untrusted GitHub event expression interpolated directly inside `run:` (pass via `env:`)')


def _iter_html_comments_linear(text: str):
    """Strict O(N) HTML/Thymeleaf comment scanner using integer offsets (no tail copies)."""
    pos = 0
    n = len(text)
    while pos < n:
        start = text.find('<!--', pos)
        if start == -1:
            break
        k = start + 4
        while k < n and text[k] in (' ', '\t'):
            k += 1
        if text.startswith('/*', k):
            end_th = text.find('*/-->', k + 2)
            if end_th != -1:
                comment = text[start:end_th + 5]
                yield start, comment, False, True
                pos = end_th + 5
                continue
        end = text.find('-->', start + 4)
        if end == -1:
            yield start, text[start:], True, False
            break
        yield start, text[start:end + 3], False, False
        pos = end + 3


def _check_markdown_and_yaml(rel: str, text: str, errors: list):
    for label, pat in R.PROMPT_INJECTION_PATTERNS:
        m = pat.search(text)
        if m:
            line_no = text.count('\n', 0, m.start()) + 1
            errors.append(f'{rel}:{line_no}: suspicious prompt-injection / sensitive-path pattern ({label})')
    for label, pat in R.DANGEROUS_SHELL_PATTERNS:
        m = pat.search(text)
        if m:
            line_no = text.count('\n', 0, m.start()) + 1
            errors.append(f'{rel}:{line_no}: dangerous shell execution pattern ({label})')

    if rel.startswith('skills/') and rel.endswith('.md'):
        for start, comment, unclosed, is_thymeleaf in _iter_html_comments_linear(text):
            stripped = comment.strip()
            if not unclosed:
                if stripped in R.SAFE_HTML_COMMENTS:
                    continue
                if is_thymeleaf and R.SAFE_THYMELEAF_STAMP_RE.fullmatch(stripped):
                    continue
            if unclosed or len(stripped) > 200 or R.COMMENT_SUSPICIOUS_RE.search(stripped):
                line_no = text.count('\n', 0, start) + 1
                kind = 'unclosed HTML comment' if unclosed else 'suspicious hidden HTML comment'
                errors.append(f'{rel}:{line_no}: {kind} in skill document')


def _has_policy_allow_implicit_false(yaml_text: str) -> bool:
    """Verify `allow_implicit_invocation: false` is set directly under top-level `policy:`."""
    in_policy = False
    child_indent = None
    found_false = False
    for line in yaml_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            continue
        indent = len(line) - len(line.lstrip(' \t'))
        if indent == 0:
            child_indent = None
            key, sep, rest = stripped.partition(':')
            rest_clean = rest.split('#', 1)[0].strip() if sep else ''
            in_policy = bool(sep and key.strip() == 'policy' and rest_clean == '')
            continue
        if not in_policy:
            continue
        if child_indent is None or indent < child_indent:
            child_indent = indent
        if indent != child_indent:
            continue
        key, sep, rest = stripped.partition(':')
        if sep and key.strip() == 'allow_implicit_invocation':
            val = rest.split('#', 1)[0].strip().strip('"\'').lower()
            if val == 'false':
                if found_false:
                    return False
                found_false = True
            else:
                return False
    return found_false


def _check_child_skill_quality(child_skills: set, all_rel_paths: set, validated_texts: dict, rejected_paths: set, errors: list):
    """Validate child plugin skills strictly from first-pass validated contents (no second reads)."""
    for sname in sorted(child_skills):
        prefix = f'skills/{sname}/'
        for rel in sorted(p for p in all_rel_paths if p.startswith(prefix)):
            rel_in_skill = rel[len(prefix):]
            if rel_in_skill not in R.ALLOWED_CHILD_TOP_FILES and not R.HISTORY_FILE_RE.fullmatch(rel_in_skill):
                errors.append(
                    f'{rel}: unauthorized file in child plugin skill '
                    '(only SKILL.md, SOURCE.md, agents/openai.yaml, references/contract.md, and history/*.md are allowed)'
                )

        oy_rel = f'{prefix}agents/openai.yaml'
        if oy_rel not in validated_texts:
            if oy_rel not in rejected_paths:
                errors.append(f'skills/{sname}: missing required agents/openai.yaml')
        elif not _has_policy_allow_implicit_false(validated_texts[oy_rel]):
            errors.append(f'{oy_rel}: child skill must set `policy.allow_implicit_invocation: false`')

        sm_rel = f'{prefix}SKILL.md'
        if sm_rel in validated_texts:
            sm = validated_texts[sm_rel]
            fm_m = re.match(r'^---\r?\n([\s\S]{1,2000}?)\r?\n---', sm)
            if not fm_m:
                errors.append(f'{sm_rel}: missing YAML frontmatter')
            else:
                fm = fm_m.group(1)
                nm = re.search(r'^name:\s*["\']?([A-Za-z0-9_-]+)["\']?\s*$', fm, re.M)
                dm = re.search(r'^description:\s*["\']?(.+?)["\']?\s*$', fm, re.M)
                if not nm or nm.group(1) != sname:
                    errors.append(f'{sm_rel}: frontmatter `name` must equal `{sname}`')
                if not dm or len(dm.group(1).strip()) < 10:
                    errors.append(f'{sm_rel}: frontmatter `description` is missing or too short')

        cm_rel = f'{prefix}references/contract.md'
        if cm_rel in validated_texts:
            cm = validated_texts[cm_rel]
            for label, pat in R.CONTRACT_PLACEHOLDER_PATTERNS:
                m = pat.search(cm)
                if m:
                    line_no = cm.count('\n', 0, m.start()) + 1
                    errors.append(f'{cm_rel}:{line_no}: unfinished placeholder ({label})')
            nonempty = [re.sub(r'\s+', ' ', l).strip() for l in cm.splitlines() if l.strip()]
            if len(nonempty) < R.MIN_CONTRACT_NONEMPTY_LINES:
                errors.append(f'{cm_rel}: only {len(nonempty)} non-empty lines (minimum {R.MIN_CONTRACT_NONEMPTY_LINES})')
            elif len(set(nonempty)) < R.MIN_CONTRACT_UNIQUE_LINES:
                errors.append(f'{cm_rel}: only {len(set(nonempty))} unique non-empty lines (minimum {R.MIN_CONTRACT_UNIQUE_LINES})')
            if '## Baseline' not in cm:
                errors.append(f'{cm_rel}: missing `## Baseline` section')
            if not re.search(r'^##\s+(?:验证边界|Validation|校验边界)', cm, re.M):
                errors.append(f'{cm_rel}: missing `## 验证边界` section')
            if 'https://' not in cm:
                errors.append(f'{cm_rel}: missing HTTPS source citation')

        src_rel = f'{prefix}SOURCE.md'
        if src_rel in validated_texts:
            fields = dict(R.FIELD_RE.findall(validated_texts[src_rel]))
            for key in ('upstream', 'documentation', 'requirementsEvidence', 'pluginIdEvidence', 'releaseNotes', 'releaseHistory'):
                val = fields.get(key, '')
                if val and R.PLACEHOLDER_URL_RE.search(val):
                    errors.append(f'{src_rel}: placeholder domain in `{key}`: {val}')
            if fields.get('sourceKind') == 'github':
                for key in ('requirementsEvidence', 'pluginIdEvidence'):
                    val = fields.get(key, '')
                    if val and R.MUTABLE_GH_REF_RE.match(val):
                        errors.append(f'{src_rel}: `{key}` points to mutable main/master branch instead of pinned commit: {val}')


def _is_allowed_python_path(rel: str) -> bool:
    parts = rel.split('/')
    if len(parts) == 2 and parts[0] == 'scripts':
        return True
    if len(parts) == 4 and parts[0] == 'skills' and parts[1] in TOOL_SKILLS and parts[2] == 'scripts':
        return True
    return False


def _inspect_git_tracked(root: Path, errors: list) -> set:
    """Audit all Git-tracked paths and modes so committed cache dirs or symlinks cannot hide."""
    if not (root / '.git').exists():
        return set()
    try:
        raw = subprocess.check_output(['git', 'ls-files', '-z', '--stage'], cwd=root, timeout=15)
    except Exception as exc:
        errors.append(f'git ls-files failed: {exc}')
        return set()
    tracked = set()
    for entry in raw.split(b'\x00'):
        if not entry:
            continue
        meta, sep, path_b = entry.partition(b'\t')
        if not sep:
            continue
        mode = meta.split(b' ', 1)[0].decode('ascii', errors='replace')
        rel = path_b.decode('utf-8', errors='replace')
        tracked.add(rel)
        if mode == '120000':
            errors.append(f'{rel}: tracked Git symlink (mode 120000) is disallowed')
        parts = rel.split('/')
        if any(part in SKIP_DIRS for part in parts[:-1]):
            errors.append(f'{rel}: tracked file inside skipped cache directory is disallowed')
    return tracked


def _collect_sensitive_diff(repo_root: Path, diff_base: str):
    if not diff_base:
        return []
    if diff_base.startswith('-') or not R.SAFE_GIT_REF_RE.fullmatch(diff_base):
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
        if rel and (rel.startswith(('.github/', 'scripts/')) or (rel.startswith('skills/') and '/scripts/' in rel)):
            sensitive.append(rel)
    return sorted(set(sensitive))


def audit_repo(repo_root: Path, diff_base: str = '') -> dict:
    root = repo_root.resolve()
    errors = []
    warnings = []
    validated_texts = {}
    rejected_paths = set()
    all_rel_paths = set()
    child_skills = set()
    checked_files = 0
    checked_python = 0

    tracked_paths = _inspect_git_tracked(root, errors)

    def _audit_single_file(fpath: Path, rel: str):
        nonlocal checked_files, checked_python
        if rel in all_rel_paths:
            return
        all_rel_paths.add(rel)
        parts = rel.split('/')
        if len(parts) >= 3 and parts[0] == 'skills' and parts[1].startswith('halo-plugin-') and parts[1] not in TOOL_SKILLS:
            child_skills.add(parts[1])

        if fpath.is_symlink():
            rejected_paths.add(rel)
            errors.append(f'{rel}: symlink file is disallowed')
            return
        checked_files += 1
        ext = fpath.suffix.lower()
        if ext in R.FORBIDDEN_EXTENSIONS:
            rejected_paths.add(rel)
            errors.append(f'{rel}: disallowed file extension `{ext}`')
            return
        try:
            size = fpath.stat().st_size
        except OSError as exc:
            rejected_paths.add(rel)
            errors.append(f'{rel}: stat failed: {exc}')
            return
        if size > R.MAX_FILE_BYTES:
            rejected_paths.add(rel)
            errors.append(f'{rel}: file size {size} exceeds {R.MAX_FILE_BYTES} bytes')
            return
        try:
            text = fpath.read_text(encoding='utf-8')
        except (OSError, UnicodeError) as exc:
            rejected_paths.add(rel)
            errors.append(f'{rel}: unreadable or non-UTF-8 file: {exc}')
            return

        validated_texts[rel] = text
        _scan_unicode(rel, text, errors)
        for label, pat in R.SECRET_AND_PATH_PATTERNS:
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
            if cur_path == root / 'skills' and d.startswith('halo-plugin-') and d not in TOOL_SKILLS:
                child_skills.add(d)
            kept_dirs.append(d)
        dirnames[:] = kept_dirs
        for fname in sorted(filenames):
            fpath = cur_path / fname
            _audit_single_file(fpath, fpath.relative_to(root).as_posix())

    # Audit any Git-tracked files that were skipped during os.walk (e.g. inside __pycache__)
    for rel in sorted(tracked_paths - all_rel_paths):
        fpath = root / rel
        if fpath.exists() or fpath.is_symlink():
            _audit_single_file(fpath, rel)

    _check_child_skill_quality(child_skills, all_rel_paths, validated_texts, rejected_paths, errors)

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
