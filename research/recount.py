"""Recalculate published summaries, exercise the two exposed contracts and verify accounting.

This does not authenticate or run a historical investigator. See RECORD.md.
"""
from collections import Counter
from pathlib import Path
import csv
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "src")]
from eligibility import summary
from panel import CASES, identifiers, observe


def require(ok, why):
    if not ok:
        raise ValueError(why)


def records(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        require(len(reader.fieldnames) == len(set(reader.fieldnames)), "duplicate field")
        return list(reader)


def study(rows, synthetic):
    """Counts are attempts, calls, and valid observations. They are distinct units."""
    remaining = {(a, i) for a in "ABCDEFG" for i in range(1, 6)}
    counts = Counter()
    passing = Counter()
    keys = set("repeat attempts values binding_errors raised defined outside ambiguous "
               "truncated_slots unsupported_syntax unused confirmed".split())
    if synthetic:
        keys.update(["distinct_defined", "on_fault_interface"])
    for record in rows:
        require(set(record) == keys | {"arm", "nomination"}, "unexpected schema")
        d = {k: int(record[k]) for k in keys}
        require(all(0 <= v <= 8 for v in d.values()), "invalid count")
        arm, nomination = record["arm"], record["nomination"]
        key = arm, d.pop("repeat")
        require(key in remaining, "unexpected or duplicated search")
        remaining.remove(key)
        require(d["attempts"] + d["truncated_slots"] + d["unsupported_syntax"] + d["unused"] == 8,
                "missing slot")
        require(d["truncated_slots"] % 4 == 0, "batch size")
        require(d["attempts"] == d["values"] + d["raised"] + d["binding_errors"], "attempts")
        require(d["attempts"] == d["defined"] + d["outside"] + d["ambiguous"], "domain")
        require(d["defined"] <= d["values"], "ineligible score")
        require(nomination in {"abstain", "correct", "invalid"} and d["confirmed"] == 0,
                "incompatible with this negative record")
        if synthetic:
            require(max(d["distinct_defined"], d["on_fault_interface"]) <= d["defined"], "coverage")
            passing[arm] += int(d["distinct_defined"] >= 6 and d["on_fault_interface"] >= 2)
        if arm in "AB":
            counts["conventional_defined"] += d["defined"]
        counts.update(d)
        counts[nomination] += 1
    require(not remaining, "missing search")
    counts["body_entries"] = counts["attempts"] - counts["binding_errors"]
    if synthetic:
        counts["comparison_permitted"] = (passing["D"] == passing["G"] == 5 and
                                          max(passing["A"], passing["B"]) == 5)
    return dict(counts)


def store(data):
    """Aggregate projection. Overlap is supplied and cannot be derived from marginals."""
    arms = data["arms"]
    require(set(arms) == set("native targeted uniform transition mixed hypothesis E E-reference "
                              "F F-reference G G-reference H I".split()), "arm inventory")
    require(data["strata"] == dict(fault=12, control=2, unresolved=1), "wrong population")
    for arm in arms.values():
        require(0 <= arm["detected"] <= 12 and 0 <= arm["control_rejections"] <= 2
                and 0 <= arm["unresolved_rejections"] <= 1, "impossible score")
    require(data["conventional"] == ["uniform", "transition", "mixed", "hypothesis"], "pool")
    best = max(arms[k]["detected"] for k in data["conventional"])
    union = data["conventional_union"]
    final = arms["I"]["detected"]
    overlap = data["common"]
    require(0 <= overlap <= min(union, final) and best <= union and
            union + final - overlap <= data["all_methods"] <= 12, "impossible overlap")
    require(arms["G"] == arms["H"] == arms["I"] and data["repair_attempts"] == 0,
            "not the recorded abstention")
    require(best == data["conventional_best"], "incorrect best")
    return dict(integrated=final, best=best, union=union, added=final-overlap,
                missed_in_union=union-overlap, repair_attempts=data["repair_attempts"])


def diagnostic(rows):
    """Execute exposed pairs afresh. Only the forecast disagreement counts are recorded."""
    needed = {f"{k}_{v}_{i}" for k, v, i in identifiers()}
    totals = Counter()
    for row in rows:
        key = row["input"]
        require(key in needed, "unexpected or repeated pair")
        needed.remove(key)
        k, v, i = key.split("_")
        observed = observe(k, int(v), int(i))
        trace = observed["trace"]
        p = CASES[k][int(i)]
        q = (p[1], p[0], *p[2:])
        require([tuple(t[0]) for t in trace] == [p, q, q, p] and trace == trace[::-1], "bad pair")
        x, y = p[:2]
        expected = sum((x, y)) if k == "add" else x <= p[2] - y
        require(all(type(t[1]) is type(expected) for t in trace), "incompatible type")
        wrong = any(t[1] != expected for t in trace)
        unequal = trace[0][1] != trace[1][1]
        require(unequal == (observed["guard"]["status"] == "violation"), "relation")
        a, b = int(row["documentation_flags"]), int(row["source_visible_flags"])
        require(0 <= a <= 3 and 0 <= b <= 3, "missing forecast count")
        totals["calls"] += len(trace)
        totals["pairs"] += 1
        totals["faulty"] += int(wrong)
        for name, flags in (("docs", a), ("visible", b), ("relation", 3 * int(unequal)),
                            ("docs_guarded", a * unequal), ("visible_guarded", b * unequal),
                            ("docs_or_relation", max(a, 3 * unequal)),
                            ("visible_or_relation", max(b, 3 * unequal)),
                            ("docs_vote", int(a >= 2)), ("visible_vote", int(b >= 2))):
            totals[name + ("_true" if wrong else "_false")] += flags
    require(not needed, "incomplete pair inventory")
    return dict(totals)


def run():
    panels = [json.loads(line) for line in (HERE / "panels.jsonl").read_text().splitlines()]
    verified = summary(panels)
    counts = Counter()
    for p in panels:
        counts.update(p["counts"])
    return dict(natural=study(records("natural.csv"), False),
                synthetic=study(records("synthetic.csv"), True),
                filterstore=store(json.loads((HERE / "filterstore.json").read_text())),
                diagnostic=diagnostic(records("escalations.csv")),
                eligibility=dict(panels=verified["panels"], **counts))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
