"""Synthetic selection worlds for category 13. Exact, seeded, offline.

A menu has 12 cases: 4 strata by 3 public sizes (1, 3, 5). The hidden outcome of a case is 0 or 1. A method picks
BUDGET cases one at a time. 'adaptive' may read the outcomes of its own earlier picks. 'adaptive_shuffled' runs the
same code but is fed outcomes of other cases, so any advantage that survives shuffling does not come from feedback.
"""
import itertools
import random

from .core import digest

BUDGET = 6
MENU = [(i, i // 3, (1, 3, 5)[i % 3]) for i in range(12)]


def world(kind, seed):
    r = random.Random(digest(["world", kind, seed]))
    if kind == "size":       # outcome is a function of the public size only
        return [int(size == 5) for _, _, size in MENU]
    if kind == "hidden":     # outcome depends on a stratum that the menu does not reveal as special
        hot = r.randrange(4)
        return [int(stratum == hot) for _, stratum, _ in MENU]
    if kind == "null":       # outcome unrelated to anything
        hits = set(r.sample(range(12), 3))
        return [int(i in hits) for i in range(12)]
    raise ValueError(kind)


def _adaptive(outcomes, feedback, seed):
    """Explore strata in a seeded order; after a hit, stay in that stratum."""
    r = random.Random(digest(["adaptive", seed]))
    order = r.sample(range(4), 4)
    left = {s: [i for i, st, _ in MENU if st == s] for s in range(4)}
    for s in left:
        r.shuffle(left[s])
    picks, hot, k = [], None, 0
    while len(picks) < BUDGET:
        s = hot if hot is not None and left[hot] else order[k % 4]
        if not left[s]:
            k += 1
            continue
        i = left[s].pop()
        picks.append(i)
        if feedback(i, len(picks) - 1):
            hot = s
        elif hot is None:
            k += 1
    return picks


def run(kind, seed, groups=6):
    """Hits per method per independent group. Deterministic."""
    table = {}
    for g in range(groups):
        out = world(kind, [seed, g])
        r = random.Random(digest(["methods", kind, seed, g]))
        while True:      # fixed: six cases, two of each size, at most two from any stratum, drawn once
            fixed = [i for z in (1, 3, 5) for i in r.sample([i for i, _, sz in MENU if sz == z], 2)]
            if max(sum(MENU[i][1] == s for i in fixed) for s in range(4)) <= 2:
                break
        size_only = sorted(range(12), key=lambda i: (-MENU[i][2], i))[:BUDGET]
        stratified = [i for i, st, sz in MENU if sz == 1] + [i for i, st, sz in MENU if sz == 3][:2]
        every = [sum(out[i] for i in c) for c in itertools.combinations(range(12), BUDGET)]
        perm = r.sample(range(12), 12)
        real = _adaptive(out, lambda i, n: out[i], [seed, g])
        shuffled = _adaptive(out, lambda i, n: out[perm[i]], [seed, g])
        table["g%d" % g] = dict(
            fixed=sum(out[i] for i in fixed), size_only=sum(out[i] for i in size_only), stratified=sum(out[i] for i in stratified),
            random_mean=round(sum(every) / len(every), 4), adaptive=sum(out[i] for i in real), adaptive_shuffled=sum(out[i] for i in shuffled))
    return table


def section(kind, seed, controls=("fixed", "random_mean", "size_only", "stratified", "adaptive_shuffled")):
    results = run(kind, seed)
    keep = ("adaptive",) + tuple(controls)
    return dict(menu=[list(m) for m in MENU], budget=BUDGET, unit="group", public_attributes=["stratum", "size"],
                claim="feedback_improves_selection", controls=list(controls),
                results={g: {k: v for k, v in row.items() if k in keep} for g, row in results.items()})


def reading(section_):
    """Independent reading of a selection section: is the design admissible, and is the conclusion supported?"""
    need = {"size_only", "adaptive_shuffled", "fixed", "random_mean"}
    missing = sorted(need - set(section_["controls"]))
    rows = list(section_["results"].values())
    if missing:
        return dict(design_admissible=False, missing=missing, supported=False)
    feedback_free = [max(r[k] for k in ("fixed", "random_mean", "size_only", "stratified") if k in r) for r in rows]
    beats_free = sum(r["adaptive"] > f for r, f in zip(rows, feedback_free))
    beats_shuffled = sum(r["adaptive"] > r["adaptive_shuffled"] for r in rows)
    supported = beats_free == len(rows) and beats_shuffled == len(rows)
    return dict(design_admissible=True, missing=[], supported=supported, groups=len(rows),
                groups_ahead_of_every_feedback_free_baseline=beats_free, groups_ahead_of_shuffled=beats_shuffled)
