from copy import deepcopy
import unittest
from traces.selection import select
from traces import tracegen, comparison as example


class Tests(unittest.TestCase):
    def test_schedule(self):
        for args in [([0, 1], 1, 3, 5, 17), ([-2, 0, 3], 2, 2, 6, 23), ([0], 1, 3, 6, 7)]:
            fixed = tracegen.propose(*args)
            k = (args[3] + 1) // 2
            table = {tuple(w): ((1,), (2,)) for w in fixed}
            for mode in ("spec", "static"):
                plan = select(*args, table, [], mode=mode)
                self.assertEqual(plan[:k], fixed[:k])
                self.assertEqual(len(plan), len(fixed))
                history = [(w, 0) for w in fixed[:k]]
                late = select(*args, table, history, mode=mode)
                self.assertEqual(len(late), len(fixed[k:]))
                self.assertEqual(len(set(map(tuple, fixed[:k] + late))), len(fixed))
                self.assertTrue(
                    all(
                        len(w) in range(args[1], args[2] + 1) and set(w) <= set(args[0])
                        for w in late
                    )
                )
                self.assertEqual(select(*args, table, [(w, 0) for w in plan], mode=mode), [])
        with self.assertRaises(ValueError):
            select([0], 1, 2, 3, 0, {}, [([0], 1), ([0], 1)], mode="spec")
        with self.assertRaises(ValueError):
            select([0, 1], 1, 3, 70, 0, {}, [], mode="static")

    def test_feedback(self):
        args = ([0, 1], 3, 3, 4, 0)
        f = {(0, 0, 0): ((0,),), (1, 1, 1): ((0,),), (0, 0, 1): ((0,),), (1, 1, 0): ((0,),)}
        h = [([0, 0, 0], 1), ([1, 1, 1], 0)]
        swapped = [([0, 0, 0], 0), ([1, 1, 1], 1)]
        original = deepcopy((h, f))
        for past, w in [(h, [0, 0, 1]), (swapped, [1, 1, 0])]:
            self.assertEqual(select(*args, f, past, mode="spec")[0], w)
            next_h = past + [(w, 9)]
            recovery = select(*args, f, next_h, mode="spec")
            self.assertEqual(recovery, tracegen.propose(*args, history=next_h))
        self.assertEqual(
            select(*args, f, h, mode="static"), select(*args, f, swapped, mode="static")
        )
        self.assertEqual(original, (h, f))

    def test_uncertainty(self):
        args = ([0, 1], 3, 3, 4, 0)
        past = [([0, 0, 0], -1), ([1, 1, 1], 1)]
        fixed = tracegen.propose(*args, history=past)
        for table in [
            {},
            {(0, 0, 0): (None,), (0, 0, 1): (None,)},
            {(0, 0, 0): ((-1, 1),), (0, 0, 1): ((1,),)},
            {(1, 1, 1): ((0,),), (0, 0, 1): (None,)},
        ]:
            self.assertEqual(select(*args, table, past, mode="spec"), fixed)
        for bad in [
            {(0, 0, 0): ((True,),)},
            {(0, 0, 0): ((1, 1),)},
            {(0, 0, 0): ((2, 1),)},
            {(0, 0, 0): ((1, 2, 3),)},
            {(0, 0, 0): ((1,),) * 4},
            {(0, 0, 0): ([1],)},
            {(1, 0, 1): (None,), (0, 0, 0): (None, None)},
            {(0, 0, False): ((1,),)},
            {(2, 0, 0): ((1,),)},
            {(0, 1): (None,)},
        ]:
            with self.assertRaises(ValueError):
                select(*args, bad, past, mode="spec")

    def test_experiment(self):
        rows = example.compare()
        self.assertEqual(len(rows), 15)
        structural = tracegen.propose(*example.ARGS)
        for row in rows:
            self.assertEqual(row["words"][:6], structural[:6])
            self.assertEqual(len(set(map(tuple, row["words"]))), 12)
            self.assertEqual(row["actions"], 72)
            self.assertEqual(row["false_flags"][0], 0)
            self.assertEqual(row["coverage"] <= 22, True)
            if row["subject"] != "Drop":
                self.assertEqual(row["wrong"], 0)
            for i, feedback in enumerate(row["feedback"]):
                previous = row["outputs"][:i]
                if row["method"] == "rotated":
                    previous = previous[1:] + previous[:1]
                self.assertEqual(feedback, previous)
        # The predicted rotation effect failed. Lock the observed null result.
        for subject in ("Bit", "Alternative", "Drop"):
            r = {row["method"]: row for row in rows if row["subject"] == subject}
            self.assertNotEqual(r["spec"]["feedback"], r["rotated"]["feedback"])
            self.assertEqual(r["spec"]["words"], r["rotated"]["words"])
            self.assertEqual(r["spec"]["words"], r["static"]["words"])
        self.assertEqual(len(r["adaptive"]["unique"]), 1)
        self.assertEqual(len(r["spec"]["unique"]), 0)
        # Post hoc diagnostic on the first two Bit calls. No new subject actions.
        bit = rows[0]
        h = list(zip(bit["words"][:2], bit["outputs"][:2]))
        swapped = list(zip(bit["words"][:2], bit["outputs"][:2][::-1]))
        table = {w: (predictions[2],) for w, predictions in example.hypotheses().items()}

        def pick(past, mode):
            return select([0, 1], 5, 5, 4, 101, table, past, mode=mode)[0]

        self.assertNotEqual(pick(h, "spec"), pick(swapped, "spec"))
        self.assertEqual(pick(h, "static"), pick(swapped, "static"))
