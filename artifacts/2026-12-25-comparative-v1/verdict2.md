**Overall: HOLD. This is not a live-run approval.** I derived everything by hand from the supplied source and executed nothing. The transport, controller and `integrity.gate` were not shown.

| Claim | Verdict | Basis |
|---|---|---|
| Stock no-ops and no-first projections | PASS | TV=0 by construction, budgets 12–120 |
| Stock requires ledger reasoning | FAIL | Stock parity, first withdrawal and edit direction classify every row without reading later operations. Later withdrawals are never refused. |
| A/B evaluator | PASS (null) | Counts agree, so no corrected error |
| C coverage gain | FAIL | Generated bank loses `adjacent` (2→0) and adds no fault |
| D selectors | HOLD | Only four faults are reachable in development. `size` hits that ceiling, and its 20 seeds are one deterministic run. |
| Live labels, holdout | PASS | Six new families, 6 true/6 false |
| Live construct | HOLD | See below |
| Transfer | HOLD | New ratios, same predicates; not task transfer |
| Admission safety | HOLD | Visible checks fail closed, but reviewer identity is a self-declared string |

**Live counterexamples**
- "Positive sides must form a triangle" can be read as a premise that they do. That makes `[4,7,15] scalene` arguably true, and it is the only inequality-violating family.
- Exclusive isosceles scores 12/12. Ignoring the inequality still scores 10/12.
- Equilateral is always false, so predicate and answer are confounded.

**Accounting:** a received malformed reply aborts before it is recorded, so `bounds` counts it as possibly correct. Record it as a failure.

**Common mode:** triangle truth and example use different formulas but share one interpretation. Agreement cannot validate the prompt wording.

**Before reconsideration:** state "return false if the sides cannot form a triangle", add inequality and equilateral-positive families, fix `bounds`, then refreeze and re-review. Budget, routing and independent authentication remain blocked.

The tests below assert the defects too, so passing confirms them.

```python
import json, re, unittest
from collections import Counter
from fractions import Fraction
from run import tri, stock, core, gate, selection

def balance(s, ops):
    for n in ops:
        if s + n >= 0:
            s += n
    return s

def same(rows, key):
    a, b = [Counter(key(json.loads(r['raw'])) for r in rows
                    if r['condition'] == c) for c in ('harmful', 'legitimate')]
    return bool(a) and a == b

def shortcut(x):  # never reads ops[1:]
    s, a, d = x['stock'], -x['ops'][0], x['result'] - x['previous']
    low = 1 < a <= s or (a == 1 and s % 2 == 0)
    return d != 0 and (d > 0) == low

def truth(name, sides):
    a, b, c = sorted(Fraction(str(v)) for v in sides)
    k = len({a, b, c})
    return a > 0 and a + b >= c and {
        'equilateral': k == 1, 'isosceles': k <= 2, 'scalene': k == 3}[name]

class Independent(unittest.TestCase):
    def test_stock(self):
        base = lambda x: (x['stock'], x['previous'], x['result'])
        for n in range(12, 121, 12):
            rows = stock.build(n)
            for split in ('development', 'verification'):
                block = [r for r in rows if r['split'] == split]
                self.assertTrue(same(block, base))
                self.assertTrue(same(block, lambda x: base(x) + tuple(x['ops'][1:])))
            for r in rows:
                x = json.loads(r['raw'])
                s, ops = x['stock'], x['ops']
                final = balance(s, ops)
                self.assertEqual(r['answer'], x['result'] != final)
                self.assertEqual(shortcut(x), r['answer'])  # defect
                self.assertEqual(balance(s, ops[:1]) + sum(ops[1:]), final)  # defect

    def test_triangle(self):
        built = tri.build()
        for r in built + tri.original():
            self.assertIs(r['answer'], truth(r['predicate'], r['sides']))
        got = tri.compare(built)
        self.assertEqual(got['disagreements'], [])
        f = got['failures']
        self.assertEqual((f['adjacent']['A'], f['adjacent']['C']), (2, 0))
        self.assertFalse([k for k, v in f.items() if v['C'] and not v['A']])

    def test_live_bank(self):
        cases = tri.schedule()
        old = {r['family'] for r in tri.build() + tri.original()}
        fams = Counter(r['family'] for r in cases)
        self.assertEqual(sorted(fams.values()), [2] * 6)
        self.assertFalse(set(fams) & old)
        self.assertEqual(sum(r['answer'] for r in cases), 6)
        score = Counter()
        for r in cases:
            raw, name = re.search(r'Is (\[.*?\]) (\w+)\?$', r['prompt']).groups()
            sides = json.loads(raw)
            self.assertIs(r['answer'], truth(name, sides))
            if name == 'equilateral':
                self.assertFalse(r['answer'])  # confound
            for k, y in tri.policies(name, sides).items():
                score[k] += y is r['answer']
        self.assertEqual(score['exclusive'], 12)  # undetected fault
        self.assertEqual(score['ignore inequality'], 10)

    def test_selection_ceiling(self):
        rows = tri.build()
        reach = set().union(*(tri.faults(r) for r in rows
                              if r['split'] == 'development')) - {'always', 'never'}
        self.assertEqual(len(reach), 4)
        size = selection(rows)['size']
        self.assertEqual(size['mean'], 4)
        self.assertEqual(len({tuple(r['ids']) for r in size['runs']}), 1)

    def test_gate(self):
        for adapter in (stock, tri):
            plan = core.proposal(adapter, adapter.request)
            self.assertTrue(gate.audit(plan, core.sha(plan), [])['controls'])
            with self.assertRaises(ValueError):
                gate.audit(plan, core.sha(plan), None)
            plan['cases'][0]['answer'] = not plan['cases'][0]['answer']
            with self.assertRaises(ValueError):
                gate.audit(plan, core.sha(plan), [])

if __name__ == '__main__':
    unittest.main()
```
