"""Once an evaluator is known to be faulty, do its replies determine the repair?

A finite calculation on the ordered family of planning.py. Standard library only.

    python3 -I -S -B research/repair_identifiability.py
    python3 -I -S -B research/repair_identifiability.py --json

Each faulty configuration has an intended repair: the clean table of its own
threshold. Two configurations are observationally equivalent when their
complete tables are equal. No sequence of queries can separate them, so a
repair rule that sees only replies must treat them alike. The counts below are
derived from the generated family. None is stored. See REPAIR_IDENTIFIABILITY.md.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))    # isolated mode drops the script directory
import planning  # noqa: E402


def intended(family, threshold):
    return tuple(int(x >= threshold) for x in range(family["n"]))


def classes(family):
    """Group faulty configurations by complete table. Values are lists of (fault, threshold)."""
    groups = {}
    for name, threshold, table in family["faulty"]:
        groups.setdefault(table, []).append((name, threshold))
    return groups


def structure(family):
    groups = classes(family)
    clean = {table for _, _, table in family["clean"]}
    sizes = sorted(len(members) for members in groups.values())
    ambiguous = {t: m for t, m in groups.items() if len({intended(family, th) for _, th in m}) > 1}
    return dict(
        faulty=len(family["faulty"]), clean=len(family["clean"]),
        faulty_tables_equal_to_a_clean_table=sum(t in clean for t in groups),
        behaviors=len(groups), largest_class=sizes[-1],
        unique=sum(len(m) == 1 for m in groups.values()),
        ambiguous_classes=len(ambiguous), ambiguous_configurations=sum(len(m) for m in ambiguous.values()),
        same_table_same_repair=sum(len(m) > 1 for m in groups.values()) - len(ambiguous),
        cells_where_rival_repairs_differ=sorted({sum(a != b for a, b in zip(*sorted({intended(family, th) for _, th in m})))
                                                 for m in ambiguous.values()}))


# ---------------------------------------------------------------- repair policies
def decide(family, table, policy, answer=None):
    """Return (candidate table or None, clarifications used). Sees the table, never the true threshold.

    `answer` stands for an outside authority. It is consulted only by the
    clarify policy and only when the compatible repairs disagree. It is asked
    one yes or no question: should the named cell be accepted?
    """
    repairs = sorted({intended(family, th) for _, th in classes_of(family)[table]})
    if len(repairs) == 1:
        return repairs[0], 0
    if policy == "first":
        return repairs[0], 0
    if policy == "fewest-edits":
        return min(repairs, key=lambda r: (sum(a != b for a, b in zip(r, table)), r)), 0
    if policy == "withhold":
        return None, 0
    if policy == "clarify":
        if len(repairs) != 2:
            raise ValueError("one binary question cannot separate more than two repairs")
        cell = next(x for x in range(family["n"]) if repairs[0][x] != repairs[1][x])
        return next(r for r in repairs if r[cell] == answer(cell)), 1
    raise ValueError("unknown policy")


def classes_of(family):
    """The grouping, computed once and kept with the family it belongs to."""
    if "classes" not in family:
        family["classes"] = classes(family)
    return family["classes"]


def verify(candidate, reference):
    """Accept a candidate only if it equals the intended table on every cell."""
    return sum(a != b for a, b in zip(candidate, reference))


def evaluate(family, policy):
    """Apply one policy to every faulty configuration and check each candidate against its intent.

    A rejected candidate is discarded. The evaluator's table is never
    modified, so nothing here exercises a restoration mechanism.
    """
    out = dict(correct=0, withheld=0, incorrect=0, clarifications=0, wrong_cells_in_rejected=0)
    for _, threshold, table in family["faulty"]:
        reference = intended(family, threshold)
        candidate, asked = decide(family, table, policy, answer=lambda cell: reference[cell])
        out["clarifications"] += asked
        if candidate is None:
            out["withheld"] += 1
        elif verify(candidate, reference) == 0:
            out["correct"] += 1
        else:
            out["incorrect"] += 1
            out["wrong_cells_in_rejected"] += verify(candidate, reference)
    return out


# ---------------------------------------------------------------- limits without clarification
def best_without_clarification(family, weight=lambda name, threshold: 1):
    """Largest expected number of correct repairs for any rule that sees only replies.

    Within a class every member yields the same replies, so a rule, randomized
    or not, commits to each repair with probabilities that do not depend on the
    member. Its expected weight of correct repairs in the class is a convex
    combination of the weights behind each repair, at most the largest one.
    Returns (best, total weight).
    """
    best = total = Fraction(0)
    for members in classes_of(family).values():
        by_repair = {}
        for name, threshold in members:
            w = Fraction(weight(name, threshold))
            by_repair[threshold] = by_repair.get(threshold, 0) + w
            total += w
        best += max(by_repair.values())
    return best, total


# ---------------------------------------------------------------- behavioral query cost
def probes(family):
    """Queries used by one schedule. This is not the schedule of the original run.

    Generalized binary search until one table remains, then any unobserved
    cell of that table's shortest witness. Returns per-configuration counts.
    """
    space, policy = planning.Space(family), planning.greedy(family)
    to_table, to_witness = [], []
    for _, _, table in family["faulty"]:
        replies, pinned = [], None
        while True:
            if pinned is None and space.one_behavior(space.live(replies)):
                pinned = len(replies)
            if pinned is not None and planning.witness(family, replies):
                break
            x = policy(replies)
            replies.append((x, table[x]))
        to_table.append(pinned)
        to_witness.append(len(replies))
    return to_table, to_witness


def example():
    """The smallest instance with an ambiguous pair, printed in full."""
    family = planning.ordered_family(8, 3, 5)
    rows = []
    for table, members in sorted(classes_of(family).items()):
        if len(members) > 1:
            rows.append(dict(replies="".join(map(str, table)),
                             readings=["%s at threshold %d" % m for m in members],
                             repairs=["".join(map(str, intended(family, th))) for _, th in members]))
    return rows


def report():
    family = planning.ordered_family()
    out = dict(structure=structure(family))
    out["policies"] = {p: evaluate(family, p) for p in ("first", "fewest-edits", "withhold", "clarify")}
    best, total = best_without_clarification(family)
    out["best_without_clarification"] = dict(uniform="%s of %s" % (best, total))
    for label, w in (("accept faults three times as likely", lambda n, t: 3 if n.startswith("accept") else 1),
                     ("reject faults absent", lambda n, t: 0 if n.startswith("reject") else 1)):
        b, t = best_without_clarification(family, w)
        out["best_without_clarification"][label] = "%s of %s" % (b, t)
    to_table, to_witness = probes(family)
    n = len(to_table)
    out["queries"] = dict(schedule="generalized binary search, then the cells of a witness",
                          until_one_table=dict(total=sum(to_table), mean=round(sum(to_table) / n, 4), max=max(to_table)),
                          until_table_and_witness=dict(total=sum(to_witness), mean=round(sum(to_witness) / n, 4),
                                                       max=max(to_witness)),
                          distinct_tables_including_clean=out["structure"]["behaviors"] + out["structure"]["clean"])
    out["reduced"] = {"24 cells": structure(planning.ordered_family(24, 4, 19))}
    out["example"] = example()
    return out


def show(r):
    s = r["structure"]
    print("Faulty configurations %d, distinct tables %d, uniquely repairable %d" % (s["faulty"], s["behaviors"], s["unique"]))
    print("Indistinguishable pairs with different repairs %d, covering %d configurations" % (
        s["ambiguous_classes"], s["ambiguous_configurations"]))
    print("Largest class %d. Faulty tables equal to a clean table %d. Rival repairs differ on %s cells." % (
        s["largest_class"], s["faulty_tables_equal_to_a_clean_table"], s["cells_where_rival_repairs_differ"]))
    print("\npolicy          correct  withheld  incorrect  clarifications")
    for name, p in r["policies"].items():
        print("%-14s %8d %9d %10d %15d" % (name, p["correct"], p["withheld"], p["incorrect"], p["clarifications"]))
    print("\nBest expected correct repairs from replies alone")
    for label, value in r["best_without_clarification"].items():
        print("  %s: %s" % (label, value))
    q = r["queries"]
    print("\nQueries with this script's schedule (%s)" % q["schedule"])
    for key in ("until_one_table", "until_table_and_witness"):
        print("  %s: total %d, mean %.4f, max %d" % (key.replace("_", " "), q[key]["total"], q[key]["mean"], q[key]["max"]))
    for label, t in r["reduced"].items():
        print("\nSame construction with %s: %d faults, %d with an ambiguous repair" % (
            label, t["faulty"], t["ambiguous_configurations"]))
    print("\nSmallest example, 8 cells, thresholds 3 to 5")
    for row in r["example"]:
        print("  replies %s  <-  %s" % (row["replies"], "  or  ".join(row["readings"])))
        print("  repairs %s" % "  or  ".join(row["repairs"]))


if __name__ == "__main__":
    result = report()
    if "--json" in sys.argv[1:]:
        print(json.dumps(result, indent=1, sort_keys=True))
    else:
        show(result)
