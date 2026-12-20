"""Summary formatting for the combined Halo core/plugin notifier."""
import re

STORE_PARSE_HINTS = (
    'halo store',
    'incomplete halo store',
    'unverified halo store',
    'could not parse stable release',
    'only pre-release versions found',
    'pagination exceeds',
)

def _clean_text(value, max_len: int) -> str:
    text = str(value or '').replace('\x00', '').replace('\r', ' ').replace('\n', ' ')
    collapsed = ' '.join(text.split())
    if len(collapsed) <= max_len:
        return collapsed
    return collapsed[: max(0, max_len - 1)].rstrip() + '…'

def _is_store_layout_error(err: dict) -> bool:
    msg = str(err.get('message') or '').lower()
    upstream = str(err.get('upstream') or '').lower()
    return any(hint in msg for hint in STORE_PARSE_HINTS) or (
        'www.halo.run/store/apps/' in upstream and ('parse' in msg or 'http ' in msg or 'timeout' in msg)
    )

def _validate_report_lists(report: dict, label: str):
    if not isinstance(report, dict):
        raise ValueError(f'{label} report must be a JSON object')
    updates = report.get('updates')
    errors = report.get('errors')
    if not isinstance(updates, list) or not isinstance(errors, list):
        raise ValueError(f'{label} report must contain list fields `updates` and `errors`')
    declared_updates = report.get('updatesCount') if label == 'plugin' else report.get('coreUpdatesCount')
    declared_errors = (report.get('pluginErrorCount', report.get('errorCount')) if label == 'plugin' else report.get('coreErrorCount'))
    if declared_updates is not None and (
        not isinstance(declared_updates, int) or isinstance(declared_updates, bool) or declared_updates != len(updates)
    ):
        field = 'updatesCount' if label == 'plugin' else 'coreUpdatesCount'
        raise ValueError(f'{label} report mismatch: {field}={declared_updates!r} != len(updates)={len(updates)}')
    if declared_errors is not None and (
        not isinstance(declared_errors, int) or isinstance(declared_errors, bool) or declared_errors != len(errors)
    ):
        field = 'errorCount' if label == 'plugin' else 'coreErrorCount'
        raise ValueError(f'{label} report mismatch: {field}={declared_errors!r} != len(errors)={len(errors)}')
    return updates, errors


