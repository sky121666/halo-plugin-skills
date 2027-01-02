"""Bind theme scenarios to verified source files. Treat theme data as inert JSON."""
import datetime as dt
import hashlib
import html
import json
import re
from pathlib import Path


def surface_key(plugin, surface):
    return plugin, (surface or '').removeprefix('custom:')


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate key {key}')
        result[key] = value
    return result


_IMPACT_RULES = json.loads(
    (Path(__file__).resolve().parents[1] / 'references/version-impact.json').read_text(encoding='utf-8'),
    object_pairs_hook=_unique,
)


def _strings(values):
    return isinstance(values, list) and all(isinstance(v, str) and v.strip() for v in values)


def _validate_check(check):
    fields = {'date', 'kind', 'result', 'scope', 'evidence', 'exclusions'}
    if (not isinstance(check, dict) or set(check) - {'assetVersion'} != fields
            or not _strings(list(check.values()))):
        raise ValueError('incomplete check')
    if 'assetVersion' in check and not re.fullmatch(r'\d+\.\d+\.\d+', check['assetVersion']):
        raise ValueError('expected a literal asset version')
    dt.date.fromisoformat(check['date'])
    if check['kind'] not in ('static', 'fixture', 'render', 'browser') or check['result'] not in ('passed', 'failed'):
        raise ValueError('invalid check kind or result')


def load(theme, rows, aliases, by_id, errors):
    """Only select files from the scanner's normal walk. Never open a path from a binding."""
    source = 'docs/plugin-surfaces.json'
    path = theme / source
    if not path.exists() and not path.is_symlink():
        return {}, {}
    try:
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(theme.resolve()):
            raise ValueError('expected a local file')
        data = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=_unique)
        if not isinstance(data, dict) or set(data) - {'bindings', 'checks'} or not isinstance(data.get('bindings'), list):
            raise ValueError('expected bindings array')
        checks = data.get('checks', {})
        if not isinstance(checks, dict):
            raise ValueError('expected checks object')
        for check in checks.values():
            _validate_check(check)
        current = {}
        for row in rows:
            if row['scope'] == 'current':
                current.setdefault(surface_key(row['plugin'], row['surface']), []).append(row)
        bindings = {}
        for item in data['bindings']:
            if (not isinstance(item, dict) or set(item) - {'plugin', 'surface', 'interfaces', 'sources', 'checks', 'checkedDigest'}
                    or not _strings([item.get('plugin'), item.get('surface')])):
                raise ValueError('invalid binding')
            pid = aliases.get(item['plugin'], item['plugin'])
            key = surface_key(pid, item['surface'])
            if key not in current or key in bindings:
                raise ValueError(f'unknown or duplicate current scene {key}')
            tags = item.get('interfaces')
            if not tags or not _strings(tags) or len(set(tags)) != len(tags):
                raise ValueError(f'invalid interfaces for {key}')
            known = by_id.get(pid, {}).get('surfaces', [])
            for tag in tags:
                if tag not in known and not re.fullmatch(r'custom:[\w.-]+', tag):
                    raise ValueError(f'unknown interface {tag} for {key}')
            anchors = item.get('sources', {})
            hosts = {h for row in current[key] for h in row['hosts']}
            if (not isinstance(anchors, dict) or not _strings(list(anchors.values()))
                    or not (anchors or hosts)):
                raise ValueError(f'expected source anchors or native hosts for {key}')
            ids = item.get('checks', [])
            if (not _strings(ids) or set(ids) - checks.keys() or len(ids) != len(set(ids))
                    or (ids and not re.fullmatch('[0-9a-f]{64}', str(item.get('checkedDigest', ''))))):
                raise ValueError(f'invalid check references for {key}')
            bindings[key] = (item, current[key], hosts)
        return bindings, checks
    except (ValueError, OSError) as exc:
        errors.append(f'{source}: {exc}')
        return {}, {}


