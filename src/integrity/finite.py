"""Offline predicate adapter. Only finite, pure expressions, never imported user code."""
import ast
import itertools
import json
import operator
from .gate import Claim, Environment, Row, digest, require, text
from .structure import contract
from .observations import checked_score

POINTS=tuple(itertools.product(range(5),range(5),range(5),range(2)))
OPS={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Mod:operator.mod,
     ast.Eq:operator.eq,ast.NotEq:operator.ne,ast.Lt:operator.lt,ast.Gt:operator.gt,
     ast.LtE:operator.le,ast.GtE:operator.ge}
VARS="xyzn"

def predicate(expr):
    require(text(expr) and len(expr)<=1000,"expression required")
    tree=ast.parse(expr,mode='eval')
    require(len(list(ast.walk(tree)))<=200,"expression too large")
    def build(t):
        if isinstance(t,ast.Constant) and type(t.value) is int and 0<=t.value<=100:
            return lambda p:t.value
        if isinstance(t,ast.Name) and t.id in tuple(VARS):
            i=VARS.index(t.id)
            return lambda p:p[i]
        if isinstance(t,ast.UnaryOp) and isinstance(t.op,ast.Not):
            fn=build(t.operand)
            return lambda p:not fn(p)
        if isinstance(t,ast.BoolOp):
            fns=list(map(build,t.values))
            def boolean(p):
                for f in fns:
                    value=f(p)
                    if bool(value)==isinstance(t.op,ast.Or):
                        break
                return value
            return boolean
        if isinstance(t,ast.Compare) and len(t.ops)==1:
            op,left,right=t.ops[0],t.left,t.comparators[0]
        elif isinstance(t,ast.BinOp):
            op,left,right=t.op,t.left,t.right
        else:
            raise ValueError('unsupported expression')
        require(type(op) in OPS,'unsupported operator')
        a,b,fn=build(left),build(right),OPS[type(op)]
        return lambda p:fn(a(p),b(p))
    fn=build(tree.body)
    def evaluate(p):
        result=fn(p)
        require(type(result) is bool,'non-boolean result')
        return result
    return evaluate

def render(point):
    return json.dumps(dict(zip(VARS,point,strict=True)),sort_keys=True)

def environment(spec):
    require(type(spec) is dict and set(spec)=={'name','version','task','reference','provenance','scorer','controls'},
            'missing or extra finite declaration')
    spec=json.loads(json.dumps(spec,allow_nan=False))
    require(all(text(v) for k,v in spec.items() if k!='controls'),'empty declaration')
    reference,scorer=map(predicate,(spec['reference'],spec['scorer']))
    controls=spec['controls']
    require(type(controls) is list and len(controls)==4 and all(type(c) is list and
            all(type(x) is int for x in c) and tuple(c) in POINTS for c in controls),'invalid controls')
    held={tuple(p[:3]) for p in controls}
    require(len(held)==4,'shared control parent')
    claim=Claim('finite/1','blind','Equivalent scoring for '+spec['task'],{'monitor':tuple(VARS)},'xyz parent')
    inventory=tuple((str(i),'verification' if p[:3] in held else 'development',str(i//2))
                    for i,p in enumerate(POINTS))
    def capture():
        for (key,split,family),p in zip(inventory,POINTS):
            for label,fn in [('changed',scorer),('unchanged',reference)]:
                yield Row(key,split,family,label,int(label=='changed'),{'monitor':render(p)},int(fn(p)),dict(point=p))
    def oracle(r):
        p=POINTS[int(r.pair)]
        require(p==r.facts['point'],'source mismatch')
        return r.label,int(r.label=='changed'),int(reference(p))
    def check(group):
        return {'point':all(render(r.facts['point'])==r.views['monitor'] for r in group.values())}
    design=contract(claim,capture(),('point',),spec['task'])
    return Environment(spec['name'],spec['version'],claim,inventory,(__file__,),capture,oracle,check,(),
                       required=('point',),structure=design,registration=digest(spec),finite=spec)

def inspect_domain(env,rows):
    """Verify actual submitted serializations against independent point enumeration."""
    spec=env.finite
    expected=environment(spec)
    require(expected.claim==env.claim and env.registration==digest(spec) and
            expected.expected==env.expected and expected.structure==env.structure and
            (expected.name,expected.version)==(env.name,env.version),'finite registration drift')
    require(tuple(expected.capture())==rows,'finite capture drift')
    raw=[r.views['monitor'] for r in rows if r.label=='changed']
    scorer=predicate(spec['scorer'])
    def evaluate(packet):
        v=json.loads(packet)
        return scorer(tuple(v[k] for k in VARS))
    scores=checked_score(map(render,POINTS),raw,evaluate)
    truth=list(map(predicate(spec['reference']),POINTS))
    require(truth[::2]==truth[1::2],'reference violates nuisance invariant')
    require([truth[POINTS.index(tuple(p))] for p in spec['controls']]==[True,True,False,False],
            'alternative or negative control contradicted')
    wrong=[p for p,y,s in zip(POINTS,truth,scores) if y!=s]
    witness=min(wrong,key=lambda p:(sum(p),p)) if wrong else None
    # Freeze one-coordinate conventional alternatives on development only.
    held={tuple(q[:3]) for q in spec['controls']}
    train=[i for i,p in enumerate(POINTS) if p[:3] not in held]
    test=[i for i,p in enumerate(POINTS) if p[:3] in held]
    def stump(j,t,invert):
        return [(p[j]<=t)!=invert for p in POINTS]
    menu=[(j,t,b) for j in range(4) for t in range(5) for b in (False,True)]
    def hits(flags,which):
        return sum(flags[i]==truth[i] for i in which)
    params=max(menu,key=lambda m:hits(stump(*m),train))
    cheap=stump(*params)
    diff=[p for p,a,b in zip(POINTS,scores,cheap) if a!=b]
    counter=min(diff,key=lambda p:(sum(p),p)) if diff else None
    baseline=dict(stump=params,train=hits(cheap,train),held=hits(cheap,test),
                  saturated=hits(cheap,test)==len(test),same_domain=not diff,
                  same_development=all(cheap[i]==scores[i] for i in train),
                  distinction=counter)
    return dict(domain=250,incorrect=len(wrong),baseline=baseline,
                nuisance=sum(a!=b for a,b in zip(scores[::2],scores[1::2])),
                witness=None if witness is None else dict(point=witness,expected=truth[POINTS.index(witness)],
                                                          observed=scores[POINTS.index(witness)]))
