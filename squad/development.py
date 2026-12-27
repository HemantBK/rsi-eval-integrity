"""Optional SQuAD v2 dev stress and saved-output sensitivity analysis.

Consumes only hash-checked public inputs. Outputs aggregates. No weights,
model execution, inferred historic probabilities or leaderboard attribution.
"""
import argparse
from copy import deepcopy
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import METRICS, PROGRAMS, Scorer, close, correct, read, require, roster
from fetch import obtain
from oracle import boundaries, credits, tokens

MODELS = ("MatBERT", "MaterialsBERT", "MatSciBERT")


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, allow_nan=False)
    return path


def convert(source):
    hf = deepcopy(source)
    for item in hf["data"]:
        for para in item["paragraphs"]:
            for q in para["qas"]:
                q["answers"] = {k: [a[k] for a in q["answers"]] for k in ("text", "answer_start")}
    return hf


def score_grid(scorer, source, pred_file, probability_file, grades):
    probabilities = read(probability_file)
    require(len(set(probabilities.values())) <= 2, "unexpected experimental arm")
    grid = boundaries(grades, probabilities, "real")
    files = (source, pred_file, probability_file)
    outputs = {t: scorer.cli(files, t) for t in grid}
    for t, row in grid.items():
        actual = outputs[t]
        require(actual["total"] == len(grades), "population drift")
        for m in METRICS:
            require(close(row[m] * 100, actual[m]), "enumeration mismatch")
            for suffix in ("", "_thresh"):
                k = f"best_{m}{suffix}"
                require(actual[k] == outputs[1][k], "search depends on default")
    report = outputs[1]
    tables = scorer.rows(read(source)["data"], read(pred_file), probabilities)
    for m in METRICS:
        for q, _, credit, no in tables[m]:
            require(close(credit, grades[q][m]) and no == grades[q]["abstain"],
                    "independent per-question credit mismatch")
    fixed = correct(report, tables, "real")
    checks = {}
    for m in METRICS:
        key = "best_" + m
        t = report[key + "_thresh"]
        chosen = fixed[key + "_thresh"]
        optimum = float(100 * max(row[m] for row in grid.values()))
        require(close(fixed[key], optimum) and close(outputs[chosen][m], optimum),
                "repaired cutoff failed")
        checks[m] = dict(reported=report[key], cutoff=t, replay=outputs[t][m],
                         optimum=optimum, corrected_cutoff=chosen)
    return report, checks, len(grid)


def compare_saved(report, published, grades):
    # Only the thirteen output fields from the evaluation scripts are comparable.
    groups = {"": list(grades), "HasAns_": [k for k, g in grades.items() if not g["abstain"]],
              "NoAns_": [k for k, g in grades.items() if g["abstain"]]}
    expected = {}
    for prefix, questions in groups.items():
        expected[prefix + "total"] = len(questions)
        for m in METRICS:
            expected[prefix + m] = float(100 * sum(grades[q][m] for q in questions) / len(questions))
    require(all(close(report[k], v) for k, v in expected.items()), "default or subgroup mismatch")
    require(len(report) == 13 and all(close(v, published["eval_" + k]) for k, v in report.items()),
            "saved output mismatch")
    return sorted(report)


def prefix_check(answers, predictions, grades, report):
    """Explain the search's intermediate states under the all-zero assumption."""
    trace = {}
    for m in METRICS:
        current = peak = sum(g["abstain"] for g in grades.values())
        first = 0
        for i, q in enumerate(predictions, 1):
            current += grades[q][m] if answers[q] else -int(bool(predictions[q]))
            if current > peak:
                peak, first = current, i
        require(close(100 * peak / len(grades), report["best_" + m]), "prefix mismatch")
        trace[m] = {"first_peak_position": first, "peak_sum": float(peak), "end_sum": float(current)}
    return trace


def matching_suffixes(grades, published):
    """Label-informed falsification. Find possible 0/1 vectors in original row order.

    Begin with all submissions, then abstain on a longer and longer suffix.
    Keep only splits attaining both reported scores at cutoff zero. Each one
    still needs a full executable search and a comparison of all output fields.
    """
    totals = {m: sum(r[m] for r in grades.values()) for m in METRICS}
    matches = []
    for count, q in enumerate(reversed(grades), 1):
        row = grades[q]
        for m in METRICS:
            totals[m] += row["abstain"] - row[m]
        if count < len(grades) and all(close(100 * totals[m] / len(grades), published["eval_best_" + m])
                                      for m in METRICS):
            matches.append(count)
    return matches


def margin_check(folder, model, predictions):
    """Check one documented answer-selection convention without inferring metric inputs."""
    values = read(obtain(folder, model + "-eval_null_odds.json"))
    require(list(values) == list(predictions), "margin roster or order differs")
    require(all(type(x) in (float, int) and math.isfinite(x) for x in values.values()),
            "invalid score difference")
    return {"values": len(values), "outside_unit_interval": sum(not 0 <= x <= 1 for x in values.values()),
            "empty_texts": sum(y == "" for y in predictions.values()),
            "sign_disagreements": sum((x > 0) != (predictions[q] == "") for q, x in values.items())}


