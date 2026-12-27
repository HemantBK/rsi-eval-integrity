"""Snapshot a trusted complete Mealy graph without stepping or mutating it."""
from collections import Counter
from types import MappingProxyType

from .predictor import Model, predict, same


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def decode(token):
    require(type(token) is tuple and len(token)==2, 'invalid output pair')
    name,x=token
    require(type(x) in (type(None),bool,int,str) and type(name) is str
            and name==type(x).__name__, 'wrong scalar type')
    return type(x),x


def bridge(machine, development, actions):
    """Pass a measured action count, or an explicit alphabet for replay-only cost."""
    states=tuple(getattr(machine,'states',()) or ())
    initial=getattr(machine,'initial_state',None)
    ids={id(s) for s in states}
    require(len(ids)==len(states) and id(initial) in ids, 'invalid state inventory')
    require(type(development) is tuple and development, 'missing development evidence')
    if type(actions) is int:
        cost=actions
        names=tuple(getattr(initial,'transitions',{}) or {})
    else:
        require(isinstance(actions,(tuple,list,set,frozenset)), 'invalid action count or alphabet')
        names=tuple(a[0] if type(a) is tuple and len(a)==1 else a for a in actions)
        cost=None
    require(names and all(type(k) is str and k.isidentifier() and not k.startswith('_')
                          for k in names) and len(set(names))==len(names), 'invalid alphabet')
    alphabet=tuple((k,) for k in sorted(names))
    frozen={}
    for i,s in enumerate(states):
        for table in (getattr(s,'transitions',None),getattr(s,'output_fun',None)):
            require(isinstance(table,dict) and set(table)==set(names),'incomplete graph')
        frozen[id(s)]=tuple(decode(s.output_fun[k]) for k, in alphabet)+(('state',i),)
    links={}
    for s in states:
        for a in alphabet:
            target=id(s.transitions[a[0]])
            require(target in ids,'foreign transition')
            links[frozen[id(s)],a]=frozen[target]
    start=frozen[id(initial)]
    reached={start}
    todo=[start]
    while todo:
        current=todo.pop()
        for a in alphabet:
            target=links[current,a]
            if target not in reached:
                reached.add(target)
                todo.append(target)
    require(len(reached)==len(states),'unreachable state')

    counts={a:Counter() for a in alphabet}
    model=Model(alphabet,development,0,start,MappingProxyType(links),MappingProxyType({}))
    for row in development:
        require(type(row) is tuple and len(row)==2,'bad row')
        t,y=row
        require(type(t) is tuple and t and type(y) is tuple and len(t)==len(y)
                and all(type(a) is tuple and len(a)==1 and type(a[0]) is str
                        and a in alphabet for a in t),'bad development trace')
        require(same(predict(model,t),y),'development replay mismatch')
        for a,v in zip(t,y):
            counts[a][type(v),v]+=1
    modes={}
    for a,c in counts.items():
        top=c.most_common(2)
        if top and (len(top)==1 or top[0][1]>top[1][1]):
            modes[a]=top[0][0][1]
    if cost is None:
        cost=sum(len(t) for t,_ in development)
    require(cost>=0,'negative action count')
    return Model(alphabet,development,cost,start,model.transitions,MappingProxyType(modes))
