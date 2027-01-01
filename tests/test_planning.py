"""Check the witness-planning study on instances small enough to verify by exhaustion."""

import importlib.util
from pathlib import Path
import random
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    path = ROOT / "research" / (name + ".py")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Reduced(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = load("planning")
        cls.small = cls.p.ordered_family(24, 4, 19)
        cls.ring = cls.p.unordered_family(24)

    def test_family_counts_and_single_flips(self):
        full = self.p.ordered_family()
        self.assertEqual((len(full["clean"]), len(full["faulty"])), (112, 448))
        clean = {t: table for _, t, table in full["clean"]}
        for _, t, table in full["faulty"]:
            self.assertEqual(sum(a != b for a, b in zip(table, clean[t])), 1)
        ring = self.p.unordered_family()
        self.assertEqual((len(ring["clean"]), len(ring["faulty"])), (128, 256))

    def test_witness_needs_observed_contradiction(self):
        w = self.p.witness
        self.assertTrue(w(self.small, [(5, 1), (9, 0)]))
        self.assertFalse(w(self.small, [(9, 1), (5, 0)]))
        self.assertFalse(w(self.small, [(5, 1)]))
        self.assertFalse(w(self.small, []))
        self.assertTrue(w(self.ring, [(3, 1), (4, 1)]))
        self.assertFalse(w(self.ring, [(3, 1), (3, 1), (4, 0)]))
        for fam in (self.small, self.ring):
            for _, _, table in fam["clean"]:
                self.assertFalse(w(fam, list(enumerate(table))))
            for _, _, table in fam["faulty"]:
                self.assertTrue(w(fam, list(enumerate(table))))

    def test_fixed_ceiling_is_exact_on_reduced_instances(self):
        self.assertEqual(self.p.best_fixed(self.small, 6), self.p.fixed_ceiling(self.small, 6))
        self.assertEqual(self.p.best_fixed(self.ring, 6), self.p.fixed_ceiling(self.ring, 6))
        self.assertEqual(self.p.fixed_hits(self.small, self.p.block(self.small, 6)), 20)

    def test_exact_recurrence_matches_brute_force(self):
        for fam, budgets in ((self.p.ordered_family(12, 3, 8), (1, 2, 3, 4)), (self.p.ordered_family(14, 3, 10), (2, 3, 4)),
                             (self.p.unordered_family(10), (1, 2, 3, 4))):
            for q in budgets:
                self.assertEqual(self.p.exact(fam, q), self.p.brute_force(fam, q), (fam["name"], fam["n"], q))

    def test_exact_bounds_every_policy_and_never_decreases(self):
        previous = 0
        for q in (4, 5, 6, 7):
            row = self.p.ordered_row(self.small, q, controls=False)
            for arm in ("fixed_block", "two_stage", "bisection", "bisection_uncorrected", "greedy", "greedy_high_ties",
                        "lookahead_identify", "lookahead_witness", "lookahead_witness_bisection"):
                self.assertLessEqual(row[arm], row["exact"], (q, arm))
            self.assertGreaterEqual(row["lookahead_witness"], row["greedy"])
            self.assertGreaterEqual(row["exact"], previous)
            self.assertEqual(row["clean_accused"], 0)
            previous = row["exact"]
        self.assertEqual(previous, len(self.small["faulty"]))

    def test_reduced_values(self):
        got = {q: self.p.ordered_row(self.small, q, controls=False) for q in (4, 5)}
        self.assertEqual([got[4][k] for k in ("greedy", "bisection", "lookahead_witness", "exact")], [11, 0, 25, 32])
        self.assertEqual([got[5][k] for k in ("greedy", "bisection", "lookahead_witness", "exact")], [33, 33, 40, 52])

    def test_budget_is_respected_and_cells_are_distinct(self):
        for policy in (self.p.greedy(self.small), self.p.bisection(self.small),
                       self.p.lookahead(self.small, 5, self.p.greedy(self.small), "witness")):
            for _, _, table in self.small["faulty"] + self.small["clean"]:
                for control in (None, "masked"):
                    _, cells = self.p.run(policy, self.small, table, 5, control, stop=False)
                    self.assertLessEqual(len(cells), 5)
                    self.assertEqual(len(set(cells)), len(cells))

    def test_results_do_not_depend_on_configuration_order(self):
        shuffled = dict(self.small)
        rng = random.Random(7)
        shuffled["faulty"] = rng.sample(self.small["faulty"], len(self.small["faulty"]))
        shuffled["clean"] = rng.sample(self.small["clean"], len(self.small["clean"]))
        for q in (4, 5):
            self.assertEqual(self.p.exact(shuffled, q), self.p.exact(self.small, q))
            for make in (self.p.greedy, self.p.bisection):
                self.assertEqual(self.p.census(make(shuffled), shuffled, q)["hits"],
                                 self.p.census(make(self.small), self.small, q)["hits"])

    def test_duplicate_tables_keep_their_weight(self):
        doubled = dict(self.small, faulty=self.small["faulty"] * 2)
        for q in (4, 6):
            self.assertEqual(self.p.exact(doubled, q), 2 * self.p.exact(self.small, q))

    def test_unordered_family_has_no_room_above_simple_search(self):
        for q in (4, 6, 8):
            row = self.p.unordered_row(self.ring, q)
            self.assertEqual(self.p.exact(self.ring, q), self.p.unordered_optimum(q))
            self.assertEqual(row["greedy"], row["optimum"])
            self.assertEqual(row["lookahead_witness"], row["optimum"])
            self.assertGreater(row["optimum"], row["fixed_ceiling"])


class FullSize(unittest.TestCase):
    """Cheap arms at full size. The lookahead and exact columns take minutes and are left to the script."""

    @classmethod
    def setUpClass(cls):
        cls.p = load("planning")
        cls.family = cls.p.ordered_family()

    def test_conventional_arms(self):
        p, fam = self.p, self.family
        for q, greedy, bisect, uncorrected, batch in ((6, 0, 0, 0, 36), (8, 284, 297, 297, 64), (10, 448, 448, 447, 100)):
            self.assertEqual(p.census(p.greedy(fam), fam, q)["hits"], greedy)
            self.assertEqual(p.census(p.bisection(fam), fam, q)["hits"], bisect)
            self.assertEqual(p.census(p.bisection(fam, corrected=False), fam, q)["hits"], uncorrected)
            self.assertEqual(p.two_stage(fam, q)["hits"], batch)
            self.assertEqual(p.fixed_hits(fam, p.block(fam, q)), p.fixed_ceiling(fam, q))

    def test_uncorrected_bisection_misses_one_boundary_fault(self):
        p, fam = self.p, self.family
        missed = [(name, t) for name, t, table in fam["faulty"]
                  if p.run(p.bisection(fam, corrected=False), fam, table, 12)[0] is None]
        self.assertEqual(missed, [("accept-2", 8)])

    def test_displaced_reply_control_depends_on_direction_and_ties(self):
        p, fam = self.p, self.family
        g, high = p.greedy(fam), p.greedy(fam, ties="high")
        self.assertEqual(p.census(g, fam, 8)["hits"], 284)
        self.assertEqual(p.census(g, fam, 8, "neighbor")["hits"], 405)
        self.assertEqual(p.census(g, fam, 8, "neighbor", shift=-1)["hits"], 207)
        self.assertEqual(p.census(high, fam, 8, "neighbor")["hits"], 207)
        self.assertEqual(p.census(high, fam, 8, "neighbor", shift=-1)["hits"], 405)
        self.assertEqual(p.census(g, fam, 12, "neighbor", shift=-1)["hits"], 360)
        self.assertEqual(p.census(g, fam, 8, "masked")["hits"], 11)
        self.assertEqual(p.census(g, fam, 8, "neighbor", shift=37)["hits"], 0)

    def test_earlier_search_rule_does_not_beat_conventional_search(self):
        rows = self.p.selector()
        self.assertEqual([rows[q]["seeded"] for q in (7, 8, 9, 10)], [0, 280, 392, 448])
        self.assertEqual([rows[q]["unchanged"] for q in (8, 9, 10, 12)], [0, 0, 280, 448])
        for row in rows.values():
            self.assertLessEqual(row["seeded"], row["greedy"])
            self.assertLessEqual(row["unchanged"], row["seeded"])


if __name__ == "__main__":
    unittest.main()
