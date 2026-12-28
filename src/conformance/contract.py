"""Declarative development adapter. Accept only public, portable JSON and supported root constraints."""

import hashlib
import json
import re
from decimal import Decimal
from itertools import zip_longest
from .proposals import _key, _boundary, _SIZE, _NUM

GENERATORS = ("boundary", "edits", "resample", "property")
SELECTORS = ("mixed", "fixed", "adaptive", "shuffled")
LIMIT = 12
KEYS = set(_NUM + _SIZE + ("type", "const", "enum", "uniqueItems", "required"))


def need(ok, what):
    if not ok:
        raise ValueError(what)


def encode(x):
    return json.dumps(
        x, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def tag(u, i, s, x):
    return hashlib.sha256(encode([u, i, s, x])).hexdigest()


def semantic(x):
    """Hashable JSON value. JSON number equality differs from Python's bool/int comparison."""
    if type(x) in (int, float, Decimal):
        return ("number", Decimal(str(x)))
    if isinstance(x, list):
        return ("array", tuple(map(semantic, x)))
    if isinstance(x, dict):
        return ("object", tuple(sorted((k, semantic(v)) for k, v in x.items())))
    return (type(x).__name__, x)


def controls(xs, labels):
    need(len(xs) == len(labels) and all(type(y) is bool for y in labels), "label shape")
    ix = [semantic(v) for v in xs]
    for i, x in enumerate(ix):
        if not labels[i]:
            continue
        j = next((n for n, y in enumerate(ix) if y[0] == x[0] and y != x and labels[n]), None)
        k = next((n for n, y in enumerate(ix) if y[0] == x[0] and not labels[n]), None)
        if j is not None and k is not None:
            return [i, j, k]
    return None


def applies(text, dialect=2020):
    """Unified validation test suite. Apply ordered constraints as defined in validation/README.md."""
    if text is None:
        return True
    rules = []
    for component in text.split(","):
        m = re.fullmatch(r"(<=|=)?([0-9]+)", component)
        need(m, "invalid compatibility")
        op, n = m.groups()
        need(not rules or rules[-1][1] <= int(n), "unordered compatibility")
        rules.append((op, int(n)))
    for op, n in rules:
        result = dialect <= n if op == "<=" else dialect == n if op == "=" else dialect >= n
        if dialect <= n:
            break
    return result


def split(name, group, index):
    need(applies(group.get("compatibility")), "other dialect")
    s = group["schema"]
    need(
        type(s) is dict and name in KEYS and name in s and set(s) <= {name, "type"},
        "unsupported keyword combination",
    )
    need(name not in _SIZE or (type(s[name]) is int and 0 <= s[name] <= 64), "size limit")
    tests = group["tests"]
    need(0 < len(tests) <= 64, "group size")
    x = [t["data"] for t in tests]
    y = [t["valid"] for t in tests]
    need(all(type(b) is bool for b in y), "invalid labels")
    _key(s)
    for v in x:
        _key(v)
    _boundary(s, x)
    return dict(schema=s, inputs=x, seed=3471 + index), y


def fresh(old, stream):
    seen = set(map(semantic, old))
    result = []
    for x in stream:
        try:
            _key(x)
        except (ValueError, TypeError, UnicodeError):
            continue
        h = semantic(x)
        if h not in seen:
            seen.add(h)
            result.append(x)
        if len(result) == LIMIT:
            break
    return result


def merge(pools):
    missing = object()
    seen = set()
    for row in zip_longest(*(pools[k] for k in GENERATORS), fillvalue=missing):
        for source, x in zip(GENERATORS, row):
            if x is missing:
                continue
            h = semantic(x)
            if h not in seen:
                seen.add(h)
                yield source, x


def flatten(pools):
    return [x for _, x in merge(pools)]


def menu(pools):
    return [(str(i), family, len(encode(x))) for i, (family, x) in enumerate(merge(pools))]


def requests(cards, plans):
    need(cards.keys() == plans.keys(), "missing group")
    groups = {}
    for u, card in cards.items():
        p = plans[u]["proposals"]
        need(set(p) == set(GENERATORS), "incomplete arm")
        for vs in p.values():
            need(
                encode(fresh(card["inputs"], vs)) == encode(vs),
                "invalid, duplicate or missing slot",
            )
        groups[u] = {"schema": card["schema"], "values": card["inputs"] + flatten(p)}
    return groups
