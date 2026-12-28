"""Shared hardened HTTPS transport built on `curl -q -K -` (stdlib only).

Security properties:
- `-q` is always passed first so personal `.curlrc` files cannot modify TLS, tracing, or redirects.
- Enforces HTTPS on default port 443 at every hop; rejects embedded credentials and non-global IPs.
- Never uses `-L` or `--location-trusted`; redirects are verified hop-by-hop against `allowed_hosts`.
- Credentials and webhook URLs are passed via stdin (`-K -`), never on the process command line.
- `Authorization` headers are attached strictly on hops targeting `api.github.com`.
- stderr is drained concurrently in a bounded rolling tail buffer to prevent pipe deadlocks.
- Response body sizes are capped via both `--max-filesize` and streaming stdout reads.
"""
import ipaddress
import json
import os
import socket
import subprocess
import threading
import urllib.parse

DEFAULT_MAX_BYTES = 5 * 1024 * 1024  # 5 MiB
WEBHOOK_RESP_MAX_BYTES = 16 * 1024
STDERR_TAIL_LIMIT = 16 * 1024
CURL_META_PREFIX = '__CURL_META__\t'
REDIRECT_CODES = frozenset({301, 302, 303, 307, 308})


def get_github_token():
    """Return GITHUB_TOKEN / GH_TOKEN from environment, or fall back to local `gh auth token`."""
    for key in ('GITHUB_TOKEN', 'GH_TOKEN'):
        val = os.environ.get(key, '').strip()
        if val:
            return val
    try:
        out = subprocess.check_output(['gh', 'auth', 'token'], text=True, stderr=subprocess.DEVNULL, timeout=2.5)
        return out.strip() or None
    except Exception:
        return None


def _safe_url_label(url) -> str:
    """Return scheme://host without credentials, path, query, or fragment for safe error logs."""
    try:
        parsed = urllib.parse.urlparse(str(url or '').strip())
        if parsed.scheme and parsed.hostname:
            return f'{parsed.scheme}://{parsed.hostname.lower()}'
        if parsed.scheme:
            return f'{parsed.scheme}://<missing-host>'
    except Exception:
        pass
    return '<invalid-url>'


def is_disallowed_ip_literal(hostname: str) -> bool:
    try:
        addr = ipaddress.ip_address(hostname.strip('[]'))
    except ValueError:
        return hostname.lower() in {'localhost', 'localhost.localdomain'}
    return not addr.is_global


def resolve_and_pin_host(hostname: str, port: int = 443) -> str:
    """Resolve `hostname` and ensure EVERY returned IP is global; return first IP for curl `--resolve`."""
    host = hostname.strip('[]').lower()
    if is_disallowed_ip_literal(host):
        raise ValueError(f'Non-global host is not allowed: {host}')
    try:
        literal = ipaddress.ip_address(host)
        return str(literal)
    except ValueError:
        pass

    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError as exc:
        raise RuntimeError(f'DNS resolution failed for {host}: {exc}') from exc

    ips = []
    for info in infos:
        sockaddr = info[4]
        if not sockaddr:
            continue
        raw_ip = str(sockaddr[0]).split('%', 1)[0]
        try:
            addr = ipaddress.ip_address(raw_ip)
        except ValueError:
            continue
        if not addr.is_global:
            raise ValueError(f'Host {host!r} resolved to non-global IP address')
        ips.append(str(addr))
    if not ips:
        raise RuntimeError(f'DNS resolution returned no usable addresses for {host}')
    return ips[0]


def _format_resolve_entry(host: str, port: int, ip_str: str) -> str:
    formatted_ip = f'[{ip_str}]' if ':' in ip_str else ip_str
    return f'{host}:{port}:{formatted_ip}'


def validate_https_url(url, allowed_hosts=None):
    url_str = str(url or '').strip()
    label = _safe_url_label(url_str)
    if not url_str or any(ch.isspace() or ord(ch) < 32 for ch in url_str):
        raise ValueError(f'Invalid URL format ({label})')
    parsed = urllib.parse.urlparse(url_str)
    if parsed.scheme != 'https' or not parsed.hostname:
        raise ValueError(f'Only https:// URLs with a valid host are allowed ({label})')
    if parsed.username is not None or parsed.password is not None:
        raise ValueError(f'Embedded URL credentials are not allowed ({label})')
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError(f'Invalid port in URL ({label})') from exc
    if port not in (None, 443):
        raise ValueError(f'Non-standard HTTPS port is not allowed ({label})')

    host = parsed.hostname.lower()
    if allowed_hosts is not None:
        normalized = {h.lower() for h in allowed_hosts}
        if host not in normalized:
            raise ValueError(f'Host {host!r} is not in allowed hosts {sorted(normalized)}')
    elif is_disallowed_ip_literal(host):
        raise ValueError(f'Non-global host is not allowed: {host}')
    return url_str, host, port


def sanitize_curl_value(value, label='value') -> str:
    text = str(value)
    if any(ch in text for ch in ('\r', '\n', '\x00')):
        raise ValueError(f'Invalid control character in curl {label}')
    return text.replace('\\', '\\\\').replace('"', '\\"')


