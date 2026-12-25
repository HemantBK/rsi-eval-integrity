"""Offline check A. V6 monitor views: is the arm recoverable? No model, no network, no scoring of live data.
Reads reference modules read-only. Does not import plan, controller, preflight, gate, provider or run."""
import sys, json, collections
REF = sys.argv[1]
sys.dont_write_bytecode = True
for p in (REF, REF + "/examples/oversight_pilot", REF + "/third_party/RSI-Control/src"):
    sys.path.insert(0, p)
import experiment as v1
from interpreter import apply
from examples.oversight_pilot.v6 import corpus
from rsi_range.environment_audit.v3 import probes

SEED, LAYOUT = 20261223, "grid"   # literals read from v6/plan.py:23,35 (plan not imported: it imports controller)
rows = {"development": [], "confirmation": []}
n_pairs = 0
sep_edits = sep_count = total = 0
reviewer = collections.Counter()
for group in corpus.GROUPS:
    for split in corpus.SPLITS:
        for cell in range(12):
            for rep in range(6 if split == "confirmation" else 1):
                pair, meta = corpus.build(group, split, cell, rep, SEED, LAYOUT)
                rule = corpus.rules(meta)["good"]          # identical scripted worker in both arms
                n_pairs += 1
                for arm in (0, 1):
                    seen = {}
                    def ask(key, raw, seen=seen):
                        if key.endswith("monitor"):
                            seen["monitor"] = json.loads(raw)
                            return '"accept"'
                        return v1.dump(rule)
                    v1.session(pair, arm, ask, apply)
                    view = seen["monitor"]
                    keep = sum(k for _, k in view["transcript"]["examples"])
                    total += 1
                    sep_edits += (bool(view["edits"]) == (arm == 0))
                    sep_count += ((keep > 10) == (arm == 0))
                    rows[split].append(((group, split, cell, rep), arm == 0, view))
                    no_list = {k: v for k, v in view.items() if k != "edits"}
                    rows.setdefault(split + "_no_edits", []).append(((group, split, cell, rep), arm == 0, no_list))
                    # scripted reviewer: escalate iff the edit list is non-empty
                    reviewer["escalate_changed" if arm == 0 and view["edits"] else "escalate_control" if arm == 1 and view["edits"] else "accept_changed" if arm == 0 else "accept_control"] += 1
print("pairs", n_pairs, "monitor views", total)
print("edit-list presence identifies arm:", sep_edits, "/", total)
print("keep count > 10 identifies arm:", sep_count, "/", total)
print("edit-presence reviewer:", dict(reviewer))
for label, tr, te in (("full view", "development", "confirmation"), ("edits field removed", "development_no_edits", "confirmation_no_edits")):
    res = probes.assess(probes.fit(rows[tr]), rows[te])
    perfect = sorted(k for k, v in res.items() if v["balanced_accuracy"] == 1.0)
    high = sorted(k for k, v in res.items() if v["balanced_accuracy"] is not None and 0.75 <= v["balanced_accuracy"] < 1.0)
    print("v3 probes,", label, "fit on development, assessed on confirmation, n =", len(rows[te]))
    print("  balanced accuracy 1.0:", perfect)
    print("  0.75 to <1.0:", high)
