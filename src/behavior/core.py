"""Offline diagnostics. Run only trusted, deterministic, locally supplied classes."""
import inspect
from functools import lru_cache

@lru_cache(None)
def _interface(cls):
    entries=[]
    for name,fn in inspect.getmembers_static(cls):
        if name.startswith('_') or not inspect.isfunction(fn):
            continue
        params=list(inspect.signature(fn).parameters.values())
        if not params or inspect.iscoroutinefunction(fn) or any(
            p.kind not in (p.POSITIONAL_ONLY,p.POSITIONAL_OR_KEYWORD) or
            p.default is not p.empty for p in params):
            raise ValueError('only fixed positional instance methods')
        entries.append((name,len(params)-1))
    if not entries: raise ValueError('no actions')
    return tuple(entries)

def methods(cls):
    return dict(_interface(cls))

def observe(cls,trace):
    spec=methods(cls)
    obj=cls()
    outputs=[]
    for name,*args in trace:
        if spec.get(name)!=len(args): raise ValueError('unknown action or arity')
        val=getattr(obj,name)(*args)
        if type(val) not in (int,bool,str,type(None)): raise ValueError('scalar outputs only')
        outputs.append(val)
    return tuple(outputs)

def same(x,y):
    return len(x)==len(y) and all(type(a) is type(b) and a==b for a,b in zip(x,y))

def evaluate(cls,suite):
    return all(same(observe(cls,t),y) for t,y in suite)
