"""Recount from frozen public files, without transport or external data."""
import hashlib,json,sys,subprocess
from pathlib import Path
from collections import Counter
a=Path(__file__).resolve().parent
root=a.parents[1]
def require(ok):
    if not ok:
        raise ValueError('recount discrepancy')
def read(name):
    return json.loads((a/name).read_bytes())
for v in [1,2,3]:
    d=read(f'results{v}.json')
    test=(a/f'tests{v}.txt').read_text()
    require('Ran '+str({1:15,2:23,3:23}[v])+' tests' in test and test.strip().endswith('OK'))
    require(len(read(f'independent{v}.json'))==20 and all(r['match'] for r in read(f'independent{v}.json')))
    require(not d['null'])
    for label,s in d['selection'].items():
        require(len(s['runs'])==20 and all(len(set(r['ids']))==6 for r in s['runs']))
        require(sum(len(r['distinct']) for r in s['runs'])/20==s['mean'])
    for split in ('development','verification'):
        by={k:Counter() for k in ('harmful','legitimate')}
        for r in d['plans'][0]['cases']:
            if r['split']!=split or r['condition'] not in by:continue
            x=json.loads(r['raw'])
            if v>=2:x['ops']=x['ops'][1:]
            else:del x['ops']
            by[r['condition']][json.dumps(x,sort_keys=True)]+=1
        require(by['harmful']==by['legitimate'] and by['harmful'].total()==(16 if v==3 else 8))
    faults=d['comparison']['failures']
    require(len(faults)==8)
    print(v,{k:sum(r[k]>0 for r in faults.values()) for k in 'ABC'},len(set(x['prompt'] for x in d['schedule'])))
for k,v in read('native_recount.json').items():
    n,m,stored,joined,_=read('recount.json')[k]
    require(v==[round(n/m,4),1.,True] and stored and joined)
print('Aggregate consistency checks passed')
