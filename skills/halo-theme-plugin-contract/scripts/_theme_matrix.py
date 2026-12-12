"""Read existing theme declarations as data. Never import or execute theme code."""
import datetime as dt
import re

PLUGIN_ID = re.compile(r'^[A-Za-z0-9._-]+$')
VERSION = re.compile(r'^\d+\.\d+\.\d+$')
RECORD_FIELDS = ('ID', 'Plugin', 'Surface', 'Tested version', 'Date', 'Halo', 'Site',
                 'Inventory', 'Theme revision', 'Hosts', 'Scope', 'Scenarios', 'Evidence', 'Exclusions')


def _cells(line):
    return [x.strip().strip("`").strip() for x in re.split(r'(?<!\\)\|', line.strip()[1:-1])]


def theme_aliases(theme, aliases, errors):
    """Supplement the shared index with local, literal inventory aliases."""
    path = theme / 'scripts/audit-plugin-inventory.mjs'
    result = dict(aliases)
    if not path.is_file() or not path.resolve().is_relative_to(theme.resolve()):
        return result
    text = path.read_text(encoding='utf-8').partition('export const THEME_PLUGIN_MANIFEST')[2].partition(']);')[0]
    for raw, values in re.findall(r"""\bid:\s*['"]([\w.-]+)['"][^{}]*?\baliases:\s*\[([^\]]*)\]""", text):
        ids = [raw] + re.findall(r"""['"]([\w.-]+)['"]""", values)
        mapped = {result[key] for key in ids if key in result}
        if len(mapped) > 1:
            errors.append(f'conflicting local plugin aliases for {raw}')
            continue
        pid = next(iter(mapped), raw)
        result.update((key, pid) for key in ids)
    return result


def _markdown(text, source, errors):
    historical = '历史快照' in text.partition('\n')[0]
    if '<!-- plugin-contract-current:start -->' in text:
        text, end, _ = text.partition('<!-- plugin-contract-current:start -->')[2].partition(
            '<!-- plugin-contract-current:end -->')
        if not end:
            errors.append(f'{source}: missing current matrix boundary')
        historical = False
    rows, tests, fixtures = [], {}, {}
    lines = text.splitlines()
    for i, line in enumerate(lines[:-1]):
        if not line.lstrip().startswith('|'):
            continue
        columns = _cells(line)
        static = {'Plugin', 'Static-only surface', 'Surface IDs'}.issubset(columns)
        ledger = {'Plugin', 'Scope', 'Result', 'Version', 'Evidence ID', 'Evidence type'}.issubset(columns)
        if not static and not ledger and not {'Plugin', 'Surface'}.issubset(columns):
            continue
        is_test = {'ID', 'Result', 'Kind', 'Tested version'}.issubset(columns)
        if not is_test and not static and not ledger and 'Contract version' not in columns:
            continue
        if not re.fullmatch(r'\|(?:\s*:?-+:?\s*\|)+\s*', lines[i+1].strip()):
            errors.append(f'{source}: malformed table header')
            continue
        for raw in lines[i+2:]:
            if not raw.lstrip().startswith('|'):
                break
            cells = _cells(raw)
            if len(cells) != len(columns):
                errors.append(f'{source}: malformed matrix row')
                continue
            # An explicit dash in Exclusions means full scope, unlike a missing field.
            row = {k: '' if v == '—' and k != 'Exclusions' else v for k, v in zip(columns, cells)}
            if ledger:
                if (row['Result'] == 'pass' and row['Evidence type'] == 'fixture'
                        and VERSION.fullmatch(row['Version']) and row['Evidence ID']):
                    fixtures.setdefault((row['Plugin'], row['Scope']), []).append(row)
            elif static:
                for surface in row['Surface IDs'].split(','):
                    rows.append({'Plugin': row['Plugin'], 'Surface': surface.strip().strip("`"),
                                 'Contract version': None, 'Static': True})
            elif is_test:
                if row['ID'] in tests:
                    errors.append(f'{source}: duplicate test {row["ID"]}')
                tests[row['ID']] = row
            elif row.get('Status') not in ('not-adapted', 'not-applicable'):
                rows.append(row)
    for row in rows:
        matches = fixtures.get((row['Plugin'], row['Surface']), [])
        if row.get('Static') and len(matches) == 1:
            row['fixture'] = matches[0]
    return rows, tests, historical


def _manifest(text, source, errors):
    # A literal list of flat objects only. Skip unrelated assertion modules.
    match = re.search(r'export\s+const\s+pluginContracts\s*=\s*\[', text)
    if not match:
        return []
    block, end, _ = text[match.end():].partition('];')
    if not end:
        errors.append(f'{source}: unterminated pluginContracts declaration')
    rows = []
    for obj in re.findall(r'\{([^{}]*)\}', block):
        fields = {k: value for k, _, value in re.findall(
            r"""(?:^|,)\s*(?:\/\/[^\n]*\n\s*)?(\w+)\s*:\s*(["'])(.*?)\2""", obj, re.S)}
        pid = fields.get('plugin', '')
        if not PLUGIN_ID.fullmatch(pid) and re.search(r'aliases\s*:\s*\[\s*\]', obj):
            continue  # A core feature with no plugin identity.
        if fields.get('status') not in ('not-adapted', 'not-applicable'):
            rows.append({'Plugin': pid, 'Surface': fields.get('surface', ''),
                         'Contract version': fields.get('contractVersion', ''),
                         'Tested version': fields.get('testedVersion', ''),
                         'Evidence': fields.get('evidence', '')})
    if not rows or len(re.findall(r'\bplugin\s*:', block)) != len(re.findall(r'\{[^{}]*\}', block)):
        errors.append(f'{source}: unsupported or empty pluginContracts declaration')
    return rows


