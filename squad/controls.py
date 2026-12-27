"""Small counterexamples, positive controls and a complete four-key permutation orbit."""
import argparse
from fractions import Fraction as Q
from itertools import permutations
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import HERE, METRICS, PROGRAMS, SEARCH, Scorer, close, correct, read, require
from oracle import boundaries, credits
from fetch import obtain

# Synthetic labels specify the intended submit credit for an independent check.
# Key -> question, accepted spans, submitted string, exact, F1.
CONTEXT = "A red kite flies over a field. A blue kite is nearby. Red blue. Yellow green."
ITEMS = {
    "A": ("What flies over a field?", ["A red kite", "red kite"], "red kite", 1, 1),
    "B": ("What is the length of its string?", [], "blue", 0, 0),
    "C": ("Which two words follow nearby?", ["Red blue"], "red green", 0, Q(1, 2)),
    "D": ("What is the wind speed?", [], "yellow", 0, 0),
    "E": ("Who owns the kite?", [], "", 1, 1),
    "F": ("Where was it made?", [], "the", 1, 1),
    "G": ("Name a color of the nearby kite.", ["blue", "blue kite"], "blue kite", 1, 1),
    "H": ("What is nearby?", ["blue kite"], "blue", 0, Q(2, 3)),
    "I": ("What two words end this context?", ["Yellow green"], "green", 0, Q(2, 3)),
    "J": ("What flies?", ["A red kite"], "", 0, 0),
}

CASES = {
    "tied": {"A": .2, "B": .2},
    "reversed": {"B": .2, "A": .2},
    "separate": {"A": .2, "B": .3},
    "adjacent_floats": {"A": .2, "B": math.nextafter(.2, 1)},
    "single": {"A": .2},
    "zero": {"B": 0.},
    "positive": {"B": .2},
    "one": {"A": 1.},
    "both_endpoints": {"A": 0., "B": 1.},
    "answerable_only": {"A": .4, "G": .4},
    "unanswerable_only": {"B": .4, "D": .4},
    "alternative": {"G": .2, "B": .3},
    "empty": {"E": .2, "A": .4},
    "empty_answerable": {"J": .2},
    "normalized_empty": {"F": .2, "A": .4},
    "fractional": {"A": .2, "B": .2, "C": .6, "D": .9},
    "fractional_reversed": {"B": .2, "A": .2, "C": .6, "D": .9},
    "fractional_distinct": {"A": .2, "B": .3, "C": .6, "D": .9},
    "separate_optima": {"A": .1, "B": .2, "H": .3, "I": .4},
}
TWO_GROUPS = {"A": .2, "B": .2, "C": .6, "D": .6}


def panel(fmt, probs):
    """Keep data and prediction order stable. Vary only the probability file."""
    questions, pred, grades = [], {}, {}
    for key in sorted(probs):
        question, texts, submitted, em, f1 = ITEMS[key]
        starts = [CONTEXT.index(t) for t in texts]
        answers = [{"text": t, "answer_start": n} for t, n in zip(texts, starts, strict=True)]
        if fmt == "hf":
            answers = {"text": texts, "answer_start": starts}
        questions.append(dict(id=key, question=question, answers=answers, is_impossible=not texts))
        pred[key] = submitted
        grades[key] = {"exact": em, "f1": f1, "abstain": int(not texts)}
        require(credits(submitted, texts) == grades[key], "hand grades disagree with token counts")
    data = [{"title": "Kites", "paragraphs": [{"context": CONTEXT, "qas": questions}]}]
    return {"version": "v2.0", "data": data}, pred, grades


def store(folder, *objects):
    paths = []
    for name, obj in zip(("data", "pred", "prob"), objects, strict=True):
        path = folder / (name + ".json")
        with path.open("x", encoding="utf-8") as stream:
            print(json.dumps(obj, allow_nan=False), file=stream)
        paths.append(path)
    return paths


def check(scorer, name, probs, folder):
    data, pred, grades = panel(scorer.fmt, probs)
    files = store(folder, data, pred, probs)
    if name in ("tied", "reversed", "separate"):
        for path, ref in zip(files, [scorer.fmt, "predictions", name], strict=True):
            require(path.read_bytes() == (HERE / "inputs" / (ref + ".json")).read_bytes(),
                    "primary fixture drift")
    rows = scorer.rows(data["data"], pred, probs)
    for metric in METRICS:
        for k, _, raw, abstain in rows[metric]:
            require(close(grades[k][metric], raw) and abstain == grades[k]["abstain"],
                    "per-item grade mismatch")

    grid = boundaries(grades, probs, "real")
    runs = {t: scorer.cli(files, t) for t in grid}
    report = runs[1]
    for t, result in runs.items():
        require(result["total"] == len(probs), "incomplete upstream execution")
        require(all(report[k] == result[k] for k in SEARCH), "unstable search fields")
        for metric in METRICS:
            require(close(result[metric], grid[t][metric] * 100), "native score mismatch")

    out = {"case": name, "key_order": "".join(probs), "calls": len(runs) + 1}
    for metric in METRICS:
        key, point = "best_" + metric, "best_" + metric + "_thresh"
        t = report[point]
        observed = {"reported": report[key], "at": t, "replay": runs[t][metric]}
        for domain in ("unit", "real"):
            fixed = correct(report, rows, domain)
            require(all(v == fixed[k] for k, v in report.items() if k not in SEARCH),
                    "unrelated field changed")
            best = 100 * max(v[metric] for v in boundaries(grades, probs, domain).values())
            witness = fixed[point]
            require(close(fixed[key], best) and close(runs[witness][metric], best),
                    "incorrect optimum or missing witness")
            valid = ((domain == "real" or 0 <= t <= 1) and close(report[key], best)
                     and close(runs[t][metric], best))
            if valid:
                require(report[key] == fixed[key] and t == witness, "valid pair changed")
            observed[domain] = {"best": float(best), "t": witness, "valid_before": valid}
        out[metric] = observed
    require(report == scorer.cli(files, 1), "rollback failed")
    return out


def run(scorer):
    panels = dict(CASES)
    for order in permutations(TWO_GROUPS):
        panels["two_groups_" + "".join(order)] = {k: TWO_GROUPS[k] for k in order}
    checks = []
    with TemporaryDirectory() as tmp:
        for name, probabilities in panels.items():
            folder = Path(tmp) / name
            folder.mkdir()
            checks.append(check(scorer, name, probabilities, folder))
    for domain in ("unit", "real"):
        for metric in METRICS:
            optima = [c[metric][domain]["best"] for c in checks if c["case"].startswith("two_groups_")]
            require(len(optima) == 24 and len(set(optima)) == 1, "order-dependent optimum")
    return {"sha256": scorer.sha, "calls": sum(c["calls"] for c in checks), "cases": checks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr", type=Path, help="compare the pinned PR instead of the two originals")
    args = parser.parse_args()
    if args.pr:
        path = obtain(args.pr, "pr926/metrics/squad_v2/compute_score.py")
        results = {"pr926": run(Scorer("hf", comparator=path))}
    else:
        results = {fmt: run(Scorer(fmt)) for fmt in PROGRAMS}
    print(json.dumps(results, indent=2, allow_nan=False))
