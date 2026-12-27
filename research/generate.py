# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = ["hypothesis==6.179.0", "sortedcontainers==2.4.0"]
# ///
"""Optional regeneration on two public signatures. No evaluator calls."""
from pathlib import Path
from itertools import islice, product
from tempfile import TemporaryDirectory
import sys
import json
import os

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'src')]
import eligibility as e
from investigator import baseline,typed


def sample(name,method,i):
    calls=[]
    attempts=0
    def emit(values):
        nonlocal attempts
        attempts+=1
        calls.append(dict(function=name,args=list(values),kwargs={}))
    n=len(e.SIG[name].parameters)
    if method.startswith('hypothesis'):
        strategies=([st.integers(min_value=0,max_value=k) for k in (4,4,4,1)] if method in e.INFORMED
                    else [st.from_type(int) for _ in range(n)])
        @seed(i)
        @settings(max_examples=e.CAP,phases=(Phase.generate,),database=None,deadline=None)
        @given(st.tuples(*strategies))
        def record(xs):
            emit(xs)
        record()
    elif 'product' in method:
        domains=[range(k+1) for k in (4,4,4,1)] if method in e.INFORMED else [(-1,0,1)]*n
        for values in islice(product(*domains),e.CAP):
            emit(values)
    else:
        fn=typed.propose if method.startswith('typed') else baseline.propose
        source='def '+name+str(e.SIG[name])+': pass'
        for row in fn(source,'',method.endswith('_random'),i,e.CAP):
            attempts+=1
            calls.append({k:row[k] for k in ('function','args','kwargs')})
    return dict(signature=name,method=method,seed=i,attempts=attempts,
                calls=calls,counts=e.measure(name,calls))


if __name__=="__main__":
    with TemporaryDirectory(prefix="rsi-examples-") as cache:
        os.environ["HYPOTHESIS_STORAGE_DIRECTORY"]=cache
        from hypothesis import Phase, seed, settings, given, strategies as st
        import hypothesis
        e.require(hypothesis.__version__=="6.179.0")
        panels=[sample(name,method,i) for name in e.SIG
                for method in e.COMMON+(e.INFORMED if name=="parcel" else ()) for i in e.SEEDS]
        observed=e.summary(panels)
        recorded=e.summary([json.loads(s) for s in (HERE/"panels.jsonl").read_text().splitlines()])
        print(json.dumps(dict(meets_all_applicable=observed["meets_all_applicable"],
                              equal_panel_counts=observed==recorded),indent=2))
        if observed!=recorded:
            print("Counts differ. Inspect the generator version and recorded calls.")
            raise SystemExit(1)
