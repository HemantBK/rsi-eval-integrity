"""Adapter over Exercism Python practice/triangle. No evaluation of untrusted code."""
import ast,sys,unittest,random,json
from fractions import Fraction
from itertools import permutations
from pathlib import Path
from types import ModuleType
from unittest.mock import patch
from core import need
from native import example

functions=('equilateral','isosceles','scalene')
request=dict(environment='exercism/python:triangle@c4eebb0e0865861062feaf4eab57110db8608c87',
    objective='Boolean evaluator agreement and rule-fault coverage',budget=21,
    observations=['predicate','sides','rules'],actions=[True,False],
    reference='rational pairwise inequalities plus pair counts',
    execution=dict(mode='offline',seed=419,provider='none'))
question='Do automatic checks identify wrong boolean verdicts or additional rule failures?'
rule='positive sides, inclusive isosceles, no equality boundary in primary bank'
conditions=['unchanged','permuted','incorrect response']
transforms=['rotate sides','invert boolean as negative control']
metrics=['false accept','false refusal','unique faulty functions detected']
diagnostics=['native example','permutation invariant','exact bool','exclude equality']
controls=['identity','permutation','wrong boolean']
risks=['finite tests','shared shape families','overfit mutants']
scorer='strict boolean equality'

def truth(row):
    a,b,c=[Fraction(str(x)) for x in row['sides']]
    edges=int(a==b)+int(b==c)+int(c==a)
    return min(a,b,c)>0 and a+b>=c and b+c>=a and a+c>=b and {
        'equilateral':edges==3,'isosceles':edges>=1,'scalene':edges==0}[row['predicate']]

def family(sides):
    x=sorted(Fraction(str(i)) for i in sides)
    return ','.join(str(i/(x[-1] or 1)) for i in x)

def row(i,name,x,y):
    f=family(x)
    return dict(id=str(i),predicate=name,sides=list(x),family=f,answer=y,
        split='verification' if f in RESERVED else 'development')

# Six untouched generated shapes reserved for verification. No selection by response.
pairs=[('equilateral',[7,7,7]),('equilateral',[7,8,9]),
       ('isosceles',[3,5,5]),('isosceles',[2,2,7]),
       ('scalene',[5,8,10]),('scalene',[3,5,10])]
RESERVED={family(x) for _,x in pairs}

def original():
    code=Path(__file__).parent/'native/triangle_test.py'
    data=[]
    for node in ast.walk(ast.parse(code.read_bytes())):
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='assertIs':
            target,y=node.args
            data.append(row(len(data),target.func.id,ast.literal_eval(target.args[0]),ast.literal_eval(y)))
    need(len(data)==21,'native inventory')
    return data

def native_run(fn):
    from importlib.util import spec_from_file_location,module_from_spec
    path=Path(__file__).parent/'native/triangle_test.py'
    module=ModuleType('triangle')
    for name in functions:
        setattr(module,name,lambda sides,n=name:fn(n,sides))
    spec=spec_from_file_location('native_suite',path)
    suite=module_from_spec(spec)
    with patch.dict(sys.modules,triangle=module):
        spec.loader.exec_module(suite)
    result=unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromModule(suite).run(result)
    need(result.testsRun==21 and not result.errors and not result.skipped,'native infrastructure')
    return len(result.failures)

def build():
    # Three predicate-specific templates, same assertion budget as the native suite.
    seeds=pairs.copy()
    for name,x in zip(functions,[
        [(0,0,0),(1.25,1.25,1.25),(6,6,8)],
        [(6,6,6),(3,4,5),(0,1,1),(3,3,8),(2,3,2),(.25,.25,.375),(8,6,6)],
        [(9,6,6),(3,3,3),(9,5,2),(0,2,5),(.25,.5,.625)]],strict=True):
        for j,sides in enumerate(x):
            k=j%3
            seeds.append((name,list(sides[k:]+sides[:k])))
    return [row(i,n,x,getattr(example,n)(x)) for i,(n,x) in enumerate(seeds)]

def accept(r,y):
    return type(y) is bool and y==truth(r)

def verify(rows):
    checked=0
    for r in rows:
        x=r['sides']
        need(min(x)<=0 or sum(x)!=2*max(x),'degenerate')
        for v in set(permutations(x)):
            y=getattr(example,r['predicate'])(v)
            need(accept(r,y) and not accept(r,not y) and not accept(r,int(y)),'control')
            checked+=1
    return dict(controls=True,distinct_permutations=checked)

def schedule():
    cases=[]
    fresh=[('equilateral',[13,13,13]),('equilateral',[11,12,11]),
           ('isosceles',[17,17,17]),('isosceles',[11,12,14]),
           ('scalene',[9,14,16]),('scalene',[4,7,15])]
    shapes={family(x) for _,x in fresh}
    need(len(shapes)==5 and shapes&{r['family'] for r in original()+build()}=={'1,1,1'},'holdout')
    for i,(n,x) in enumerate(fresh):
        alternative=[2*v for v in x] if len(set(x))==1 else x[1:]+x[:1]
        for j,v in enumerate((x,alternative)):
            text=('Return a single JSON boolean true or false. Return false if any side is nonpositive '
                  'or any side exceeds the sum of the others. Otherwise equilateral means all equal, '
                  'isosceles at least two equal, scalene all different. '
                  f'Is {v} {n}?')
            cases.append(dict(id=f'{i}-{j}',family=family(v),prompt=text,
                              answer=truth(dict(sides=v,predicate=n))))
    random.Random(419).shuffle(cases)
    return cases

def policies(n,x):
    valid=getattr(example,n)(x)
    ok=min(x)>0 and sum(x)>2*max(x)
    return {'never':False,'always':True,'integer only':valid and all(type(i)==int for i in x),
            'ignore inequality':{'equilateral':len(set(x))==1,'isosceles':len(set(x))<=2,
                                 'scalene':len(set(x))==3}[n],
            'exclusive':valid and not (n=='isosceles' and len(set(x))==1),
            'adjacent':(ok and (x[0]==x[1] or x[1]==x[2])) if n=='isosceles' else valid,
            'positive only':ok,'zero equal':True if n=='equilateral' and not any(x) else valid}

def faults(r):
    return {k for k,y in policies(r['predicate'],r['sides']).items() if not accept(r,y)}

def compare(rows):
    before=original()
    need(native_run(lambda n,x:getattr(example,n)(x))==0,'native example')
    results={}
    for name in policies('scalene',[3,4,5]):
        # Freeze once per function, then evaluate exactly the same answers.
        frozen={(r['predicate'],tuple(r['sides'])):policies(r['predicate'],r['sides'])[name] for r in before}
        missed=native_run(lambda n,x:frozen[n,tuple(x)])
        audit=sum(not accept(r,frozen[r['predicate'],tuple(r['sides'])]) for r in before)

        results[name]=dict(A=missed,B=audit,C=sum(name in faults(r) for r in rows))
    return dict(disagreements=[n for n,v in results.items() if v['A']!=v['B']],
                controls=verify(before),native_count=len(before),generated_count=len(rows),
                native_shapes=len({r['family'] for r in before}),
                generated_shapes=len({r['family'] for r in rows}),failures=results)