def classify_report(report: dict) -> dict:
    """Validate and summarize plugin and optional Halo core JSON reports."""
    updates, errors = _validate_report_lists(report, 'plugin')
    if 'coreChecked' in report:
        if not isinstance(report['coreChecked'], bool):
            raise ValueError('Combined report field `coreChecked` must be a boolean')
        core_checked = report['coreChecked']
    else:
        core_checked = any(
            field in report
            for field in ('coreUpdates', 'coreErrors', 'coreUpdatesCount', 'coreErrorCount')
        )
    core_updates = report.get('coreUpdates', [])
    core_errors = report.get('coreErrors', [])
    if not isinstance(core_updates, list) or not isinstance(core_errors, list):
        raise ValueError('Combined report fields `coreUpdates` and `coreErrors` must be lists')
    if report.get('coreUpdatesCount') is not None and report['coreUpdatesCount'] != len(core_updates):
        raise ValueError('Combined report mismatch: coreUpdatesCount does not match coreUpdates')
    if report.get('coreErrorCount') is not None and report['coreErrorCount'] != len(core_errors):
        raise ValueError('Combined report mismatch: coreErrorCount does not match coreErrors')

    total_errors = errors + core_errors
    store_errors = [e for e in errors if isinstance(e, dict) and _is_store_layout_error(e)]
    other_errors = [e for e in total_errors if not (isinstance(e, dict) and _is_store_layout_error(e))]
    has_updates = bool(updates or core_updates)
    has_errors = bool(total_errors)
    if has_updates and has_errors:
        status = 'updates_and_errors'
    elif has_updates:
        status = 'updates'
    elif has_errors:
        status = 'errors'
    else:
        status = 'up_to_date'

    if core_checked:
        if has_updates and has_errors:
            title = 'Halo Plugin Skills：发现核心／插件新版与探测异常'
            subtitle = f'{len(core_updates)} 个核心更新 · {len(updates)} 个插件更新 · {len(total_errors)} 个异常'
        elif has_updates:
            title = 'Halo Plugin Skills：发现 Halo 核心／插件新版本'
            subtitle = f'{len(core_updates)} 个核心更新 · {len(updates)} 个插件更新'
        elif has_errors:
            title = 'Halo Plugin Skills：商店页面／核心或插件探测异常' if store_errors and not other_errors else 'Halo Plugin Skills：上游巡检异常'
            subtitle = f'{len(total_errors)} 项探测失败' + (f'（含 {len(store_errors)} 项商店解析）' if store_errors else '')
        else:
            title = 'Halo Plugin Skills：核心与插件巡检无更新'
            count_label = f'{report.get("totalPlugins")} 个插件' if isinstance(report.get('totalPlugins'), int) else '全部插件'
            subtitle = f'{count_label}与 Halo 核心均为最新'
    elif has_updates and has_errors:
        title = 'Halo Plugin Skills：发现插件新版与探测异常'
        subtitle = f'{len(updates)} 个插件更新 · {len(total_errors)} 个异常'
    elif has_updates:
        title = 'Halo Plugin Skills：发现插件新版本'
        subtitle = f'{len(updates)} 个插件更新'
    elif has_errors:
        title = 'Halo Plugin Skills：商店页面／插件探测异常' if store_errors and not other_errors else 'Halo Plugin Skills：插件巡检异常'
        subtitle = f'{len(total_errors)} 项探测失败' + (f'（含 {len(store_errors)} 项商店解析）' if store_errors else '')
    else:
        title = 'Halo Plugin Skills：插件巡检无更新'
        count_label = f'{report.get("totalPlugins")} 个插件' if isinstance(report.get('totalPlugins'), int) else '全部插件'
        subtitle = f'{count_label}均无新版本'

    body_parts = []
    if core_updates:
        c_items = [
            f"Halo {_clean_text(u.get('edition') or 'core', 20)} "
            f"{_clean_text(u.get('baselineVersion'), 16)}→{_clean_text(u.get('upstreamVersion'), 16)}"
            for u in core_updates[:3] if isinstance(u, dict)
        ]
        body_parts.append('核心更新: ' + ', '.join(c_items))
    if updates:
        u_items = [
            f"{_clean_text(u.get('pluginId') or u.get('skill'), 32)} "
            f"{_clean_text(u.get('baselineVersion'), 16)}→{_clean_text(u.get('upstreamVersion'), 16)}"
            for u in updates[:4] if isinstance(u, dict)
        ]
        more = f' 等 {len(updates)} 个' if len(updates) > 4 else ''
        body_parts.append('插件更新: ' + ', '.join(u_items) + more)
    if store_errors:
        s_items = [_clean_text(e.get('pluginId') or e.get('skill') or 'store', 32) for e in store_errors[:3]]
        more = f' 等 {len(store_errors)} 项' if len(store_errors) > 3 else ''
        body_parts.append('商店解析异常: ' + ', '.join(s_items) + more)
    if other_errors:
        o_items = [
            _clean_text((e.get('pluginId') or e.get('skill') or e.get('edition') or 'repo') if isinstance(e, dict) else str(e), 32)
            for e in other_errors[:3]
        ]
        more = f' 等 {len(other_errors)} 项' if len(other_errors) > 3 else ''
        body_parts.append('探测失败: ' + ', '.join(o_items) + more)
    checked_at = _clean_text(report.get('checkedAt') or '', 40)
    desktop_body = _clean_text('；'.join(body_parts) if body_parts else f'检查时间 {checked_at}', 240)

    md_lines = [f'### {title}', '']
    meta_bits = []
    if checked_at:
        meta_bits.append(f'检查时间：`{checked_at}`')
    if isinstance(report.get('totalPlugins'), int):
        meta_bits.append(f'已纳管插件：`{report["totalPlugins"]}`')
    if core_checked:
        meta_bits.append(f'核心更新：`{len(core_updates)}`')
    meta_bits += [f'插件更新：`{len(updates)}`', f'异常：`{len(total_errors)}`']
    md_lines.append(' | '.join(meta_bits))
    if core_updates:
        md_lines += ['', '**Halo 核心新版本**']
        for update in core_updates[:10]:
            if not isinstance(update, dict):
                continue
            edition = _clean_text(update.get('edition') or 'core', 24)
            old_v = _clean_text(update.get('baselineVersion') or '?', 20)
            new_v = _clean_text(update.get('upstreamVersion') or '?', 20)
            link = _clean_text(update.get('releaseUrl') or '', 200)
            manual = '，需人工复核接口' if update.get('requiresManualReview') else ''
            md_lines.append(f'- `Halo/{edition}`: `{old_v}` → **`{new_v}`**{manual}' + (f' — {link}' if link else ''))
    if updates:
        md_lines += ['', '**插件新版本**']
        for u in updates[:20]:
            if not isinstance(u, dict):
                continue
            pid = _clean_text(u.get('pluginId') or u.get('skill') or 'unknown', 48)
            old_v = _clean_text(u.get('baselineVersion') or '?', 20)
            new_v = _clean_text(u.get('upstreamVersion') or '?', 20)
            kind = _clean_text(u.get('sourceKind') or '', 24)
            link = _clean_text(u.get('compareUrl') or u.get('releaseUrl') or '', 200)
            suffix = f' ({kind})' if kind else ''
            link_part = f' — {link}' if link else ''
            md_lines.append(f'- `{pid}`: `{old_v}` → **`{new_v}`**{suffix}{link_part}')
        if len(updates) > 20:
            md_lines.append(f'- … 其余 {len(updates) - 20} 个更新已省略')
    if total_errors:
        md_lines += ['', '**探测／解析异常**']
        for error in total_errors[:20]:
            if isinstance(error, dict):
                tag = '[商店解析/改版] ' if error in store_errors else ''
                label = _clean_text(error.get('pluginId') or error.get('skill') or error.get('edition') or 'global', 48)
                msg = _clean_text(error.get('message') or 'unknown error', 220)
                md_lines.append(f'- {tag}`{label}`: {msg}')
            else:
                md_lines.append(f'- {_clean_text(error, 220)}')
        if len(total_errors) > 20:
            md_lines.append(f'- … 其余 {len(total_errors) - 20} 项异常已省略')

    markdown = '\n'.join(md_lines)
    if len(markdown) > 4000:
        markdown = markdown[:3990].rstrip() + '\n…(已截断)'
    return {
        'status': status,
        'shouldNotify': has_updates or has_errors,
        'title': _clean_text(title, 80),
        'subtitle': _clean_text(subtitle, 120),
        'body': desktop_body,
        'markdown': markdown,
        'updatesCount': len(updates),
        'coreUpdatesCount': len(core_updates),
        'errorCount': len(total_errors),
        'coreErrorCount': len(core_errors),
        'coreChecked': core_checked,
        'storeErrorCount': len(store_errors),
        'checkedAt': checked_at,
        'totalPlugins': report.get('totalPlugins'),
    }
