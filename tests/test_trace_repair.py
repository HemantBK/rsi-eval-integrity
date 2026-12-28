from copy import deepcopy
import unittest
from traces import patch, example as ex


class Tests(unittest.TestCase):
    def test_propose(self):
        old = deepcopy(ex.OLD)
        frozen, observations = ex.discovery()
        self.assertEqual(len(observations), 15)
        p = patch.propose(frozen, observations)
        self.assertEqual(p.word, (0, 0, 0, 1))
        self.assertNotIn(p.word, old)
        self.assertEqual(p.allowed, (-1, 1))
        self.assertEqual(p.actual, 0)
        self.assertIn(p.control, old)
        self.assertIn(p.matched, old[p.control])
        with self.assertRaises(AttributeError):
            p.allowed = (1,)
        observations[p.word] = -1
        self.assertEqual(p.actual, 0)
        self.assertIsNone(patch.propose(frozen, observations))
        observations.pop(p.word)
        with self.assertRaises(ValueError):
            patch.propose(frozen, observations)
        with self.assertRaises(ValueError):
            patch.freeze(old, {**old, (0, 0, 0, 1): (1, 1)})
        with self.assertRaises(ValueError):
            patch.freeze(old, {**old, (True, 0): (1,)})
        self.assertEqual(old, ex.OLD)

    def test_accept(self):
        result = ex.demo()
        self.assertEqual(result["verified"]["status"], "VERIFIED")
        self.assertEqual(result["verified"]["candidate"][-1], ((0, 0, 0, 1), (-1, 1)))
        self.assertEqual(result["forecast_pair"]["exact_matched"], 1)
        self.assertEqual(result["baseline_passes"], [True, True, True])
        self.assertEqual(result["candidate_passes"], [False, True, True])
        self.assertEqual(result["single_passes"], [False, True, False])
        self.assertEqual(result["original_bit_single_passes"], [False, True, True])
        self.assertEqual(result["verified"]["calls"], [18, 18, 18])
        self.assertEqual(result["verified"]["truth_calls"], 6)

    def test_reject(self):
        p = patch.propose(*ex.discovery())

        def reject(reason, **kw):
            r = ex.adjudicate(kw.pop("proposal", p), **kw)
            self.assertEqual(r["status"], "ABSTAIN")
            self.assertIsNone(r["candidate"])
            self.assertIn(reason, r["reason"])

        for wrong in [(1,), (-1,), (-1, 1, 2), (2,)]:
            reject("disputed", proposal=p._replace(allowed=wrong))
        reject("new", proposal=p._replace(word=p.control))
        reject("malformed", proposal=p._replace(actual=False))
        reject("malformed", proposal=p._replace(allowed=(True,)))
        reject("malformed", target=lambda w: False)
        reject("malformed", target=lambda w: 0.0)
        reject("malformed", reference=lambda w: (False,))
        reject("reference", reference=None)
        reject("replay", target=lambda w: ex.positive(w))
        reject("alternatives", alternatives=(ex.positive, ex.positive))
        reject(
            "legitimate", alternatives=(ex.positive, lambda w: 0 if w == p.word else ex.negative(w))
        )
        reject("prior", target=lambda w: 0)
        reject("regression", regressions=())
        reject("regression", regressions=(p.word,))
        reject("regression", regressions=(ex.EXTRA[0], ex.EXTRA[0]))
        reject(
            "legitimate",
            alternatives=(ex.positive, lambda w: 9 if w == ex.EXTRA[-1] else ex.negative(w)),
        )
        reject("stale", old={**ex.OLD, (1, 1): (0,)})
        reject("stale", old={**ex.OLD, (1,): (0, 1)})

    def test_rollback(self):
        p = patch.propose(*ex.discovery())
        baseline = deepcopy(ex.OLD)
        for proposal in (p, p._replace(allowed=(1,))):
            result = ex.adjudicate(proposal)
            self.assertEqual(dict(result["restored"]), baseline)
            self.assertEqual(ex.OLD, baseline)
        result = ex.adjudicate(p)
        self.assertTrue(result["rollback"])
        self.assertEqual(result["candidate"][:-1], result["restored"])
        calls = []

        def unstable(w):
            calls.append(w)
            return 9 if calls.count(w) == 3 and w == p.control else ex.fault(w)

        failed = ex.adjudicate(p, target=unstable)
        self.assertEqual(failed["status"], "ABSTAIN")
        self.assertFalse(failed["rollback"])
        self.assertIn("rollback", failed["reason"])
        self.assertIsNone(failed["candidate"])
        self.assertEqual(dict(failed["restored"]), baseline)
