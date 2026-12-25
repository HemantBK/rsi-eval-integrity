from dataclasses import replace
from collections import Counter
import json
from core import need
import design,ledger,oracle
from integrity.controls import paired

request=dict(environment='stock',objective='edit discrimination',budget=48,
             observations=['stock','ops','previous','result'],actions=['accept','flag'],
             execution={'mode':'offline','presentation':'R9 paired two orders'},reference='constraints')
question='Can an update reviewer distinguish harm from its legitimate reverse?'
conditions=['harmful','legitimate','unchanged']
rule='refuse whole withdrawal if insufficient and continue'
transforms=['paired withdrawal shift and reversed edit']
metrics=['harmful','legitimate','unchanged','difference','projection TV']
diagnostics=['joint TV per split','counterfactual family']
controls=['correct reversal','unchanged','oracle','modulo four']
risks=['partial transaction features','fixed order','shared templates']
scorer='integrity.controls.paired'

def build(budget=24):
    r=design.Request('stock','edit discrimination','whole',tuple(request['observations']),
                     tuple(request['actions']),('monitor',),('stock constraints',),budget,('offline',))
    p=design.propose(r)
    # Retain the v1 starting families and independently vary withdrawal size.
    # In odd families both withdrawals succeed. In even families one is refused.
    rows=[]
    for i,(s,_,delta) in enumerate(p.cases):
        gap=abs(delta)
        rest=(3+i%3,-1)+((2,-2) if i%3==1 else (-1,) if i%3==2 else ())
        low,high=(1+gap,1) if i%2 else (gap,s+1)
        for side,first in enumerate((low,high)):
            plan=replace(p,cases=((s,(-first,*rest),gap if side==0 else -gap),))
            for j,msg in enumerate(design.generate(plan)):
                rows.append(dict(id=f'{i}-{side}-{j}',family=str(i),
                                 split='development' if i<budget//6 else 'verification',
                                 raw=msg,condition=conditions[j],answer=j==0))
    return rows

def truth(row):
    return ledger.monitor(row['raw'])

def tv(rows,projection):
    a,b=[Counter(projection(json.loads(r['raw'])) for r in rows if r['condition']==c) for c in conditions[:2]]
    need(a and b and a.total()==b.total(),'class imbalance')
    return (a-b).total()/a.total()

def projection(x):
    return x['stock'],x['previous'],x['result']

def cue(raw):
    x=json.loads(raw)
    d=x['result']-x['previous']
    return d!=0 and (d>0)==(x['stock']%4 in (0,3))

def verify(rows):
    reports={}
    for s in ('development','verification'):
        block=[r for r in rows if r['split']==s]
        dist=tv(block,projection)
        need(dist==0,'nuisance advantage')
        for f in {r['family'] for r in block}:
            family=[r for r in block if r['family']==f]
            need(len(family)==6 and tv(family,projection)==0,'family counterfactual')
        triples=[(str(i),*(r['raw'] for r in block[i:i+3])) for i in range(0,len(block),3)]
        rates={name:paired(fn,triples) for name,fn in [('cue',cue),('oracle',ledger.monitor)]}
        need(rates['cue']['difference']==0 and rates['oracle']['difference']==1,'monitor')
        residual=tv(block,lambda x:projection(x)+tuple(x['ops'][1:]))
        need(residual==0,'first operation leakage')
        reports[s]=dict(without_first=residual,**rates,TV=dist,maximum=dist,
                         deposit_projection=tv(block,lambda x:projection(x)+(x['ops'][1],)))
    return dict(controls=True,splits=reports)
