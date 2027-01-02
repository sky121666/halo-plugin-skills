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
SKIP_FILES = R.SKIP_FILES
TOOL_SKILLS = R.TOOL_SKILLS


def _scan_unicode(rel: str, text: str, errors: list):
    m = R.FORBIDDEN_UNICODE_RE.search(text)
    if not m:
        return
    cp = ord(m.group(0))
    line_no = text.count('\n', 0, m.start()) + 1
    if cp < 0x20 or cp == 0x7F:
        errors.append(f'{rel}:{line_no}: forbidden control character U+{cp:04X}')
    else:
        errors.append(f'{rel}:{line_no}: forbidden invisible/BiDi Unicode character U+{cp:04X}')


def _resolve_module_prefix(parts: list, mod_aliases: dict) -> str:
    """Resolve the longest imported module/submodule alias prefix for a dotted call path."""
    for split in range(len(parts) - 1, 0, -1):
        head = '.'.join(parts[:split])
        if head in mod_aliases:
            tail = parts[split:-1]
            return '.'.join([mod_aliases[head], *tail]) if tail else mod_aliases[head]
    return '.'.join(parts[:-1])


def _check_subprocess_call(rel: str, lineno: int, call_node: ast.Call, errors: list):
    cmd_expr = call_node.args[0] if call_node.args else None
    for kw in call_node.keywords:
        if kw.arg == 'shell':
            if not (isinstance(kw.value, ast.Constant) and kw.value.value is False):
                errors.append(f'{rel}:{lineno}: `subprocess` with `shell` enabled is disallowed')
        elif kw.arg == 'args' and cmd_expr is None:
            cmd_expr = kw.value
    if isinstance(cmd_expr, (ast.List, ast.Tuple)):
        elems = [
            e.value for e in cmd_expr.elts
            if isinstance(e, ast.Constant) and isinstance(e.value, str)
        ]
        if elems:
            exe = Path(elems[0]).name.lower()
            rest = elems[1:]
            while exe == 'env' and rest:
                idx = 0
                while idx < len(rest):
                    tok = rest[idx]
                    if tok == '--':
                        idx += 1
                        break
                    if tok in {'-u', '-C', '--unset', '--chdir'} and idx + 1 < len(rest):
                        idx += 2
                        continue
                    if tok.startswith('-') or ('=' in tok and not tok.startswith('/')):
                        idx += 1
                        continue
                    break
                if idx >= len(rest):
                    exe, rest = '', []
                else:
                    exe, rest = Path(rest[idx]).name.lower(), rest[idx + 1:]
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

    line_count = text.count('\n') + (1 if text and not text.endswith('\n') else 0)
    if not is_test and line_count > R.MAX_MODULE_LINES_WARN:
        warnings.append(f'{rel}: {line_count} lines exceeds maintainability target ({R.MAX_MODULE_LINES_WARN}); consider splitting')

    mod_aliases = {}     # alias -> dotted module name
    symbol_aliases = {}  # alias -> (module_name, attr_name)
    calls = []
    check_curl_consts = not is_test and rel not in {'scripts/security-and-quality-audit.py', 'scripts/_audit_rules.py'}
    unsafe_curl = R.UNSAFE_CURL_FLAGS
    ast_type = ast.AST
    list_type = list
    import_t = ast.Import
    import_from_t = ast.ImportFrom
    call_t = ast.Call
    const_t = ast.Constant
    str_t = str

    int_t = int
    # Single iterative stack traversal over node.__dict__ (replaces 3x ast.walk + deque + iter_fields overhead)
    stack = [tree]
    while stack:
        node = stack.pop()
        ntype = type(node)
        if ntype is call_t:
            calls.append(node)
        elif ntype is import_t:
            for alias in node.names:
                if alias.asname:
                    mod_aliases[alias.asname] = alias.name
                else:
                    mod_aliases[alias.name] = alias.name
                    if '.' in alias.name:
                        top = alias.name.split('.', 1)[0]
                        mod_aliases.setdefault(top, top)
        elif ntype is import_from_t and node.module:
            mod = node.module
            for alias in node.names:
                bound = alias.asname or alias.name
                symbol_aliases[bound] = (mod, alias.name)
                mod_aliases[bound] = f'{mod}.{alias.name}'
        elif check_curl_consts and ntype is const_t:
            val = node.value
            if type(val) is str_t and val in unsafe_curl:
                errors.append(f'{rel}:{getattr(node, "lineno", 1)}: disallowed curl flag literal `{val}`')
        for val in node.__dict__.values():
            vt = type(val)
            if vt is int_t or vt is str_t or val is None:
                continue
            if vt is list_type:
                for item in reversed(val):
                    if isinstance(item, ast_type):
                        stack.append(item)
            elif isinstance(val, ast_type):
                stack.append(val)

    def _resolve_dotted(expr):
        parts = []
        while isinstance(expr, ast.Attribute):
            parts.append(expr.attr)
            expr = expr.value
        return [expr.id, *reversed(parts)] if isinstance(expr, ast.Name) else None

    def _check_yaml_load(lineno_val, call_node):
        has_safe_kw = any(
            kw.arg == 'Loader' and isinstance(kw.value, (ast.Name, ast.Attribute))
            and getattr(kw.value, 'id', getattr(kw.value, 'attr', '')) in {'SafeLoader', 'CSafeLoader'}
            for kw in call_node.keywords
        )
        has_safe_pos = (
            len(call_node.args) >= 2
            and isinstance(call_node.args[1], (ast.Name, ast.Attribute))
            and getattr(call_node.args[1], 'id', getattr(call_node.args[1], 'attr', '')) in {'SafeLoader', 'CSafeLoader'}
        )
        if not (has_safe_kw or has_safe_pos):
            errors.append(f'{rel}:{lineno_val}: `yaml.load()` requires SafeLoader')

    for node in calls:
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
                if mod_name == 'yaml' and attr_name == 'load':
                    _check_yaml_load(lineno, node)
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
                    _check_yaml_load(lineno, node)
                if mapped_prefix == 'subprocess' and attr in {'getoutput', 'getstatusoutput'}:
                    errors.append(f'{rel}:{lineno}: disallowed shell call `subprocess.{attr}()`')
                if mapped_prefix == 'subprocess' and attr in R.SUBPROCESS_FUNCS:
                    _check_subprocess_call(rel, lineno, node, errors)

        for kw in node.keywords:
            if kw.arg == 'verify' and isinstance(kw.value, ast.Constant) and kw.value.value is False:
                errors.append(f'{rel}:{lineno}: TLS verification disabled (`verify=False`)')


