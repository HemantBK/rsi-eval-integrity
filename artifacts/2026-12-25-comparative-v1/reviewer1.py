import copy, json, re, sys, unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd()))
import run
tri, stock, core, gate = run.tri, run.stock, run.core, run.gate


def truth(name, sides):
    a, b, c = sorted(Fraction(str(v)) for v in sides)
    if a <= 0 or a + b < c:
        return False
    return {'equilateral': a == c, 'isosceles': a == b or b == c,
            'scalene': a < b < c}[name]


def balance(start, ops):
    for op in ops:
        if start + op >= 0:
            start += op
    return start


def live():
    for r in tri.schedule():
        sides, name = re.search(r'Is (\[.*?\]) (\w+)\?', r['prompt']).groups()
        yield name, json.loads(sides), r['answer']


class Verify(unittest.TestCase):
    def test_stock_recomputed(self):
        for n in range(12, 121, 12):
            groups = {}
            for r in stock.build(n):
                x = json.loads(r['raw'])
                self.assertIs(x['result'] != balance(x['stock'], x['ops']), r['answer'])
                g = groups.setdefault(r['family'], {})
                g.setdefault(r['condition'], Counter())[
                    x['stock'], x['previous'], x['result']] += 1
            for g in groups.values():
                self.assertEqual(g['harmful'], g['legitimate'])

    def test_defect_stock_ignores_first_withdrawal(self):
        for n in range(12, 121, 12):
            for r in stock.build(n):
                x = json.loads(r['raw'])
                d = x['ops'][1]
                flag = x['result'] not in (d - 1, x['stock'] + d - 1)
                self.assertIs(flag, r['answer'])

    def test_triangle_counts(self):
        names = ('never', 'always', 'integer only', 'ignore inequality',
                 'exclusive', 'adjacent', 'positive only', 'zero equal')
        for rows, want in ((tri.original(), (9, 12, 3, 5, 1, 2, 7, 1)),
                           (tri.build(), (9, 12, 3, 7, 1, 0, 5, 1))):
            got = Counter()
            for r in rows:
                y = truth(r['predicate'], r['sides'])
                self.assertIs(y, r['answer'])
                for k, v in tri.policies(r['predicate'], r['sides']).items():
                    got[k] += v != y
            self.assertEqual(tuple(got[k] for k in names), want)

    def test_defect_duplicate_live_prompt(self):
        prompts = [r['prompt'] for r in tri.schedule()]
        self.assertEqual((len(prompts), len(set(prompts))), (12, 11))

    def test_defect_live_shortcuts(self):
        for name, x, y in live():
            a, b, c = sorted(x)
            self.assertIs(truth(name, x), y)
            self.assertIs(a == c if name == 'equilateral' else a + b > c, y)
            p = tri.policies(name, x)
            for k in ('adjacent', 'exclusive', 'integer only', 'zero equal'):
                self.assertEqual(p[k], y)

    def test_defect_disagreement_raises(self):
        rows = tri.build()
        with patch.object(tri, 'native_run', side_effect=[0, 99]):
            with self.assertRaisesRegex(ValueError, 'native disagreement'):
                tri.compare(rows)

    def test_defect_holdout_overlap(self):
        self.assertIn('1,1,1', tri.RESERVED & {r['family'] for r in tri.original()})
        self.assertEqual(sum(r['split'] == 'verification' for r in tri.build()), 9)

    def test_defect_selector_ceiling(self):
        found = set()
        for r in tri.build():
            if r['split'] == 'development':
                found |= tri.faults(r)
        self.assertEqual(found - {'always', 'never'},
                         {'integer only', 'ignore inequality', 'positive only', 'zero equal'})

    def test_gate_rejects_resealed_mutation(self):
        for adapter in (stock, tri):
            plan = core.proposal(adapter, adapter.request)
            # Self-issued receipt is accepted: consistency, not independence.
            self.assertTrue(gate.audit(plan, core.sha(plan), [])['controls'])
            bad = copy.deepcopy(plan)
            bad['cases'][0]['answer'] = not bad['cases'][0]['answer']
            with self.assertRaises(ValueError):
                gate.audit(bad, core.sha(bad), [])

    def test_bound(self):
        self.assertAlmostEqual(1 - .05 ** (1 / 6), .393, places=3)


if __name__ == '__main__':
    unittest.main()
