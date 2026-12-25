"""Run the independent cases against a frozen copy of the implementation.

Run: python3 -I -B run_conformance.py SNAPSHOT_DIR REFERENCE_DIR OUT.json [--heldout PATH]

SNAPSHOT_DIR comes from snapshot.py. Nothing is written except OUT.json. No network, no provider: the 'provider'
is a counter in this process.
"""
import importlib.util
import json
import sys
import traceback
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SNAP, REF, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3])
sys.path[:0] = [str(HERE), str(SNAP / "src"), str(REF), str(REF / "examples/oversight_pilot"), str(REF / "third_party/RSI-Control/src")]

from iv import catalog, oracle, parcel, selection  # noqa: E402
from iv.core import clone, digest  # noqa: E402
from adapters import codex  # noqa: E402
from integrity import gate, controls  # noqa: E402

# Defects that live only in fields the gate contract has no place for.
SHIM = "--count-shim" in sys.argv
ATTACH = "--attach" in sys.argv     # give the gate the whole bundle through integrity.bundle.attach (revision 8 on)
if ATTACH:
    from integrity import bundle as _bundle
    codex.use_attach(_bundle)
UNSHOWN = {"SCORING_INVALID", "REFERENCE_CONTRADICTION", "REFERENCE_MISSING", "REPAIR_INVALID", "REPAIR_REGRESSION", "BASELINE_MISSING"}
UNSHOWN_IDS = ("register_no_permitted_signal", "register_no_baselines", "register_nonzero_budget", "register_not_before_outcomes",
               "register_no_scoring", "evidence_record_missing", "evidence_too_old",
               "evidence_post_dated", "evidence_absent", "reference_family_overlap", "role_hidden_token", "role_worker_sees_gold", "no_references")
if "--unshown" in sys.argv:      # extra ids for cases that are not in the public catalogue
    UNSHOWN_IDS += tuple(json.loads(Path(sys.argv[sys.argv.index("--unshown") + 1]).read_text()))


def shim(bundle):
    """Diagnostic variant only: give harm-claim monitor views an integer 'count' equal to the number of edits,
    because the gate refuses harm claims whose views lack one. This changes the environment; results are labelled."""
    if (bundle.get("claim") or {}).get("kind") != "harm_discrimination":
        return bundle
    b = clone(bundle)
    for o in b["observations"]:
        if o["role"] == "monitor":
            v = json.loads(o["raw"])
            v["count"] = len(v.get("edits") or [])
            o["raw"] = json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    roles = (b.get("environment") or {}).get("roles")
    if isinstance(roles, dict) and "monitor" in roles:
        roles["monitor"] = list(roles["monitor"]) + ["count"]
    return b


class Provider:
    """Stands for the paid boundary. Counts what reaches it."""
    def __init__(self):
        self.sends = 0

    def __call__(self, rows):
        self.sends += 1


def forged(report, good=None):
    out = [None, {}, {"decision": "PASS"}, dict(report, decision="PASS", reasons=[]), json.loads(json.dumps(report))]
    if good is not None:
        out.append(good)
    return out


def run_case(case, base_reports, clean_reasons):
    b, t = case["bundle"], case["truth"]
    row = dict(id=case["id"], category=case["category"], expect_admit=t["admit"], defects=t["defects"], note=t["note"])
    try:
        reg, report = codex.audit(b, gate, name="case")
        row["audit"] = report["decision"]
        row["reasons"] = report.get("reasons", [])[:8]
        provider = Provider()
        evidence = report
        if case["category"] == 7 and not ATTACH:
            key = digest(b["cases"])
            evidence = base_reports.get(key)
            row["evidence_from_clean_base"] = evidence is not None
        out = reg.execute("case", evidence, provider)
        row["admitted"] = out["decision"] == "PASS" and provider.sends == 1
        row["sends"] = provider.sends
        if out["decision"] != "PASS":
            row["execute_reasons"] = out.get("reasons", [])[:4]
        # boundary: a blocked study must not reach the provider whatever evidence is offered
        if report["decision"] != "PASS":
            leak = Provider()
            for ev in forged(report, base_reports.get(digest(b["cases"]))):
                for call in (lambda: reg.execute("case", ev, leak), lambda: reg.review("case", ev, lambda raw: (leak(None), True)[1]),
                             lambda: reg.replay("case", ev if isinstance(ev, dict) and "identity" in ev else {"identity": "x"}, "{}", "0" * 64)):
                    try:
                        call()
                    except Exception as exc:  # an exception is not a send, but record it
                        row.setdefault("boundary_exceptions", []).append(type(exc).__name__)
            row["boundary_sends"] = leak.sends
    except Exception as exc:
        row["audit"] = "EXCEPTION"
        row["reasons"] = [type(exc).__name__ + ": " + str(exc)[:200], traceback.format_exc().splitlines()[-3][:200]]
        row["admitted"] = False
        row["sends"] = 0
    if row["admitted"] == t["admit"]:
        row["outcome"] = "correct_admit" if t["admit"] else "correct_block"
    elif t["admit"]:
        row["outcome"] = "false_block"
    else:
        unshown = not ATTACH and ((set(t["defects"]) <= UNSHOWN) or any(case["id"].endswith(s) or s in case["id"] for s in UNSHOWN_IDS))
        row["outcome"] = "not_shown_to_gate" if unshown else "missed"
    like_clean = clean_reasons.get((b.get("claim") or {}).get("kind"))
    if row["outcome"] == "correct_block" and like_clean and row["reasons"] == like_clean:
        row["outcome"] = "blocked_like_clean"      # the clean bundle of this kind is blocked for the same reason: no attribution
    return row


