"""Pure offline accounting for two exposed development signatures."""
import inspect
import json


def add(x:int,y:int):
    raise AssertionError("signature only")


def parcel(x:int,y:int,z:int,n:int):
    raise AssertionError("signature only")


SIG={f.__name__:inspect.signature(f) for f in (add,parcel)}
SEEDS=(101,211,307)
COMMON=('primitive','primitive_random','typed','typed_random','hypothesis','product')
INFORMED=('hypothesis_bounded','bounded_product')
CAP=8


def require(test):
    if not test:
        raise ValueError('invalid call record or incomplete panel')


def classify(name,c):
    require(name in SIG and type(c) is dict and set(c)=={'function','args','kwargs'})
    require(c['function']==name and type(c['args']) is list and type(c['kwargs']) is dict)
    try:
        args=SIG[name].bind(*c['args'],**c['kwargs']).args
    except TypeError:
        return False,False,json.dumps(c,allow_nan=False,sort_keys=True)
    legal=all(type(x) is int for x in args)
    if name=='parcel':
        legal=legal and all(0<=x<=bound for x,bound in zip(args,(4,4,4,1),strict=True))
    return True,legal,json.dumps(args,allow_nan=False,sort_keys=True)


def measure(name,calls):
    require(type(calls) is list and len(calls)<=CAP)
    data=[classify(name,c) for c in calls]
    n=len(data)
    good=[k for _,valid,k in data if valid]
    hits=len(set(good))
    return dict(returned=n,bound=sum(b for b,_,_ in data),invalid=n-len(good),
                unique_legal=hits,legal_repeats=len(good)-hits,
                duplicates=n-len({k for _,_,k in data}),unfilled=CAP-n,
                **{'pass':hits>=4})


def summary(data):
    expected={(s,m,i) for s in SIG for m in COMMON+(INFORMED if s=='parcel' else ()) for i in SEEDS}
    require(len(data)==len(expected))
    results={}
    for p in data:
        s,m,i=p['signature'],p['method'],p['seed']
        require(type(i) is int and (s,m,i) in expected)
        expected.remove((s,m,i))
        counts=measure(s,p['calls'])
        require(type(p['attempts']) is int and p['attempts']==counts['returned'])
        require(json.dumps(counts,sort_keys=True)==json.dumps(p['counts'],sort_keys=True))
        require(sum(counts[k] for k in ('invalid','unique_legal','legal_repeats','unfilled'))==CAP)
        results.setdefault(m,{}).setdefault(s,{})[str(i)]=counts|{'attempts':p['attempts']}
    return dict(minimum=4,cap=CAP,panels=len(data),results=results,
                meets_all_applicable={m:all(row['pass'] for panel in d.values() for row in panel.values())
                                      for m,d in results.items()})
