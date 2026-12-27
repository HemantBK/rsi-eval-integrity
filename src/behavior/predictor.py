"""Finite observations only. No task oracle or class instance retained by a model."""
from collections import Counter
from dataclasses import dataclass
from types import MappingProxyType
from .core import methods, observe, same


@dataclass(frozen=True)
class Model:
    alphabet: tuple
    development: tuple
    actions: int
    start: object
    transitions: object
    modes: object


def learn(cls, development):
    spec=methods(cls)
    if any(spec.values()):
        raise ValueError('only zero-argument actions')
    alphabet=tuple((name,) for name in sorted(spec))
    edges={}
    counts={a:Counter() for a in alphabet}
    rows=[]
    conflict=False
    for trace in development:
        if type(trace) is not tuple or not trace or any(a not in alphabet for a in trace):
            raise ValueError('invalid development trace')
        outputs=observe(cls,trace)
        rows.append((trace,outputs))
        for i,(a,value) in enumerate(zip(trace,outputs,strict=True)):
            token=(type(value),value)
            counts[a][token]+=1
            if edges.setdefault(trace[:i],{}).setdefault(a,token)!=token:
                conflict=True
    # No additional observations for incomplete prefixes.
    states={p:tuple(row[a] for a in alphabet) for p,row in edges.items()
            if len(row)==len(alphabet)}
    links={}
    for p,state in states.items():
        for a in alphabet:
            q=p+(a,)
            if q in states:
                links.setdefault((state,a),set()).add(states[q])
    transitions={k:next(iter(v)) for k,v in links.items() if len(v)==1}
    # Propagate along sparse histories too. Partial evidence may veto a link,
    # but may never supply a new transition.
    reachable=states.copy()
    for q in sorted(edges,key=len):
        if not q or q[:-1] not in reachable:
            continue
        link=(reachable[q[:-1]],q[-1])
        dest=transitions.get(link)
        if dest is not None:
            if any(dest[alphabet.index(b)]!=y for b,y in edges[q].items()):
                transitions.pop(link)
            else:
                reachable[q]=dest
    modes={}
    for action,c in counts.items():
        top=c.most_common(2)
        if top and (len(top)==1 or top[0][1]>top[1][1]):
            modes[action]=top[0][0][1]
    return Model(alphabet,tuple(rows),sum(len(t) for t,y in rows),
                 None if conflict else states.get(()),MappingProxyType(transitions),
                 MappingProxyType({} if conflict else modes))


def predict(model, trace):
    state=model.start
    outputs=[]
    for a in trace:
        if state is None or a not in model.alphabet:
            return None
        outputs.append(state[model.alphabet.index(a)][1])
        state=model.transitions.get((state,a))
    return tuple(outputs)


def memoryless(model, trace):
    if all(a in model.modes for a in trace):
        return tuple(model.modes[a] for a in trace)
    return None


def find_witness(model, faulty, candidates, budget):
    """Budget in suspect actions. Finite candidate iterable. Freeze before execution."""
    if type(budget) is not int or budget<0:
        raise ValueError('invalid budget')
    seen={t for t,y in model.development}
    frozen=[]
    for t in candidates:
        if t and t not in seen:
            seen.add(t)
            frozen.append((t,predict(model,t)))
    result=dict(decision='ABSTAIN',witness=None,expected=None,observed=None,
                actions=0,probes=0,abstained=0)
    for t,y in frozen:
        if y is None:
            result['abstained']+=1
            continue
        if result['actions']+len(t)>budget:
            break
        actual=observe(faulty,t)
        result['actions']+=len(t)
        result['probes']+=1
        if not same(y,actual):
            return dict(result,decision='CANDIDATE',witness=t,expected=y,observed=actual)
    if result['probes']:
        result['decision']='NO_WITNESS'
    return result
