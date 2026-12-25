from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
sys.path.append(str(Path(__file__).resolve().parents[1]/'validation'))
from integrity import controls
import core,stock,triangle_adapter as tri

gate=core.Gate([stock,tri])

def selection(rows):
    pool={r['id']:r for r in rows if r['split']=='development'}
    menu=[(k,r['predicate'],len(core.canonical(r['sides']))) for k,r in pool.items()]
    outcomes={k:bool(tri.faults(r)-{'always','never'}) for k,r in pool.items()}
    results={}
    for method in ('fixed','random','stratified','size','adaptive','shuffled'):
        runs=[]
        for seed in range(20):
            run=controls.select(menu,outcomes,method,budget=6,seed=seed)
            controls.verify_history(menu,outcomes,run)
            for i in range(6):
                alt={k:v if k in run['cases'][:i] else not v for k,v in outcomes.items()}
                core.need(controls.select(menu,alt,method,budget=6,seed=seed)['cases'][:i+1]==run['cases'][:i+1],'future')
            found=set().union(*(tri.faults(pool[k]) for k in run['cases']))-{'always','never'}
            runs.append(dict(ids=run['cases'],hits=run['hits'],distinct=sorted(found)))
        results[method]=dict(runs=runs,mean=sum(len(r['distinct']) for r in runs)/len(runs))
    return results

def report():
    plans=[core.proposal(a,a.request) for a in (stock,tri)]
    reports=[gate.audit(p,core.sha(p),[]) for p in plans]
    comparisons=tri.compare(plans[1]['cases'])
    def gain(x,y):
        return bool(y-x) and not x-y
    counts={m:{k for k,v in comparisons['failures'].items() if v[m]} for m in 'ABC'}
    return dict(plans=plans,receipts=list(map(core.sha,plans)),reports=reports,comparison=comparisons,
                selection=selection(plans[1]['cases']),schedule=tri.schedule(),
                gain=gain(counts['A'],counts['C']),null=gain(counts['A'],counts['A']),
                stock={n:stock.verify(stock.build(n)) for n in range(12,121,12)})

if __name__=='__main__':
    print(json.dumps(report(),sort_keys=True,indent=2))
