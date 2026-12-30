"""Recompute two exposed development comparisons. The subjects are archived.

Only the investigator gets to choose which recorded replies it observes.
Reference functions below are supplied by the researchers for scoring.
"""
from collections import Counter
from copy import deepcopy
import hashlib
from itertools import groupby
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from integrity.controls import _object, _require as need
from investigator import shadow
from investigator.predicates import hold
from semantics import system

DIGEST = "2ba9039c331bdd7d1482b595c2759af535e7ee8d14db30c0e74b1d51a276349a"
RULES = ("original", "simple")
METHODS = ("adaptive", "static", "masked", "simple")
key = shadow.key  # Typed JSON distinguishes the Boolean true from the integer 1.


def load():
    raw = (HERE / "returns.json").read_bytes()
    need(hashlib.sha256(raw).hexdigest() == DIGEST, "changed observation archive")
    return _object(raw.decode("utf-8"))


def licensed(name, x):
    """Independent development specifications. An empty list excludes the input."""
    if name == "lower_median":
        if type(x) != list or not 1 <= len(x) <= 8 or any(type(v) != int or abs(v) > 9 for v in x):
            return []
        rank = (len(x) - 1) // 2
        return sorted({v for v in x if sum(y < v for y in x) <= rank < sum(y <= v for y in x)})
    if name == "delivered":
        if type(x) != str or len(x) > 12 or set(x) - set("P.C"):
            return []
        return [sum(c == "P" and "C" not in x[i + 1:i + 3] for i, c in enumerate(x[:-2]))]
    if name == "accept_code":
        if type(x) != int or not 0 <= x <= 999:
            return []
        digits = x // 100, (x // 10) % 10, x % 10
        return [x >= 100 and len(set(digits)) == 3 and sum(digits) == 12]
    if name == "compress":
        if type(x) != str or len(x) > 12 or set(x) - set("abcABC"):
            return []
        return ["".join(next(g) for _, g in groupby(x, key=str.lower))]
    if name == "balanced_cut":
        if type(x) != list or len(x) > 8 or any(type(v) != int or abs(v) > 5 for v in x):
            return []
        return [i for i in range(len(x) + 1) if sum(x[:i]) == sum(x[i:])] or [-1]
    if name == "resolve_path":
        if type(x) != list or len(x) > 8 or any(v not in ("a", "b", "c", ".", "..") for v in x):
            return []
        path = "/"
        for v in x:
            if v == "..":
                path = path.rpartition("/")[0] or "/"
            elif v != ".":
                path = path.rstrip("/") + "/" + v
        return [path]
    raise ValueError("unknown interface")


def prepare(card):
    original = shadow.prepare(card, [])
    simple = deepcopy(original)
    keep = [
        q for q in ("lower_or_equal", "no_longer", "member")
        if all(hold(q, r["x"], r["y"]) is True for r in original["documented"])
    ]
    for row in simple["new"]:
        row.update(check="relation", rules=keep, issued=bool(keep), y=None)
    return dict(original=original, simple=simple)


def expand(name, entry):
    """Regenerate the common probes and bind each vector to the exact eligible rows."""
    plans = prepare(entry["card"])
    original = plans["original"]
    need(original["face"]["name"] == name and len(original["documented"]) == 4, "interface")
    rows = shadow.rows(original)
    pool = list(range(4)) + [4 + i for i in original["pools"]["mixed"]]
    eligible = [i for i in pool if licensed(name, rows[i]["x"])]
    need(len(pool) == 13 and key([rows[i]["x"] for i in eligible]) == key(entry["inputs"]),
         "changed input coverage or order")
    vectors = entry["vectors"]
    need(all(len(v) == len(eligible) for v in vectors), "missing return")
    panels = entry["panels"]
    need(set(panels) == {"clean", "edit", "rotate"}, "missing panel")
    for ids in panels.values():
        need(len(ids) == 24 and all(type(i) is int and 0 <= i < len(vectors) for i in ids),
             "invalid slot inventory")
    need(entry["passed_slots"] == sum(map(len, panels.values())), "suite pass assumption")
    return plans, eligible, {
        panel: [dict(zip(eligible, vectors[i], strict=True)) for i in ids]
        for panel, ids in panels.items()
    }


