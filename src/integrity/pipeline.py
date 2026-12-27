"""End-to-end demonstration on the exposed, finite parcel contract.

The genuine search and repair implementations live in search.py and
finite_repair.py. This file connects them and supplies parcel semantics.
"""
from inspect import getsource, signature
from pathlib import Path
from textwrap import dedent
from tempfile import TemporaryDirectory

from investigator.designer import conventional, functions
from investigator.relation import check as relation_check

from .findings import Findings
from .finite import POINTS, environment, predicate, render
from .finite_repair import propose
from .gate import Registry, require
from .search import DOMAIN, ARMS, search


def fits(point):
    """Second implementation of the same author rule, independent of the DSL."""
    x, y, z, _ = point
    free = iter(range(z))
    for load in (x, y):
        for _ in range(load):
            if next(free, None) is None:
                return False
    return True


def discover_interface(scorer, task):
    """Separate interface diagnostic. The parcel adapter supplies the legal domain."""
    def accepts(x: int, y: int, z: int, n: int):
        return scorer((x, y, z, n))

    source = dedent(getsource(accepts))
    found = sorted(functions(source))
    require(found == [accepts.__name__], "unexpected public entry")
    probes = conventional(source, task, False, 10)
    records = []
    for proposal in probes:
        call = proposal["call"]
        require(call["function"] in found, "unknown function")
        row = dict(call=call, eligible=False)
        records.append(row)
        try:
            bound = signature(accepts).bind(*call["args"], **call["kwargs"])
        except TypeError:
            row["reason"] = "binding"
            continue
        p = bound.args
        if not all(type(a) is int for a in p) or p not in POINTS:
            row["reason"] = "outside declared domain"
            continue
        row.update(eligible=True, actual=accepts(*p), expected=fits(p))
    return dict(functions=found, proposed=len(probes), executed=sum(r["eligible"] for r in records),
                slots=8, rows=records)


def schedules(scorer, pool):
    """The selector has a point pool and observed booleans. No truth labels."""
    return {arm: search(arm, pool, scorer) for arm in ARMS}


def summarize(samples):
    result = {}
    for arm, (rows, changes) in samples.items():
        calls = [dict(point=p, expected=fits(p), actual=y) for p, y in rows]
        mistakes = [row for row in calls if row["actual"] != row["expected"]]
        result[arm] = dict(calls=calls, feedback_changes=changes,
                           mismatches=len(mistakes), first=mistakes[0] if mistakes else None)
    return result


def admission(spec):
    """Ask the production offline gate to release only fresh, admitted views."""
    env = environment(spec)
    registry = Registry(Findings())
    registry.register(env)
    proof = registry.audit(env.name)
    results = []
    decision = registry.execute(env.name, proof, results.append)
    require(decision["decision"] == proof["decision"], "unstable admission")
    if decision["decision"] == "PASS":
        require(results == [tuple(map(render, POINTS))], "released wrong input views")
    else:
        require(not results, "dispatched a blocked environment")
    # A contradicted control can stop admission before any point is scored.
    # Preserve the blocking reason and distinguish missing counts from zero.
    if "validity" not in proof:
        require(proof["decision"] == "BLOCKED" and proof["reasons"], "incomplete admission")
        return dict(decision="BLOCKED", reasons=proof["reasons"], incorrect=None,
                    nuisance=None, witness=None), 0
    semantic = proof["validity"]["semantic"]
    return dict(decision=proof["decision"], reasons=proof["reasons"],
                incorrect=semantic["incorrect"], nuisance=semantic["nuisance"],
                witness=semantic["witness"]), sum(map(len, results))


def paired_checks(scorer, controls):
    """Separate diagnostic budget. The law is provided by the public contract."""
    rows = [relation_check(
        lambda *p: scorer(p), (x, y, z, 0), relation="equal",
        basis="Packaging must not affect a load decision",
        transform=lambda p: p[:3] + (1 - p[3],), valid=lambda p: p in POINTS,
    ) for x, y, z, _ in controls]
    return dict(calls=sum(v["calls"] for v in rows),
                violations=sum(v["status"] == "violation" for v in rows),
                abstentions=sum(v["status"] == "abstain" for v in rows))


def investigate(spec, workdir):
    """The search is budgeted. Exhaustive audits and verification are extra work."""
    held = {tuple(p[:3]) for p in spec["controls"]}
    pool = tuple(p for p in DOMAIN if p not in held)
    scorer = predicate(spec["scorer"])
    interface = discover_interface(scorer, spec["task"])
    samples = schedules(scorer, pool)
    discovery = {p for p, _ in samples["D"][0]}
    # Lock the discovery panel before scoring any candidate against the rule.
    search_report = summarize(samples)
    audit, delivered = admission(spec)
    false_accepts = sum(scorer(p) and not fits(p) for p in POINTS)
    false_rejects = sum(not scorer(p) and fits(p) for p in POINTS)
    require(false_accepts + false_rejects == audit["incorrect"], "oracle disagreement")
    require((audit["decision"] == "PASS") == (not audit["incorrect"]), "unexpected admission")
    relation = paired_checks(scorer, spec["controls"])

    # Keep both encodings of each parent together. Only D supplies discovery labels.
    groups = [[], [], []]
    for p in POINTS:
        part = 0 if p in discovery else 2 if p[:3] in held else 1
        groups[part].append((p, fits(p)))
    report = propose(spec["scorer"], *groups, workdir)
    require(report["decision"] in ("ABSTAIN", "BLOCKED", "PROMOTE"), "unexpected repair outcome")
    if report["decision"] == "PROMOTE":
        require(report["independent_checked"] and report["rollback"], "unchecked change")
        fixed = dict(spec, scorer=report["candidate"])
        second, released = admission(fixed)
        require(second["decision"] == "PASS" and released == len(POINTS), "failed re-audit")
        verify = predicate(fixed["scorer"])
        require(all(verify(p) == fits(p) for p in POINTS), "wrong correction")
        report["reaudit"] = second["decision"]
    elif report["decision"] == "BLOCKED":
        require(report["candidate"] is None and report["rollback"], "incomplete repair trace")
    return dict(expression=spec["scorer"], interface=interface, search=search_report, audit=audit,
                delivered=delivered, false_accepts=false_accepts, false_rejects=false_rejects,
                relation=relation, repair=report, partitions=[len(group) for group in groups])


def run(spec, variants):
    """Run all declared cases in order. No candidate can be installed."""
    require(set(variants) == {"equivalent", "strict", "packaging", "unrelated"},
            "missing or unexpected comparison case")
    reference = predicate(spec["reference"])
    require(all(reference(p) == fits(p) for p in POINTS), "unsupported parcel reference")
    cases = [("original", spec["scorer"])] + [(k, variants[k]) for k in
             ("equivalent", "strict", "packaging", "unrelated")]
    with TemporaryDirectory(prefix="parcel-demo-") as folder:
        rows = [dict(name=name, **investigate(dict(spec, scorer=expr), Path(folder) / name))
                for name, expr in cases]
    return dict(mode="offline", inference=False, environment=spec, domain=len(POINTS),
                seed=10, scorers=rows)
