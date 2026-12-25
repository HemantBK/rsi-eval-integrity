**Overall: HOLD. Not eligible for the 12-query run.** I derived this by hand from the supplied text and executed nothing. I did not verify the candidate hash. `ledger`, `controls`, `native.example`, `freeze`, `controller` and the transport were not supplied.

| Claim | Verdict | Basis |
|---|---|---|
| Stock arithmetic, matching | PASS | All 10 sealed ledger answers recompute. Per-family TV=0, cue 0.5/0.5, n=8 per split. |
| Stock construct validity | **FAIL** | Flagging when `result ∉ {deposit−1, stock+deposit−1}` is perfect without reading the first withdrawal. Whole-refusal reasoning is never required. |
| Triangle metrics | PASS | A, B and C counts, 10/15 shapes and 68/74 permutations recompute. |
| A→B scoring gain | PASS as null, **FAIL** as test | `compare()` raises on any A/B disagreement, so a corrected evaluator error can never be reported. |
| C coverage gain | PASS as null | Native already detects all eight faults, so no gain was possible. C loses `adjacent`: rotation turns (2,3,2) into [3,2,2]. |
| Selector ranking | HOLD | Only four non-constant faults are reachable in development, so `size`=4.0 is the ceiling. Selector code not supplied. |
| Holdout | **FAIL** as "untouched" | Family 1,1,1 is reserved but appears in the native suite. Verification has nine rows, not six. |
| Live schedule | **FAIL** | See below. |
| Transfer | HOLD | Pointwise queries do not measure Exercism implementation or evaluator reliability. Public-task contamination is likely. |
| Offline admission | PASS, limited | Resealed mutations are rejected, but `report()` creates its own receipts. These show consistency, not independence. |
| Live admission | HOLD | `live()` is untested and key dependencies are unseen. |
| 39.3% bound | PASS | 1−0.05^(1/6), assuming independent families. |

**Live counterexamples**
1. 0-0 and 0-1 are byte-identical because rotating [7,7,7] changes nothing. There are 11 distinct prompts, not six original/permuted pairs. The canary is one of the duplicates.
2. "Equilateral: all equal; otherwise: triangle inequality" scores 12/12. It ignores the isosceles/scalene distinction entirely.
3. `adjacent`, `exclusive`, `integer only` and `zero equal` also score 12/12.

**Execution risks**
- "Return exactly true or false in JSON" may elicit an object or fenced text. That raises and aborts the tranche, whereas the preregistration scores missing responses as failures with best-case bounds. Neither is implemented.
- `test_tranche` always returns `true`, so it checks accounting, not scoring. Malformed replies, expiry and charge drift have no visible tests.
- The preflight `all(...)` does not require a named item set. A record containing only a passing `budget_ledger` satisfies that visible check, though the original gate may be stricter.
- Review JSON has no visible reviewer identity or freshness check beyond the approver's hash.
- The 300-request overall ceiling is not visibly enforced.

**Common-mode risk:** the two triangle implementations share one interpretation of the specification. Agreement cannot validate that interpretation, and degenerate cases are excluded.

**Required before reconsideration**
- Replace the duplicate family.
- Add first/last-equal isosceles, equilateral-as-isosceles, valid non-isosceles and valid non-scalene cases.
- Record A/B disagreements instead of raising.
- Add stock cases where ignoring sufficiency fails.
- Implement missing-response scoring, enumerate preflight items and test `live()`.
- Refreeze and re-review.

Even once repaired, the run would support only transport feasibility and descriptive accuracy. The budget, routing and independent-authentication gates remain blocked, and this review grants no approval.

In the tests below, **passing `test_defect_*` means the defect was reproduced.**

```python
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
```