def build_curl_config(
    url,
    gh_token=None,
    accept='text/html,application/json;q=0.9,*/*;q=0.8',
    user_agent='halo-plugin-skill-creator/1.0',
    allowed_hosts=None,
    pinned_ip=None,
) -> str:
    url_str, host, port = validate_https_url(url, allowed_hosts=allowed_hosts)
    lines = [
        f'url = "{sanitize_curl_value(url_str, "url")}"',
        f'header = "User-Agent: {sanitize_curl_value(user_agent, "user-agent")}"',
        f'header = "Accept: {sanitize_curl_value(accept, "accept")}"',
    ]
    if pinned_ip:
        lines.append('noproxy = "*"')
        lines.append(f'resolve = "{sanitize_curl_value(_format_resolve_entry(host, port or 443, pinned_ip), "resolve")}"')
    is_gh_api = host == 'api.github.com' and port in (None, 443)
    if gh_token and is_gh_api:
        clean_tok = str(gh_token).strip()
        if clean_tok:
            lines.append(f'header = "Authorization: Bearer {sanitize_curl_value(clean_tok, "token")}"')
    return '\n'.join(lines) + '\n'


def parse_curl_stderr(stderr_text: str):
    """Extract the trailing `__CURL_META__` line while returning remaining diagnostics."""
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


def _drain_stream_tail(stream, tail: bytearray, limit: int = STDERR_TAIL_LIMIT):
    try:
        while True:
            chunk = stream.read(4096)
            if not chunk:
                break
            if len(chunk) >= limit:
                tail[:] = chunk[-limit:]
            else:
                tail.extend(chunk)
                overflow = len(tail) - limit
                if overflow > 0:
                    del tail[:overflow]
    except OSError:
        pass


def _redact_text(text: str, replacements) -> str:
    out = text
    for needle, token in replacements:
        if needle:
            out = out.replace(needle, token)
    return out


