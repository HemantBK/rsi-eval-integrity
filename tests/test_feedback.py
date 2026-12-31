"""Guard empirical conclusions, independent witness checks and repair eligibility."""

from copy import deepcopy
import importlib.util
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from integrity import clarification as rules
from integrity.finite import predicate
from semantics import planner

spec = importlib.util.spec_from_file_location(
    "feedback_replay", Path(__file__).resolve().parents[1] / "research/feedback.py"
)
feedback = importlib.util.module_from_spec(spec)
spec.loader.exec_module(feedback)


class PairedEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = feedback.run()

    def test_no_dropping_or_converting_silence(self):
        expected = {
            "arrays": (15, 16, 3, 4, 900),
            "finite": (5, 7, 1, 3, 480),
            "suite": (8, 8, 0, 0, 672),
            "policy": (33, 33, 1, 1, 1440),
        }
        for name, (a, b, win, loss, cost) in expected.items():
            panel = self.report["archived"][name]
            arm = panel["methods"]["adaptive"]
            other = panel["methods"][feedback.PANELS[name][0]]
            self.assertEqual(
                (
                    arm["hits"],
                    other["hits"],
                    other["primary_only"],
                    other["other_only"],
                ),
                (a, b, win, loss),
            )
            for result in panel["methods"].values():
                self.assertEqual(result["hits"] + result["missed"], panel["faults"])
                self.assertEqual(
                    result["hits"] + result["unsupported"] + result["silent"],
                    panel["subjects"],
                )
                self.assertEqual(result["cost"], cost)
        literal = self.report["archived"]["arrays"]["methods"]["literal"]
        self.assertEqual((literal["unsupported"], literal["clean_flags"]), (25, 6))
        self.assertEqual(
            self.report["retrospective"]["clause"], {"+": 69, "p": 27, "r": 0}
        )

    def test_reject_changed_archive_and_unpaired_row(self):
        with TemporaryDirectory() as root:
            p = Path(root) / "feedback.json"
            p.write_text("{}")
            with self.assertRaisesRegex(ValueError, "archive"):
                feedback.load(p)
        panel = feedback.load()["archive"]["suite"]
        panel["rows"][0][3].pop()
        with self.assertRaisesRegex(ValueError, "unpaired"):
            feedback.archive("suite", panel)

    def test_timing_and_weak_baseline(self):
        settings = self.report["settings"]
        self.assertEqual(settings["kinds"], {"point": 8, "joint": 22, "lawful": 18})
        self.assertEqual(settings["witness_sizes"], {1: 4, 2: 13, 3: 2, 4: 5})
        masked = settings["methods"]["masked"]
        self.assertEqual(
            (
                masked["primary_only"],
                masked["other_only"],
                masked["wins_earlier"],
                masked["wins_on_decision"],
            ),
            (3, 2, 0, 3),
        )
        for m in ("joint", "static", "greedy"):
            s = settings["methods"][m]
            self.assertEqual(
                (s["hits"], s["silent"], s["cost"], s["clean_flags"]), (24, 24, 192, 0)
            )

    def test_discretion_changes_what_is_evidence(self):
        table = tuple(
            map(feedback.decode, feedback.load()["settings"]["rounding"]["profiles"])
        )
        history = [(11, 0), (2, 0), (0, 1), (6, 0)]
        self.assertIsNone(planner.authority(table, history, False))
        self.assertEqual(planner.authority(table, history), [0, 1, 2, 3])
        for j in range(4):
            self.assertIsNone(planner.authority(table, history[:j] + history[j + 1 :]))
        # If a lawful profile was omitted, even a minimal joint proof can be spurious.
        missing = list(table[0])
        for i, v in history:
            missing[i] = v
        self.assertIsNone(planner.authority(table + (tuple(missing),), history))
        with self.assertRaises(ValueError):
            planner.investigate(table, "joint", lambda i: False)

    def test_script_edits_do_not_get_credit_for_table_overlays(self):
        results = self.report["base_repairs"]
        self.assertEqual(results["minimum"], results["guarded"])
        self.assertEqual(results["guarded"]["source_exact"], 12)
        self.assertEqual(
            (results["lookup"]["exact"], results["lookup"]["source_exact"]), (12, 0)
        )
        self.assertEqual(
            (results["masked"]["source_exact"], results["masked"]["remaining"]),
            (6, 168),
        )
        self.assertEqual(
            (results["first"]["introduced"], results["first"]["alternative_loss"]),
            (1056, 508),
        )


class Clarification(unittest.TestCase):
    def test_unknown_point_does_not_authorize_an_edit(self):
        item = feedback.load()["repairs"][0]
        card = item["card"]
        question, cells, _, common = rules.known(card)
        point = next(
            k for k in cells if cells[k] == cells[question] and rules.part(k) == "D"
        ) + (0,)
        self.assertIsNone(common[cells[point[:3]]])
        source = item["programs"][0]
        with self.assertRaisesRegex(ValueError, "unlicensed"):
            rules.propose(card, source, point, "guarded", True)
        self.assertEqual(
            rules.propose(card, source, None, "guarded", True)["kind"], "none"
        )
        with self.assertRaisesRegex(ValueError, "teacher"):
            rules.propose(card, source, None, "masked", False)
        with self.assertRaisesRegex(ValueError, "grade"):
            rules.investigate(card, lambda p: 1)
        conflict = deepcopy(card)
        x, y, z, ok = card["examples"][0]
        conflict["examples"].append([x, y, z, not ok])
        with self.assertRaisesRegex(ValueError, "conflicting"):
            rules.infer(conflict)

    def test_consistent_graders_are_silent(self):
        for pair in feedback.load()["repairs"]:
            card = pair["card"]
            _, _, worlds, _ = rules.known(card)
            for law in worlds:
                expr = rules.render(card["atoms"], law, "1 == 0")
                t = rules.investigate(card, predicate(expr))
                self.assertEqual(len(t["rows"]), 24)
                self.assertIsNone(t["first"])

    def test_simple_completion_tie_is_forced(self):
        # Encode each feature subset as an integer, independently of the compiler.
        masks = range(8)
        laws = [
            w
            for w in product((0, 1), repeat=8)
            if all(w[i] <= w[j] for i in masks for j in masks if i & j == i)
        ]
        self.assertEqual(set(laws), set(rules.ALL))
        count = 0
        for facts in product((-1, 0, 1), repeat=8):
            if 0 not in facts or 1 not in facts:
                continue
            possible = [
                w
                for w in laws
                if all(y == -1 or y == w[i] for i, y in enumerate(facts))
            ]
            if len(possible) != 2:
                continue
            (unresolved,) = [i for i in masks if possible[0][i] != possible[1][i]]
            for law in possible:
                positive = [
                    i for i in masks if facts[i] == 1 or (i == unresolved and law[i])
                ]
                least = tuple(any(i & j == i for i in positive) for j in masks)
                self.assertEqual(least, law)
                count += 1
        self.assertEqual(count, 816)