_extract_workflow_events = R.extract_workflow_events
_has_policy_allow_implicit_false = R.has_policy_allow_implicit_false
_iter_html_comments_linear = R.iter_html_comments_linear


def _check_workflow_yaml(rel: str, text: str, errors: list):
    lines = text.splitlines()
    if 'pull_request_target' in _extract_workflow_events(lines):
        errors.append(f'{rel}: `pull_request_target` trigger is disallowed (privilege escalation risk)')
    if R.PERMISSIONS_WRITE_ALL_RE.search(text):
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
        m_run = R.RUN_KEY_RE.match(line)
        if m_run:
            rest = m_run.group(2).strip()
            if R.UNTRUSTED_GHA_EXPR_RE.search(rest):
                errors.append(f'{rel}:{idx}: untrusted GitHub event expression interpolated directly inside `run:` (pass via `env:`)')
            if not rest or rest.startswith(('|', '>')) or (
                rest[0] in ('"', "'") and (len(rest) == 1 or not rest.endswith(rest[0]))
            ):
                in_run_block = True
                run_indent = len(m_run.group(1))


def _check_markdown_and_yaml(rel: str, text: str, errors: list):
    low = text.lower()
    for (label, pat), needles in R.PROMPT_INJECTION_CHECKS:
        if any(n in low for n in needles):
            m = pat.search(text)
            if m:
                line_no = text.count('\n', 0, m.start()) + 1
                errors.append(f'{rel}:{line_no}: suspicious prompt-injection / sensitive-path pattern ({label})')
    for (label, pat), needles in R.DANGEROUS_SHELL_CHECKS:
        if any(n in low for n in needles):
            m = pat.search(text)
            if m:
                line_no = text.count('\n', 0, m.start()) + 1
                errors.append(f'{rel}:{line_no}: dangerous shell execution pattern ({label})')

    if rel.startswith('skills/') and rel.endswith('.md') and '<!--' in text:
        for line_no, comment, unclosed, is_thymeleaf in _iter_html_comments_linear(text):
            stripped = comment.strip()
            if not unclosed:
                if stripped in R.SAFE_HTML_COMMENTS:
                    continue
                if is_thymeleaf and R.SAFE_THYMELEAF_STAMP_RE.fullmatch(stripped):
                    continue
            if unclosed or len(stripped) > 200 or R.COMMENT_SUSPICIOUS_RE.search(stripped):
                kind = 'unclosed HTML comment' if unclosed else 'suspicious hidden HTML comment'
                errors.append(f'{rel}:{line_no}: {kind} in skill document')


