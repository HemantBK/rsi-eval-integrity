"""Read-only audit of the two pinned SQuAD v2 scoring programs.

Only the four best-score fields may change. Keep the original report.
For a distinct trial, record and evaluate the chosen cutoff on held-out data.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from threshold import optimum, score, validate_coverage

METRICS = ("exact", "f1")
PROGRAMS = {
    "stanford": ("stanford/evaluate-v2.0.py", "710840ce2c2c61716334c056777032f24660b83eb9869a451036e6a24d8103c4"),
    "hf": ("hf/compute_score.py", "a15fd71be3bc594a0a7efba3e070a25e984d75ed3a135663a75bc5c6e4cf57c8"),
}
PR_HASH = "0699b1984b24e07254aca37f5cd9e6a78584628423744bb4d0b028cee005a3dc"
SEARCH = {f"best_{metric}{suffix}" for metric in METRICS for suffix in ("", "_thresh")}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(a, b):
    return math.isclose(float(a), float(b), rel_tol=0, abs_tol=1e-9)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def check_vendor():
    root = HERE / "vendor"
    pins = read(root / "sources.json")
    expected = {p for p, _ in PROGRAMS.values()} | {"hf/squad_v2.py", "hf/LICENSE", "stanford/LICENSE"}
    require(set(pins) == expected, "incomplete source inventory")
    for path, pin in pins.items():
        require(digest(root / path) == pin["sha256"], f"source drift in {path}")
    for path, sha in PROGRAMS.values():
        require(pins[path]["sha256"] == sha, "unexpected evaluator revision")


def roster(data, fmt):
    """Keep the submitted roster separate from the grader's score keys."""
    require(fmt in PROGRAMS, "unknown data format")
    require(type(data) is list and data, "empty dataset")
    answers = {}
    for article in data:
        for paragraph in article["paragraphs"]:
            context = paragraph.get("context")
            require(type(context) is str and context.strip(), "invalid context")
            for qa in paragraph["qas"]:
                question = qa.get("question")
                require(type(question) is str and question.strip(), "invalid question")
                key = qa["id"]
                require(type(key) is str and key.strip() and key not in answers,
                        "empty or repeated question ID")
                spans = qa["answers"]
                if fmt == "hf":
                    texts, starts = spans["text"], spans["answer_start"]
                    require(type(texts) is list and type(starts) is list, "invalid answer columns")
                    pairs = list(zip(texts, starts, strict=True))
                else:
                    require(type(spans) is list, "invalid answer list")
                    pairs = [(x["text"], x["answer_start"]) for x in spans]
                for text, start in pairs:
                    require(type(text) is str and text and type(start) is int and start >= 0
                            and context[start:start+len(text)] == text, "answer span mismatch")
                if "is_impossible" in qa:
                    require(qa["is_impossible"] is (not pairs), "answerability mismatch")
                answers[key] = [text for text, _ in pairs]
    require(answers, "no questions")
    return answers


def validate(data, fmt, predictions, probabilities):
    answers = roster(data, fmt)
    for table in predictions, probabilities:
        require(type(table) is dict and table.keys() == answers.keys(), "incomplete or extra IDs")
    require(all(type(y) is str for y in predictions.values()), "prediction must be text")
    require(all(type(p) in (float, int) and 0 <= p <= 1 and math.isfinite(p)
                for p in probabilities.values()), "invalid probability")
    return answers


