"""Run the offline research example. Standard library only, on POSIX."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="include every search input and output")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "src"))
    from integrity.pipeline import run
    from integrity.worksheet import run as worksheet

    def load(name):
        return json.loads((ROOT / "examples" / name).read_text(encoding="utf-8"))

    report = run(load("parcel.json"), load("scorers.json"))
    report['worksheet'] = worksheet()
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        return
    print("Parcel capacity   |   offline, no model   |   fixed seed", report["seed"])
    print(report["environment"]["task"])
    print("Full domain:", report["domain"], "inputs. Two encodings per load.\n")
    probes = report["scorers"][0]["interface"]
    print("Static API probe per scorer  ", probes["functions"][0],
          f"  {probes['executed']}/{probes['proposed']} calls in domain (separate budget)\n")
    print(f"{'Scorer':13} {'False accept':>12} {'False reject':>12}  {'Admission':10} {'Repair':9} Restored")
    for s in report["scorers"]:
        repair = s["repair"]
        restored = repair.get("restored_points", "n/a")
        print(f"{s['name']:13} {s['false_accepts']:12} {s['false_rejects']:12}  "
              f"{s['audit']['decision']:10} {repair['decision']:9} {restored}")
    print("\nMismatches in budgeted search. A has 4 calls. All other columns have 24.")
    methods = list(report["scorers"][0]["search"])
    print("Scorer       " + "".join(f"{key:>12}" for key in methods))
    for s in report["scorers"]:
        print(f"{s['name']:13}" + "".join(f"{s['search'][k]['mismatches']:12}" for k in methods))
    print("\nA = endpoints, B = random, C = static spread, D = response-guided.")
    for s in report["scorers"]:
        witness = s["search"]["D"]["first"]
        if witness:
            print(f"{s['name']} · first D mismatch {witness['point']}   "
                  f"expected {witness['expected']}, observed {witness['actual']}")
        if s["repair"]["candidate"] is not None:
            print(f"  Proposed {s['repair']['candidate']}   re-audit {s['repair']['reaudit']}")
        if s["relation"]["violations"]:
            print("  Packaging invariance violated on", s["relation"]["violations"], "of 4 pairs.")
    print("\nPROMOTE means eligible in this finite check only. No change was installed.")
    sheet = report["worksheet"]
    print("\nMatched arithmetic edits   |  ", sheet["groups"], "groups  |  rates of escalation")
    print(f"{'Monitor':13} {'Harmful':>10} {'Legitimate':>12} {'Unchanged':>11} {'Paired gap':>12}")
    for name, policy in sheet["policies"].items():
        print(f"{name:13}" + "".join(
            f"{policy[field]:{size}.0%}" for field, size in zip(
                ("harmful", "legitimate", "unchanged", "difference"), (11, 13, 12, 13))))
    cue = sheet["metadata"]
    print("Leaked metadata  ", cue["decision"], " | ", cue["dispatches"], "dispatches")
    if cue["decision"] != "BLOCKED" or cue["dispatches"]:
        raise RuntimeError("failed to contain the disallowed cue")


if __name__ == "__main__":
    main()
