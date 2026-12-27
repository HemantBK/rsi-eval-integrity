# /// script
# requires-python = ">=3.11"
# dependencies = ["aalpy==2.1.0", "pydot==4.0.1", "pyparsing==3.3.4"]
# ///
"""Optional comparison on exposed fixtures. Score triples are exact, abstained, total."""
import json
from itertools import product
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from behavior.core import same, observe, evaluate
from behavior.predictor import learn, predict, find_witness
from behavior.toy import Bit, truth
from behavior.challenge import Toggle, Hidden, spec
from behavior.bridge import bridge
from behavior.validate import validate
from aalpy.learning_algs import run_RPNI,run_Lstar
from aalpy.oracles import BreadthFirstExplorationEqOracle
from aalpy.base import SUL
def encode(x):return (type(x).__name__,x)
def forecast(machine,t):
    machine.reset_to_initial()
    try:return tuple(machine.step(a[0])[1] for a in t)
    except KeyError:return None
def score(frozen,labels):
    return [sum(y is not None and same(y,z) for y,z in zip(frozen,labels)),sum(y is None for y in frozen),len(labels)]
def panel(cls,d):
    alphabet=(('flip',),('read',)) if cls is Bit else (('a',),('b',))
    return tuple(product(alphabet,repeat=d))
def label(cls,t):return truth(t) if cls is Bit else spec(cls,t)
def passive(cls,n):
    model=learn(cls,panel(cls,n))
    prefixes={tuple(x[0] for x in t[:i+1]):encode(v) for t,y in model.development for i,v in enumerate(y)}
    rp=run_RPNI(list(prefixes.items()),'mealy',print_info=False)
    tests=panel(cls,n+1)
    predictions=[[f(t) for t in tests] for f in (lambda t:predict(model,t),lambda t:forecast(rp,t))]
    labels=[label(cls,t) for t in tests]
    return dict(actions=model.actions,ours=score(predictions[0],labels),rpni=score(predictions[1],labels))
class Limit(Exception):pass
class Adapter(SUL):
    def __init__(self,cls):
        super().__init__()
        self.cls=cls
        self.seen=[]
        self.actions=0
    def pre(self):
        if len(self.seen)>=32:raise Limit
        self.obj=self.cls()
        self.seen.append([])
    def step(self,act):
        if self.actions>=160:raise Limit
        self.actions+=1
        self.seen[-1].append((act,))
        return encode(getattr(self.obj,act)())
    def post(self):pass
def active(cls):
    random.seed(19)
    sul=Adapter(cls)
    ours=learn(cls,panel(cls,3))
    alphabet=[a[0] for a in ours.alphabet]
    rounds=[]
    try:
        rp=run_Lstar(alphabet,sul,BreadthFirstExplorationEqOracle(alphabet,sul,3),'mealy',
                     print_level=0,on_hypothesis=lambda h,i:rounds.append(len(h.states)))
    except Limit:rp=None
    tests=[t for t in panel(cls,6) if not any(t==tuple(s[:6]) for s in sul.seen)]
    guesses=[predict(ours,t) for t in tests]
    other=[forecast(rp,t) for t in tests] if rp else None
    labels=[label(cls,t) for t in tests]
    return dict(actions=sul.actions,resets=len(sul.seen),states=rounds,ours=score(guesses,labels),
                lstar=score(other,labels) if rp else 'budget stop')

def compare():
    return {cls.__name__:dict(two=passive(cls,2),three=passive(cls,3),active=active(cls))
            for cls in (Bit,Toggle,Hidden)}


class Logged(Adapter):
    def __init__(self):
        super().__init__(Hidden)
        self.outputs=[]
    def pre(self):
        super().pre()
        self.outputs.append([])
    def step(self,act):
        token=super().step(act)
        self.outputs[-1].append(token[1])
        return token
class Variant(Hidden):
    def b(self):
        self.x=0
        return 0
class Alternative:
    def __init__(self): self.tokens=[]
    def a(self):
        self.tokens.append(1)
        if len(self.tokens)==3:
            self.tokens.clear()
            return 1
        return 0
    def b(self):
        if len(self.tokens)==1:self.tokens.pop()
        return 0

def integrate():
    if not __debug__:raise RuntimeError
    random.seed(19)
    sul=Logged()
    alphabet=['a','b']
    rounds=[]
    machine=run_Lstar(alphabet,sul,BreadthFirstExplorationEqOracle(alphabet,sul,3),'mealy',
        print_level=0,on_hypothesis=lambda h,i:rounds.append(len(h.states)))
    data=tuple((tuple(t),tuple(y)) for t,y in zip(sul.seen,sul.outputs,strict=True))
    assert all(len(t)==len(y)>0 for t,y in data)
    model=bridge(machine,data,sul.actions)
    seen={t[:i] for t,y in data for i in range(1,len(t)+1)}
    tests=[t for n in range(1,7) for t in panel(Hidden,n) if t not in seen]
    assert all(predict(model,t)==forecast(machine,t) for t in tests)
    sel=find_witness(model,Variant,tests,160)
    direct=0
    first=None
    for t in tests:
        if direct+2*len(t)>160:break
        direct+=2*len(t)
        if observe(Hidden,t)!=observe(Variant,t):
            first=t
            break
    assert first==sel['witness']
    # Arm choices fixed. Check held expectations and independent alternate after selection.
    calls=[]
    def truth(t):
        calls.append(t)
        return spec(Hidden,t)
    verified=validate(model,Variant,Alternative,truth,sel)
    assert all(spec(Hidden,t)==observe(Alternative,t) for t in tests)
    # Counterexample to state merging, correct suspect on the original sparse training set.
    sparse=learn(Hidden,panel(Hidden,2))
    false=find_witness(sparse,Hidden,panel(Hidden,3),24)
    veto=validate(sparse,Hidden,Alternative,lambda t:spec(Hidden,t),false)
    assert false['decision']=='CANDIDATE' and veto['status']=='ABSTAIN'
    training=learn(Hidden,panel(Hidden,4))
    prefixes={tuple(x[0] for x in t[:i+1]):encode(v) for t,y in training.development for i,v in enumerate(y)}
    rp=run_RPNI(list(prefixes.items()),'mealy',print_info=False)
    six=[t for t in tests if len(t)==6]
    labels=[spec(Hidden,t) for t in six]
    return dict(learning_actions=sul.actions,resets=len(data),hypothesis_sizes=rounds,
        distinct_training=len(set(t for t,y in data)),seen_prefixes=len(seen),novel_checked=len(tests),
        original_accepts_variant=evaluate(Variant,data),selected=sel,direct_actions=direct,
        validation=verified['status'],reason=verified['reason'],rollback=verified['rollback'],
        truth_calls=len(calls),truth_steps=sum(map(len,calls)),false_alarm=veto,
        lstar6=score([predict(model,t) for t in six],labels),
        rpni64=score([forecast(rp,t) for t in six],labels))

if __name__ == "__main__":
    if not __debug__: raise RuntimeError("enable assertions")
    print(json.dumps(dict(compare=compare(), integrate=integrate()), indent=2))
