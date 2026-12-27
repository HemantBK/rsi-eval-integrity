"""Regression and rejection tests. The first test group executes both CLIs."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from audit import METRICS, PROGRAMS, Scorer, audit, correct, read, validate
from controls import CASES, panel, store
from oracle import boundaries, credits


class OriginalPrograms(unittest.TestCase):
    def test_clean_command(self):
        out = subprocess.check_output([sys.executable, "-I", "-B", ROOT / "reproduce.py", "--json"])
        observed = json.loads(out)
        self.assertEqual(observed, read(ROOT / "evidence/primary.json"))
        self.assertEqual(len(observed), 6)
        self.assertEqual({(r["scorer"], r["case"]) for r in observed},
                         {(s, c) for s in PROGRAMS for c in ("tied", "reversed", "separate")})
        expected = {"tied": (100, .2, 50, 50), "reversed": (50, 0, 50, 50),
                    "separate": (100, .2, 100, 100)}
        for item in observed:
            replay = {r["threshold"]: r for r in item["replays"]}
            src = item["original"]
            for m in METRICS:
                label = "best_" + m
                t = src[label + "_thresh"]
                self.assertEqual((src[label], t, replay[t][m], item["corrected"][label]),
                                 expected[item["case"]])

    def test_nonfixture_answers_and_identity(self):
        for fmt in PROGRAMS:
            scorer = Scorer(fmt)
            original = {"Other": 0.45, "Hold": 0.45}
            data, _, _ = panel(fmt, CASES["tied"])
            questions = data["data"][0]["paragraphs"][0]["qas"]
            for q, name in zip(questions, original, strict=True):
                q["id"] = name
            for y, optimum in [("blue", 50), ("", 100)]:
                with TemporaryDirectory() as tmp:
                    files = store(Path(tmp), data, {"Other": "red kite", "Hold": y}, original)
                    result = audit(scorer, files, rollback=True)
                    self.assertEqual(result["corrected"]["best_exact"], optimum)
                    self.assertEqual(result["corrected"]["best_f1"], optimum)

    def test_missing_prediction(self):
        for fmt in PROGRAMS:
            native = Scorer(fmt)
            probs = CASES["tied"]
            data, _, _ = panel(fmt, probs)
            with TemporaryDirectory() as tmp:
                files = store(Path(tmp), data, {"A": "red kite"}, probs)
                with self.assertRaisesRegex(ValueError, "extra IDs"):
                    audit(native, files)
                # The full original CLI fails, even though a lower-level scorer skips.
                with self.assertRaises(subprocess.CalledProcessError) as original:
                    native.cli(files, 1)
                self.assertIn(b"KeyError", original.exception.stderr)

    def test_search_failure_modes(self):
        for fmt in PROGRAMS:
            native = Scorer(fmt)
            cases = {"normalized_empty": (50, 100, 100), "zero": (100, 0, 100),
                     "fractional": (75, 62.5, 62.5)}
            for case, want in cases.items():
                probs = CASES[case]
                data, pred, _ = panel(fmt, probs)
                with TemporaryDirectory() as tmp:
                    files = store(Path(tmp), data, pred, probs)
                    unit = audit(native, files)
                    real = audit(native, files, "real")
                    self.assertEqual((unit["original"]["best_f1"], unit["corrected"]["best_f1"],
                                      real["corrected"]["best_f1"]), want)
                    if case == "zero":
                        self.assertLess(real["corrected"]["best_f1_thresh"], 0)
                    if case == "normalized_empty":
                        self.assertEqual(unit["original"]["best_f1"], unit["replays"][0]["f1"])

    def test_incomplete_question_files(self):
        # These files used to earn full credit. Check the public command as well as validation.
        for fmt in PROGRAMS:
            for key, field in [("E", "context"), ("A", "question")]:
                p = {key: .5}
                data, pred, _ = panel(fmt, p)
                para = data["data"][0]["paragraphs"][0]
                owner = para if field == "context" else para["qas"][0]
                owner[field] = None
                with self.subTest(fmt=fmt, field=field), TemporaryDirectory() as tmp:
                    files = store(Path(tmp), data, pred, p)
                    result = subprocess.run([sys.executable, "-I", "-B", HERE / "audit.py", fmt,
                                             *files], capture_output=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, b"")
                    self.assertIn(("invalid " + field).encode(), result.stderr)
                for invalid in (False, 4, [], " ", ""):
                    owner[field] = invalid
                    with self.subTest(fmt=fmt, field=field, value=invalid):
                        with self.assertRaisesRegex(ValueError, "invalid " + field):
                            validate(data["data"], fmt, pred, p)

    def test_decimal_precision(self):
        # The native JSON parser reads binary64. Distinct decimal strings can collapse.
        p = json.loads('{"A":0.5,"B":0.50000000000000001}')
        self.assertEqual(p["A"], p["B"])
        for fmt in PROGRAMS:
            data, pred, _ = panel(fmt, p)
            with TemporaryDirectory() as tmp:
                files = store(Path(tmp), data, pred, p)
                result = audit(Scorer(fmt), files)
                self.assertEqual(result["corrected"]["best_exact"], 50)

    def test_comparator_digest_before_import(self):
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "other.py"
            f.write_text('raise AssertionError("an unpinned module ran")', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "upstream code changed"):
                Scorer("hf", comparator=f)


class Validation(unittest.TestCase):
    def test_roster(self):
        for fmt in PROGRAMS:
            prob = CASES["tied"]
            data, pred, _ = panel(fmt, prob)
            dataset = data["data"]
            for p, q in [({"A": "red kite"}, prob), (pred, {"A": .2}),
                         (pred | {"X": ""}, prob), (pred, prob | {"X": 0}),
                         (pred | {"A": None}, prob), (pred, prob | {"B": True}),
                         (pred, prob | {"B": float("nan")})]:
                with self.assertRaises(ValueError):
                    validate(dataset, fmt, p, q)
            for mutation in ("flag", "repeat", "offset", "omitted"):
                changed = deepcopy(dataset)
                questions = changed[0]["paragraphs"][0]["qas"]
                if mutation == "flag":
                    questions[0]["is_impossible"] = True
                if mutation == "repeat":
                    questions.append(questions[0])
                if mutation == "offset":
                    spans = questions[0]["answers"]
                    if fmt == "hf":
                        spans["answer_start"][0] = 1
                    else:
                        spans[0]["answer_start"] = 1
                if mutation == "omitted":
                    questions.pop()
                with self.assertRaises(ValueError):
                    validate(changed, fmt, pred, prob)

    def test_duplicate_key(self):
        with TemporaryDirectory() as tmp:
            f = Path(tmp) / "probabilities.json"
            f.write_text('{"q": 0.2, "q": 0.4}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                read(f)

    def test_legitimate_alternative(self):
        report = dict(total=2, best_exact=100, best_exact_thresh=.25,
                      best_f1=100, best_f1_thresh=.23, exact=50, f1=50)
        tables = {k: [("A", .2, 1, 0), ("B", .3, 0, 1)] for k in METRICS}
        before = report.copy()
        self.assertEqual(correct(report, tables, "unit"), before)
        self.assertEqual(report, before)
        changed = report | {"best_exact_thresh": .3}
        result = correct(changed, tables, "unit")
        self.assertEqual(result["best_exact_thresh"], .2)
        self.assertEqual(result["best_f1_thresh"], .23)
        self.assertEqual(result["exact"], 50)
        self.assertEqual(changed["best_exact_thresh"], .3)
        for bad in [report | {"total": 1}, report | {"best_exact": None}]:
            with self.assertRaises(ValueError):
                correct(bad, tables, "unit")
        for edit in [[("A", .3, 1, 0), ("B", .3, 0, 1)], [("B", .3, 0, 1)]]:
            with self.assertRaises(ValueError):
                correct(report, tables | {"f1": edit}, "unit")

    def test_disjoint_optima_and_normalization(self):
        p = CASES["separate_optima"]
        _, _, grades = panel("stanford", p)
        grid = boundaries(grades, p, "unit")
        self.assertEqual([max(grid, key=lambda t: grid[t][k]) for k in METRICS], [.1, .4])
        self.assertEqual(credits("the", [])["exact"], 1)
        self.assertEqual(credits("red green", ["Red blue"])["f1"], .5)


if __name__ == "__main__":
    unittest.main()