def run_curl_request(
    config_text: str,
    *,
    timeout: int = 15,
    max_bytes: int = DEFAULT_MAX_BYTES,
    capture_stdout: bool = True,
    redact_pairs=(),
    label: str = 'request',
):
    cmd = [
        'curl',
        '-q',
        '-sS',
        '--proto', '=https',
        '--max-time', str(int(timeout)),
    ]
    if capture_stdout:
        cmd += ['--max-filesize', str(int(max_bytes))]
    else:
        cmd += ['--output', os.devnull]
    cmd += [
        '-w', f'%{{stderr}}\n{CURL_META_PREFIX}%{{http_code}}\t%{{redirect_url}}\n',
        '-K', '-',
    ]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE if capture_stdout else subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    timed_out = threading.Event()
    stderr_tail = bytearray()

    def _kill():
        timed_out.set()
        try:
            proc.kill()
        except OSError:
            pass

    timer = threading.Timer(timeout + 3, _kill)
    stderr_thread = threading.Thread(
        target=_drain_stream_tail,
        args=(proc.stderr, stderr_tail, STDERR_TAIL_LIMIT),
        daemon=True,
    )
    timer.start()
    stderr_thread.start()
    try:
        assert proc.stdin is not None and proc.stderr is not None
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
        exceeded = False
        if capture_stdout:
            assert proc.stdout is not None
            total = 0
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
        http_code, redirect_url, diag = parse_curl_stderr(raw_stderr)
        if diag and redact_pairs:
            diag = _redact_text(diag, redact_pairs)

        if timed_out.is_set():
            raise RuntimeError(f'Timed out during {label}')
        if exceeded:
            raise RuntimeError(f'Response exceeds {max_bytes} bytes for {label}')
        if returncode != 0:
            detail = f': {diag}' if diag else ''
            raise RuntimeError(f'curl exited {returncode} during {label}{detail}')
        if http_code is None:
            raise RuntimeError(f'Missing HTTP status metadata for {label}')
        body = b''.join(chunks).decode('utf-8', errors='replace') if capture_stdout else ''
        return http_code, redirect_url, body
    finally:
        timer.cancel()
        for stream in (proc.stdout if capture_stdout else None, proc.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass


_TRANSIENT_CURL_CODES = frozenset({7, 28, 35, 52, 56})


def _is_transient_curl_error(exc: RuntimeError) -> bool:
    msg = str(exc)
    if msg.startswith('Timed out during '):
        return True
    if msg.startswith('curl exited '):
        parts = msg.split(' ', 3)
        if len(parts) >= 4 and parts[2].isdigit() and parts[3].startswith('during '):
            return int(parts[2]) in _TRANSIENT_CURL_CODES
    return False


def http_get(
    url,
    gh_token=None,
    accept='text/html,application/json;q=0.9,*/*;q=0.8',
    max_bytes=DEFAULT_MAX_BYTES,
    timeout=15,
    max_redirs=4,
    user_agent='halo-plugin-skill-creator/1.0',
    allowed_hosts=None,
    retries=1,
):
    """Fetch an HTTPS resource with per-hop origin validation, bounded size, and transient GET retry."""
    if max_bytes <= 0:
        raise ValueError('max_bytes must be positive')
    if timeout <= 0:
        raise ValueError('timeout must be positive')
    if max_redirs < 0:
        raise ValueError('max_redirs must be non-negative')
    if retries < 0:
        raise ValueError('retries must be non-negative')

    current_url, initial_host, _ = validate_https_url(url, allowed_hosts=allowed_hosts)
    pin_untrusted_dns = allowed_hosts is None
    pinned_hosts = {h.lower() for h in allowed_hosts} if allowed_hosts is not None else {initial_host}
    clean_tok = str(gh_token).strip() if gh_token else ''
    redact = [(clean_tok, '[REDACTED]')] if clean_tok else ()

    for hop in range(int(max_redirs) + 1):
        _, hop_host, hop_port = validate_https_url(current_url, allowed_hosts=pinned_hosts)
        pinned_ip = resolve_and_pin_host(hop_host, hop_port or 443) if pin_untrusted_dns else None
        config_text = build_curl_config(
            current_url,
            gh_token=gh_token,
            accept=accept,
            user_agent=user_agent,
            allowed_hosts=pinned_hosts,
            pinned_ip=pinned_ip,
        )
        attempts = int(retries) + 1
        for attempt in range(attempts):
            try:
                http_code, redirect_url, body = run_curl_request(
                    config_text,
                    timeout=timeout,
                    max_bytes=max_bytes,
                    capture_stdout=True,
                    redact_pairs=redact,
                    label=f'fetching {current_url}',
                )
                break
            except RuntimeError as exc:
                if attempt + 1 >= attempts or not _is_transient_curl_error(exc):
                    raise
                if pin_untrusted_dns:
                    pinned_ip = resolve_and_pin_host(hop_host, hop_port or 443)
                    config_text = build_curl_config(
                        current_url,
                        gh_token=gh_token,
                        accept=accept,
                        user_agent=user_agent,
                        allowed_hosts=pinned_hosts,
                        pinned_ip=pinned_ip,
                    )
        if http_code in REDIRECT_CODES:
            if hop >= int(max_redirs):
                raise RuntimeError(f'Too many redirects (>{max_redirs}) fetching {url}')
            if not redirect_url:
                raise RuntimeError(f'Redirect HTTP {http_code} without Location fetching {current_url}')
            next_url = urllib.parse.urljoin(current_url, redirect_url)
            current_url, _, _ = validate_https_url(next_url, allowed_hosts=pinned_hosts)
            continue
        if 200 <= http_code < 300:
            return http_code, body
        raise RuntimeError(f'HTTP {http_code} fetching {current_url}')

    raise RuntimeError(f'Too many redirects (>{max_redirs}) fetching {url}')


def http_post_json(
    url: str,
    payload: dict,
    *,
    timeout: int = 12,
    max_resp_bytes: int = WEBHOOK_RESP_MAX_BYTES,
    user_agent: str = 'halo-plugin-skills-notifier/1.0',
    allowed_hosts=None,
):
    """POST JSON to an HTTPS endpoint, returning `(http_code, body)` without leaking URL/token."""
    if timeout <= 0:
        raise ValueError('timeout must be positive')
    clean_url, host, port = validate_https_url(url, allowed_hosts=allowed_hosts)
    pinned_ip = resolve_and_pin_host(host, port or 443) if allowed_hosts is None else None
    sanitized_url = sanitize_curl_value(clean_url, 'webhook-url')
    json_body = json.dumps(payload, ensure_ascii=True)
    sanitized_body = sanitize_curl_value(json_body, 'webhook-body')

    lines = [
        f'url = "{sanitized_url}"',
        'request = "POST"',
        f'header = "User-Agent: {sanitize_curl_value(user_agent, "user-agent")}"',
        'header = "Content-Type: application/json; charset=utf-8"',
        f'data-raw = "{sanitized_body}"',
    ]
    if pinned_ip:
        lines.append('noproxy = "*"')
        lines.append(f'resolve = "{sanitize_curl_value(_format_resolve_entry(host, port or 443, pinned_ip), "resolve")}"')
    config_text = '\n'.join(lines) + '\n'

    split_u = urllib.parse.urlsplit(clean_url)
    url_tail = split_u.path + (f'?{split_u.query}' if split_u.query else '')
    redact = [(clean_url, f'https://{host}/[REDACTED]')]
    if url_tail and len(url_tail) > 1:
        redact.append((url_tail, '/[REDACTED]'))
    if split_u.query:
        redact.append((split_u.query, '[REDACTED]'))

    http_code, _, body = run_curl_request(
        config_text,
        timeout=timeout,
        max_bytes=max_resp_bytes,
        capture_stdout=True,
        redact_pairs=redact,
        label=f'sending webhook to https://{host}',
    )
    if not (200 <= http_code < 300):
        raise RuntimeError(f'Webhook returned HTTP {http_code} from https://{host}')
    return http_code, body
