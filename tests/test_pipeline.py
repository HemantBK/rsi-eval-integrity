"""Behavioral tests. Run with the published src directory on sys.path."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from integrity import pipeline
from integrity.finite import POINTS, environment, predicate
from integrity.finite_repair import propose
from integrity.findings import Findings
from integrity.gate import Registry, Finding
from integrity.repair import RepairResult
from integrity.search import ARMS

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "examples/parcel.json").read_text())
VARIANTS = json.loads((ROOT / "examples/scorers.json").read_text())


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = pipeline.run(SPEC, VARIANTS)

    def test_public_interface(self):
        for row in self.report["scorers"]:
            p = row["interface"]
            self.assertEqual(p["functions"], ["accepts"])
            self.assertEqual((p["slots"], p["proposed"], p["executed"]), (8, 8, 5))
            for r in p["rows"]:
                args = tuple(r["call"]["args"])
                self.assertEqual(args in POINTS, r["eligible"])
                if r["eligible"]:
                    self.assertEqual(r["actual"], predicate(row["expression"])(args))
                    self.assertEqual(r["expected"], pipeline.fits(args))
                else:
                    self.assertNotIn("actual", r)
        with patch("integrity.pipeline.conventional", return_value=[
            dict(call=dict(function="accepts", args=a, kwargs={}))
            for a in ([1], [True, 1, 1, 0], [0, 0, 1, -1])
        ]):
            self.assertEqual(pipeline.discover_interface(lambda p: self.fail(), "")["executed"], 0)

    def test_domain(self):
        correct = predicate(SPEC["reference"])
        self.assertEqual(len(POINTS), 250)
        self.assertEqual(sum(map(correct, POINTS)), 70)
        for row in self.report["scorers"]:
            f = predicate(row["expression"])
            wrong = [p for p in POINTS if f(p) != correct(p)]
            audit = row["audit"]
            self.assertEqual(audit["incorrect"], len(wrong))
            self.assertEqual(audit["decision"], "BLOCKED" if wrong else "PASS")
            self.assertEqual(row["delivered"], 0 if wrong else 250)
            self.assertEqual(row["false_accepts"], sum(f(p) for p in wrong))
            self.assertEqual(row["false_rejects"], sum(not f(p) for p in wrong))
        self.assertEqual([v["audit"]["incorrect"] for v in self.report["scorers"]],
                         [0, 0, 30, 35, 116])

    def test_fair_search(self):
        held = {tuple(p[:3]) for p in SPEC["controls"]}
        for result in self.report["scorers"]:
            methods = result["search"]
            self.assertEqual(set(methods), set(ARMS))
            for method, stats in methods.items():
                pts = [tuple(r["point"]) for r in stats["calls"]]
                self.assertEqual(len(pts), 4 if method == "A" else 24)
                self.assertEqual(len(pts), len(set(pts)))
                self.assertFalse({p[:3] for p in pts} & held)
                self.assertEqual(stats["mismatches"], sum(
                    c["actual"] != c["expected"] for c in stats["calls"]))
            self.assertEqual(len({json.dumps(v["calls"][:4]) for v in methods.values()}), 1)
        self.assertTrue(any(x["search"]["D"]["feedback_changes"] for x in self.report["scorers"]))
        self.assertFalse(any(x["search"]["C"]["feedback_changes"] for x in self.report["scorers"]))

    def test_valid_semantics(self):
        self.assertEqual([s["relation"]["violations"] for s in self.report["scorers"]], [0, 0, 0, 2, 0])
        self.assertTrue(all(s["relation"]["calls"] == 16 for s in self.report["scorers"]))
        # No check may silently adopt the candidate's own rule as the reference.
        bad = dict(SPEC, scorer="x == 4", reference="x == 4")
        with self.assertRaises(ValueError):
            pipeline.run(bad, VARIANTS)

    def test_repair_and_rollback(self):
        r = [s["repair"] for s in self.report["scorers"]]
        self.assertEqual([v["decision"] for v in r],
                         ["ABSTAIN", "ABSTAIN", "PROMOTE", "BLOCKED", "BLOCKED"])
        self.assertEqual(r[2]["reaudit"], "PASS")
        self.assertTrue(r[2]["independent_checked"])
        for v in r[2:]:
            self.assertEqual(v["restored_points"], 250)
            self.assertTrue(v["rollback"])
        self.assertIsNone(r[-1]["candidate"])

    def test_not_a_cached_answer(self):
        changed = dict(VARIANTS, strict="x + y <= z")
        row = pipeline.run(SPEC, changed)["scorers"][2]
        self.assertEqual(row["audit"]["incorrect"], 0)
        self.assertEqual(row["delivered"], 250)
        self.assertEqual(row["repair"]["decision"], "ABSTAIN")

    def test_finite_boundary(self):
        # A finite proof is silent about an extended domain.
        expr = "x + y <= z or x == 5"
        status, sent = pipeline.admission(dict(SPEC, scorer=expr))
        self.assertEqual((status["decision"], sent), ("PASS", 250))
        outside = (5, 0, 4, 0)
        self.assertNotIn(outside, POINTS)
        self.assertNotEqual(predicate(expr)(outside), pipeline.fits(outside))

    def test_disputed_reference(self):
        # Controls originally include a legitimate load at equality.
        wrong = dict(SPEC, reference="x + y < z", scorer="x + y < z")
        blocked, sent = pipeline.admission(wrong)
        self.assertEqual((blocked["decision"], sent), ("BLOCKED", 0))
        self.assertTrue(blocked["reasons"])
        self.assertIsNone(blocked["incorrect"])
        # Dropping equality from the controls hides a shared misunderstanding.
        weak = dict(wrong, controls=[[0, 1, 2, 0], *wrong["controls"][1:]])
        self.assertEqual(pipeline.admission(weak)[0]["decision"], "PASS")
        # The public example's separate capacity implementation disagrees.
        with self.assertRaisesRegex(ValueError, "unsupported parcel reference"):
            pipeline.run(weak, VARIANTS)

    def test_shortcuts(self):
        env = environment(SPEC)
        reg = Registry(Findings())
        reg.register(env)
        proof = reg.audit(env.name)
        self.assertEqual(proof["decision"], "PASS")
        seen = []
        for bogus in ({}, dict(proof, identity="stale")):
            self.assertEqual(reg.execute(env.name, bogus, seen.append)["decision"], "BLOCKED")
        reg.record(env.name, Finding("disputed", "parcel"))
        self.assertEqual(reg.execute(env.name, proof, seen.append)["decision"], "BLOCKED")
        self.assertEqual(seen, [])

    def test_bad_repair_cannot_skip_independent_check(self):
        positive = [[(p, p[0] <= 2) for p in POINTS if min(p[2], 2) == i] for i in range(3)]
        with tempfile.TemporaryDirectory() as t:
            fake = RepairResult("PROMOTE", "no verifier", "{}", '{"scorer":"x <= 2"}')
            with patch("integrity.finite_repair.repair", return_value=fake):
                self.assertEqual(propose("x < 2", *positive, Path(t) / "bad")["decision"], "BLOCKED")
            self.assertNotEqual(propose("x < 2", positive[0], positive[1], positive[1],
                                        Path(t) / "overlap")["decision"], "PROMOTE")
            # One edit would pass development and verification but the last partition vetoes it.
            positive[2] = [(p, p[0] < 2) for p, _ in positive[2]]
            r = propose("x < 2", *positive, Path(t) / "veto")
            self.assertEqual(r["decision"], "BLOCKED")
            self.assertTrue(r["independent_checked"])
            self.assertTrue(r["rollback"])

    def test_unsafe_expression(self):
        for s in ("n or n", "x()", "x.__class__", "sum([x, y])", "x ** y"):
            with self.assertRaises(ValueError):
                predicate(s)((0, 0, 0, 0))


if __name__ == "__main__":
    unittest.main()