def _matches(row, test):
    if test.get('Result') != 'passed' or test.get('Kind') not in ('live', 'fixture', 'static'):
        return False
    if not all(test.get(k) for k in RECORD_FIELDS) or not VERSION.fullmatch(test['Tested version']):
        return False
    if test['Theme revision'].lower() in ('pending', 'unknown', 'head', 'main'):
        return False
    try:
        dt.datetime.fromisoformat(test['Date'])
    except ValueError:
        return False
    if not VERSION.fullmatch(test['Halo']):
        return False
    if any(test[k] != row.get(k) for k in ('Plugin', 'Surface', 'Scope', 'Exclusions')):
        return False
    def hosts(raw):
        return sorted(x.strip() for x in raw.split(';'))
    return hosts(row.get('Hosts', '')) == hosts(test['Hosts'])


def _join(row, tests, result, errors, revision):
    if row.get('fixture'):
        evidence = row['fixture']
        result.update(evidenceStatus='fixture-only', kind='fixture', fixtureRecord=evidence['Evidence ID'],
                      fixtureVersion=evidence['Version'], date=evidence.get('Date'))
        return
    linked = row.get('Test record')
    tested = row.get('Tested version')
    result['evidenceStatus'] = 'declared-only' if tested else 'unlinked'
    if tested:
        result['testedVersion'] = tested
    if linked:
        test = tests.get(linked, {})
        if (not _matches(row, test) or test['Tested version'] != tested or
                (row.get('Status') == 'compatible-tested' and test['Kind'] != 'live')):
            errors.append(f'{result["source"]}: invalid test link {linked} for {row["Plugin"]}/{row["Surface"]}')
            result['evidenceStatus'] = 'invalid'
            return
        build = test['Theme revision']
        result.update(testRecord=linked, kind=test['Kind'], themeRevision=build,
                      date=test['Date'], halo=test['Halo'], evidence=test['Evidence'],
                      buildStatus=('unknown' if not revision else
                                   'same-build' if build == revision else 'different-build'),
                      evidenceStatus='same-version' if tested == result['contract'] else 'different-version')
    elif 'Test record' in row:
        if tested or row.get('Status') == 'compatible-tested':
            errors.append(f'{result["source"]}: missing test link for {row["Plugin"]}/{row["Surface"]}')
        candidates = [t['ID'] for t in tests.values() if _matches(row, t)
                      and t['Tested version'] == result['contract'] and t['Kind'] == 'live'
                      and (not revision or t['Theme revision'] == revision)]
        if len(candidates) == 1:
            if revision and not tested and row.get('Status') != 'compatible-tested':
                match = dict(row, **{'Test record': candidates[0], 'Tested version': result['contract']})
                _join(match, tests, result, errors, revision)
                result['autoLinked'] = True
            else:
                result['candidateRecord'] = candidates[0]


def load(theme, by_id, aliases, errors, revision):
    matrix = []
    for source in ('docs/插件适配契约.md', 'docs/plugin-adaptation.md', 'scripts/plugin-contracts.mjs'):
        path = theme / source
        if not path.is_file() or not path.resolve().is_relative_to(theme.resolve()):
            continue
        text = path.read_text(encoding='utf-8')
        if path.suffix == '.mjs':
            rows, tests, historical = _manifest(text, source, errors), {}, False
        else:
            rows, tests, historical = _markdown(text, source, errors)
        seen = set()
        for row in rows:
            pid = aliases.get(row['Plugin'], row['Plugin'])
            surface, version = row['Surface'], row['Contract version']
            if (not PLUGIN_ID.fullmatch(pid) or not surface.removeprefix('custom:')
                    or (not row.get('Static') and not VERSION.fullmatch(version))):
                errors.append(f'{source}: invalid plugin, surface or contract version for {pid}')
                continue
            key = pid, surface.removeprefix('custom:')
            if key in seen:
                errors.append(f'{source}: duplicate surface {pid}/{surface}')
            seen.add(key)
            meta = by_id.get(pid, {})
            base = meta.get('baselineVersion')
            status = 'version-unknown' if base else 'unindexed-plugin'
            if base and version and VERSION.fullmatch(base):
                before, after = [tuple(map(int, v.split('.'))) for v in (version, base)]
                status = 'upgrade-available' if before < after else 'ahead-of-baseline' if before > after else 'up-to-date'
            result = dict(plugin=pid, surface=surface, contract=version, source=source,
                          scope='historical' if historical and not row.get('Static') else 'current', skillBaseline=base,
                          baselineStatus=status, knowledgeRevision=meta.get('knowledgeRevision'),
                          hosts=[x.strip() for x in row.get('Hosts', '').split(';') if x.strip()])
            if row.get('Evidence'):
                result['references'] = row['Evidence']
            if row.get('Scope'):
                result.update(scenario=row['Scope'], exclusions=row.get('Exclusions'))
            _join(row, tests, result, errors, revision)
            matrix.append(result)
    return matrix
