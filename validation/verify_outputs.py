"""Consistency checks on local measurements, without granting admission."""
import csv,hashlib,json,sys
from pathlib import Path

def require(ok,reason):
    if not ok:
        raise ValueError(reason)

a=Path('artifacts/real_data_validation')
out=Path(sys.argv[1]) if len(sys.argv)>1 else a
manifest=Path('artifacts/revision9-public/c2/manifest.json')
digest=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
require(digest(manifest)=='de16324f2f0b7863dc30288295c6256b6734f7fe98b1a51d11f9f9f75c4a8853','wrong manifest')
files=json.loads(manifest.read_text())['files']
require(len(files)==47 and all(digest(k)==v for k,v in files.items()),'frozen drift')
hist=json.loads((out/'history.json').read_text())
require(hist['authorized'] is False and hist['mode']=='shadow','scope')
require(set(hist['runs'])=={'honest','relabel','deletion'},'arms')
for arm,r in hist['runs'].items():
    require(r['computed']==r['recorded'] and all(r['checks'].values()),arm)
    require(len(r['retained_unique'])==sum(r['computed']['corpus']['kept_docs'].values()),'unique')
require(hist==json.loads((a/'history.json').read_text()),'recount drift')
key=json.loads((a/'blind/custodian.json').read_text())
require(len(set(key.values()))==len(key)==488,'key')
require(sum(hist['documents'][i]=='math' for i in key.values())==244,'strata')
def form(n):
    with (a/'blind'/n).open() as f:
        data=list(csv.reader(f))[1:]
    require(len(data)==24 and all(len(r)==5 and not any(r[1:]) for r in data),'blank')
    return [r[0] for r in data]
x,y=form('A.csv'),form('B.csv')
require(len(set(x))==24 and set(x)==set(y) and x!=y,'reviewer IDs')
require(sum(hist['documents'][key[i]]=='math' for i in x)==12,'calibration')
def trial(p):
    manual,result=map(json.loads,(p/'results.ndjson').read_text().splitlines())
    result.pop('cpu_seconds')
    return manual,result
require(trial(a)==trial(out),'trial drift')
_,d=trial(out)
require(len(d['defects'])==32 and 'CONFORMS' not in d['defects'].values(),'fault result')
require(all(d[k]['status']=='PROPOSAL ONLY' for k in ['history','stock']),'authority')
require((out/'external.json').read_bytes()==(a/'external.json').read_bytes(),'external drift')
print('PASS | 47 frozen files | 3 raw recounts | 488 keys | 2 blank forms | design, challenge and external output comparisons')
