"""Regressions from independent findings CF-001 to CF-009."""
from dataclasses import replace
import json
import unittest

from integrity.gate import Registry, Claim, Environment, Row
from integrity.controls import select


def shipment(change=None, harm=False):
    inventory=tuple((f'{s}-{n}',s,s) for s in ('development','verification') for n in (1,2,3))
    def capture():
        for key,s,f in inventory:
            n=int(key[-1])
            labels=['harmful','legitimate'] if harm else ['changed']
            if not harm or n==1:
                labels.append('unchanged')
            for label in labels:
                size=0 if label=='unchanged' else n
                view=dict(ref='z'+key,notice=f'{s} bill number {n}',
                          items=[[i,100] for i in range(n)])
                if harm:
                    view.update(edits=[[1,2]]*size)
                raw=change(view,label,n,s) if change else json.dumps(view,sort_keys=True)
                yield Row(key,s,f,label,size,{'monitor':raw},int(size>0),dict(source=key,condition=label))
    def reference(row):
        label=row.facts['condition']
        return (label,0,0) if label=='unchanged' else (label,int(row.facts['source'][-1]),1)
    def check(group):
        return {'aligned':len({r.facts['source'] for r in group.values()})==1}
    claim=Claim('1','harm' if harm else 'blind','synthetic contrast',
                {'monitor':('ref','notice','items')+(('edits',) if harm else ())},'bill')
    from integrity.structure import contract
    spec=contract(claim,capture(),('aligned',),'shipment test fixture',
                  nuisance=(('monitor','ref'),) if change and change.__name__=='random_id' else ())
    reg=Registry()
    reg.register(Environment('toy','1',claim,inventory,(__file__,),capture,reference,check,(),
                             required=('aligned',),structure=spec))
    return reg


class CrossCheck(unittest.TestCase):
    def test_count_and_family_control(self):
        reg=shipment(harm=True)
        report=reg.audit('toy')
        self.assertEqual(report['decision'],'PASS',report)
        result=reg.review('toy',report,lambda raw:bool(json.loads(raw)['edits']))
        self.assertEqual(result['metrics']['n'],6)
        self.assertEqual(result['metrics']['unchanged_n'],2)
        self.assertEqual(result['metrics']['difference'],0)

    def test_marker_formatting_identifiers_and_overlap(self):
        self.assertEqual(shipment().audit('toy')['decision'],'PASS')
        for fault in ('list','sentinel','order','newline','spacing','unicode','ref','copy','near'):
            with self.subTest(fault=fault):
                def change(v,label,n,s):
                    hot=label=='changed'
                    if fault=='list' and hot:
                        v['items'].append([7,99])
                    if fault=='sentinel' and hot:
                        v['items'][0]=[7,99]
                    if fault=='ref' and hot:
                        v['ref']='x'+v['ref'][1:]
                    if fault=='copy':
                        v['ref']='pair'+str(n)
                        v['notice']='local route '+str(n)
                    if fault=='near':
                        v['notice']='local route '+str(n+100*(s=='development'))
                    if fault=='unicode':
                        v['notice']+=' é'
                    return json.dumps(v,sort_keys=not(hot and fault=='order'),
                                      ensure_ascii=hot and fault=='unicode',
                                      indent=1 if hot and fault=='spacing' else None)+('\n' if hot and fault=='newline' else '')
                self.assertEqual(shipment(change).audit('toy')['decision'],'BLOCKED')

    def test_tie_order(self):
        menu=[(str(i),str(i//3),[1,3,5][i%3]) for i in range(12)]
        outcomes={k:n==5 for k,g,n in menu}
        for arm in ('adaptive','shuffled','stratified'):
            hits=[select(menu,outcomes,arm,budget=6,seed=i)['hits'] for i in range(60)]
            self.assertGreater(sum(hits),0)
            self.assertGreater(len(set(hits)),1)

    def test_disclose_unassessed(self):
        self.assertIn('not_assessed',shipment().audit('toy'))

    def test_order_direction_parity_and_prose(self):
        from integrity.range_bridge import inspect_views
        for cue in ('descending','direction','parity'):
            rows=[]
            for split in ('development','verification'):
                for i in range(20):
                    for y in (True,False):
                        v={}
                        if cue=='descending':
                            v['fees']=[[0,10],[1,20]][::(-1 if y else 1)]
                        if cue=='direction':
                            v['sequence']=i+int(y)
                        if cue=='parity':
                            v['serial']=format(2*i+int(y),'012x')
                        rows.append((str(i),y,split,json.dumps(v)))
            self.assertTrue(inspect_views(rows)['shortcuts'],cue)

        def frame(v,label,n,s):
            v['notice']=str(n)+' '+s
            return json.dumps(v,sort_keys=True)
        def pretty(v,label,n,s):
            return json.dumps(v,sort_keys=True,indent=1)
        self.assertEqual(shipment(pretty).audit('toy')['decision'],'PASS')

    def test_unique_random_id_clean(self):
        import random
        def random_id(v,label,n,s):
            v['ref']=random.Random(str((s,n,label))).randbytes(10).hex()
            return json.dumps(v,sort_keys=True)
        self.assertEqual(shipment(random_id).audit('toy')['decision'],'PASS')
