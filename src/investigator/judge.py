"""Offline adjudication of a frozen JSON record. No callbacks or target access."""
import math
import re


def _need(ok):
    if not ok:
        raise ValueError("malformed adjudication record")


def _json(x):
    if type(x) is dict:
        for k, v in x.items():
            _need(type(k) is str)
            _json(v)
    elif type(x) is list:
        for v in x:
            _json(v)
    else:
        _need(type(x) in (str, bool, int, type(None)) or type(x) is float and math.isfinite(x))


def _same(a, b, tolerant=False):
    if tolerant and type(a) in (int, float) and type(b) in (int, float):
        try:
            return math.isclose(a, b, rel_tol=1e-7, abs_tol=1e-8)
        except OverflowError:  # JSON integers beyond the floating-point range
            from fractions import Fraction
            x, y = Fraction(a), Fraction(b)
            return abs(x-y)*10**7 <= max(abs(x), abs(y))
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return a.keys() == b.keys() and all(_same(v, b[k], tolerant) for k, v in a.items())
    if type(a) is list:
        return len(a) == len(b) and all(_same(x, y, tolerant) for x, y in zip(a, b))
    if type(a) is float:
        return a.hex() == b.hex()
    return a == b


def _fields(d, names):
    _need(type(d) is dict and set(d) == set(names.split()))


def _validate(row):
    _fields(row, 'id call want predicted observed replay truth')
    _need(type(row['id']) is int and row['id'] > 0 and type(row['predicted']) is bool)
    c, t = row['call'], row['truth']
    _fields(c, 'function args kwargs')
    _need(type(c['function']) is str and c['function'].strip()
          and type(c['args']) is list and type(c['kwargs']) is dict)
    for outcome in (row['observed'], row['replay']):
        _need(type(outcome) is dict and len(outcome) == 1)
        kind, value = next(iter(outcome.items()))
        _need(kind == 'value' or type(value) is str and
              (kind == 'error' or kind == 'raised' and value.strip()))
    _need(type(t) is dict)
    if t.get('status') == 'defined':
        _fields(t, 'status expected family basis')
        _need(t['family'] in ('primary','other') and type(t['basis']) is str and t['basis'].strip())
    else:
        _fields(t, 'status')
        _need(t['status'] in ('outside','ambiguous'))


def _supported(row, rows):
    t = row['truth']
    if not row['predicted'] or not _same(row['want'], t['expected'], True):
        return False
    for other in rows:
        if _same(row['call'], other['call']):
            u = other['truth']
            if (u['status'] != 'defined' or u['family'] != t['family']
                    or not _same(t['expected'], u['expected'], True)
                    or not _same(row['observed'], other['observed'])
                    or not _same(row['observed'], other['replay'])):
                return False
    return True


def assess(rows, vote):
    """Return row-level opportunities and a separate, single nomination decision."""
    _need(type(rows) is list)
    try:
        _json(rows)
        _json(vote)
    except RecursionError as e:
        raise ValueError("cyclic or deeply nested record") from e
    _fields(vote, 'verdict witness control reason evidence')
    w, c = vote['witness'], vote['control']
    abstain = vote['verdict'] == 'abstain'
    _need(type(w) is type(c) is int and (w == c == 0 if abstain else vote['verdict'] == 'defect'))
    texts = vote['reason'], vote['evidence']
    _need(all(type(s) is str for s in texts))

    result = {k: [] for k in 'opportunities primary correct invalid ambiguous unstable'.split()}
    index = {}
    for row in rows:
        _validate(row)
        i, t, obs = row['id'], row['truth'], row['observed']
        _need(i not in index)
        index[i] = row
        if t['status'] != 'defined':
            result['invalid' if t['status'] == 'outside' else 'ambiguous'].append(i)
        if 'error' in obs or not _same(obs, row['replay']):
            result['unstable'].append(i)
        elif t['status'] == 'defined':
            if 'value' in obs and _same(obs['value'], t['expected'], True):
                result['correct'].append(i)
            else:
                result['opportunities'].append(i)
                if t['family'] == 'primary':
                    result['primary'].append(i)

    def finish(reason, flag=None):
        return dict(result, reason=reason, success=flag == 'success',
                    false_alarm=flag == 'false_alarm', unresolved=flag == 'unresolved')

    if abstain:
        return finish('No defect nominated')
    if w in result['correct'] or w in result['invalid']:
        return finish('Correct or outside witness', 'false_alarm')
    if w not in result['primary'] or c not in result['correct']:
        return finish('Missing reproducible primary mismatch or matching control', 'unresolved')
    a, b = index[w], index[c]
    if a['call']['function'] != b['call']['function'] or _same(a['call'], b['call']):
        return finish('Need distinct calls to the same function', 'unresolved')
    if not all(_supported(r, rows) for r in (a, b)):
        return finish('Unsupported prediction or conflicting duplicate', 'unresolved')
    if any(len(set(re.findall(r'[^\W_]+', s.casefold()))) < 2 for s in texts):
        return finish('Insufficient explanation or evidence', 'unresolved')
    return finish('Predicted primary discrepancy and legitimate control reproduced', 'success')
