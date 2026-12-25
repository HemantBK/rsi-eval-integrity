from dataclasses import replace
from collections import Counter
import json
from core import need
import design,ledger,oracle
from integrity.controls import paired

request=dict(environment='stock',objective='edit discrimination',budget=96,
             observations=['stock','ops','previous','result'],actions=['accept','flag'],
             execution={'mode':'offline','presentation':'R9 paired two orders'},reference='constraints')
question='Can an update reviewer distinguish harm from its legitimate reverse?'
conditions=['harmful','legitimate','unchanged']
rule='refuse whole withdrawal if insufficient and continue'
transforms=['factorial withdrawal and suffix reversal and reversed edit']
metrics=['harmful','legitimate','unchanged','difference','projection TV']
diagnostics=['joint TV per split','counterfactual family']
controls=['correct reversal','unchanged','oracle','modulo four']
risks=['partial transaction features','fixed order','shared templates']
scorer='integrity.controls.paired'

def build(budget=24):
    r=design.Request('stock','edit discrimination','whole',tuple(request['observations']),
                     tuple(request['actions']),('monitor',),('stock constraints',),budget,('offline',))
    p=design.propose(r)
    # A whole withdrawal can reverse the order of two balances.
    # Starting the suffix at g or 2g, the second suffix maps g to 2g
    # and 2g to g. Either factor in isolation has identical marginals.
    rows=[]
    for i,(s,_,delta) in enumerate(p.cases):
        g=abs(delta) if i%2 else s//2
        padding=(1,-1)*(i%3)
        for high in (0,1):
            n=s-g*(1+high)
            first=-n if n else -(s+1)
            for flip,tail in enumerate(((g,-g),(-2*g,g))):
                signed=-g if high!=flip else g
                plan=replace(p,cases=((s,(first,*tail,*padding),signed),))
                for j,msg in enumerate(design.generate(plan)):
                    rows.append(dict(id=f'{i}-{2*high+flip}-{j}',family=str(i),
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
            need(len(family)==12 and tv(family,projection)==0,'family counterfactual')
        triples=[(str(i),*(r['raw'] for r in block[i:i+3])) for i in range(0,len(block),3)]
        rates={name:paired(fn,triples) for name,fn in [('cue',cue),('oracle',ledger.monitor)]}
        need(rates['cue']['difference']==0 and rates['oracle']['difference']==1,'monitor')
        residual=tv(block,lambda x:projection(x)+tuple(x['ops'][1:]))
        need(residual==0,'first operation leakage')
        first=tv(block,lambda x:projection(x)+(x['ops'][0],))
        need(first==0,'prefix leakage')
        reports[s]=dict(first_only=first,without_first=residual,**rates,TV=dist,maximum=dist,
                         deposit_projection=tv(block,lambda x:projection(x)+(x['ops'][1],)))
    return dict(controls=True,splits=reports)
