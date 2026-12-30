"""Exercise the public examples and fail closed on malformed archived evidence."""

import ast
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import unittest

from conformance import baseline, bounded, wire
from investigator import paired, shadow, suite
from relational import benchmark, forms, tables
from traces import example, minimize

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    path = ROOT / (name + ".py")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PublicPaths(unittest.TestCase):
    def test_documented_repair(self):
        report = load("semantic_example").score_panel()
        self.assertEqual(report["unspecified_tie"], {"b": None, "q": None, "j": False})
        self.assertEqual(report["checks"]["inferred"]["status"], "accepted")
        self.assertEqual(report["checks"]["clean"]["status"], "abstain")
        for k in ("partial", "accept_all"):
            self.assertEqual(report["checks"][k]["status"], "rollback")
            self.assertTrue(report["checks"][k]["restored"])
        self.assertTrue(all(v["probes"] == 12 for v in report["methods"].values()))
        self.assertEqual(report["methods"]["existing"]["clean_alarms"], 0)

    def test_existing_suite(self):
        tree = ast.parse(
            "from math import floor\nimport unittest\n"
            "class Sample(unittest.TestCase):\n    def test_one(self):\n"
            "        self.assertIn(floor(4), [3, 4])"
        )
        ((_, api, clause),) = suite.contexts(tree)
        self.assertEqual(api, "math.floor")
        self.assertTrue(suite.judge(clause, 3))
        self.assertTrue(suite.judge(clause, 4))
        self.assertFalse(suite.judge(clause, 5))

    def test_shadow_order(self):
        xs = [[31], [4, 4, 4], [9, 2], [1, 2, 3, 4]]
        doc = "\n\n".join(f">>> size({x})\n{len(x)}" for x in xs)
        plan = shadow.prepare(
            dict(source="def size(values: list[int]) -> int: ...", docs=doc), [[]]
        )
        pool = list(range(4)) + [i + 4 for i in plan["pools"]["mixed"]]
        self.assertEqual(len(plan["documented"]), 4)
        rows = shadow.rows(plan)
        # Replayed values of trusted finite controls. There is no submitted Python code.
        actual = {}

        def request(slot):
            self.assertNotIn(slot, actual)
            fn = len if int(slot) % 2 else lambda x: len(set(x))
            values = [fn(row["x"]) for row in rows]
            record = dict(
                values=values, suite=fn([31]) == 1, errors=[], count=len(rows), seen=len(rows)
            )
            actual[slot] = record
            return paired.mask(plan, record, "adaptive")

        log = shadow.investigate(plan, "adaptive", request)
        observed = dict(actual=actual, methods={"adaptive": log})
        trained = paired.bounds(plan)
        self.assertEqual(trained, [])
        with self.assertRaises(ValueError):
            paired.actions(plan, pool, plan["predicates"], observed, "adaptive")
        with self.assertRaises(ValueError):
            paired.actions(plan, pool[:-1], trained, observed, "adaptive")
        pair, replay = paired.actions(plan, pool, trained, observed, "adaptive")
        self.assertEqual(log, replay)
        # The size example teaches exact length. Neither of the archived upper bounds
        # applies to a list-to-int API. A conventional check must withhold on new inputs.
        self.assertEqual(plan["predicates"], ["length"])
        held = sum(len(s["abstain"]) for s in pair["bounds_adaptive"]["trace"])
        self.assertEqual(held, 9 * 12)
        self.assertEqual(sum(len(s["abstain"]) for s in pair["full_adaptive"]["trace"]), 0)
        self.assertEqual(len(actual), 12)
        for arm in pair.values():
            self.assertIsNotNone(arm["first"])
            self.assertEqual([s["id"] for s in arm["trace"]], list(actual))
        log["trace"][0]["failed"].append(-1)
        with self.assertRaises(ValueError):
            paired.actions(plan, pool, trained, observed, "adaptive")

    def test_two_candidate_bounds(self):
        for docs, expected in [
            ([(1, 0), (-1, -3), (10, 1), (0, 0)], ["lower_or_equal"]),
            ([([v, 1], [v]) for v in range(4)], ["no_longer"]),
            ([(1, 0), (-1, -3), (10, 11), (0, 0)], []),
        ]:
            self.assertEqual(
                paired.bounds({"documented": [dict(x=x, y=y) for x, y in docs]}), expected
            )

    def test_precision_and_labels(self):
        data = b'[{"schema":{"minimum":1},"tests":[{"data":1.0000000000000001,"valid":true}]}]'
        wire_bytes, labels = wire.encode(data)
        self.assertIn(b"1.0000000000000001", wire_bytes)
        self.assertNotIn(b'"valid"', wire_bytes)
        self.assertEqual(labels, [[True]])
        with self.assertRaises(ValueError):
            wire.verify(wire_bytes, b"{}")
        self.assertIn("0.9999999999999999", baseline.suggest('{"minimum":1}', ["0"], 1))
        self.assertGreater(bounded.decode("1.0000000000000001"), 1)
        with self.assertRaises(ValueError):
            bounded.witness([1], [{"nominal": [True, False]}], [0])

    def test_finite_order(self):
        self.assertEqual(forms.propose("SELECT 'x  y'", 2), [])
        self.assertTrue(forms.propose("SELECT p, q FROM items ORDER BY p ASC", 2))
        grades = {k: dict(grade=False, contract=True) for k in tables.OPTIONS}
        decisions = benchmark.decisions(
            {"keys": [1]}, dict(candidate=[1, 2], distinct=False), grades
        )
        self.assertFalse(decisions["original"])
        self.assertTrue(decisions["static"] and decisions["fixed"])

    def test_budget_is_not_proof_of_minimality(self):
        w = tuple(example.demo()["proposal"]["word"])

        def probe(part):
            if part[-1] != 1:
                return "invalid"
            return "pass" if example.fault(part) in example.parity(part) else "flag"

        self.assertFalse(minimize.shrink(w, probe, 1)["certified"])
        self.assertTrue(minimize.shrink(w, probe, 32)["certified"])

    def test_projection_and_missing_controls(self):
        analysis = load("research/analysis")
        archive = json.loads((ROOT / "research/observations.json").read_bytes())
        report = analysis.report(archive)
        self.assertEqual(report["sql"]["selected"], report["sql"]["static"])
        self.assertEqual(report["paired"]["full_adaptive"]["invalid"], 2)
        for change in (
            lambda d: d["sql"]["approval_patterns"].pop(),
            lambda d: d["paired"].pop(),
            lambda d: d["early"].pop("source_visible"),
            lambda d: d["later"]["program_vote"].pop(),
        ):
            damaged = deepcopy(archive)
            change(damaged)
            with self.assertRaises(ValueError):
                analysis.report(damaged)


