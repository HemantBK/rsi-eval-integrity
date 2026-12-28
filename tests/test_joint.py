from itertools import product
import unittest
from semantics.joint import audit


def contradicts(rows, answers, indices, fixed):
    if not fixed:
        return any(answers[i] not in rows[i] for i in indices)
    return tuple(answers[i] for i in indices) not in set(zip(*(rows[i] for i in indices)))


def by_projection(rows, answers, fixed):
    best = None
    for mask in range(1, 1 << len(rows)):
        ids = [i for i in range(len(rows)) if mask & (1 << i)]
        if contradicts(rows, answers, ids, fixed):
            if best is None or (len(ids), ids) < (len(best), best):
                best = ids
    return best


def sweep():
    summary = []
    for h, w in product(range(1, 4), repeat=2):
        total = local = joint = three = 0
        for bits in product([False, True], repeat=h * w + h):
            rows = [list(bits[i * w : i * w + w]) for i in range(h)]
            observed = list(bits[h * w :])
            total += 1
            for fixed in (False, True):
                got = audit(rows, observed, fixed)
                expected = by_projection(rows, observed, fixed)
                rival = contradicts(rows, observed, list(range(h)), fixed)
                if got != expected or (got is not None) != rival:
                    raise AssertionError((rows, observed, fixed, expected, got))
                if got is not None:
                    if type(got) is not list or any(type(i) is not int for i in got):
                        raise TypeError("invalid certificate")
                    local += not fixed
                    joint += fixed
                    three += len(got) == 3
        summary.append(
            dict(
                height=h,
                width=w,
                inputs=total,
                local=local,
                fixed=joint,
                fixed_only=joint - local,
                minimum_three=three,
            )
        )
    return summary


class Joint(unittest.TestCase):
    def test_semantics(self):
        p = [[False, True], [False, True]]
        self.assertIsNone(audit(p, [False, True]))
        self.assertIsNone(audit(p, [False, True], False))
        self.assertEqual(audit(p, [False, True], True), [0, 1])
        for column in zip(*p):
            self.assertIsNone(audit(p, list(column), True))
        for fixed in [False, True]:
            self.assertEqual(audit(p + [[False, False]], [False, True, True], fixed), [2])
            self.assertEqual(audit([[True], [True]], [False, False], fixed), [0])

    def test_rival(self):
        x = [[False, True], [False, True]]
        y = [False, True]
        self.assertEqual([[i for i in range(2) if x[i][j] != y[i]] for j in range(2)], [[1], [0]])
        self.assertIsNone(audit([x[i] + [y[i]] for i in range(2)], y, True))
        excluded = [{0, 1}, {2, 3}, {0}, {1}, {2, 3}]
        rows = [[k not in bad for k in range(4)] for bad in excluded]
        all_yes = [True] * 5
        ids = list(range(5))
        for i in range(5):
            trial = [j for j in ids if i != j]
            if contradicts(rows, all_yes, trial, True):
                ids = trial
        self.assertEqual(ids, [2, 3, 4])
        self.assertEqual(audit(rows, all_yes, True), [0, 1])
        self.assertIsNone(audit(rows, all_yes))

    def test_minimal(self):
        stats = sweep()
        self.assertEqual(
            sum(t["inputs"] for t in stats),
            sum(2 ** (h * (w + 1)) for h in range(1, 4) for w in range(1, 4)),
        )
        self.assertGreater(sum(t["minimum_three"] for t in stats), 0)
        # Exactly one essential rejection per action. Last three columns repeat earlier behaviors.
        wide = [[j % 12 != i for j in range(15)] for i in range(12)]
        self.assertEqual(audit(wide, [True] * 12, True), list(range(12)))
        self.assertIsNone(audit(wide, [True] * 12, False))
        for missing in range(12):
            self.assertIsNone(audit(wide[:missing] + wide[missing + 1 :], [True] * 11, True))

    def test_invalid(self):
        for p, y in [
            (None, [True]),
            ([], []),
            ([[]], [True]),
            ([(False,)], [True]),
            ([[False]], (True,)),
            ([[False]], []),
            ([[False]], None),
            ([[False], [True, False]], [True, False]),
            ([[0]], [True]),
            ([[False]], [1]),
            ([[False], [None]], [True, True]),
            ([[False] * 16], [True]),
            ([[False]] * 13, [True] * 13),
        ]:
            for mode in (False, True):
                self.assertIsNone(audit(p, y, mode))
        for mode in (0, 1, "fixed", None, []):
            self.assertIsNone(audit([[False]], [True], mode))