def bind(bindings, checks, sources, stamps, native, errors):
    markers = {(*surface_key(m['plugin'], m['surface']), m['file']) for m in native}
    for (pid, scene), (item, rows, hosts) in bindings.items():
        anchors = item.get('sources', {})
        paths = sorted(hosts | anchors.keys())
        missing = [p for p in paths if p not in sources or anchors.get(p, '') not in sources[p]]
        if missing or any((pid, scene, path) not in markers for path in hosts):
            errors.append(f'{pid}/{scene}: missing source, anchor or native marker ({", ".join(missing or sorted(hosts))})')
            continue
        versions = sorted({r['contract'] for r in rows if r['contract']})
        tags = sorted(item['interfaces'])
        hashes = [(p, hashlib.sha256(sources[p].encode()).hexdigest()) for p in paths]
        scopes = [[r.get('scenario'), r.get('exclusions')] for r in rows]
        inputs = [pid, scene, versions, tags, sorted(hosts), anchors, hashes, scopes]
        digest = hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()
        ids = item.get('checks', [])
        status = 'none'
        if ids:
            status = ('stale' if digest != item['checkedDigest'] else
                      'failed' if any(checks[i]['result'] != 'passed' for i in ids) else 'matched')
        # A stamp from a different host must not satisfy this scene.
        covered = {path: set() for path in paths}
        for stamp in stamps:
            path = stamp['file']
            if path not in covered or stamp.get('plugin') != pid:
                continue
            matched = set(tags).intersection(stamp['surfaces'])
            if not matched and 'custom:' + scene not in stamp['surfaces']:
                continue
            if versions and stamp['contract'] not in versions:
                errors.append(f'{path}: mapped stamp {stamp["contract"]} conflicts with {pid}/{scene} {versions}')
            else:
                covered[path].update(matched)
        shared = set().union(*(covered[p] for p in paths if p not in hosts))
        missing_tags = set(tags) - shared
        if hosts:
            missing_tags -= set.intersection(*(covered[h] for h in hosts))
        for row in rows:
            row['mapping'] = dict(interfaces=tags, files=paths, digest=digest, missingInterfaces=sorted(missing_tags),
                                  checks=ids, checkStatus=status,
                                  observedAssets=sorted({checks[i]['assetVersion'] for i in ids if 'assetVersion' in checks[i]}))


def regression_plan(rows, stamps, by_id):
    """Group by the exact version pair. A missing delta requires review, never an inferred pass."""
    rules = _IMPACT_RULES
    groups = {}
    for row in rows:
        if row['scope'] != 'current' or row['baselineStatus'] != 'upgrade-available':
            continue
        key = row['plugin'], row['contract'], row['skillBaseline']
        mapping = row.get('mapping', {})
        cases = groups.setdefault(key, {})
        scene = row['surface'].removeprefix('custom:')
        direct = [scene] if scene in by_id[row['plugin']].get('surfaces', ()) else []
        case = cases.setdefault(('scene', scene), dict(
            surface=scene, interfaces=mapping.get('interfaces', direct),
            files=[], scope=row.get('scenario', row['surface']), checks=mapping.get('checks', []),
            checkStatus=mapping.get('checkStatus'), exclusions=row.get('exclusions'),
            testRecord=row.get('testRecord'), testedVersion=row.get('testedVersion')))
        case['files'] = sorted(set(case['files']).union(mapping.get('files', row['hosts'])))
    for stamp in stamps:
        if stamp['status'] != 'upgrade-available':
            continue
        key = stamp['plugin'], stamp['contract'], stamp['skillBaseline']
        cases = groups.setdefault(key, {})
        path = stamp['file']
        covered = {tag for case in cases.values() if case['surface'] and path in case['files']
                   for tag in case['interfaces'] + ['custom:' + case['surface']]}
        extra = set(stamp['surfaces']) - covered
        if extra:
            case = cases.setdefault(('file', path), dict(surface=None, interfaces=[], files=[path]))
            case['interfaces'] = sorted(extra.union(case['interfaces']))
    plan = []
    for (pid, old, new), cases in sorted(groups.items()):
        rule = rules.get(f'{pid}@{old}..{new}', {})
        affected = [case for _, case in sorted(cases.items())]
        checks = []
        covered = set()
        for task in rule.get('checks', []):
            tags = set(task['interfaces'])
            selected = [c for c in affected if tags.intersection(c['interfaces'])]
            if selected:
                checks.append(dict(verify=task['verify'], targets=[c['surface'] or c['files'][0] for c in selected]))
                covered.update(tags)
        mode = rule.get('mode', 'review')
        pending = []
        for case in affected:
            case['uncoveredInterfaces'] = sorted(set(case['interfaces']) - covered)
            # Explicit review rules cover the whole case. Otherwise only fill gaps.
            remaining = case['interfaces'] if mode == 'review' else case['uncoveredInterfaces']
            if remaining or not case['interfaces']:
                pending.append((case['surface'] or case['files'][0], remaining))
        if pending:
            mode = 'review'
            checks.append(dict(verify='核对该版本跨度的发版说明和主题接口差异，逐项复核所列场景及排除项。',
                               targets=[name for name, _ in pending]))
            for tags, verify in (
                ({'route', 'template', 'fragment'}, '核对入口、详情与返回路径，验证空数据和模板回退。'),
                ({'finder', 'rss-finder', 'rest-api'}, '检查字段、分页、空值及不同权限下的只读结果。'),
                ({'js-api', 'script-injection', 'template-tag'}, '冷启动并连续换页，检查挂载、清理和资源单实例。'),
                ({'color-scheme', 'css-vars', 'code-dom'}, '验证亮暗主题、窄屏和长内容。'),
            ):
                targets = [name for name, remaining in pending if tags.intersection(remaining)]
                if targets:
                    checks.append(dict(verify=verify, targets=targets))
        plan.append(dict(plugin=pid, fromContract=old, toBaseline=new, mode=mode,
                         reference=by_id[pid]['skill'] + '/references/contract.md', cases=affected, checks=checks))
    return plan


