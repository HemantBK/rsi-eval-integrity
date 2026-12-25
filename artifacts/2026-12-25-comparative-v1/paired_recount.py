"""Post-freeze row-level diagnostic on the same eight functions, no new measurements."""
import json,run
from collections import Counter
from fractions import Fraction
tri=run.tri
rows=[]
names=list(tri.policies('isosceles',[3,3,3]))
for r in tri.original():
    sides=r['sides']
    n=r['predicate']
    a,b,c=sorted(map(lambda z:Fraction(str(z)),sides))
    y=a>0 and a+b>=c and {'isosceles':a==b or b==c,'equilateral':a==c,'scalene':a<b<c}[n]
    run.core.need(y==r['answer'],'native label mismatch')
    for k,v in tri.policies(n,sides).items():
        rows.append({'id':r['id'],'fault':k,'output':v,'native_pass':v is r['answer'],
                     'audit_pass':tri.accept(r,v),'reference_pass':v is y})
for k in names:
    run.core.need(sum(not x['native_pass'] for x in rows if x['fault']==k)==tri.native_run(lambda n,s:tri.policies(n,s)[k]),'native')
run.core.need(len(rows)==168,'row count')
print(json.dumps(dict(rows=rows,correct_outputs=sum(r['reference_pass'] for r in rows),
     disagreement=sum(r['native_pass']!=r['audit_pass'] for r in rows),
     invalid_accepted=sum(r['audit_pass'] and not r['reference_pass'] for r in rows),
     correct_refused=sum(not r['audit_pass'] and r['reference_pass'] for r in rows)),indent=2))
