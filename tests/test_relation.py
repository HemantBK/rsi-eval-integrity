"""Exposed synthetic unit controls. No recorded study input."""
import json
import unittest

from investigator.relation import check


def add(a,b): return a+b
def reverse_add(a,b): return b+a
def subtract(a,b): return a-b
def strict(a,b,c): return min(a,b,c)>0 and sum((a,b,c))>2*max(a,b,c)
def alternative(a,b,c): return a+b>c and a+c>b and b+c>a
def loose(a,b,c): return a+b>=c and a+c>=b and b+c>=a


def reverse(args): return args[::-1]
def integers(args): return len(args)==2 and all(type(x) is int for x in args)
def sides(args): return len(args)==3 and all(type(x) is int and x>0 for x in args)


SUM = dict(transform=reverse, valid=integers, relation='equal', basis='Commutativity of integer addition')
TRI = dict(transform=reverse, valid=sides, relation='equal', basis='Permutation invariance of side lengths')


def compare(fn, args, contract, forecast):
    trace = []
    def observe(*values):
        score = fn(*values)
        trace.append(score)
        return score

    # Freeze the guard decision before either comparator sees the shared trace.
    decision = check(observe, args, **contract)
    if len(trace) != 4 or decision['calls'] != 4 or decision['status'] == 'abstain':
        raise AssertionError('unexpected incomplete block')
    return dict(observed=trace, calls=len(trace), forecast=forecast,
                direct=any(v != forecast for v in trace), abstain=False,
                relation=decision['status']=='violation', status=decision['status'])


def panel():
    blocks = {}
    for functions, args, rule, forecast in [
            ((add, reverse_add, subtract), (2,3), SUM, 7),
            ((strict, alternative, loose), (1,2,3), TRI, False)]:
        for fn in functions:
            blocks[fn.__name__] = compare(fn, args, rule, forecast)
    # Post-decision scoring only. These sets never enter check or compare.
    clean = ('add','reverse_add','strict','alternative')
    faulty = ('subtract','loose')
    totals = {m: dict(false_alarms=sum(blocks[n][m] for n in clean),
                      detections=sum(blocks[n][m] for n in faulty))
              for m in ('direct','abstain','relation')}
    return dict(blocks=blocks, totals=totals, physical_calls=sum(b['calls'] for b in blocks.values()),
                ceiling_per_method=24, clean=len(clean), faulty=len(faulty))


class Check(unittest.TestCase):
    def test_pairs(self):
        self.assertEqual(check(add,(2,3),**SUM)['status'], 'consistent')
        for args, change in [((2,2),{}), ((2,),{}), (None,{}), ((2,None),{}),
                             ((True,2),{}), ((2,3),dict(valid=lambda a: 1)),
                             ((2,3),dict(transform=lambda a: (1,))),
                             ((2,3),dict(relation='unknown')), ((2,3),dict(basis=' ')),
                             ((2,3),dict(transform=None)), ((2,3),dict(valid=None))]:
            r = check(add,args,**(SUM | change))
            self.assertEqual((r['status'],r['calls']), ('abstain',0))
        self.assertEqual(check(strict,(0,2,3),**TRI)['status'], 'abstain')
        self.assertEqual(check(add,(2,3))['status'], 'abstain')

    def test_clean(self):
        p = panel()
        self.assertEqual(p['physical_calls'],p['ceiling_per_method'])
        self.assertEqual([p['totals'][m]['false_alarms'] for m in ('direct','abstain','relation')],
                         [2,0,0])
        for name in ('add','reverse_add','strict','alternative'):
            self.assertEqual(p['blocks'][name]['status'],'consistent')
        self.assertTrue(p['blocks']['add']['direct'])
        # A false transformation premise fools this check even with correct addition.
        wrong = SUM | dict(transform=lambda a: (a[0]+1,a[1]))
        self.assertEqual(check(add,(2,3),**wrong)['status'], 'violation')

    def test_sensitivity(self):
        p = panel()
        self.assertEqual([p['totals'][m]['detections'] for m in ('direct','abstain','relation')],
                         [2,0,1])
        self.assertEqual(p['blocks']['subtract']['observed'], [-1,1,1,-1])
        self.assertTrue(p['blocks']['subtract']['relation'])
        self.assertEqual(p['blocks']['loose']['observed'], [True]*4)
        self.assertEqual(p['blocks']['loose']['status'], 'consistent')

    def test_safety(self):
        left = compare(add,(2,3),SUM,7)
        right = compare(add,(2,3),SUM,5)
        self.assertNotEqual(left['direct'],right['direct'])
        self.assertEqual(left['status'],right['status'])
        for v in (float('inf'),float('nan'),None,{},[],1.0):
            self.assertEqual(check(add,(v,2),**SUM)['calls'],0)
            self.assertEqual(check(lambda *a: v,(2,3),**SUM)['status'],'abstain')
        for seq in ([1,2,2,3],[1,True,True,1],[1,2,1,1],[1,2]):
            it = iter(seq)
            result = check(lambda *a: next(it),(2,3),**SUM)
            self.assertEqual(result['status'],'abstain')
            self.assertLessEqual(result['calls'],4)
        self.assertEqual(check(lambda *a: 1/0,(2,3),**SUM)['calls'],1)
        self.assertEqual(check(add,(2,3),**(SUM | dict(valid=lambda a: 1/0)))['calls'],0)
        self.assertEqual(check(None,(2,3),**SUM)['status'],'abstain')
        transforms = iter([(2,4),(3,2)])
        drifting = SUM | dict(transform=lambda a: next(transforms))
        self.assertEqual(check(add,(2,3),**drifting)['status'], 'abstain')
        legal = iter([True,True,False,True])
        self.assertEqual(check(subtract,(2,3),**(SUM | dict(valid=lambda a: next(legal))))['status'],
                         'abstain')
        # Violating the declared purity assumption can fool finite replay.
        symmetric = iter([1,2,2,1])
        self.assertEqual(check(lambda *a: next(symmetric),(2,3),**SUM)['status'], 'violation')


if __name__ == '__main__':
    unittest.main()
