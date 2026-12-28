from copy import deepcopy
import json, unittest
from semantics import laws
from semantics.bounded import assess
from integrity.controls import _require as need


def panel(scores, yes, no):
    return [
        dict(scores=dict(scores), candidate=k, accepted=y)
        for keys, y in ((yes, True), (no, False))
        for k in keys
    ]


def discovery():
    return panel(dict(c=4, a=4, b=1), "ca", "b")


def fresh():
    return panel(dict(h=-7, i=-5, j=-5), "ij", "h")


def canonical(scores, candidate):
    return candidate == max(scores, key=scores.get)


def all_best(scores, candidate):
    return scores[candidate] == max(scores.values())


def examples():
    def partial(scores, candidate):
        return canonical(scores, candidate) or (
            scores[candidate] >= 0 and all_best(scores, candidate)
        )

    def over(scores, candidate):
        return True

    return dict(
        conditional=assess(canonical, all_best, discovery(), fresh),
        partial=assess(canonical, partial, discovery(), fresh),
        permissive=assess(canonical, over, discovery(), fresh),
        clean=assess(all_best, over, discovery(), fresh),
    )


class Bounds(unittest.TestCase):
    def test_alternatives(self):
        # Use the existing finite hypothesis query to locate a distinguishing case.
        start = panel(dict(m=9, n=2), "m", "n")
        x = discovery()
        split = laws.distinguish(start, [x[0]["scores"]])
        need(split is not None and split["candidate"] in ("a", "c"), "no useful tie")
        self.assertEqual(laws.infer(start + x, x[0]["scores"])["hypotheses"], ["max"])
        history = []

        def instrument(fn):
            def observed(scores, candidate):
                history.append((fn.__name__, tuple(scores)))
                return fn(scores, candidate)

            return observed

        def independent():
            history.append("open")
            return fresh()

        before = deepcopy(x)
        result = assess(instrument(canonical), instrument(all_best), x, independent)
        self.assertEqual(x, before)
        self.assertEqual(result["status"], "accepted")
        self.assertEqual(history.index("open"), 9)
        self.assertEqual(history.count("open"), 1)
        self.assertEqual(history[6][1], tuple("bac"))
        self.assertEqual(result["calls"], len(history) - 1)
        self.assertEqual(result["calls"], 18)
        self.assertEqual(result["counts"]["independent_multi"], 1)
        self.assertEqual(json.loads(json.dumps(result)), result)
        missing = panel(dict(u=None, v=3, w=3), "vw", "u")

        def ignore_missing(s, k):
            return s[k] is not None and s[k] == max(v for v in s.values() if v is not None)

        def first_available(s, k):
            return k == max((j for j in s if s[j] is not None), key=s.get)

        self.assertEqual(
            assess(first_available, ignore_missing, x, lambda: missing)["status"], "accepted"
        )

    def test_rollback(self):
        runs = examples()
        for name, calls, requests in [("partial", 24, 1), ("permissive", 12, 0)]:
            r = runs[name]
            self.assertEqual(
                (r["status"], r["calls"], r["independent_calls"]), ("rollback", calls, requests)
            )
            self.assertTrue(r["restored"])
        self.assertGreater(runs["partial"]["counts"]["independent_errors"], 0)

        def brittle(s, k):
            return all_best(s, k) and next(iter(s)) != "b"

        self.assertEqual(assess(canonical, brittle, discovery(), fresh)["independent_calls"], 0)

        def too_broad(s, k):
            return min(s.values()) < 0 or all_best(s, k)

        self.assertEqual(assess(canonical, too_broad, discovery(), fresh)["status"], "rollback")
        attempts = []

        def unstable(s, k):
            attempts.append(k)
            return canonical(s, k) if len(attempts) <= 3 else True

        r = assess(unstable, lambda s, k: True, discovery(), fresh)
        self.assertEqual((r["status"], r["restored"]), ("abstain", False))

    def test_invalid(self):
        x = discovery()
        for k, v in [
            ("accepted", 1),
            ("scores", {"a": 1, "c": False}),
            ("candidate", True),
            ("candidate", "out"),
            ("scores", {"c": 4.0}),
            ("extra", None),
        ]:
            bad = deepcopy(x)
            bad[0][k] = v
            self.assertEqual(assess(canonical, all_best, bad, fresh)["calls"], 0)

        def circular(*args):
            return all_best(*args) if args else fresh()

        self.assertEqual(assess(canonical, circular, x, circular)["status"], "abstain")

        class Circular:
            def operation(self, *args):
                return circular(*args)

        obj = Circular()
        self.assertEqual(assess(canonical, obj.operation, x, obj.operation)["status"], "abstain")
        reversed_panel = panel(dict(b=1, a=4, c=4), "ac", "b")
        for held in (
            x,
            reversed_panel,
            fresh() + x,
            fresh()[:2],
            fresh()[1:],
            [],
            fresh() + [fresh()[0]],
            fresh() + [dict(fresh()[0], accepted=False)],
        ):
            r = assess(canonical, all_best, x, lambda: held)
            self.assertEqual(r["status"], "abstain")
            self.assertTrue(r["restored"])
        self.assertEqual(assess(canonical, all_best, x[:2], fresh)["independent_calls"], 0)

        def corrupt(s, k):
            s[k] = True
            return True

        def fail(s, k):
            raise RuntimeError

        for bad in (corrupt, fail, lambda s, k: 1):
            before = deepcopy(x)
            r = assess(canonical, bad, x, fresh)
            self.assertEqual((r["status"], r["calls"], r["independent_calls"]), ("rollback", 7, 0))
            self.assertEqual(x, before)
            r = assess(bad, all_best, x, fresh)
            self.assertEqual((r["status"], r["calls"]), ("abstain", 1))
        r = assess(canonical, all_best, x, lambda: 1 / 0)
        self.assertEqual((r["status"], r["calls"], r["independent_calls"]), ("abstain", 12, 1))

    def test_clean(self):
        def forbidden(*args):
            raise AssertionError("unexpected call")

        r = assess(all_best, forbidden, discovery(), forbidden)
        self.assertEqual((r["status"], r["calls"], r["independent_calls"]), ("abstain", 3, 0))
        self.assertEqual(r["counts"]["proposed"], 0)
        self.assertEqual(r["counts"]["discovery_defects"], 0)
