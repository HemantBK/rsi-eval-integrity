"""Check the repair-identifiability counts from first principles and on a hand-sized instance."""

from fractions import Fraction
import importlib.util
import itertools
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    path = ROOT / "research" / (name + ".py")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


class Identifiability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = load("repair_identifiability")
        cls.p = cls.r.planning
        cls.family = cls.p.ordered_family()

    def test_structure(self):
        s = self.r.structure(self.family)
        self.assertEqual((s["faulty"], s["behaviors"], s["unique"]), (448, 338, 228))
        self.assertEqual((s["ambiguous_classes"], s["ambiguous_configurations"], s["largest_class"]), (110, 220, 2))
        self.assertEqual(s["faulty_tables_equal_to_a_clean_table"], 0)
        self.assertEqual(s["same_table_same_repair"], 0)
        self.assertEqual(s["unique"] + s["ambiguous_configurations"], s["faulty"])

    def test_grouping_against_pairwise_comparison(self):
        small = self.p.ordered_family(24, 4, 19)
        faulty = small["faulty"]
        pairs = sum(a[2] == b[2] for a, b in itertools.combinations(faulty, 2))
        self.assertEqual(pairs, self.r.structure(small)["ambiguous_classes"])
        for a, b in itertools.combinations(faulty, 2):
            if a[2] == b[2]:
                self.assertEqual({a[0], b[0]}, {"accept-2", "reject+1"})
                self.assertEqual(abs(a[1] - b[1]), 2)

    def test_policies(self):
        got = {p: self.r.evaluate(self.family, p) for p in ("first", "fewest-edits", "withhold", "clarify")}
        for name in ("first", "fewest-edits"):
            self.assertEqual((got[name]["correct"], got[name]["withheld"], got[name]["incorrect"]), (338, 0, 110))
            self.assertEqual(got[name]["clarifications"], 0)
        self.assertEqual((got["withhold"]["correct"], got["withhold"]["withheld"], got["withhold"]["incorrect"]), (228, 220, 0))
        self.assertEqual((got["clarify"]["correct"], got["clarify"]["withheld"], got["clarify"]["incorrect"]), (448, 0, 0))
        self.assertEqual(got["clarify"]["clarifications"], 220)
        self.assertEqual(got["first"]["wrong_cells_in_rejected"], 220)

    def test_decision_depends_only_on_the_table(self):
        for policy in ("first", "fewest-edits", "withhold"):
            seen = {}
            for _, _, table in self.family["faulty"]:
                decision = self.r.decide(self.family, table, policy)
                self.assertEqual(seen.setdefault(table, decision), decision)
        def refuse(cell):
            raise AssertionError("clarification requested where the repair is determined")
        for table, members in self.r.classes(self.family).items():
            if len(members) == 1:
                self.assertEqual(self.r.decide(self.family, table, "clarify", refuse)[1], 0)

    def test_verification_rejects_the_rival_repair(self):
        for table, members in self.r.classes(self.family).items():
            if len(members) == 2:
                a, b = (self.r.intended(self.family, t) for _, t in members)
                self.assertEqual(self.r.verify(a, a), 0)
                self.assertEqual(self.r.verify(a, b), 2)

    def test_no_rule_beats_the_bound_on_a_small_instance(self):
        small = self.p.ordered_family(12, 3, 8)
        groups = self.r.classes(small)
        ambiguous = [m for m in groups.values() if len(m) == 2]
        bound, total = self.r.best_without_clarification(small)
        self.assertEqual(total, len(small["faulty"]))
        singles = sum(len(m) == 1 for m in groups.values())
        scores = set()
        for choice in itertools.product((0, 1), repeat=len(ambiguous)):      # every deterministic committing rule
            correct = sum(self.r.intended(small, members[c][1]) == self.r.intended(small, t)
                          for members, c in zip(ambiguous, choice) for _, t in members)
            scores.add(singles + correct)
        self.assertEqual(scores, {bound})                                    # a mixture of these rules earns the same

    def test_prior_changes_the_bound_but_not_the_ambiguity(self):
        skew, total = self.r.best_without_clarification(self.family, lambda n, t: 3 if n.startswith("accept") else 1)
        self.assertEqual((skew, total), (786, 896))
        self.assertLess(skew, total)
        only, total = self.r.best_without_clarification(self.family, lambda n, t: 0 if n.startswith("reject") else 1)
        self.assertEqual(only, total)

    def test_query_schedule(self):
        to_table, to_witness = self.r.probes(self.family)
        self.assertEqual(len(to_table), 448)
        self.assertTrue(all(a <= b for a, b in zip(to_table, to_witness)))
        distinct = len({t for _, _, t in self.family["faulty"] + self.family["clean"]})
        self.assertEqual(distinct, 450)
        self.assertGreaterEqual(max(to_table), (distinct - 1).bit_length())
        self.assertEqual((sum(to_witness), max(to_witness)), (3924, 10))

    def test_example(self):
        rows = self.r.example()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["replies"], "00010111")
        self.assertEqual(sorted(rows[0]["repairs"]), ["00000111", "00011111"])


if __name__ == "__main__":
    unittest.main()
