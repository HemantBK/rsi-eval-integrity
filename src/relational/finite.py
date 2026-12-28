"""Development exhaustiveness check. Does the task-specific search have any detection headroom?"""

from itertools import permutations, product
from collections import Counter
import sqlite3
from . import tables as i, relation as r
from .tables import fixed
from .baseline import make


def signed(w, n):
    for positions in permutations(range(1, w + 1), n):
        for dirs in product((1, -1), repeat=n):
            yield [p * d for p, d in zip(positions, dirs, strict=True)]


def valid_pairwise(required, full, distinct):
    # Enumerate all coordinate comparisons, without using the proposed signed-prefix shortcut.
    # A pair sorted by the candidate cannot fall in the opposite strict reference order.
    if distinct:
        return False

    def relation(deltas, order):
        return next(
            (deltas[abs(k) - 1] * (1 if k > 0 else -1) for k in order if deltas[abs(k) - 1]), 0
        )

    return all(
        relation(ds, full) >= 0 or relation(ds, required) <= 0
        for ds in product((-1, 0, 1), repeat=len(full))
    )


def counts():
    total = Counter()
    methods = {n: Counter() for n in ["fixed", "reference", "tailored", "random", "static"]}
    for w in [2, 3]:
        cols = list("pqr"[:w])
        for n in range(w + 1):
            for order in signed(w, n):
                task = dict(
                    rows=[[(x + 1) * (y + 1) + 10 for x in range(w)] for y in range(3)],
                    order=order,
                    candidate=[],
                    distinct=False,
                )
                plan = i.design(
                    dict(reference=r.speak(task), columns=cols, rows=task["rows"]), fixed
                )
                assert plan["keys"] == order
                total["references"] += 1
                for full in signed(w, w):
                    for flag in (False, True):
                        gt = valid_pairwise(order, full, flag)
                        total["legal" if gt else "invalid"] += 1
                        t = dict(plan["tables"], tailored=make(w, order, full, flag))
                        for m, stats in methods.items():
                            if m == "static":
                                ok = i.law(order, full, flag)
                            else:
                                rows = t[m]
                                q = dict(rows=rows, order=order, candidate=full, distinct=flag)
                                # Derive ordering from the actual statement and submit it to SQLite.
                                facts = r.reference(q)
                                ok = facts["predictions"]["contract"]
                                stats["row_cost"] += len(rows)
                            stats[
                                "correct"
                                if ok == gt
                                else ("false_accept" if ok else "false_reject")
                            ] += 1
                            stats["valid_preserved"] += int(gt and ok)
                            stats["faults_exposed"] += int(not gt and not ok)
    return dict(
        population=total,
        methods=methods,
        sqlite=sqlite3.sqlite_version,
        assistance="Known finite grammar and table-generating algorithms",
    )