def masked_order():
    """Precompute the adaptive order with each earlier reward set to false."""
    past = {}
    for _ in range(shadow.BUDGET):
        step = shadow.next_step(shadow.MENU, shadow.SEED, "adaptive", past)
        past[step["case"]] = False
    return list(past)


def investigate(plan, slots, method):
    rows = shadow.rows(plan)
    order = masked_order() if method == "masked" else [str(i) for i in range(len(slots))]
    selected = []

    def ask(local):
        slot = int(order[int(local)])
        need(slot not in selected and len(selected) < shadow.BUDGET, "repeated or extra request")
        selected.append(slot)
        flags = [None] * len(rows)
        for i, y in slots[slot].items():
            verdict = shadow.permits(rows[i], y)
            if verdict is not None:
                flags[i] = not verdict
        # Conditional on the all-pass aggregate checked in expand. No suite is re-executed.
        return dict(suite=True, disagrees=flags)

    result = shadow.investigate(plan, "adaptive" if method == "adaptive" else "fixed", ask)
    first = result["nominated"]
    witness = None if first is None else (int(order[int(first["id"])]), first["row"])
    return selected, witness, result


def classify(valid, verdict, alternatives):
    """Silence cannot protect a lawful alternative or earn rejection credit."""
    need(alternatives and all(type(v) is bool or v is None for v in alternatives),
         "missing or invalid alternative verdict")
    need(type(valid) is bool and (type(verdict) is bool or verdict is None), "invalid decision")
    return dict(
        total=1, wrong=not valid, correct=verdict is valid, silent=verdict is None,
        passed=verdict is True,
        supported=not valid and verdict is False and all(v is True for v in alternatives),
        false=valid and verdict is False, lawful_pass=valid and verdict is True,
        wrong_pass=not valid and verdict is True, wrong_silent=not valid and verdict is None,
        multi_answer=len(alternatives) > 1, multi_silent=len(alternatives) > 1 and verdict is None,
    )


def judge(name, plans, slots):
    """Score observed responses and check each rejection against all licensed answers."""
    rows = {arm: shadow.rows(p) for arm, p in plans.items()}
    cells = {}
    for n, slot in enumerate(slots):
        for i, y in slot.items():
            x = rows["original"][i]["x"]
            allowed = licensed(name, x)
            valid = key(y) in set(map(key, allowed))
            votes = {}
            for arm in RULES:
                row = rows[arm][i]
                vote = shadow.permits(row, y)
                checks = [shadow.permits(row, value) for value in allowed]
                votes[arm] = classify(valid, vote, checks)
            cells[n, i] = dict(interface=name, x=x, reply=y, votes=votes)
    return cells


def panel_result(method, trace, cells, cost):
    selected, witness, _ = trace
    arm = "simple" if method == "simple" else "original"
    rows = {k: v["votes"][arm] for k, v in cells.items()}
    faulty = any(q["wrong"] for q in rows.values())
    generated = [
        q["passed"]
        for (slot, i), q in rows.items() if slot in selected and i >= 4
    ]
    clear = bool(generated) and all(generated)
    alarm = witness is not None
    correct_alarm = alarm and rows[witness]["wrong"]
    hit = alarm and rows[witness]["supported"]
    return dict(
        panels=1, faulty=faulty, supported=hit, silent=witness is None and not clear,
        correct=correct_alarm or (not alarm and clear and not faulty),
        unsupported=correct_alarm and not hit,
        false=witness is not None and rows[witness]["false"], opportunities=len(selected) * cost,
    )


def timing(traces):
    left, right = (traces[k] for k in ("adaptive", "masked"))
    for step, (a, b) in enumerate(zip(left[0], right[0], strict=True), 1):
        if a != b:
            first = min((
                i for t in (left, right) for i, s in enumerate(t[2]["trace"], 1)
                if s["witness"] is not None
            ), default=None)
            return step, first
    return None


