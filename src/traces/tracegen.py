"""Bounded integer words. No targets or inferred domains. Python standard library."""

from fractions import Fraction
from itertools import combinations, product
from random import Random


def features(word, edges):
    found = {("length", len(word))}
    found.update(("position", i, x) for i, x in enumerate(word))
    found.update(("transition", x, y) for x, y in zip(word, word[1:]))
    if word:
        for index in (0, -1):
            if word[index] in edges:
                found.add(("edge", index, word[index]))
        if word[0] in edges and len(set(word)) == 1:
            found.add(("run", word[0]))
    return found


def _distance(a, b):
    return abs(len(a) - len(b)) + sum(x != y for x, y in zip(a, b))


def propose(alphabet, low, high, budget, seed, *, history=(), method="cover"):
    """Return at most budget-len(history) new words. Replan after each real result."""
    if not (
        type(alphabet) in (tuple, list)
        and 1 <= len(alphabet) <= 16
        and all(type(x) is int for x in alphabet)
        and len(set(alphabet)) == len(alphabet)
        and all(type(x) is int for x in (low, high, budget, seed))
        and 0 <= low <= high <= 8
        and 0 <= budget <= 64
        and sum(len(alphabet) ** n for n in range(low, high + 1)) <= 4096
        and type(method) is str
        and method in ("cover", "random", "adaptive")
        and type(history) in (tuple, list)
        and len(history) <= budget
    ):
        raise ValueError("invalid or oversized domain, budget, method or history")
    seen = {}
    for entry in history:
        if type(entry) not in (tuple, list) or len(entry) != 2:
            raise ValueError("expected word and response")
        word, out = entry
        if not (
            type(word) is list
            and low <= len(word) <= high
            and all(type(x) is int and x in alphabet for x in word)
            and type(out) is int
            and tuple(word) not in seen
        ):
            raise ValueError("invalid or repeated observation")
        seen[tuple(word)] = out
    pool = [w for n in range(low, high + 1) for w in product(sorted(alphabet), repeat=n)]
    if method == "random":
        Random(seed).shuffle(pool)
        return [list(w) for w in pool if w not in seen][: budget - len(seen)]

    edges = (min(alphabet), max(alphabet))
    fs = {w: features(w, edges) for w in pool}
    used = set()
    for w in seen:
        used.update(fs.pop(w))
    focus = None
    if method == "adaptive" and len(set(seen.values())) > 1:
        focus = max(
            combinations(seen, 2),
            key=lambda p: Fraction(abs(seen[p[0]] - seen[p[1]]), _distance(*p)),
        )
    result = []
    while fs and len(seen) + len(result) < budget:

        def priority(w):
            new = fs[w] - used
            # Both extremes and every possible length before marginal feature gain.
            gain = (
                len(w) if any(f[0] == "run" for f in new) else 0,
                ("length", len(w)) in new,
                len(new),
            )
            if focus and len(seen) + len(result) >= (budget + 1) // 2:
                return (-max(_distance(w, a) for a in focus), gain)
            return (0, gain)

        chosen = max(fs, key=priority)
        used.update(fs.pop(chosen))
        result.append(list(chosen))
    return result
