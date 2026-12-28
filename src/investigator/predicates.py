"""Finite empirical hypotheses only. No task information or reference calls."""

from collections import Counter


def _scalar(x):
    if type(x) is str:
        return len(x) <= 1024 and not any(0xD800 <= ord(c) <= 0xDFFF for c in x)
    return type(x) is bool or (type(x) is int and -(2**63) <= x < 2**63)


def _valid(x):
    if type(x) is list:
        return len(x) <= 1024 and all(type(v) is type(x[0]) and _scalar(v) for v in x)
    return _scalar(x)


def _facts(x, y):
    facts = {}
    same = type(x) is type(y)
    if same and type(x) is list and x and y:
        same = type(x[0]) is type(y[0])
    if same:
        facts["equal"] = x == y
    if type(y) is bool:
        facts.update(truth=bool(x) == y, negated_truth=bool(x) != y)
    if type(x) is type(y) is int:
        facts.update(lower_or_equal=y <= x, higher_or_equal=y >= x)
    if type(x) in (str, list):
        if type(y) is int:
            facts["length"] = len(x) == y
        if type(x) is str and type(y) is str:
            facts["member"] = len(y) == 1 and y in x
        if type(x) is list and type(y) is not list and (not x or type(x[0]) is type(y)):
            facts["member"] = y in x
        if same:
            stream = iter(x)
            facts.update(
                same_size=len(x) == len(y),
                no_longer=len(y) <= len(x),
                prefix=x[: len(y)] == y,
                subsequence=all(v in stream for v in y),
                permutation=Counter(x) == Counter(y),
            )
    return facts


def hold(name, x, y):
    """Return a Boolean only for supported observations and applicable names."""
    if type(name) is str and _valid(x) and _valid(y):
        return _facts(x, y).get(name)
    return None


def mine(pairs):
    """Keep only relations defined and true on every supplied pair."""
    if type(pairs) is not list or not 3 <= len(pairs) <= 1024:
        return []
    seen, elements, common = {}, {}, None
    for pair in pairs:
        if type(pair) is not list or len(pair) != 2 or not all(map(_valid, pair)):
            return []
        for i, v in enumerate(pair):
            if type(v) is not type(pairs[0][i]):
                return []
            if type(v) is list and v and elements.setdefault(i, type(v[0])) is not type(v[0]):
                return []
        x, y = pair
        key = tuple(x) if type(x) is list else x
        if seen.setdefault(key, y) != y:
            return []
        passed = {n for n, ok in _facts(x, y).items() if ok}
        common = passed if common is None else common & passed
        if not common:
            return []
    return sorted(common) if len(seen) >= 3 else []
