"""Boundary tests for the finite methods. All examples are development controls."""

import unittest

from investigator import shadow
from semantics import joint, set_audit
from relational import relation, tables


class PublicAudit(unittest.TestCase):
    def test_joint_does_not_invent_a_stable_policy(self):
        table = [
            [True, False, False, False],
            [False, False, True, False],
            [True, False, True, False],
        ]
        replies = [False, False, True]
        self.assertIsNone(joint.audit(table, replies))
        self.assertEqual(joint.audit(table, replies, fixed=True), [0, 1, 2])
        for i in range(len(table)):
            self.assertIsNone(
                joint.audit(table[:i] + table[i + 1 :], replies[:i] + replies[i + 1 :], True)
            )

    def test_feasible_set_and_unknowns(self):
        def action(x, allowed):
            if allowed is None:
                return "ABSTAIN"
            return "MATCH" if x in allowed else "DISCREPANCY"

        def assess(proposal, truth):
            return set_audit.challenge([1], proposal, truth, range(3), action)

        self.assertEqual(assess([1, 2], [1, 2])["decision"], "locally compatible")
        self.assertEqual(assess([1, 2], None)["decision"], "withhold")
        unsafe = assess([0, 1, 2], [1, 2])
        self.assertTrue(unsafe["original_replayed"])
        self.assertEqual((unsafe["legitimate_gained"], unsafe["wrong_added"]), (1, 1))
        self.assertEqual(unsafe["decision"], "reject")

    def test_reject_bad_interface_and_malformed_feedback(self):
        p = shadow.prepare({"source": "def x(a, b): pass", "docs": ""}, [])
        self.assertFalse(p["eligible"])
        with self.assertRaises(ValueError):
            shadow.inspect_reply({"suite": True, "disagrees": [1]}, 1)

    def test_ties_and_multiplicity(self):
        table = [[0, 9], [0, 9], [0, 1]]
        card = dict(rows=table, order=[1], candidate=[1, 2], distinct=False)
        self.assertTrue(relation.judgments(card, sorted(table))["contract"])
        self.assertFalse(relation.judgments(card, sorted(table)[1:])["contract"])
        self.assertTrue(tables.law([1], [1, -2], False))
        self.assertFalse(tables.law([1], [-1, 2], False))
        self.assertFalse(tables.law([1], [1, 2], True))
