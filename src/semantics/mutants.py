"""Prospective schedules. A list shorter than 12 exhausts all determinate calls."""

from itertools import combinations
from collections import Counter
import random


def _winners(scores, direction):
    if not scores:
        return []
    best = direction(scores.values())
    return [k for k, v in scores.items() if v == best]


def _label(winners, c, tie):
    if c not in winners:
        return False
    if len(winners) == 1 or tie == "all":
        return True
    if tie == "unknown":
        return None
    if tie == "none":
        return False
    return c == (min(winners) if tie == "first" else max(winners))


def _records(panels, objective, tie):
    if (
        type(panels) is not dict
        or type(objective) is not str
        or objective not in ("min", "max")
        or type(tie) is not str
        or tie not in ("first", "last", "none", "all", "unknown")
    ):
        raise ValueError("invalid contract")
    direction = min if objective == "min" else max
    for p, s in panels.items():
        if (
            type(p) is not str
            or type(s) is not dict
            or any(type(k) is not str or type(x) is not int for k, x in s.items())
        ):
            raise ValueError("invalid score panel")
        winners = _winners(s, direction)
        for index, c in enumerate(s):
            label = _label(winners, c, tie)
            if label is not None:
                yield (p, c), label, s, winners, direction, index


def _quota(labels):
    counts = Counter(labels)
    size = min(12, sum(counts.values()))
    yes = min(counts[True], max(6, size - counts[False]))
    return {True: yes, False: size - yes}


def balanced(panels, objective, tie):
    """Simple class-balanced random baseline using only declared semantics."""
    buckets = {True: [], False: []}
    for key, y, *_ in _records(panels, objective, tie):
        buckets[y].append(key)
    quotas = _quota(y for y, items in buckets.items() for _ in items)
    rng = random.Random(2812)
    calls = [k for y in buckets for k in rng.sample(buckets[y], quotas[y])]
    rng.shuffle(calls)
    return calls


def _features(key, label, s, winners, direction, index):
    c = key[1]
    gap = abs(s[c] - s[winners[0]])
    signs = tuple(sorted({(v > 0) - (v < 0) for v in s.values()}))
    alternatives = {rule: _label(winners, c, rule) for rule in ("first", "last", "all", "none")}
    alternatives.update(
        listed_first=c == winners[0], listed_last=c == winners[-1], within_one=gap <= 1
    )
    forms = {
        "reversed": _winners(s, max if direction is min else min),
        "absolute": _winners({k: abs(v) for k, v in s.items()}, direction),
        "clamped": _winners({k: max(0, v) for k, v in s.items()}, direction),
        "drop_last": _winners(dict(list(s.items())[:-1]), direction),
    }
    return alternatives, forms, gap, signs


def choose(panels, objective, tie):
    """Greedy mutant coverage with pairwise feature diversity as first tiebreak."""
    options = {}
    labels = {}
    for key, y, s, winners, direction, index in _records(panels, objective, tie):
        c = key[1]
        labels[key] = y
        alts, forms, gap, signs = _features(key, y, s, winners, direction, index)
        alts.update({k: _label(v, c, tie) for k, v in forms.items()})
        kills = {
            (name, scope)
            for name, value in alts.items()
            if value is not None and value != y
            for scope in ("global", len(s), signs)
        }
        attrs = (len(s), signs, index, gap, len(winners), y)
        features = set(combinations(enumerate(attrs), 2))
        ranks = {name: i for i, name in enumerate(sorted(s))}
        order = tuple(ranks[k] for k in s)
        options[key] = kills, features, (tuple(s.values()), order, index)
    quota = _quota(labels.values())
    result = []
    covered = set()
    dead = set()
    visits = Counter()
    while sum(quota.values()):

        def priority(key):
            kills, features, order = options[key]
            return -len(kills - dead), -len(features - covered), visits[key[0]], order

        best = min((k for k in options if quota[labels[k]]), key=priority)
        kills, features, _ = options.pop(best)
        result.append(best)
        dead.update(kills)
        covered.update(features)
        visits[best[0]] += 1
        quota[labels[best]] -= 1
    return result
