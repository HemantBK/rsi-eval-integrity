"""Rank a bounded batch using only caller-supplied forecasts and earlier responses."""

from itertools import combinations
from . import tracegen


def _check(table, alphabet, low, high):
    if type(table) is not dict:
        raise ValueError("expected forecast dictionary")
    width = None
    for w, row in table.items():
        if not (
            type(w) is tuple
            and low <= len(w) <= high
            and all(type(x) is int and x in alphabet for x in w)
            and type(row) is tuple
            and len(row) <= 3
            and width in (None, len(row))
        ):
            raise ValueError("invalid word or hypothesis roster")
        width = len(row)
        for a in row:
            if a is not None and not (
                type(a) is tuple
                and len(a) in (1, 2)
                and all(type(v) is int for v in a)
                and tuple(sorted(set(a))) == a
            ):
                raise ValueError("invalid allowed set")


def select(alphabet, low, high, budget, seed, forecasts, history, *, mode):
    """Return remaining words. Reinvoke on actual history to adapt between calls."""
    if type(history) is not list or type(mode) is not str or mode not in ("spec", "static"):
        raise ValueError("invalid mode or history")
    fixed = tracegen.propose(alphabet, low, high, budget, seed, history=history, method="cover")
    _check(forecasts, alphabet, low, high)
    half = (budget + 1) // 2
    prefix = fixed[: max(0, half - len(history))]
    used = {tuple(w) for w, y in history}.union(map(tuple, prefix))
    anchors = []
    if mode == "spec":
        for w, y in history:
            for j, allowed in enumerate(forecasts.get(tuple(w), ())):
                if allowed is not None and y not in allowed:
                    anchors.append((tuple(w), j))

    def priority(w):
        row = forecasts[w]
        distance = min(
            (tracegen._distance(w, p) for p, j in anchors if row[j] is not None), default=high + 1
        )
        pairs = [(a, b) for a, b in combinations(row, 2) if a and b and a != b]
        return high + 1 - distance, sum(set(a).isdisjoint(b) for a, b in pairs), len(pairs)

    order = {tuple(w): i for i, w in enumerate(fixed)}

    def rank(w):
        return tuple(-x for x in priority(w)) + (order.get(w, budget), len(w), w)

    ranked = iter(sorted((w for w in forecasts if w not in used and any(priority(w))), key=rank))
    while len(prefix) < len(fixed):
        slot = len(history) + len(prefix) - half
        pick = next((w for w in ranked if w not in used), None) if slot % 2 == 0 else None
        if pick is None:
            pick = next(tuple(w) for w in fixed if tuple(w) not in used)
        prefix.append(list(pick))
        used.add(pick)
    return prefix