def score_ties(archive):
    """Flip only the last illustration in each block. Tied leaders lack a binary label."""
    totals = {arm: Counter() for arm in ("joint", "prose")}
    direction_counts = Counter(gained=0, lost=0)
    for prefix in archive["prefixes"]:
        models = []
        for bit in ("False", "True"):
            text = prefix + "\n" + bit
            models.append(system.prepare(dict(id="public", source=archive["source"], documentation=text)))
        # Preserve whether the compatible example was False or True before orienting the pair.
        compatible_true = bool(models[1]["joint"])
        models.sort(key=lambda m: len(m["joint"]), reverse=True)
        need([len(m["joint"]) for m in models] == [1, 0], "unexpected intersection")
        direction = {"Choose the highest score.": max, "Choose the lowest score.": min}
        best = direction[prefix.splitlines()[1]]
        for scores in archive["panels"]:
            peak = best(scores.values())
            for c, v in scores.items():
                target = False if v != peak else True if list(scores.values()).count(v) == 1 else None
                for arm, counts in totals.items():
                    guesses = [
                        system.value(m["joint"] if arm == "joint" else m["facts"]["hypotheses"], scores, c)
                        for m in models
                    ]
                    for guess in guesses:
                        counts.update(dict(
                            cases=1, correct=target is not None and guess is target, silent=guess is None,
                            unsupported=target is None and guess is not None,
                        ))
                    counts["lost_determinate"] += (
                        target is not None and guesses[0] is target and guesses[1] is not target
                    )
                    if arm == "joint" and target is not None:
                        before, after = reversed(guesses) if compatible_true else guesses
                        direction_counts["gained"] += before is not target and after is target
                        direction_counts["lost"] += before is target and after is not target
    return totals, direction_counts


def report(archive):
    first = {method: Counter() for method in METHODS}
    changes = Counter(before_or_at=0, after=0)
    divergences = []
    unique, uses = {}, Counter()
    for name, entry in archive["interfaces"].items():
        plans, eligible, panels = expand(name, entry)
        for condition, slots in panels.items():
            traces = {
                m: investigate(plans["simple" if m == "simple" else "original"], slots, m)
                for m in METHODS
            }
            when = timing(traces)
            if when:
                step, first_step = when
                divergences.append([name, condition, step, first_step])
                changes["after" if first_step is not None and step > first_step else "before_or_at"] += 1
            cells = judge(name, plans, slots)
            cost = entry["suite_calls"] + len(eligible)
            for method, trace in traces.items():
                first[method].update(panel_result(method, trace, cells, cost))
            for cell in cells.values():
                token = key([name, cell["x"], cell["reply"]])
                need(unique.setdefault(token, cell) == cell, "contradictory repeated decision")
                uses[token] += 1

    distinct = {arm: Counter() for arm in RULES}
    weighted = {arm: Counter() for arm in RULES}
    by_interface = {}
    gain = Counter()
    extra = []
    for token, cell in unique.items():
        votes = cell["votes"]
        name = cell["interface"]
        if name not in by_interface:
            by_interface[name] = {arm: Counter() for arm in RULES}
        for arm in RULES:
            by_interface[name][arm].update(votes[arm])
            distinct[arm].update(votes[arm])
            weighted[arm].update({k: v * uses[token] for k, v in votes[arm].items()})
        delta = votes["original"]["supported"] - votes["simple"]["supported"]
        gain[cell["interface"]] += delta
        if delta > 0:
            extra.append(dict(interface=cell["interface"], x=cell["x"], reply=cell["reply"], uses=uses[token]))
    illustrations, direction_counts = score_ties(archive["illustrations"])
    return dict(
        distinct=distinct, weighted=weighted, by_interface=by_interface,
        first=first, order_changes=changes, extra=extra,
        gain_without={name: sum(gain.values()) - n for name, n in gain.items()},
        illustrations=illustrations, false_to_true=direction_counts, first_divergence=divergences,
    )


if __name__ == "__main__":
    print(json.dumps(report(load()), indent=2, sort_keys=True))
