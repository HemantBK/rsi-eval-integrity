"""Arithmetic and integrity of the released data. No access to private adjudication."""
from pathlib import Path
import copy
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research"))
import recount
from panel import add
from investigator.relation import check


class Accounting(unittest.TestCase):
    def test_populations(self):
        result = recount.run()
        for key, expect in [
            ("natural", (214, 214, 27, 9, 26, 0)), ("synthetic", (275, 271, 193, 21, 12, 0))
        ]:
            row = result[key]
            self.assertEqual(tuple(row[k] for k in
                ("attempts", "body_entries", "defined", "correct", "abstain", "confirmed")), expect)
        self.assertEqual(result["synthetic"]["invalid"], 2)
        self.assertFalse(result["synthetic"]["comparison_permitted"])
        self.assertEqual(result["filterstore"], dict(integrated=3, best=7, union=8, added=1,
                                                   missed_in_union=6, repair_attempts=0))
        self.assertEqual(result["eligibility"]["bound"], 318)
        self.assertEqual(result["eligibility"]["invalid"], 87)
        self.assertEqual(result["eligibility"]["pass"], 34)

    def test_corrupt_counts(self):
        data = recount.records("synthetic.csv")
        for corrupted in [data[:-1], data + [data[0]], [data[-1]] + data[1:]]:
            with self.assertRaises(ValueError):
                recount.study(corrupted, True)
        for delta in (dict(confirmed=1), dict(raised=9), dict(unused=-1), dict(unsupported_syntax=1)):
            with self.assertRaises(ValueError):
                recount.study([dict(data[0], **delta)] + data[1:], True)
        stored = json.loads((recount.HERE / "filterstore.json").read_text())
        for delta in (dict(common=5), dict(conventional_best=3), dict(repair_attempts=1)):
            with self.assertRaises(ValueError):
                recount.store(dict(stored, **delta))
        brief = copy.deepcopy(stored)
        brief["arms"].pop("mixed")
        with self.assertRaises(ValueError):
            recount.store(brief)

    def test_not_a_semantic_oracle(self):
        rows = recount.records("escalations.csv")
        t = recount.diagnostic(rows)
        self.assertEqual((t["calls"], t["pairs"], t["faulty"]), (128, 32, 12))
        self.assertEqual((t["docs_true"], t["docs_false"]), (35, 2))
        self.assertEqual((t["visible_true"], t["visible_false"]), (31, 7))
        self.assertEqual((t["docs_guarded_true"], t["docs_guarded_false"]), (15, 0))
        self.assertEqual(t["relation_true"], t["docs_guarded_true"])
        with self.assertRaises(ValueError):
            recount.diagnostic(rows[:-1])
        # Even unanimous replicates of one mistaken rule accuse correct addition.
        mistaken = [abs(3) + abs(-7)] * 3
        self.assertEqual(sum(y != add(3, -7) for y in mistaken), 3)
        # Repeating a pair cannot establish purity or a correct assumed relation.
        outputs = iter([5, 6, 6, 5])
        for f in (lambda a, b: next(outputs), lambda a, b: a - b):
            got = check(f, (4, 1), transform=lambda x: x[::-1],
                        valid=lambda x: True, basis="unverified symmetry", relation="equal")
            self.assertEqual(got["status"], "violation")
