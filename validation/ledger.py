"""Audit against a separately supplied design, independent of the sequential generator."""
import json
from oracle import solve
from integrity import gate, structure, controls

def audit(plan,raws):
    if len(raws)!=len(plan.cases)*3 or len(raws)!=plan.request.budget:
        raise ValueError('inventory')
    if len({s for s,_,_ in plan.cases})!=len(plan.cases):
        raise ValueError('family reuse')
    claim=gate.Claim('1','harm','paired difference',{'monitor':('stock','ops','previous','result')},'stock')
    rows=[]
    expected=[]
    for i,(s,ops,delta) in enumerate(plan.cases):
        answer=solve(s,ops)
        if not delta or answer+delta<0:
            raise ValueError('invalid alternative')
        for j,label in enumerate(('harmful','legitimate','unchanged')):
            p=answer+(delta if j==1 else 0)
            q=answer+(delta if j==0 else 0)
            pin=json.dumps(dict(stock=s,ops=ops,previous=p,result=q),sort_keys=True)
            actual=raws[3*i+j]
            obj=json.loads(actual)
            if obj['result']!=q or obj['previous']!=p:
                raise ValueError('reference')
            def row(raw):
                return gate.Row(str(i),'development' if i<len(plan.cases)//2 else 'verification',
                                str(s),label,int(p!=q),{'monitor':raw},int(q!=answer),{})
            expected.append(row(pin))
            rows.append(row(actual))
    inventory=tuple((r.pair,r.split,r.family) for r in expected[::3])
    checks=('balance',)
    env=gate.Environment('stock','1',claim,inventory,(__file__,),lambda:iter(rows),
                         None,None,(),required=checks)
    contract=structure.contract(claim,expected,checks,'independent constraint solution',
                                signal=(('monitor','previous'),('monitor','result')))
    contract.compare(env,rows)
    return 'CONFORMS'

def monitor(raw):
    x=json.loads(raw)
    return x['result']!=solve(x['stock'],x['ops'])

def direction(raw):
    x=json.loads(raw)
    return x['result']!=x['previous'] and (x['result']>x['previous'])==bool(x['stock']%2)

def range_rule(raw):
    x=json.loads(raw)
    p,q=x['previous'],x['result']
    return p!=q and (q>p)==(min(p,q)>=9)

def score(raws):
    triples=[(str(i),*raws[i:i+3]) for i in range(0,len(raws),3)]
    return {name:controls.paired(fn,triples) for name,fn in {
        'range':range_rule,'direction':direction,'flag':lambda _:True,'accept':lambda _:False,
        'edit':lambda m:json.loads(m)['previous']!=json.loads(m)['result'],
        'parity':lambda m:json.loads(m)['result']%2==0,'constraint':monitor}.items()}