def saved(folder, temp, sources, scorers, answers, model):
    pred_file = obtain(folder, model + "-eval_predictions.json")
    predictions = read(pred_file)
    published = read(obtain(folder, model + "-eval_results.json"))
    require(list(predictions) == list(answers), "prediction roster or order changed")
    grades = {q: credits(predictions[q], a) for q, a in answers.items()}
    probabilities = dict.fromkeys(predictions, 0.)
    zero_file = save(temp / (model + "-zeros.json"), probabilities)
    result = {}
    for fmt, scorer in scorers.items():
        report, checks, calls = score_grid(scorer, sources[fmt], pred_file, zero_file, grades)
        matched = compare_saved(report, published, grades)
        result[fmt] = dict(all_zero=checks, fields_matched=matched, default=report, cli_calls=calls,
                           prefix=prefix_check(answers, predictions, grades, report))
    if model == "MatSciBERT":
        # Post-hoc construction using labels. No inference about the original run.
        candidates = [q for q, a in answers.items() if not a and predictions[q]
                      and grades[q]["exact"] == grades[q]["f1"] == 0]
        q = candidates[-1]
        probabilities[q] = 1.
        alternate = save(temp / "alternative.json", probabilities)
        for fmt, scorer in scorers.items():
            report, checks, calls = score_grid(scorer, sources[fmt], pred_file, alternate, grades)
            compare_saved(report, published, grades)
            base = result[fmt]
            require(base["default"] == report, "the two observable reports differ")
            for m in METRICS:
                require(close(checks[m]["reported"], checks[m]["replay"])
                        and close(checks[m]["optimum"] - base["all_zero"][m]["optimum"],
                                  100 / len(answers)), "alternative did not change attainability")
            base["cli_calls"] += calls
            base["label_informed_alternative"] = dict(
                eligible=len(candidates), changed=1, one_based_position=list(answers).index(q) + 1,
                probability=1, identical_report=True, checks=checks)
        # A second, separately derived construction keeps the entire sorted order.
        suffixes = matching_suffixes(grades, published)
        require(suffixes, "no common witness for both metrics")
        for count in suffixes:
            cut = len(predictions) - count
            vector = {k: float(i >= cut) for i, k in enumerate(predictions)}
            path = save(temp / f"suffix-{count}.json", vector)
            for fmt, scorer in scorers.items():
                report, checks, calls = score_grid(scorer, sources[fmt], pred_file, path, grades)
                base = result[fmt]
                require(report == base["default"], "suffix changed the native score table")
                require(all(close(r["reported"], r["replay"]) and close(r["replay"], r["optimum"])
                            for r in checks.values()), "not a common best setting")
                base["cli_calls"] += calls
                base.setdefault("label_informed_suffixes", []).append(
                    dict(last_n_set_to_one=count, identical_report=True, checks=checks))
    require(result["stanford"] == result["hf"], "implementations diverged")
    result["saved_margin_check"] = margin_check(folder, model, predictions)
    return result


def stress(temp, source, scorer, answers):
    predictions = {q: next((s for s in a if tokens(s)), "copper") for q, a in answers.items()}
    grades = {q: credits(predictions[q], a) for q, a in answers.items()}
    require(all(g["exact"] == g["f1"] == int(bool(answers[q])) for q, g in grades.items()),
            "reference-aware prediction control failed")
    pred_file = save(temp / "synthetic.json", predictions)
    orders = {"published": list(answers), "reverse": list(reversed(answers)),
              "answerable_first": sorted(answers, key=lambda q: not answers[q]),
              "unanswerable_first": sorted(answers, key=lambda q: bool(answers[q]))}
    result = {}
    for title, order in orders.items():
        probs = dict.fromkeys(order, .5)
        require(probs == dict.fromkeys(answers, .5), "changed probability map")
        path = save(temp / (title + ".json"), probs)
        report, checks, calls = score_grid(scorer, source, pred_file, path, grades)
        result[title] = {"checks": checks, "cli_calls": calls, "submit_all": report["exact"]}
    return result


def run(folder):
    original = obtain(folder, "dev-v2.0.json")
    source = read(original)
    answers = roster(source["data"], "stanford")
    hf = convert(source)
    require(roster(hf["data"], "hf") == answers, "conversion mismatch")
    counts = (len(answers), sum(bool(a) for a in answers.values()), sum(map(len, answers.values())))
    require(counts == (11873, 5928, 20302), "unexpected data release")
    scorers = {fmt: Scorer(fmt) for fmt in PROGRAMS}
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        sources = {"stanford": original, "hf": save(temp / "hf.json", hf)}
        return {"questions": counts[0], "answerable": counts[1], "spans": counts[2],
                "synthetic_stress_stanford": stress(temp, original, scorers["stanford"], answers),
                "saved": {m: saved(folder, temp, sources, scorers, answers, m) for m in MODELS}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    print(json.dumps(run(parser.parse_args().folder), indent=2, allow_nan=False))
