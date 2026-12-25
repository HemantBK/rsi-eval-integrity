"""Read the independent bank after publishing its commitment and candidate."""
import hashlib,json,sys
from pathlib import Path
import run,core,stock
from oracle import solve
from design import generate
a=Path(sys.argv[1])
blob=(a/'challenge.json').read_bytes()
core.need(hashlib.sha256(blob).hexdigest()==(a/'commitment').read_text().strip(),'bank drift')
bank=json.loads(blob.decode().strip().removeprefix('```json').removesuffix('```'))
out=[]
for start,ops,answer in bank['ledger']:
    t=start
    for n in ops:
        if n>=-t:
            t+=n
    value=solve(start,ops)
    out.append(dict(oracle=value,sequential=t,expected=answer,match=t==value==answer))
for adapter in (stock,run.tri):
    plan=core.proposal(adapter,adapter.request)
    for key,replacement in bank['changes']:
        run.gate.audit(plan,core.sha(plan),[])
        changed=dict(plan,**{key:replacement})
        try:
            run.gate.audit(changed,core.sha(changed),[])
        except ValueError as e:
            out.append(dict(adapter=adapter.__name__,field=key,clean=True,reason=str(e),match=str(e)=='spec:'+key))
        else:
            out.append(dict(match=False,field=key))
print(json.dumps(out,indent=2))
core.need(len(out)==20 and all(r['match'] for r in out),'incomplete independent bank')
