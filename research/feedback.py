"""Recount archived comparisons, replay four-query plans and test finite repairs.

This script does not call a model, load an external suite or install edits.
The archive contains signed first decisions, equality-preserving numerical
responses and public finite premises. The three evidence levels differ.
"""

import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from integrity import clarification as rules
from integrity.finite import POINTS, predicate
from semantics import planner

PIN = "e877bb16b1bfd3bf0a3b5c2b5060f2d6608297a1a0cbe2abea2c164109420b49"
PANELS = {
    "policy": ("branch", {"N": 24, "T": 24}, 12),
    "arrays": ("direct", {"A": 10, "P": 10, "U": 10}, 12),
    "suite": ("direct", {"H": 6, "B": 6}, 12),
    "finite": ("direct", dict.fromkeys("ABCD", 5), 24),
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(path=HERE / "feedback.json"):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == PIN, "unexpected development archive")
    return json.loads(data)


def summarize(methods, rows, primary):
    """One matched unit per row. Firsts are one-based, negative if unjustified."""
    index = methods.index(primary)
    out = {}
    for j, method in enumerate(methods):
        s = Counter(
            dict.fromkeys(
                (
                    "hits",
                    "missed",
                    "silent",
                    "unsupported",
                    "clean_flags",
                    "cost",
                    "primary_only",
                    "other_only",
                    "earlier_order",
                    "on_decision",
                    "wins_earlier",
                    "wins_on_decision",
                ),
                0,
            )
        )
        for _, fault, cost, steps, divergence in rows:
            hit = steps[j] > 0
            other = steps[index] > 0
            require(
                fault or not (hit or other), "supported accusation on a clean subject"
            )
            s.update(
                hits=hit,
                missed=fault and not hit,
                silent=not steps[j],
                unsupported=steps[j] < 0,
                clean_flags=not fault and bool(steps[j]),
                cost=cost,
                primary_only=other and not hit,
                other_only=hit and not other,
            )
            # A query differing on the deciding action can still use earlier feedback.
            end = min((abs(n) for n in (steps[j], steps[index]) if n), default=None)
            change = divergence[j]
            if change and end:
                s["earlier_order"] += change < end
                s["on_decision"] += change == end
                if other and not hit:
                    s["wins_earlier"] += change < end
                    s["wins_on_decision"] += change == end
        out[method] = dict(s)
    return dict(
        subjects=len(rows),
        faults=sum(r[1] for r in rows),
        methods=out,
        families={
            k: {
                m: sum(s[j] > 0 for g, f, c, s, d in rows if g == k)
                for j, m in enumerate(methods)
            }
            for k in sorted({g for g, *_ in rows})
        },
    )


def archive(name, panel):
    simple, sizes, limit = PANELS[name]
    methods = panel["methods"]
    require(
        len(set(methods)) == len(methods)
        and {simple, "adaptive", "masked"} <= set(methods),
        "method roster",
    )
    require(Counter(r[0] for r in panel["rows"]) == sizes, "incomplete panel")
    rows = []
    for family, kind, cost, steps, change in panel["rows"]:
        require(
            type(cost) is int
            and cost >= limit
            and len(steps) == len(change) == len(methods),
            "unpaired row",
        )
        require(
            all(type(s) is int and abs(s) <= limit for s in steps)
            and all(type(x) is int and 0 <= x <= limit for x in change)
            and change[methods.index("adaptive")] == 0,
            "invalid step",
        )
        rows.append((family, kind not in ("clean", "lawful"), cost, steps, change))
    return summarize(methods, rows, "adaptive")


def shortest(table, observations, fixed=True):
    """Independent check by enumerating subsets of chronological observations."""
    for size in range(1, len(observations) + 1 if fixed else 2):
        for choice in combinations(range(len(observations)), size):
            if not any(
                all(p[observations[j][0]] == observations[j][1] for j in choice)
                for p in table
            ):
                return list(choice)
    return None


def decode(s):
    require(len(s) == 12 and set(s) <= set("01234567x"), "invalid response vector")
    return tuple(-1 if x == "x" else int(x) for x in s)


def replay(encoded):
    methods = planner.METHODS
    rows = []
    witnesses = Counter()
    kinds = Counter()
    traces = []
    for family, panel in encoded.items():
        table = tuple(map(decode, panel["profiles"]))
        require(
            len(panel["subjects"]) == 24 and all(-1 not in r for r in table),
            "incomplete profiles",
        )
        for vector in panel["subjects"]:
            answers = decode(vector)
            kind = (
                "lawful" if answers in table else "point" if -1 in answers else "joint"
            )
            kinds[kind] += 1
            steps = []
            orders = []
            proof = None
            # Investigation receives the table and a callable, never the classification.
            for method in methods:
                history = []

                def observe(i, history=history, answers=answers):
                    require(
                        0 <= i < 12 and i not in dict(history) and len(history) < 4,
                        "budget",
                    )
                    history.append((i, answers[i]))
                    return answers[i]

                log = planner.investigate(table, method, observe)
                require(len(history) == 4, "incomplete schedule")
                first = next(
                    (
                        k
                        for k in range(1, 5)
                        if shortest(table, history[:k]) is not None
                    ),
                    0,
                )
                cert = shortest(table, history[:first]) if first else None
                require(
                    log["first"] == (first - 1 if first else None)
                    and log["witness"] == cert,
                    "witness",
                )
                require(
                    log["discretion"] == shortest(table, history, False), "discretion"
                )
                if method == "joint" and cert is not None:
                    witnesses[len(cert)] += 1
                    proof = [history[j] for j in cert]
                orders.append([i for i, _ in history])
                steps.append(first)
            divergence = [
                next(
                    (
                        i
                        for i, (x, y) in enumerate(zip(orders[0], z, strict=True), 1)
                        if x != y
                    ),
                    0,
                )
                for z in orders
            ]
            rows.append((family, kind != "lawful", 4, steps, divergence))
            traces.append(
                dict(
                    family=family,
                    kind=kind,
                    steps=steps,
                    divergence=divergence,
                    joint_witness=proof,
                )
            )
    return dict(
        summarize(methods, rows, "joint"),
        kinds=kinds,
        witness_sizes=witnesses,
        arm_order=methods,
        subjects_detail=traces,
    )


