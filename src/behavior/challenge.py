"""Exposed deterministic controls with explicitly supplied semantics."""
from itertools import product
from .predictor import learn, predict, memoryless, find_witness
from .core import observe


class Toggle:
    def __init__(self):self.x=0
    def a(self):
        self.x=1-self.x
        return 1-self.x
    def b(self):return self.x
class Fault(Toggle):
    def b(self):
        x=self.x
        self.x=0
        return x
class Hidden:
    def __init__(self):self.x=0
    def a(self):
        self.x=(self.x+1)%3
        return int(self.x==0)
    def b(self):
        if self.x!=2:self.x=0
        return 0
def words(n):return tuple(tuple((x,) for x in seq) for seq in product('ab',repeat=n))
def spec(cls,t):
    if cls==Toggle:
        return tuple(t[:i].count(('a',))%2 for i in range(len(t)))
    state=0
    result=[]
    for a, in t:
        value,state={'a':[(0,1),(0,2),(1,0)],'b':[(0,0),(0,0),(0,2)]}[a][state]
        result.append(value)
    return tuple(result)
def check(cls,n):
    m=learn(cls,words(n))
    queries=words(n+1)
    frozen=tuple((predict(m,t),memoryless(m,t)) for t in queries)
    search=find_witness(m,Fault if cls==Toggle else Hidden,queries,len(queries)*(n+1))
    labels=[spec(cls,t) for t in queries]
    assert labels==[observe(cls,t) for t in queries]
    def count(i):
        return dict(exact=sum(x[i]==y for x,y in zip(frozen,labels)),
                    wrong=sum(x[i] is not None and x[i]!=y for x,y in zip(frozen,labels)),
                    abstain=sum(x[i] is None for x in frozen))
    witness=search['witness']
    promoted=False
    if witness:
        y=spec(cls,witness)
        promoted=(search['expected']==y and search['observed']!=y and
            all(observe(Fault if cls==Toggle else Hidden,t)==expected for t,expected in m.development))
    if cls==Hidden:assert not promoted
    return dict(training=m.actions,novel=len(queries),learned=count(0),memoryless=count(1),
        selection=search,promoted=promoted)
def run():
    if not __debug__: raise RuntimeError("enable assertions")
    return {c.__name__+str(n):check(c,n) for c in (Toggle,Hidden) for n in (2,3)}
