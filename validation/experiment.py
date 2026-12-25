import sys,json,time,hashlib
from dataclasses import asdict,replace
sys.path.insert(0,'../src')
from design import Request,propose,generate
from ledger import audit,score
stock=Request('stock','edit discrimination','whole',('stock','ops','previous','result'),
              ('accept','flag'),('monitor',),('stock constraints',),24,('offline',))
archive=Request('row01b','recount','historical',('delivery','examples'),('score',),
                ('auditor',),('membership',),3,('offline','shadow'))

def trial():
    start=time.process_time()
    plan=propose(stock)
    raws=list(generate(plan))
    clean=audit(plan,raws)
    original=replace(plan,cases=tuple((s,(-s-i%2,4+i%3,-1),(-1,1,-2,2)[i%4]) for i,(s,ops,_) in enumerate(plan.cases)))
    prior=list(generate(original))
    faults={}
    for i in range(0,len(raws),3):
        for name,alter in [('label',lambda m:json.dumps(dict(json.loads(m),result=999))),
                           ('space',lambda m:m+' '),('metadata',lambda m:json.dumps(dict(json.loads(m),bin=1))),
                           ('order',lambda m:json.dumps(dict(reversed(list(json.loads(m).items())))))]:
            changed=raws.copy()
            changed[i]=alter(raws[i])
            try:
                faults[name+str(i)]=audit(plan,changed)
            except ValueError as e:
                faults[name+str(i)]=str(e)
    checks=[]
    for budget in (12,24,36,48):
        p=propose(replace(stock,budget=budget))
        checks.append(audit(p,list(generate(p))))
    return dict(stock=asdict(plan),history=asdict(propose(archive)),messages=raws,
                prior=score(prior),prior_structure=audit(original,prior),clean=clean,grids=checks,defects=faults,metrics=score(raws),
                repeated=raws==list(generate(propose(stock))),cpu_seconds=time.process_time()-start)

if __name__=='__main__':
    print(json.dumps(trial(),sort_keys=True))
