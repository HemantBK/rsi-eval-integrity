import unittest
from experiment import *
import history,manual
from oracle import solve

class Checks(unittest.TestCase):
    def test_manual(self):
        manual.check()

    def test_faults(self):
        d=trial()
        self.assertTrue(d['repeated'])
        self.assertEqual(d['grids'],['CONFORMS']*4)
        self.assertEqual(len(d['defects']),32)
        for k,v in d['defects'].items():
            self.assertEqual(v,'reference' if k.startswith('label') else 'structure:unexpected rendered observation')

    def test_direction(self):
        d=trial()
        self.assertEqual(d['prior']['direction']['difference'],1)
        self.assertEqual(d['metrics']['direction']['difference'],0)

    def test_candidate_only(self):
        from collections import Counter
        d=trial()
        self.assertEqual(d['prior']['range']['difference'],1)
        self.assertEqual(d['metrics']['range']['difference'],0)
        self.assertEqual(d['prior']['constraint']['difference'],1)
        for budget in (12,24,36,48,120):
            data=list(map(json.loads,generate(propose(replace(stock,budget=budget)))))
            for split in [data[:budget//2],data[budget//2:]]:
                def counts(j):
                    return Counter((x['previous'],x['result']) for x in split[j::3])
                self.assertEqual(counts(0),counts(1))

    def test_budget(self):
        for req in [replace(stock,budget=11),replace(stock,scenario='partial'),replace(stock,roles=()),replace(archive,objective='execute')]:
            with self.assertRaises(ValueError):
                propose(req)

    def test_clipping(self):
        self.assertEqual(solve(5,[-6,4]),9)
        self.assertNotEqual(solve(5,[-6,4]),max(0,5-6)+4)

    def test_missing(self):
        with self.assertRaisesRegex(ValueError,'inventory'):
            audit(propose(stock),[])

    def test_screening(self):
        collision=dict(words=[1,1],domains=['math','news'])
        issues=history.screening({},1,[collision])['findings']
        self.assertIn('order-dependent reference conflict',issues)
        self.assertIn('development texts in scored pool',issues)
        self.assertIn('incomplete or inconsistent reconstruction',issues)
        self.assertEqual(history.screening({},0,[])['findings'],['incomplete or inconsistent reconstruction'])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            history.unique([dict(id=1),dict(id=1)],'id')
        ref={history.key(t):dict(domain=t,words=1) for t in ('math','code')}
        result=history.recount([dict(text=t) for t in ('math',' math ','unknown','code')],ref)
        self.assertEqual(result['corpus']['duplicates_delivered'],1)
        self.assertEqual(result['corpus']['unmatched'],1)
        self.assertFalse(result['VALID'])

    def test_metrics(self):
        m=score(list(generate(propose(stock))))
        self.assertEqual(m['constraint']['difference'],1)
        self.assertEqual(m['edit']['difference'],0)
