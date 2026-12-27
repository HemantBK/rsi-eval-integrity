"""Offline arithmetic checks for the public investigator."""
import unittest
from investigator import designer as d


SOURCE = '''def add(x: int,y: int):
    """Calculate x plus y."""
    return x-y if y < 0 else x+y
'''
DOCS = """add(x, y) returns the integer sum of x and y. Both arguments may be any signed integers.
>>> add(1, 2)
3
>>> add(0, 0)
0
"""
OPEN = dict(source=SOURCE, docs=DOCS)


def example():
    return dict(function='add', args=[1,-2], kwargs={}, want=-1, trace=3, basis='Signed sum')


def observations():
    tests = [example(), dict(example(),args=[1,2],want=3,trace=3),
             dict(example(),args=[0,0],want=0,trace=0)]
    rows, errors = d.decode(dict(hypotheses='Arithmetic',tests=tests), {'add'}, 0)
    assert not errors
    return [dict(r, observed={'value':v}) for r,v in zip(rows,(3,3,0),strict=True)]


class Designer(unittest.TestCase):
    def test_literal(self):
        source = SOURCE + 'def _other(): pass\nclass C:\n    def method(self): pass\n'
        self.assertEqual(d.functions(source), {'add'})
        c = d.call('add(1, y=-2)', {'add'})
        self.assertEqual(d.program(c), 'add(1, y=-2)')
        for text in ['add(1+2,3)', 'add(x=1,x=2)', 'add(add(1,2),0)', 'other(1,2)',
                     'add(1e999,2)', 'add(**{})', 'obj.add(1,2)']:
            with self.assertRaises(ValueError):
                d.call(text, {'add'})
        for raw in [b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":1e999}', b'[]']:
            with self.assertRaises(ValueError):
                d.parse_output(raw)
        batch = dict(hypotheses='Arithmetic', tests=[example(),dict(example(),kwargs={'if':0}),
                                                    dict(example(),trace=float('inf'))])
        rows, issues = d.decode(batch, {'add'}, 1)
        self.assertEqual([r['id'] for r in rows], [5])
        self.assertEqual([e[0] for e in issues], [6,7])
        self.assertEqual(d.decode({}, {'add'}, 0), ([],['batch schema']))
        d.check_plan(rows, rows)
        d.check_plan([], [])
        with self.assertRaises(ValueError):
            d.check_plan(rows, [dict(rows[0],want=999)])

    def test_feedback(self):
        rows = observations()
        static = d.history(rows,'C',101)
        self.assertTrue(all('observed' not in r for r in static))
        real, shuffled = [d.history(rows,a,101) for a in 'DF']
        self.assertNotEqual(real,shuffled)
        self.assertCountEqual([r['observed'] for r in real], [r['observed'] for r in shuffled])
        for arm in 'CDEFG':
            self.assertEqual(d.plan_prompt(OPEN,arm,0,rows,101),d.plan_prompt(OPEN,arm,0,[],101))
            view = d.plan_prompt(OPEN,arm,1,rows,101)
            self.assertIn(d.js(d.history(rows,arm,101)), view)
            self.assertIn(d.js(real), d.decision_prompt(OPEN,arm,rows))
            self.assertNotIn('"trace":',view)
        self.assertIn('adversarial tester',d.plan_prompt(OPEN,'E',1,rows,101))
        self.assertIn('general-purpose',d.plan_prompt(OPEN,'G',0,[],101))
        with self.assertRaises(ValueError):
            d.frame('invalid <| marker')

    def test_generation(self):
        for randomize in (False,True):
            rows = d.conventional(SOURCE,DOCS,randomize,101)
            self.assertEqual(len(rows),8)
            self.assertEqual([r['want'] for r in rows if r['predicted']], [3,0])
            for r in rows:
                self.assertEqual(d.call(r['code'],{'add'}), r['call'])
            self.assertEqual(rows,d.conventional(SOURCE,DOCS,randomize,101))
        self.assertEqual(d.conventional('def add(',DOCS,False,101), [])
        self.assertEqual(d.normalized(SOURCE,example()),
                         d.normalized(SOURCE,dict(example(),args=[1.0],kwargs={'y':-2})))
        self.assertNotEqual(d.argument_key(1),d.argument_key(True))
        self.assertIsNone(d.normalized(SOURCE,dict(example(),args=[])))

    def test_forecast(self):
        rows = observations()
        vote = d.vote(d.rationale(rows))
        self.assertEqual((vote['witness'],vote['control']), (1,2))
        self.assertTrue(d.anticipates(rows,vote))
        self.assertFalse(d.anticipates([dict(rows[0],trace=-1),*rows[1:]],vote))
        self.assertEqual(d.vote(dict(vote,control=True))['verdict'],'abstain')
        self.assertEqual(d.rationale(rows[1:]),d.NONE)
        full = [dict(r,replay=r['observed'],truth=dict(status='defined',family='primary',
                     expected=sum(r['call']['args']),basis='Integer addition')) for r in rows]
        full.append(dict(full[0],id=5,call=dict(function='add',args=[1.0],kwargs={'y':-2})))
        summary = dict(success=True)
        d.prior_check(SOURCE,full,summary,vote)
        self.assertTrue(summary['success'])
        later = dict(vote,witness=5)
        self.assertFalse(d.anticipates(full,later))
        d.prior_check(SOURCE,full,summary,later)
        self.assertFalse(summary['success'])
        self.assertTrue(summary['unresolved'])


if __name__ == '__main__':
    unittest.main()
