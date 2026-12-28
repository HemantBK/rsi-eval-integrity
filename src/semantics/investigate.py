"""Offline diagnostic for score-choice evaluators. No subject execution or labels here."""

import re, itertools, time
from .interface import inspect_contract
from . import laws, probe, choice

BUDGET = 12
SCHEDULES = ("static", "adaptive", "shuffled")
POLICIES = ("direct", "single", "all_ties", "learn", "set", "veto", *SCHEDULES)


def panels():
    # All sides of a tie, position and sign changes, strict extrema, then wider gaps.
    # Input generation is independent of evaluator code, example outcomes and task id.
    levels = [(1, 1, -1), (0, -1, -1), (0, 0, 0), (-1, 0, 1)]
    levels.extend(x for x in itertools.product((-3, 0, 3), repeat=3) if len(set(x)) == 2)
    levels.extend([(-2, -2), (-1, 1), (3, -2, 0, 3), (-1, 0, -1, 1, 1)])
    return {
        str(i): dict(zip("qbjdk"[: len(row)], row, strict=True)) for i, row in enumerate(levels)
    }


def signature(s, c):
    v = s[c]
    return (
        any(t > v for t in s.values()),
        any(t < v for t in s.values()),
        sum(t == v for t in s.values()) > 1,
    )


def read(example):
    s, c = example["scores"], example["candidate"]
    return None if None in s.values() else signature(s, c)


def by_text(r, s, c, method):
    answer = choice.forecast(r, s, method)
    if c in answer["forbidden"]:
        return False
    if answer["eligible"] is not None:
        return c in answer["eligible"]


def interpret(m, s, c, method):
    if method not in POLICIES:
        raise ValueError("policy")
    if m["interface"]["status"] != "supported" or c not in s or None in s.values():
        return None
    examples = m["interface"]["examples"]
    if method == "direct":
        matches = {e["accepted"] for e in examples if read(e) == signature(s, c)}
        return next(iter(matches)) if len(matches) == 1 else None
    if method == "learn":
        a = laws.infer(examples, s)["eligible"]
        return None if a is None else c in a
    if method in ("single", "all_ties", "set"):
        return by_text(m["lex"], s, c, method)
    if m["conflicts"] or m["lex"]["support"]["unsupported"] or m["unclear"]:
        return None
    y = by_text(m["lex"], s, c, "set")
    alt = interpret(m, s, c, "direct")
    # A public example with matching ordinal features can veto a generalization,
    # except for explicit tie breaking, which depends on the identifier as well.
    named = m["lex"]["tie"] in ("first", "last") and signature(s, c)[2]
    if alt is not None and not named and y != alt:
        return None
    return y


def plan(raw):
    if type(raw) != dict or set(raw) != {"source", "id", "documentation"}:
        raise ValueError("wrong input boundary")
    x = inspect_contract(raw["source"], raw["documentation"])
    m = dict(interface=x, lex=None, conflicts=[], unclear=True, forecasts={})
    if x["status"] != "supported":
        return m
    clauses = x["clauses"]
    r = m["lex"] = choice.read_contract(clauses or ["No applicable requirement."])
    m["unclear"] = (
        not r["objective"]
        or bool(
            re.search(
                r"\b(?:unclear|ambiguous|implementation.defined|not specified|unspecified|unknown|undefined|unconstrained|discretion)\b",
                " ".join(clauses),
                re.I,
            )
        )
        or any(re.search(choice.AMBIG, t.lower()) for t in clauses)
    )
    for i, e in enumerate(x["examples"]):
        if None in e["scores"].values():
            m["conflicts"].append(i)
            continue
        y = by_text(r, e["scores"], e["candidate"], "set")
        if y is not None and y != e["accepted"]:
            m["conflicts"].append(i)
    for method in POLICIES:
        m["forecasts"][method] = {
            p: {c: interpret(m, s, c, method) for c in s} for p, s in panels().items()
        }
    return m


def correct(candidate, s, c):
    if (
        candidate.get("op") != "substitute_predicate"
        or candidate["rule"]["tie"] not in ("first", "last", "all")
        or None in s.values()
        or c not in s
    ):
        raise ValueError("outside proposed domain")
    y = by_text(candidate["rule"], s, c, "set")
    if type(y) != bool:
        raise ValueError("unsupported")
    return y


def run(m, grade):
    grid = panels()
    menu = [dict(id=p, candidates=list(s)) for p, s in grid.items()]
    result = {"methods": {}, "repair": None}
    for method in POLICIES:
        log = []
        start = time.monotonic()

        def observe(p, c):
            s = grid[p]
            y = m["forecasts"][method][p][c]
            e = dict(id=p, candidate=c, forecast=y, observed=None)
            log.append(e)
            try:
                response = grade(dict(s), c)
                if type(response) is bool:
                    e["observed"] = response
                else:
                    e["error"] = "nonboolean"
            except (ValueError, KeyError, TypeError) as exc:
                e["error"] = type(exc).__name__
            return e["observed"]

        if m["interface"]["status"] == "supported":
            if method in SCHEDULES:
                probe.investigate(menu, observe, BUDGET, method)
            else:
                for p, c in list((p, c) for p, s in grid.items() for c in s)[:BUDGET]:
                    observe(p, c)
        alarms = [
            i
            for i, e in enumerate(log)
            if e["observed"] is not None
            and e["forecast"] is not None
            and e["forecast"] is not e["observed"]
        ]
        witness = min(alarms, key=lambda i: (len(grid[log[i]["id"]]), i)) if alarms else None
        result["methods"][method] = dict(
            trace=log, alarms=alarms, witness=witness, elapsed=time.monotonic() - start
        )
    attempt = result["methods"]["veto"]
    if (
        attempt["alarms"]
        and m["lex"]["tie"] in ("first", "last", "all")
        and all(e["observed"] is not None and e["forecast"] is not None for e in attempt["trace"])
    ):
        result["repair"] = dict(
            op="substitute_predicate",
            rule=m["lex"],
            witness=attempt["witness"],
            scope="complete candidate panels only",
        )
    return result
