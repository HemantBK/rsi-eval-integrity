import copy, json, re, unittest
from collections import Counter
from fractions import Fraction
from run import tri, stock, core, gate

def sim(s, ops):
    for n in ops:
        if s + n >= 0:
            s += n
    return s

def truth(p, sides):
    a, b, c = sorted(Fraction(str(v)) for v in sides)
    k = len({a, b, c})
    return a > 0 and a + b >= c and {
        'equilateral': k == 1, 'isosceles': k < 3, 'scalene': k == 3}[p]

def shape(sides):
    x = sorted(Fraction(str(v)) for v in sides)
    return tuple(v / (x[-1] or 1) for v in x)

def tv(rows, ops_key):
    def count(label):
        out = Counter()
        for r in rows:
            if r['condition'] == label:
                x = json.loads(r['raw'])
                out[(x['stock'], x['previous'], x['result'],
                     tuple(ops_key(x['ops'])))] += 1
        return out
    h, l = count('harmful'), count('legitimate')
    assert sum(h.values()) == sum(l.values()) > 0
    return sum((h - l).values()) / sum(h.values())

def queries():
    for r in tri.schedule():
        s, p = re.search(r'Is (\[.*\]) (\w+)\?$', r['prompt']).groups()
        yield r, p, json.loads(s)

class Independent(unittest.TestCase):
    def test_stock(self):
        for n in range(12, 121, 12):
            rows = stock.build(n)
            self.assertEqual(len(rows), 4 * n)
            for r in rows:
                x = json.loads(r['raw'])
                t = sim(x['stock'], x['ops'])
                self.assertIs(r['answer'], x['result'] != t)
                # Counterexample: never checks whether result is correct.
                self.assertIs(r['answer'], x['previous'] == t
                              and x['result'] != x['previous'])
            for f in {r['family'] for r in rows}:
                b = [r for r in rows if r['family'] == f]
                self.assertEqual(tv(b, lambda o: ()), 0)
                self.assertEqual(tv(b, lambda o: o[:1]), 0)
                self.assertEqual(tv(b, lambda o: o[1:]), 0)
                self.assertEqual(tv(b, lambda o: o[:2]), 1)

    def test_triangle_counts(self):
        def score(rows):
            c = Counter()
            for r in rows:
                t = truth(r['predicate'], r['sides'])
                self.assertIs(r['answer'], t)
                for k, y in tri.policies(r['predicate'], r['sides']).items():
                    c[k] += y is not t
            return c
        names = ('never', 'always', 'integer only', 'ignore inequality',
                 'exclusive', 'adjacent', 'positive only', 'zero equal')
        a, c = score(tri.original()), score(tri.build())
        self.assertEqual([a[k] for k in names], [9, 12, 3, 5, 1, 2, 7, 1])
        self.assertEqual([c[k] for k in names], [9, 12, 3, 7, 1, 0, 5, 1])

    def test_schedule(self):
        q = list(queries())
        self.assertEqual(len({r['prompt'] for r, _, _ in q}), 12)
        self.assertEqual(sum(r['answer'] for r, _, _ in q), 6)
        for r, p, s in q:
            self.assertIs(r['answer'], truth(p, s))
        old = {shape(r['sides']) for r in tri.original() + tri.build()}
        new = {shape(s) for _, _, s in q}
        self.assertEqual(len(new - old), 4)
        self.assertEqual(new & old, {(1, 1, 1)})
        self.assertEqual({r['id'].split('-')[0] for r, _, s in q
                          if shape(s) == (1, 1, 1)}, {'0', '2'})

    def test_schedule_shortcut(self):
        # Counterexample: conflating isosceles with equilateral is perfect.
        for r, p, s in queries():
            p = 'equilateral' if p == 'isosceles' else p
            self.assertIs(r['answer'], truth(p, s))
        self.assertTrue(truth('isosceles', [3, 4, 4]))
        self.assertFalse(truth('equilateral', [3, 4, 4]))

    def test_bound(self):
        self.assertAlmostEqual(1 - .05 ** (1 / 4), .527, places=3)

    def test_gate(self):
        for a in (stock, tri):
            plan = core.proposal(a, a.request)
            # The caller supplies both the receipt and the empty findings.
            self.assertTrue(gate.audit(plan, core.sha(plan), [])['controls'])
            bad = copy.deepcopy(plan)
            bad['cases'][0]['answer'] = not bad['cases'][0]['answer']
            for p, r, f in ((bad, core.sha(bad), []), (plan, 'stale', []),
                            (plan, core.sha(plan), ['open'])):
                with self.assertRaises(ValueError):
                    gate.audit(p, r, f)

if __name__ == '__main__':
    unittest.main()
