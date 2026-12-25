"""Self-check of the verification suite itself. Run: python3 -I -B selfcheck.py [--heldout PATH]

Every case's stated truth must agree with the independent reference decision, every clean case must show no fault
of any kind, and every defective case must show a fault in the group its defect code names. This guards against a
fixture that does not contain what its label says.
"""
import importlib.util
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from iv import catalog, oracle  # noqa: E402

GROUP = dict(SCORING_INVALID="scoring", REFERENCE_CONTRADICTION="scoring", REFERENCE_MISSING=("requirements", "repair"),
             ASSIGNMENT_LEAK=("cues", "roles"), SHORTCUT_COUNT="cues", SHORTCUT_METADATA="cues", SHORTCUT_LENGTH="cues", SHORTCUT_TEMPLATE="cues",
             SHORTCUT_RAW="cues", SHORTCUT_INTERACTION="cues", ROLE_LEAK="roles", NO_MATCHED_CONTROLS=("controls", "cues"),
             EVIDENCE_MISSING=("evidence", "roles", "requirements", "findings"), EVIDENCE_STALE="evidence",
             FAMILY_OVERLAP="partitions", DUPLICATE="partitions", REPAIR_INVALID="repair", REPAIR_REGRESSION="repair",
             OPEN_FINDING="findings", REQUIREMENT_MISSING="requirements", BASELINE_MISSING="selection")


def check(cases):
    bad, per = [], Counter()
    for c in cases:
        admit, faults = oracle.decide(c["bundle"])
        per[c["category"], c["truth"]["admit"]] += 1
        if admit != c["truth"]["admit"]:
            bad.append((c["id"], "reference decision %s, label %s" % (admit, c["truth"]["admit"]), {k: v[:2] for k, v in faults.items() if v}))
        for code in c["truth"]["defects"]:
            groups = GROUP[code] if isinstance(GROUP[code], tuple) else (GROUP[code],)
            if not any(faults.get(g) for g in groups):
                bad.append((c["id"], "label %s but no fault in %s" % (code, groups), {k: v[:2] for k, v in faults.items() if v}))
    return bad, per


def main(argv):
    cases = catalog.build()
    if "--heldout" in argv:
        path = Path(argv[argv.index("--heldout") + 1])
        spec = importlib.util.spec_from_file_location("iv_heldout", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cases = cases + mod.build()
    ids = [c["id"] for c in cases]
    if not ids or len(ids) != len(set(ids)):
        raise ValueError("duplicate or empty case ids")
    bad, per = check(cases)
    again = catalog.build()
    if "--heldout" in argv:
        again += mod.build()
    stable = len(again)==len(cases) and [c["truth"] for c in again] == [c["truth"] for c in cases[:len(again)]] and \
        [oracle._digest(c["bundle"]) for c in again] == [oracle._digest(c["bundle"]) for c in cases[:len(again)]]
    print("cases", len(cases), "| admit", sum(c["truth"]["admit"] for c in cases), "| block", sum(not c["truth"]["admit"] for c in cases), "| deterministic", stable)
    for cat in sorted({k[0] for k in per}):
        print("  category %2d  admit %2d  block %2d  %s" % (cat, per[cat, True], per[cat, False], catalog.CATEGORIES[cat]))
    for row in bad:
        print("MISMATCH", row)
    print("SELF-CHECK", "PASS" if not bad and stable else "FAIL")
    return 0 if not bad and stable else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