class Scorer:
    """Hash-check before importing the original functions or running the CLI."""

    def __init__(self, fmt, *, comparator=None):
        check_vendor()
        self.fmt = fmt
        filename, self.sha = PROGRAMS[fmt]
        self.path = HERE / "vendor" / filename
        if comparator is not None:
            require(fmt == "hf", "the comparator requires HF data")
            self.path, self.sha = comparator, PR_HASH
        self.verify()
        spec = importlib.util.spec_from_file_location("pinned_squad", self.path)
        self.native = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.native)

    def verify(self):
        require(digest(self.path) == self.sha, "upstream code changed")

    def cli(self, files, t):
        data, preds, probs = files
        self.verify()
        command = [sys.executable, "-I", "-B", self.path, data, preds,
                   "--na-prob-file", probs, "--na-prob-thresh", str(t)]
        result = subprocess.run(command, capture_output=True, check=True, timeout=90)
        return json.loads(result.stdout, object_pairs_hook=unique)

    def rows(self, data, pred, prob):
        answers = validate(data, self.fmt, pred, prob)
        flags = self.native.make_qid_to_has_ans(data)
        require(flags == {k: bool(a) for k, a in answers.items()}, "native label drift")
        grades = self.native.get_raw_scores(data, pred)
        tables = {}
        for key, grade in zip(METRICS, grades, strict=True):
            require(grade.keys() == answers.keys(), "missing or extra grade")
            rows = [(k, prob[k], grade[k], int(not flags[k])) for k in answers]
            validate_coverage(rows, list(answers))
            tables[key] = rows
        return tables


def correct(report, tables, domain):
    """Keep valid alternatives, including a plateau's noncanonical cutoff."""
    require(set(tables) == set(METRICS) and SEARCH <= report.keys(), "missing metric")
    require(type(report["total"]) is int and report["total"] == len(tables["exact"]),
            "question count mismatch")
    for rows in tables.values():
        validate_coverage(rows, [q for q, *_ in tables["exact"]])
    def identifiers(rows):
        return {q: (p, no) for q, p, _, no in rows}
    require(identifiers(tables["exact"]) == identifiers(tables["f1"]),
            "metrics disagree on decisions")
    result = report.copy()
    for metric in METRICS:
        rows = tables[metric]
        label = "best_" + metric
        value, t = report[label], report[label + "_thresh"]
        require(all(type(x) in (float, int) and math.isfinite(x) for x in (value, t)),
                "invalid search field")
        best = optimum(rows, domain=domain)
        legal = domain == "real" or 0 <= t <= 1
        if (not legal or score(rows, t, domain=domain) != best["score"]
                or not close(value, 100 * best["score"])):
            result[label] = float(100 * best["score"])
            result[label + "_thresh"] = float(best["threshold"])
        chosen = result[label + "_thresh"]
        require(score(rows, chosen, domain=domain) == best["score"], "lossy witness")
    return result


def audit(scorer, files, domain="unit", *, at=1.0, rollback=False):
    """Apply a postprocessor. Replay both metrics at every named cutoff."""
    before = list(map(digest, files))
    data, pred, prob = map(read, files)
    rows = scorer.rows(data["data"], pred, prob)
    original = scorer.cli(files, at)
    corrected = correct(original, rows, domain)
    replay = {}
    for report in original, corrected:
        for metric in METRICS:
            t = report[f"best_{metric}_thresh"]
            if t not in replay:
                raw = scorer.cli(files, t)
                require(raw["total"] == original["total"], "changed replay population")
                replay[t] = {m: raw[m] for m in METRICS}
                for m in METRICS:
                    require(close(raw[m], 100 * score(rows[m], t, domain="real")),
                            "replay differs from the declared rule")
            if report is corrected:
                require(close(replay[t][metric], report["best_" + metric]), "repair failed")
    if rollback:
        require(scorer.cli(files, at) == original, "original behavior changed")
    scorer.verify()
    require(before == list(map(digest, files)), "input changed during audit")
    return {"domain": domain, "original": original, "corrected": corrected,
            "replays": [{"threshold": t, **replay[t]} for t in sorted(replay)]}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("format", choices=PROGRAMS)
    ap.add_argument("files", nargs=3, type=Path, metavar="FILE",
                    help="dataset, predictions and no-answer probabilities in this order")
    ap.add_argument("--domain", choices=("unit", "real"), default="unit")
    args = ap.parse_args()
    try:
        result = audit(Scorer(args.format), args.files, args.domain, rollback=True)
    except ValueError as error:
        ap.error(str(error))
    except (KeyError, TypeError, AttributeError, OverflowError, OSError, subprocess.SubprocessError):
        ap.error("unreadable input, malformed dataset or failed native execution")
    print(json.dumps(result, indent=2, allow_nan=False))