def version_review(rows):
    """Report unknowns separately. Asset parameters are observations, not installed versions."""
    review = {}
    baselines = {row['plugin']: row['skillBaseline'] for row in rows}
    for row in rows:
        pid, base = row['plugin'], row['skillBaseline']
        mapping = row.get('mapping', {})
        if not base:
            review.setdefault((pid, 'unindexed', ''), set()).add(row['surface'])
        elif not row['contract']:
            review.setdefault((pid, 'unknown-contract', ''), set()).add(row['surface'])
        if base and mapping.get('checkStatus') == 'matched':
            for asset in mapping['observedAssets']:
                if asset != base:
                    review.setdefault((pid, 'asset-differs', asset), set()).add(row['surface'])
    return [dict(plugin=pid, reason=reason, assetVersion=asset or None, skillBaseline=baselines[pid], surfaces=sorted(surfaces))
            for (pid, reason, asset), surfaces in sorted(review.items())]


def markdown(reports):
    """Render only portable project identifiers, never the contents of evidence records."""
    def literal(value):
        return '<code>' + html.escape(' '.join(value.split())) + '</code>'

    lines = ['# 主题插件升级回归清单', '', '按实际采用版本生成。复核项须先核对版本跨度，清单不代表已实测。']
    reasons = {'unindexed': '缺共享基线', 'unknown-contract': '采用版本未知', 'asset-differs': '资源参数与基线不一致'}
    for name, report in reports.items():
        lines.extend(['', '## ' + literal(name), ''])
        if report['errors']:
            lines.append('扫描阻断。先处理源文件或声明冲突，再重新生成清单。')
            continue
        coverage = report['coverage']
        counts = report['summary']['supplementalCounts']
        lines.append(f'场景映射 {coverage["mappedCount"]}/{coverage["declaredCount"]}，'
                     f'共享印章缺口 {len(coverage["missingSurfaces"])}，过期记录 {counts["stale"]}，失败记录 {counts["failed"]}。')
        for group in report['regressionPlan']:
            label = '先复核' if group['mode'] == 'review' else '定向检查'
            lines.extend(['', f'### {literal(group["plugin"])} {group["fromContract"]} → {group["toBaseline"]}（{label}）',
                          '', '依据为 ' + literal(group['reference']), ''])
            for case in group['cases']:
                if case['surface']:
                    files = '、'.join(literal(p) for p in case['files'])
                    lines.append('- ' + literal(case['surface']) + (' · ' + files if files else ''))
                    if case.get('exclusions'):
                        lines.append('  - 原验证排除项 ' + literal(case['exclusions']))
                if case['uncoveredInterfaces']:
                    prefix = '  - ' if case['surface'] else '- ' + literal(case['files'][0]) + ' '
                    lines.append(prefix + '需复核的接口 ' +
                                 '、'.join(literal(tag) for tag in case['uncoveredInterfaces']))
            lines.append('')
            for check in group['checks']:
                targets = check['targets']
                common = len(targets) == len(group['cases']) and all(c['surface'] for c in group['cases'])
                suffix = '' if common else ' ' + '、'.join(literal(t) for t in targets)
                lines.append('- [ ] ' + check['verify'] + suffix)
        if not report['regressionPlan']:
            lines.extend(['', '未检出能够确定升级跨度的项目。'])
        if report['versionReview']:
            lines.extend(['', '### 另行核实', ''])
            for item in report['versionReview']:
                detail = f'（资源 {item["assetVersion"]}，基线 {item["skillBaseline"]}）' if item['assetVersion'] else ''
                lines.append('- ' + literal(item['plugin']) + ' ' + reasons[item['reason']] + detail
                             + ' · ' + '、'.join(literal(v) for v in item['surfaces']))
    return '\n'.join(lines)