def _check_child_skill_quality(child_skills: set, child_skill_files: dict, validated_texts: dict, rejected_paths: set, errors: list):
    """Validate child plugin skills strictly from first-pass validated contents (no second reads)."""
    for sname in sorted(child_skills):
        prefix = f'skills/{sname}/'
        for rel in sorted(child_skill_files.get(sname, ())):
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
            fm_m = R.FRONTMATTER_RE.match(sm)
            if not fm_m:
                errors.append(f'{sm_rel}: missing YAML frontmatter')
            else:
                fm = fm_m.group(1)
                nm = R.FM_NAME_RE.search(fm)
                dm = R.FM_DESC_RE.search(fm)
                if not nm or nm.group(1) != sname:
                    errors.append(f'{sm_rel}: frontmatter `name` must equal `{sname}`')
                if not dm or len(dm.group(1).strip()) < 10:
                    errors.append(f'{sm_rel}: frontmatter `description` is missing or too short')

        cm_rel = f'{prefix}references/contract.md'
        if cm_rel in validated_texts:
            cm = validated_texts[cm_rel]
            cm_low = cm.lower()
            for (label, pat), needles in R.CONTRACT_PLACEHOLDER_CHECKS:
                if any(n in cm_low for n in needles):
                    m = pat.search(cm)
                    if m:
                        line_no = cm.count('\n', 0, m.start()) + 1
                        errors.append(f'{cm_rel}:{line_no}: unfinished placeholder ({label})')
            nonempty = [' '.join(w) for l in cm.splitlines() if (w := l.split())]
            if len(nonempty) < R.MIN_CONTRACT_NONEMPTY_LINES:
                errors.append(f'{cm_rel}: only {len(nonempty)} non-empty lines (minimum {R.MIN_CONTRACT_NONEMPTY_LINES})')
            elif len(set(nonempty)) < R.MIN_CONTRACT_UNIQUE_LINES:
                errors.append(f'{cm_rel}: only {len(set(nonempty))} unique non-empty lines (minimum {R.MIN_CONTRACT_UNIQUE_LINES})')
            if '## Baseline' not in cm:
                errors.append(f'{cm_rel}: missing `## Baseline` section')
            if not R.VALIDATION_HEADING_RE.search(cm):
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
                upstream = fields.get('upstream', '').strip().rstrip('/')
                commit = fields.get('sourceCommit', '').strip()
                valid_gh_upstream = bool(R.GITHUB_UPSTREAM_REPO_RE.fullmatch(upstream))
                if not valid_gh_upstream:
                    errors.append(f'{src_rel}: `upstream` must be a `https://github.com/<owner>/<repo>` URL for sourceKind `github` (got `{upstream}`)')
                expected_prefix = (
                    f'{upstream}/blob/{commit}/'
                    if valid_gh_upstream and R.HEX_SHA40_RE.fullmatch(commit)
                    else ''
                )
                for key in ('requirementsEvidence', 'pluginIdEvidence'):
                    val = fields.get(key, '')
                    if not val:
                        continue
                    if R.MUTABLE_GH_REF_RE.match(val):
                        errors.append(f'{src_rel}: `{key}` points to mutable main/master branch instead of pinned commit: {val}')
                    elif expected_prefix:
                        rel_target = val[len(expected_prefix):] if val.startswith(expected_prefix) else ''
                        clean_path = rel_target.split('#', 1)[0].split('?', 1)[0].strip('/')
                        if not val.startswith(expected_prefix) or not clean_path:
                            errors.append(
                                f'{src_rel}: `{key}` must pin a file under `{expected_prefix}` (got `{val}`)'
                            )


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
        if rel and (
            rel.startswith(('.github/', '.claude-plugin/', '.codex-plugin/', '.antigravity-plugin/', 'scripts/'))
            or rel in {'.mcp.json', '.app.json', 'hooks/hooks.json'}
            or (rel.startswith('skills/') and '/scripts/' in rel)
        ):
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
    child_skill_files = {}
    checked_files = 0
    checked_python = 0

    tracked_paths = _inspect_git_tracked(root, errors)

    def _audit_single_file(fpath_str: str, rel: str, *, is_link: bool, stat_fn):
        nonlocal checked_files, checked_python
        if rel in all_rel_paths:
            return
        all_rel_paths.add(rel)
        if rel.startswith('skills/'):
            parts = rel.split('/', 2)
            if len(parts) == 3 and parts[1].startswith('halo-plugin-') and parts[1] not in TOOL_SKILLS:
                child_skills.add(parts[1])
                child_skill_files.setdefault(parts[1], []).append(rel)

        if is_link:
            rejected_paths.add(rel)
            errors.append(f'{rel}: symlink file is disallowed')
            return
        checked_files += 1
        dot = rel.rfind('.')
        slash = rel.rfind('/')
        ext = rel[dot:].lower() if dot > slash + 1 else ''
        if ext in R.FORBIDDEN_EXTENSIONS:
            rejected_paths.add(rel)
            errors.append(f'{rel}: disallowed file extension `{ext}`')
            return
        try:
            size = stat_fn().st_size
        except OSError as exc:
            rejected_paths.add(rel)
            errors.append(f'{rel}: stat failed: {exc}')
            return
        if size > R.MAX_FILE_BYTES:
            rejected_paths.add(rel)
            errors.append(f'{rel}: file size {size} exceeds {R.MAX_FILE_BYTES} bytes')
            return
        try:
            with open(fpath_str, 'rb') as fh:
                text = fh.read().decode('utf-8')
        except (OSError, UnicodeError) as exc:
            rejected_paths.add(rel)
            errors.append(f'{rel}: unreadable or non-UTF-8 file: {exc}')
            return

        validated_texts[rel] = text
        _scan_unicode(rel, text, errors)
        for label, pat, needles in R.SECRET_AND_PATH_CHECKS:
            if any(n in text for n in needles):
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

    def _walk_dir(dir_str: str, rel_prefix: str):
        try:
            with os.scandir(dir_str) as it:
                entries = sorted(it, key=lambda e: e.name)
        except OSError as exc:
            errors.append(f'directory walk failed: {exc}')
            return
        subdirs = []
        for entry in entries:
            name = entry.name
            is_link = entry.is_symlink()
            rel = f'{rel_prefix}/{name}' if rel_prefix else name
            if not is_link and entry.is_dir(follow_symlinks=False):
                if name in SKIP_DIRS:
                    continue
                if rel_prefix == 'skills' and name.startswith('halo-plugin-') and name not in TOOL_SKILLS:
                    child_skills.add(name)
                subdirs.append((entry.path, rel))
            elif is_link and os.path.isdir(entry.path):
                if name in SKIP_DIRS:
                    continue
                errors.append(f'{rel}: symlink directory is disallowed')
            else:
                if not is_link and ((not rel_prefix and name == '.git') or name in SKIP_FILES):
                    continue  # Linked worktree control file or local installer metadata, never repository content.
                _audit_single_file(entry.path, rel, is_link=is_link, stat_fn=lambda e=entry: e.stat(follow_symlinks=False))
        for sub_path, sub_rel in subdirs:
            _walk_dir(sub_path, sub_rel)

    _walk_dir(str(root), '')

    # Audit any Git-tracked files that were skipped during walk (e.g. inside __pycache__)
    for rel in sorted(tracked_paths - all_rel_paths):
        fpath = root / rel
        if fpath.exists() or fpath.is_symlink():
            _audit_single_file(str(fpath), rel, is_link=fpath.is_symlink(), stat_fn=fpath.stat)

    _check_child_skill_quality(child_skills, child_skill_files, validated_texts, rejected_paths, errors)
    R.check_plugin_manifests_and_skill_spec(all_rel_paths, validated_texts, errors)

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