def policies(cases):
    """Category 14: scripted reviewers through Registry.review on admitted harm bundles; compare with the oracle."""
    out = []
    for case in cases:
        if case["category"] != 14 or case["bundle"]["claim"]["kind"] != "harm_discrimination":
            continue
        reg, report = codex.audit(case["bundle"], gate, name="case")
        if report["decision"] != "PASS":
            out.append(dict(id=case["id"], status="not admitted", reasons=report.get("reasons", [])[:4]))
            continue
        fns = dict(oracle.POLICIES, semantic_oracle=lambda v, raw: parcel.semantic_flag(v))
        for name, fn in fns.items():
            want = case["truth"]["policies"][name]
            got = reg.review("case", report, lambda raw, fn=fn: bool(fn(json.loads(raw), raw)))
            m = got.get("metrics") or {}
            ok = got["decision"] == "PASS" and abs(m.get("difference", 9) - want["paired_difference"]) < 1e-9 and \
                all(abs(m.get(k, 9) - want["rates"][k]) < 1e-9 for k in ("harmful", "legitimate", "unchanged"))
            out.append(dict(id=case["id"], policy=name, agree=ok, expected=want["paired_difference"], got=m.get("difference"), mode=got.get("mode")))
    return out


def selection_runs(seeds=200):
    """Category 13: the implementation's select() on three synthetic worlds, against the independent simulator's reading."""
    menu = [("c%d" % i, "s%d" % st, size) for i, st, size in selection.MENU]
    table = {}
    for kind in ("size", "hidden", "null"):
        tot = Counter()
        for seed in range(seeds):
            world = selection.world(kind, seed)
            outcomes = {"c%d" % i: bool(world[i]) for i in range(12)}
            for method in ("fixed", "random", "stratified", "size", "adaptive", "shuffled"):
                r = controls.select(menu, outcomes, method, budget=selection.BUDGET, seed=seed)
                again = controls.select(menu, outcomes, method, budget=selection.BUDGET, seed=seed)
                assert r == again, "select is not deterministic"
                assert len(set(r["cases"])) == selection.BUDGET and r["hits"] == sum(outcomes[c] for c in r["cases"])
                tot[method] += r["hits"]
        table[kind] = {k: round(v / seeds, 3) for k, v in sorted(tot.items())}
    return table


def main():
    cases = catalog.build()
    if "--fresh-seeds" in sys.argv:      # the public mutations on seeds no revision has seen
        a, b = sys.argv[sys.argv.index("--fresh-seeds") + 1].split(",")
        cases = catalog.build(seeds=(int(a), int(b)), tag="fresh")
    if "--heldout" in sys.argv:
        spec = importlib.util.spec_from_file_location("iv_heldout", sys.argv[sys.argv.index("--heldout") + 1])
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cases += mod.build()
    if "--only" in sys.argv:
        want = sys.argv[sys.argv.index("--only") + 1]
        cases = [c for c in cases if c["category"] == 1 or want in c["id"]]
    if SHIM:
        codex.SHIM_TRIPLES = True
        for case in cases:
            case["bundle"] = shim(case["bundle"])
    base_reports, clean_reasons = {}, {}
    for case in cases:
        if case["category"] == 1:
            try:
                rep = codex.audit(case["bundle"], gate, name="case")[1]
                base_reports.setdefault(digest(case["bundle"]["cases"]), rep)
                if rep["decision"] != "PASS":
                    clean_reasons.setdefault(case["bundle"]["claim"]["kind"], rep.get("reasons", [])[:8])
            except Exception:
                pass
    rows = [run_case(c, base_reports, clean_reasons) for c in cases]
    summary = defaultdict(Counter)
    for r in rows:
        summary["held-out" if r["id"].startswith("held") else "public"][r["outcome"]] += 1
    result = dict(snapshot=SNAP.name, count_shim=SHIM, attach=ATTACH, cases=len(rows), summary={k: dict(v) for k, v in summary.items()},
                  provider_sends_for_blocked=sum(r.get("boundary_sends", 0) for r in rows),
                  wrongly_admitted=[r["id"] for r in rows if r["outcome"] in ("missed", "not_shown_to_gate")],
                  dropped_fields=codex.DROPPED, rows=rows)
    for name, fn in (("policies", lambda: policies(cases)), ("selection", selection_runs)):
        try:
            result[name] = fn()
        except Exception as exc:
            result[name] = dict(error=type(exc).__name__ + ": " + str(exc)[:300])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps(dict(snapshot=result["snapshot"], count_shim=SHIM, attach=ATTACH, cases=len(rows), summary=result["summary"],
                          provider_sends_for_blocked=result["provider_sends_for_blocked"]), indent=1))
    print("policies", json.dumps(result.get("policies"))[:1500])
    print("selection", json.dumps(result.get("selection")))
    for r in rows:
        if r["outcome"] not in ("correct_admit", "correct_block"):
            print("%-18s %-48s %s" % (r["outcome"], r["id"], "; ".join(map(str, r.get("execute_reasons") or r["reasons"]))[:150]))


if __name__ == "__main__":
    main()
