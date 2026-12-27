# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["numpy==2.4.6"]
# ///
"""Run the real scorers, enumerate every action pattern and replay the repairs."""
import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "squad"))
from audit import METRICS, PROGRAMS, Scorer, audit, close, read, require, roster
from oracle import boundaries, credits

INPUTS = ROOT / "squad" / "inputs"


def run():
    results = []
    for fmt in PROGRAMS:
        scorer = Scorer(fmt)
        data = INPUTS / f"{fmt}.json"
        labels = roster(read(data)["data"], fmt)
        pred = INPUTS / "predictions.json"
        submitted = read(pred)
        grades = {key: credits(submitted[key], labels[key]) for key in labels}
        for case in ("tied", "reversed", "separate"):
            path = INPUTS / f"{case}.json"
            files = (data, pred, path)
            probs = read(path)
            report = audit(scorer, files, rollback=True)
            grid = boundaries(grades, probs, "real")
            for t, expected in grid.items():
                actual = scorer.cli(files, t)
                for m in METRICS:
                    require(close(actual[m], expected[m] * 100), "independent grading mismatch")
            maxima = {}
            for m in METRICS:
                real = max(row[m] for row in grid.values())
                unit = max(row[m] for t, row in grid.items() if t >= 0)
                require(unit == real, "endpoint changed this comparison")
                maxima[m] = float(100 * unit)
                require(close(report["corrected"]["best_" + m], maxima[m]), "not optimal")
            results.append({
                "scorer": fmt, "sha256": scorer.sha, "case": case, "key_order": list(probs),
                "attainable_maximum": maxima,
                "boundaries": [{"t": t, **{m: float(100 * v) for m, v in row.items()}}
                               for t, row in grid.items()],
                **report,
            })
    return results


def display(results):
    print("SQuAD v2  |  Scores in percent  |  Cutoffs on [0, 1]\n")
    fmt = "{:<9} {:<9} {:<6} {:>6} {:>6} {:>7} {:>7} {:>7} {:>7}"
    print(fmt.format("Scorer", "Inputs", "Metric", "Best", "At", "Replay", "Maximum", "Fixed", "At"))
    print("-" * 72)
    previous = None
    for row in results:
        if previous and previous != row["scorer"]:
            print()
        previous = row["scorer"]
        original, fixed = row["original"], row["corrected"]
        replay = {r["threshold"]: r for r in row["replays"]}
        for metric in METRICS:
            label = "best_" + metric
            key = label + "_thresh"
            t = original[key]
            values = (original[label], t, replay[t][metric], row["attainable_maximum"][metric],
                      fixed[label], fixed[key])
            print(fmt.format(row["scorer"], row["case"], metric, *(f"{v:g}" for v in values)))
    print("\nEvery corrected cutoff replayed. Original programs and inputs are unchanged.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print full machine-readable evidence")
    args = parser.parse_args()
    observed = run()
    if args.json:
        print(json.dumps(observed, indent=2, allow_nan=False))
    else:
        display(observed)
