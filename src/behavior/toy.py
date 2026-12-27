"""One author-specified unit fixture. No challenge information in the predictor."""
from itertools import product, accumulate
import json
from .core import observe, same, evaluate
from .predictor import learn, predict, memoryless, find_witness

class Bit:
    def __init__(self): self.on=False
    def flip(self): self.on=not self.on
    def read(self): return self.on

class Alternative:
    def __init__(self): self.count=0
    def flip(self): self.count+=1
    def read(self): return self.count%2==1

class Drop(Bit):
    def __init__(self):
        super().__init__()
        self.streak=0
    def flip(self):
        self.streak+=1
        if self.streak!=3:
            super().flip()
    def read(self):
        self.streak=0
        return self.on

alphabet=(('flip',),('read',))
dev=tuple(product(alphabet,repeat=3))
panel=tuple(product(alphabet,repeat=4))

def truth(trace):
    counts=accumulate(a==('flip',) for a in trace)
    return tuple(bool(n%2) if a==('read',) else None for a,n in zip(trace,counts))

def forecast(model):
    return tuple((t,predict(model,t),memoryless(model,t)) for t in panel)

def direct(limit):
    spent=0
    for t in panel:
        if spent+2*len(t)>limit: break
        expected=observe(Bit,t)
        actual=observe(Drop,t)
        spent+=2*len(t)
        if not same(expected,actual):
            return dict(witness=t,actions=spent,expected=expected,observed=actual)
    return dict(witness=None,actions=spent)

def compare():
    model=learn(Bit,dev)
    guesses=forecast(model)
    selected=find_witness(model,Drop,panel,64)
    baseline=direct(model.actions+64)
    # Only after the choices are locked, open arithmetic truth and alternative.
    labels={t:truth(t) for t in panel}
    def summary(index):
        exact=sum(y is not None and same(y,labels[t]) for t,*ys in guesses for y in [ys[index]])
        missing=sum(row[index+1] is None for row in guesses)
        return dict(exact=exact,abstained=missing,wrong=len(panel)-exact-missing)
    old=model.development
    w=selected['witness']
    repair=dict(verified=False,rollback=False)
    if w is not None and same(selected['expected'],labels[w]) and not same(selected['observed'],labels[w]):
        candidate=old+((w,selected['expected']),)
        original=tuple(evaluate(c,old) for c in (Bit,Alternative,Drop))
        changed=tuple(evaluate(c,candidate) for c in (Bit,Alternative,Drop))
        restored=tuple(evaluate(c,candidate[:-1]) for c in (Bit,Alternative,Drop))
        repair=dict(verified=all(original) and changed==(True,True,False) and
                    all(same(y,truth(t)) for t,y in old) and candidate[:-1]==old,
                    rollback=candidate[:-1]==old and original==restored,
                    original=original,candidate=changed,restored=restored)
    return dict(prediction=summary(0),memoryless=summary(1),selection=selected,
                training_actions=model.actions,direct=baseline,repair=repair)

if __name__=='__main__':
    print(json.dumps(compare(),indent=2))