def reference(card, question, answer):
    """Independently check that positive and negative closures partition the cube."""
    features = list(map(predicate, card["atoms"]))

    def key(p):
        return frozenset(i for i, test in enumerate(features) if test(p))

    constraints = [(key(tuple(r[:3]) + (0,)), r[3]) for r in card["examples"]]
    constraints.append((key(question + (0,)), answer))
    universe = {frozenset(k) for n in range(4) for k in combinations(range(3), n)}
    yes = {a for a in universe if any(y and b <= a for b, y in constraints)}
    no = {a for a in universe if any(not y and a <= b for b, y in constraints)}
    require(not (yes & no) and yes | no == universe, "unresolved law")
    return tuple(key(p) in yes for p in POINTS)


def repairs(pairs):
    """Vary both possible clarifications on the same unmodified search trace."""
    stats = {
        m: Counter(
            dict.fromkeys(
                (
                    "actions",
                    "exact",
                    "source_exact",
                    "remaining",
                    "introduced",
                    "corrected",
                    "alternative_loss",
                ),
                0,
            )
        )
        for m in rules.METHODS
    }
    for pair in pairs:
        card = pair["card"]
        q = rules.question(card)
        sources = pair["programs"]
        require(len(sources) == len(set(sources)) == 3, "source pairing")
        traces = [rules.investigate(card, predicate(s)) for s in sources]
        truths = {b: reference(card, q, b) for b in (False, True)}
        for source, trace in zip(sources, traces, strict=True):
            require(trace["first"] is not None, "missing contradiction")
            point = tuple(trace["rows"][trace["first"]]["x"])
            before = tuple(map(predicate(source), POINTS))
            i = POINTS.index(point)
            require(
                all(t[i] != before[i] for t in truths.values()), "unlicensed witness"
            )
            for answer, truth in truths.items():
                count = Counter(
                    p[:2]
                    for p, ok in zip(POINTS, truth, strict=True)
                    if ok and p[3] == 0
                )
                for method, s in stats.items():
                    a = rules.propose(
                        card,
                        source,
                        point,
                        method,
                        None if method == "masked" else answer,
                    )
                    changed = set(a["changes"])
                    after = tuple(x ^ (j in changed) for j, x in enumerate(before))
                    if a["kind"] == "source":
                        require(
                            tuple(map(predicate(a["expr"]), POINTS)) == after,
                            "source disagreement",
                        )
                    s.update(
                        actions=a["kind"] != "none",
                        exact=after == truth,
                        source_exact=a["kind"] == "source" and after == truth,
                    )
                    for p, old, new, law in zip(
                        POINTS, before, after, truth, strict=True
                    ):
                        s["remaining"] += new != law
                        s["corrected"] += old != law and new == law
                        s["introduced"] += old == law and new != law
                        s["alternative_loss"] += (
                            old and law and not new and count[p[:2]] > 1
                        )
    return stats


def retrospective(panel):
    patterns = panel["patterns"]
    require(
        sum(patterns.values()) == 96
        and all(len(a) == 5 and set(a) <= set("+pr") for a in patterns),
        "retrospective counts",
    )
    return {
        m: {s: sum(v for a, v in patterns.items() if a[i] == s) for s in "+pr"}
        for i, m in enumerate(panel["methods"])
    }


def run():
    data = load()
    require(
        set(data["archive"]) == set(PANELS)
        and len(data["repairs"]) == 2
        and set(data["settings"]) == {"rounding", "quantiles"},
        "panel inventory",
    )
    return dict(
        archived={k: archive(k, v) for k, v in data["archive"].items()},
        retrospective=retrospective(data["retrospective"]),
        settings=replay(data["settings"]),
        base_repairs=repairs(data["repairs"]),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--json", action="store_true")
    args = cli.parse_args()
    report = run()
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(
            "Archive   supported firsts   adaptive / conventional   adaptive-only / other-only"
        )
        for k, p in report["archived"].items():
            methods = p["methods"]
            baseline = PANELS[k][0]
            other = methods[baseline]
            print(
                f"{k:10} {methods['adaptive']['hits']:2} / {other['hits']:2} of {p['faults']:2} faults   {other['primary_only']} / {other['other_only']} vs {baseline}"
            )
        print("Rank replay   supported firsts out of", report["settings"]["faults"])
        print(
            "   ".join(
                f"{m} {s['hits']}" for m, s in report["settings"]["methods"].items()
            )
        )
        print(
            "Shortest joint witnesses by size",
            dict(sorted(report["settings"]["witness_sizes"].items())),
        )
        print(
            "Finite base   exact behavior / exact source edits (out of 12) / new errors"
        )
        for method, s in report["base_repairs"].items():
            print(
                f"{method:10} {s['exact']:2} / {s['source_exact']:2} / {s['introduced']:4}"
            )
        print(
            "Table overlays are ineligible as source repairs. Extension and restoration checks are historical."
        )