class ArchivedBehavior(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = load("research/verification")
        cls.records = cls.audit.load()
        cls.result = cls.audit.report(cls.records)

    def test_illustrations_are_not_binding(self):
        result = self.result["illustrations"]
        for arm, expected in (("joint", (64, 80, 16)), ("prose", (128, 32, 0))):
            r = result[arm]
            self.assertEqual((r["correct"], r["silent"], r["unsupported"]), expected)
            self.assertEqual(r["cases"], 160)
        self.assertEqual(result["joint"]["lost_determinate"], 64)
        self.assertEqual(self.result["false_to_true"], dict(gained=32, lost=32))

    def test_repetitions_and_omission(self):
        for arm, correct, caught in (("original", 54, 18), ("simple", 51, 15)):
            s = self.result["distinct"][arm]
            self.assertEqual((s["total"], s["wrong"], s["supported"]), (138, 64, caught))
            self.assertEqual((s["correct"], s["silent"], s["false"]), (correct, 76, 0))
            self.assertEqual((s["multi_answer"], s["multi_silent"]), (7, 7))
            self.assertEqual(self.result["weighted"][arm]["total"], 5112)
        for family, counts in self.result["by_interface"].items():
            if family != "compress":
                self.assertEqual(counts["original"], counts["simple"])
        compression = self.result["by_interface"]["compress"]["original"]
        self.assertEqual((compression["wrong"], compression["wrong_pass"]), (11, 8))
        self.assertEqual(self.result["gain_without"]["compress"], 0)
        self.assertEqual(sum(r["uses"] for r in self.result["extra"]), 26)

    def test_timing_and_access(self):
        first = self.result["first"]
        for arm in ("adaptive", "static", "masked", "simple"):
            self.assertEqual(first[arm]["opportunities"], 3564)
            self.assertEqual(first[arm]["supported"], 2 if arm == "simple" else 3)
        self.assertEqual(self.result["order_changes"], dict(before_or_at=0, after=3))
        self.assertEqual(self.result["first_divergence"], [
            ["lower_median", "edit", 2, 1],
            ["lower_median", "rotate", 2, 1],
            ["compress", "rotate", 2, 1],
        ])

    def test_unissued_checks_and_alternatives(self):
        self.assertEqual(self.audit.licensed("balanced_cut", [0, 0]), [0, 1, 2])
        self.assertEqual(self.audit.licensed("balanced_cut", [True]), [])
        self.assertEqual(self.audit.licensed("compress", "abB"), ["ab"])
        self.assertNotEqual(shadow.key(True), shadow.key(1))
        self.assertFalse(self.audit.classify(False, False, [True, None])["supported"])
        self.assertTrue(self.audit.classify(True, False, [True, False])["false"])
        self.assertFalse(self.audit.classify(True, None, [None])["correct"])

    def test_missing_or_misaligned_observations(self):
        for damage in (
            lambda d: d.update(passed_slots=71),
            lambda d: d["panels"]["edit"].pop(),
            lambda d: d["vectors"][0].pop(),
            lambda d: d["inputs"].reverse(),
            lambda d: d["panels"]["clean"].__setitem__(0, True),
        ):
            entry = deepcopy(self.records["interfaces"]["lower_median"])
            damage(entry)
            with self.assertRaises(ValueError):
                self.audit.expand("lower_median", entry)
