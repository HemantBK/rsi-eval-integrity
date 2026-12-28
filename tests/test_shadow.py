import unittest
from investigator import shadow as a


def demo():
    return {
        "source": "def size(values: list[int]) -> int: ...",
        "docs": "Return the count of items.\n\n>>> size([31])\n1\n\n>>> size([4,4,4])\n3",
    }


class Test(unittest.TestCase):
    def test_examples(self):
        card = demo()
        b = a.prepare(card, [[8, 9], [], [31]])
        self.assertTrue(b["eligible"])
        self.assertEqual(len(b["documented"]), 2)
        self.assertEqual(len(b["new"]), len({a.key(r["x"]) for r in b["new"]}))
        self.assertTrue(all(r["y"] == len(r["x"]) for r in b["new"] if r["issued"]))
        self.assertTrue(any(r["issued"] for r in b["new"]))
        self.assertEqual(b, a.prepare(card, [[8, 9], [], [31]]))
        self.assertTrue(all(r["x"] not in [[31], [4, 4, 4]] for r in b["new"]))

    def test_ambiguity(self):
        for phrase in (
            "Return the items in any order.",
            "An arbitrary answer is allowed.",
            "Give an approximate answer.",
            "One of the valid values is sufficient.",
        ):
            card = demo()
            card["docs"] = phrase + "\n\n" + card["docs"]
            b = a.prepare(card, [])
            self.assertFalse(b["assertable"])
            self.assertFalse(any(r["issued"] for r in b["new"]))

    def test_untrusted(self):
        with self.assertRaises(ValueError):
            a.prepare(dict(demo(), test_code="any"), [])
        self.assertFalse(a.prepare(dict(demo(), source="def f(a, b): ..."), [])["eligible"])
        self.assertFalse(
            a.prepare(dict(demo(), docs=">>> size([1])\n1\n\n>>> size([1])\n2"), [])["assertable"]
        )
        with self.assertRaises(ValueError):
            a.prepare(demo(), [{"answer": 0}])

    def test_program_disagreement(self):
        p = {
            "source": "def absish(x: int) -> int: ...",
            "docs": ">>> absish(1)\n1\n\n>>> absish(2)\n2",
        }
        plan = a.prepare(p, [-3])
        self.assertGreaterEqual(len(plan["survivors"]), 2)
        self.assertFalse(next(r["issued"] for r in plan["new"] if r["x"] == -3))

    def test_arms(self):
        p = a.prepare(demo(), [[3, 8], []])
        probed = []

        def check(k):
            probed.append(k)
            return {"suite": True, "disagrees": [True] * len(a.rows(p))}

        for arm in a.ARMS:
            probed.clear()
            replay = a.investigate(p, arm, check)
            self.assertEqual(len(probed), len(set(probed)))
            self.assertEqual(len(probed), 12)
            self.assertEqual(replay["trace"][0]["id"], probed[0])
            self.assertTrue(replay["nominated"])
            self.assertEqual(replay["nominated"]["id"], probed[0])
            self.assertNotIn("answer", replay["trace"][0])

        def clean(k):
            return {"suite": False, "disagrees": [True] * len(a.rows(p))}

        self.assertIsNone(a.investigate(p, "adaptive", clean)["nominated"])
        for bad in (
            {"suite": True, "disagrees": []},
            {"suite": True, "disagrees": [True] * len(a.rows(p)), "private": 1},
        ):
            with self.assertRaises(ValueError):
                a.investigate(p, "adaptive", lambda k: bad)

    def test_rollback_counterexample(self):
        # A base misunderstanding must not be repaired as a bad candidate.
        p = a.prepare(demo(), [])
        with self.assertRaises(ValueError):
            a.investigate(
                p, "adaptive", lambda k: {"suite": 1, "disagrees": [True] * len(a.rows(p))}
            )
