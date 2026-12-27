"""Portable tests for threshold.py. Run with python3 -I -B test_scope.py -v."""
from fractions import Fraction as F
from itertools import permutations, product
from math import inf, nan, nextafter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from threshold import optimum, score, validate_coverage


def direct(rows, t):
    """Evaluate each decision from scratch without sorting or grouping."""
    return sum(F(no if F(p) > t else yes) for _, p, yes, no in rows) / len(rows)


class Scope(unittest.TestCase):
    def test_domain(self):
        tied = [('a', 0.5, 1, 0), ('b', 0.5, 0, 1)]
        # An illegal intermediate prefix would submit a and abstain on b.
        impossible = F(tied[0][2] + tied[1][3], 2)
        for domain in ('unit', 'real'):
            best = optimum(tied, domain=domain)
            self.assertEqual(best['score'], F(1, 2))
            self.assertGreater(impossible, best['score'])
            self.assertEqual(direct(tied, best['threshold']), best['score'])

        zero = [('a', 0, 0, 1)]
        self.assertEqual(optimum(zero)['score'], 0)
        free = optimum(zero, domain='real')
        self.assertEqual((free['threshold'], free['score']), (-1, 1))
        self.assertNotEqual(score(zero, 0), free['score'])
        self.assertEqual(score(zero, -2, domain='real'), 1)
        one = [('a', 1, 1, 0)]
        self.assertEqual(optimum(one)['threshold'], 1)
        self.assertEqual(score(one, 1), 1)

    def test_exhaustive(self):
        # On this finite alphabet the grid covers every action pattern,
        # including intervals between consecutive observed probabilities.
        alphabet = list(product((0, F(1, 2), 1), (0, 1), (0, 1)))
        points = (0, F(1, 4), F(1, 2), F(3, 4), 1)
        count = 0
        for size in (1, 2, 3):
            for panel in product(alphabet, repeat=size):
                rows = [(str(i), *v) for i, v in enumerate(panel)]
                for domain, grid in [('unit', points), ('real', (-1,) + points)]:
                    expected = max(grid, key=lambda t: direct(rows, t))
                    result = optimum(rows, domain=domain)
                    self.assertIs(type(result['score']), F)
                    self.assertIs(type(result['threshold']), F)
                    self.assertEqual(result['threshold'], expected)
                    self.assertEqual(result['score'], direct(rows, expected))
                    self.assertEqual(result['n'], size)
                    count += 1
        self.assertEqual(count, 3768)

    def test_invariance(self):
        rows = [('a', F(1, 2), F(2, 3), 0), ('b', 0.5, 0, F(1, 3)),
                ('c', nextafter(0.5, 1), 0, 1), ('d', 1, 1, 1)]
        original = rows.copy()
        for order in permutations(rows):
            result = optimum(list(order))
            self.assertEqual(result['threshold'], F(1, 2))
            self.assertEqual(result['score'], F(2, 3))
        self.assertEqual(rows, original)
        self.assertEqual(score(rows, 0.5), direct(rows, F(1, 2)))
        self.assertLess(score(rows, rows[2][1]), result['score'])
        # Decimal-looking floats are exact binary values, not decimal literals.
        close = [('a', F(1, 10), 1, 0), ('b', 0.1, 0, 1)]
        self.assertEqual(optimum(close)['score'], 1)
        self.assertEqual(score(close, 0.1), F(1, 2))
        plateau = [('a', F(1, 3), 1, 0), ('b', F(2, 3), 0, 1)]
        self.assertEqual(score(plateau, 0.5), optimum(plateau)['score'])
        self.assertEqual(optimum(plateau)['threshold'], F(1, 3))

    def test_validation(self):
        row = ('a', 1, 1, 0)
        for bad in (None, [], (row,), [list(row)], [row[:-1]], [row, row],
                    [(' ', 0, 0, 0)], [(1, 0, 0, 0)]):
            with self.assertRaises(ValueError):
                optimum(bad)
        for x in (True, False, None, '0', nan, inf, -inf, -1, F(11, 10)):
            for i in (1, 2, 3):
                bad = row[:i] + (x,) + row[i+1:]
                with self.assertRaises(ValueError):
                    optimum([bad])
            with self.assertRaises(ValueError):
                score([row], x)
        for domain in ('', 'other', None, True):
            with self.assertRaises(ValueError):
                optimum([row], domain=domain)
        validate_coverage([row, ('b', 0, 1, 0)], ['b', 'a'])
        for roster in ([], ['a', 'b'], ['b'], ['a', 'a'], [' '], None, 'a'):
            with self.assertRaises(ValueError):
                validate_coverage([row], roster)
        with self.assertRaises(ValueError):
            validate_coverage([row, row], ['a'])
        with self.assertRaises(ValueError):
            validate_coverage([row, ('b', 0, 1, 0)], ['a'])


if __name__ == '__main__':
    unittest.main()
