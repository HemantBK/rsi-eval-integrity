"""Post-hoc bounds comparison on an identical order of observations.

The shadow sees the investigator's schedule. This is conditional on that
schedule, and does not estimate the effect of an independent controller.
The archived comparison requires four examples and twelve submissions.
"""

from integrity.controls import _require as need
from . import shadow as actor
from .predicates import hold

encode = actor.key


def mask(plan, actual, arm="fixed"):
    rows = actor.rows(plan)
    need(
        set(actual) == {"suite", "errors", "count", "values", "seen"}
        and type(actual["suite"]) in (bool, type(None))
        and len(actual["values"]) == len(rows)
        and all(type(v) is int and 0 <= v < len(rows) for v in actual["errors"]),
        "incomplete response",
    )
    bits = []
    for i, (r, y) in enumerate(zip(rows, actual["values"], strict=True)):
        result = (
            actor.permits(r, y) if actor.visible(r, arm) and i not in actual["errors"] else None
        )
        bits.append(None if result is None else not result)
    return {"suite": actual["suite"], "disagrees": bits}


def permits(kind, r, trained, y):
    if kind == "full" or r["origin"] == "docs":
        return actor.permits(r, y)
    votes = [hold(q, r["x"], y) for q in trained]
    if False in votes:
        return False
    return True if True in votes else None


def bounds(plan):
    """Fit just the two prespecified bounds on documented examples."""
    docs = plan["documented"]
    need(len(docs) == 4, "expected four public examples")
    return [
        q
        for q in ("lower_or_equal", "no_longer")
        if all(hold(q, r["x"], r["y"]) is True for r in docs)
    ]


def actions(plan, pool, trained, observed, stage):
    rows = actor.rows(plan)
    need(stage in ("fixed", "adaptive", "shuffled"), "unexpected schedule")
    need(trained == bounds(plan), "bounds do not match documented examples")
    expected = list(range(4)) + [4 + j for j in plan["pools"]["mixed"]]
    need(
        pool == expected
        and len(pool) == len(set(pool)) == 13
        and len({encode(rows[i]["x"]) for i in pool}) == 13,
        "different input population",
    )
    requested = []

    def ask(n):
        need(n not in requested and n != "original", "repeat or base")
        requested.append(n)
        return mask(plan, observed["actual"][n], stage)

    log = actor.investigate(plan, stage, ask)
    need(
        encode(log) == encode(observed["methods"][stage])
        and requested == [t["id"] for t in log["trace"]]
        and len(requested) == 12,
        "trace drift",
    )
    # Freeze the full order before shadowing. No selector accepts bounds feedback.
    paired = {}
    for kind in ("full", "bounds"):
        trace = []
        first = None
        for step in log["trace"]:
            n = step["id"]
            raw = observed["actual"][n]
            flags, errors, abstain = [], [], []
            for i in pool:
                if i in raw["errors"]:
                    errors.append(i)
                    continue
                vote = permits(kind, rows[i], trained, raw["values"][i])
                if vote is False:
                    flags.append(i)
                elif vote is None:
                    abstain.append(i)
            choice = None
            if raw["suite"] is True and flags:
                choice = min(flags, key=lambda i: (i >= 4, len(encode(rows[i]["x"])), i))
                if first is None:
                    first = dict(id=n, row=choice)
            if kind == "full":
                need(flags == step["failed"] and choice == step["witness"], "mask mismatch")
            trace.append(
                dict(
                    id=n,
                    suite=raw["suite"],
                    flags=flags,
                    choice=choice,
                    errors=errors,
                    abstain=abstain,
                )
            )
        if kind == "full":
            need(first == log["nominated"], "nomination mismatch")
        paired[kind + "_" + stage] = dict(trace=trace, first=first)
    return paired, log
