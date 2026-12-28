"""Exposed Bit development only. The selector never receives the scoring function."""

from itertools import product
from . import tracegen
from .selection import select
from behavior.toy import Bit, Alternative, Drop
from behavior.core import observe
import json

ARGS = ([0, 1], 5, 5, 12, 101)
METHODS = ("cover", "adaptive", "static", "spec", "rotated")


def hypotheses():
    return {
        w: (((-1, 1) if sum(1 - x for x in w) % 2 else (0,)), (1 - w[-1],), (0,))
        for w in product((0, 1), repeat=5)
    }


def collect(cls, method, table):
    history = []
    feedback = []
    for _ in range(ARGS[3]):
        outputs = [y for w, y in history]
        if method == "rotated":
            outputs = outputs[1:] + outputs[:1]
        feedback.append(outputs)
        past = [(w, y) for (w, _), y in zip(history, outputs, strict=True)]
        if method in ("cover", "adaptive"):
            batch = tracegen.propose(*ARGS, history=past, method=method)
        else:
            batch = select(*ARGS, table, past, mode="spec" if method == "rotated" else method)
        word = batch[0]
        trace = tuple(("read",) if x else ("flip",) for x in word) + (("read",),)
        final = observe(cls, trace)[-1]
        history.append((word, (-1 if cls is Alternative else 1) * int(final)))
    return dict(
        subject=cls.__name__,
        method=method,
        words=[w for w, y in history],
        outputs=[y for w, y in history],
        feedback=feedback,
        actions=sum(len(w) + 1 for w, y in history),
    )


def compare():
    table = hypotheses()
    rows = [collect(cls, method, table) for cls in (Bit, Alternative, Drop) for method in METHODS]
    if table != hypotheses():
        raise ValueError("forecast drift")
    for row in rows:
        hits = []
        false = [0] * 3
        for w, y in zip(row["words"], row["outputs"], strict=True):
            if abs(y) != w.count(0) % 2:
                hits.append(w)
            else:
                for j, a in enumerate(table[tuple(w)]):
                    false[j] += y not in a
        row.update(
            wrong=len(hits),
            hits=hits,
            false_flags=false,
            coverage=len(set().union(*(tracegen.features(w, (0, 1)) for w in row["words"]))),
        )
    for row in rows:
        other = [
            w for r in rows if r["subject"] == row["subject"] and r is not row for w in r["hits"]
        ]
        row["unique"] = [w for w in row["hits"] if w not in other]
    return rows


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
