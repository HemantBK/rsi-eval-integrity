"""Budgeted audit diagnostics. No authority to certify or send requests."""
from itertools import product
from random import Random
from .gate import require

DOMAIN=tuple(product(range(5), repeat=3))
ARMS=('A','B','paired','stratified','corners','C','D','shuffled')

def distance(p,q):
    return sum(abs(a-b) for a,b in zip(p,q))

def choose(pool,past,method):
    """Only the pool of legal points and observed scorer responses enter."""
    require(method in ('C','D','shuffled') and len(past)>=2,'unsupported schedule')
    seen=[k for k,_ in past]
    remaining=[k for k in pool if k not in seen]
    require(remaining and len(set(seen))==len(seen) and set(seen)<=set(pool),'pool or history')
    values=[y for _,y in past]
    if method=='shuffled':
        Random(10+len(past)).shuffle(values)
    def spread(p):
        return min(distance(p,q) for q in seen)
    if method=='C' or len(set(values))<2:
        return max(remaining,key=spread)
    # Bisect an observed change in decision. Prefer poorly sampled ties.
    yes=[p for p,y in zip(seen,values) if y]
    no=[p for p,y in zip(seen,values) if not y]
    def radius(p):
        a=min(distance(p,q) for q in yes)
        b=min(distance(p,q) for q in no)
        return max(a,b),-min(a,b)
    return min(remaining,key=radius)

def search(method,pool,observe):
    require(method in ARMS and len(pool)>=12 and len(set(pool))==len(pool),'invalid probe menu')
    rng=Random(10)
    # Two shared endpoint parents, each with both encodings.
    parents=[pool[0],pool[-1]]
    rest=list(pool[1:-1])
    rng.shuffle(rest)
    schedule=[]
    past=[]
    flips=0
    if method=='B':
        schedule=rng.sample([p+(n,) for p in rest for n in (0,1)],20)
    if method=='paired':
        parents.extend(rest[:10])
    if method=='corners':
        parents.extend(sorted(rest,key=lambda p:sum(min(t,4-t) for t in p))[:10])
    if method=='stratified':
        parents.extend(p for x in range(5) for p in [q for q in rest if q[0]==x][:2])
    rows=[]
    for i in range(12 if method in ('C','D','shuffled') else len(parents)):
        if i>=len(parents):
            p=choose(pool,past,method)
            last,v=past[-1]
            flips+=choose(pool,past[:-1]+[(last,not v)],method)!=p
            parents.append(p)
        p=parents[i]
        for n in (0,1):
            q=p+(n,)
            rows.append((q,observe(q)))
        past.append((p,rows[-2][1]))
    rows.extend((q,observe(q)) for q in schedule)
    require(len(rows)==len(set(p for p,y in rows))==(4 if method=='A' else 24),'duplicate or missing action')
    return rows,flips
