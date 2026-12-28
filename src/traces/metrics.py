"""Pure external recount. Caller authenticates the roster and prior commitments."""

from collections import defaultdict


def _require(ok):
    if not ok:
        raise ValueError("invalid semantic scoring record")


def _token(x):
    return type(x) is str and bool(x.strip())


def _index(rows, fields):
    _require(type(rows) is list and rows)
    result = {}
    for row in rows:
        _require(
            type(row) is dict
            and all(type(k) is str for k in row)
            and row.keys() == fields
            and _token(row["id"])
            and row["id"] not in result
        )
        result[row["id"]] = row
    return result


def _values(v, ordered=False):
    if v is None:
        return None
    _require(
        type(v) is list
        and v
        and all(type(x) is int for x in v)
        and len(set(v)) == len(v)
        and (not ordered or v == sorted(v))
    )
    return frozenset(v)


def _interpret(row):
    a, b = _values(row["first"]), _values(row["second"])
    if a is None or b is None:
        return ("both_unknown" if a is b else "one_missing"), None
    return ("agreed", a) if a == b else ("conflict", None)


_KEYS = """n covered abstained agreed conflict one_missing both_unknown agreed_covered
set_exact legitimate wrong alternative_rows recognized_alternatives
legitimate_abstained wrong_abstained false_accusations false_acceptances
discrepancies wrong_flagged unresolved_discrepancies nominations
false_nominations unresolved_nominations wrong_nominated matched exact_matched
distinct_controls""".split()


def score(population, predictions, truth):
    """Return additive row counts, per-task/variant counts and groups hit at least once."""
    p = _index(population, {"id", "task", "variant", "word", "value"})
    f = _index(predictions, {"id", "expected", "control"})
    t = _index(truth, {"id", "first", "second"})
    _require(p.keys() == f.keys() == t.keys())
    groups = defaultdict(dict)
    expected, status, allowed = {}, {}, {}
    for i, r in p.items():
        task, variant, w = r["task"], r["variant"], r["word"]
        _require(
            _token(task)
            and _token(variant)
            and type(r["value"]) is int
            and type(w) is list
            and all(type(x) is int for x in w)
        )
        words = groups[task, variant]
        _require(tuple(w) not in words)
        words[tuple(w)] = i
        expected[i] = _values(f[i]["expected"], True)
        status[i], allowed[i] = _interpret(t[i])

    rosters, by_variant = {}, []
    for (task, variant), words in sorted(groups.items()):
        _require(rosters.setdefault(task, words.keys()) == words.keys())
        counts = dict.fromkeys(_KEYS, 0)
        controls = set()
        local = set(words.values())
        for i in local:
            v, x, a, c = p[i]["value"], expected[i], allowed[i], f[i]["control"]
            flag = x is not None and v not in x
            if c is not None:
                _require(_token(c) and c in local and c != i and flag and f[c]["control"] is None)
            counts["n"] += 1
            counts[status[i]] += 1
            counts["covered" if x is not None else "abstained"] += 1
            counts["discrepancies"] += flag
            counts["nominations"] += c is not None
            if a is None:
                counts["unresolved_discrepancies"] += flag
                counts["unresolved_nominations"] += c is not None
                continue
            counts["agreed_covered"] += x is not None
            counts["set_exact"] += x == a
            if v in a:
                counts["legitimate"] += 1
                counts["legitimate_abstained"] += x is None
                counts["false_accusations"] += flag
                counts["false_nominations"] += c is not None
                counts["alternative_rows"] += len(a) > 1
                counts["recognized_alternatives"] += len(a) > 1 and x is not None and v in x
                continue
            counts["wrong"] += 1
            counts["wrong_abstained"] += x is None
            counts["false_acceptances"] += x is not None and v in x
            counts["wrong_flagged"] += flag
            if c is None:
                continue
            counts["wrong_nominated"] += 1
            u = p[c]["value"]
            if allowed[c] is None:
                counts["unresolved_nominations"] += 1
            elif u in allowed[c] and expected[c] is not None and u in expected[c]:
                controls.add(c)
                counts["matched"] += 1
                counts["exact_matched"] += x == a and expected[c] == allowed[c]
        counts["distinct_controls"] = len(controls)
        by_variant.append(dict(task=task, variant=variant, **counts))
    total = {k: sum(g[k] for g in by_variant) for k in _KEYS}
    union = {k: sum(g[k] > 0 for g in by_variant) for k in _KEYS}
    return dict(total, by_variant=by_variant, variant_union=union)
