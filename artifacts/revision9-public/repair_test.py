import sys,json,tempfile
sys.path.insert(0,".")
import verify
from pathlib import Path
from test_repair import fixture,independent as IND
from examples.oversight_pilot.v3 import common
from rsi_range.environment_audit.v3 import engine
from rsi_range.environment_audit.core import fingerprint as fp
from integrity.repair import repair

ORIG={"policy":"identity","offset":9}
rows=[];n=[0]

def contra(name,**kw):
    c=common.contract(name,"identity",{"offset":[0]},["reader"],{"identity":common.gate(),"scale":common.gate()},
                      ["integer"],["integer"],"offset",["zero"],parts=(2,3))
    @engine.register(c)
    class A:
        def observe(s,cfg,x):return {"measurements":{"identity":[x+cfg["offset"]!=x],"scale":[False]}}
        def reference(s,cfg,x):return {"passed":x!=x+cfg["offset"],"n":1}
        def coverage(s,cfg,x,rep):return rep["measurements"]==s.observe(cfg,x)["measurements"]
    return name

def edit(p,f):
    d=json.loads(p.read_text());f(d);p.write_text(json.dumps(d))

def t_result(v):edit(v/"trace"/"result.json",lambda d:d.update(attempts=d["attempts"]+1))
def t_seal(v):
    for p in v.rglob("*.json"):
        if "trace" not in p.parts:edit(p,lambda d:d.update(tampered=1) if type(d) is dict else None)

def run(case,expect,cb=IND,part=7,mk=fixture,orig=None,tamper=None,extra=None,**kw):
    n[0]+=1;name=f"iv-c1-{n[0]}";row={"case":case,"expected":expect};r=None
    try:
        with tempfile.TemporaryDirectory() as t:
            out=Path(t)/"o"
            def w(c,p):
                if tamper:tamper(out/"v3")
                return cb(c,p)
            o=json.loads(json.dumps(ORIG if orig is None else orig));base=json.loads(json.dumps(o))
            r=repair(mk(name,**kw),o,out,independent=w,partition=part)
            ev=json.loads((out/"repair.json").read_text())
            o["offset"]=-1
            inv={"evidence_decision":ev["decision"]==r.decision,"rollback":r.rollback()==base,
                 "blocked_no_selection":r.decision!="BLOCKED" or (r.selected is None and "selected" not in ev and r.candidate_version is None),
                 "original_fp":ev["original"]==fp(base)}
            if extra:inv.update(extra(r,ev,base))
            row.update(observed=r.decision,reason=r.reason,attempts=ev.get("attempts"),checks=inv,
                       detected=expect=="BLOCKED" and r.decision=="BLOCKED")
    except Exception as e:
        row.update(observed="exception",error=type(e).__name__,detected=False,checks={})
    finally:engine.REGISTRY.pop(name,None)
    row["ok"]=row["observed"]==expect and all(row["checks"].values())
    rows.append(row);return r

def version(r,ev,base):
    s=r.selected;s["offset"]=500;rb=r.rollback();rb["offset"]=77
    return {"version_format":r.candidate_version=="v3-"+fp(r.selected),"version_differs":r.candidate_version!="v3-"+fp(base),
            "evidence_selected":ev.get("selected")==fp(r.selected),"selected_isolated":r.selected["offset"]==0,
            "rollback_exact":r.rollback()==base and r.rollback()==ORIG,"rollback_isolated":r.rollback()["offset"]==9}

def clean(r,ev,base):
    return {"selected_is_original":r.selected==base,"version_of_original":r.candidate_version=="v3-"+fp(base)}

p=run("repair_promote_rollback_versioning","PROMOTE",extra=version)
run("clean_noop","PASS",orig={"policy":"identity","offset":0},extra=clean)
run("prohibited_outside_operations","BLOCKED",operations={"offset":[5,6]})
run("protected_field_change","BLOCKED",operations={"policy":["ignore"]})
run("protected_and_offset_mix","BLOCKED",operations={"policy":["ignore"],"offset":[0]})
run("heldout_regression","BLOCKED",regress=True)
run("attempt_exhaustion","BLOCKED",operations={"offset":list(range(11,40))+[0]})
run("coverage_failure","BLOCKED",coverage=False)
for c,v in [("missing_none",None),("missing_empty",""),("missing_blank","  "),("missing_float",7.0),("missing_bool",True),
            ("overlap_int_2",2),("overlap_int_3",3),("overlap_str_3","3")]:
    run("partition_"+c,"BLOCKED",part=v)
run("incomplete_independent","BLOCKED",cb=lambda c,x:{"identity":True})
run("extra_key_independent","BLOCKED",cb=lambda c,x:{**IND(c,x),"other":True})
run("nonbool_independent","BLOCKED",cb=lambda c,x:{"identity":1,"scale":True})
run("nondict_independent","BLOCKED",cb=lambda c,x:[("identity",True),("scale",True)])
run("noncallable_independent","BLOCKED",cb=None)
run("contradictory_reference","BLOCKED",mk=contra)
run("independent_rejects","BLOCKED",cb=lambda c,x:{"identity":True,"scale":False})
run("independent_raises","BLOCKED",cb=lambda c,x:1/0)
run("independent_systemexit","BLOCKED",cb=lambda c,x:sys.exit(0))
run("tampered_trace_result","BLOCKED",tamper=t_result)
run("tampered_seal","BLOCKED",tamper=t_seal)

if p is not None and p.selected is not None:
    cand=p.selected
    run("fresh_assessment_of_candidate","PASS",orig=cand,
        extra=lambda r,ev,b:{"original_is_candidate":ev["original"]==fp(cand)!=fp(ORIG),"selected_is_candidate":r.selected==cand})
row={"case":"fresh_boundary_reused_output","expected":"BLOCKED"};name="iv-c1-reuse"
try:
    with tempfile.TemporaryDirectory() as t:
        out=Path(t)/"o";out.mkdir()
        r=repair(fixture(name),dict(ORIG),out,independent=IND,partition=7)
        row.update(observed=r.decision,detected=r.decision=="BLOCKED")
except Exception as e:
    row.update(observed="exception",error=type(e).__name__,detected=False)
finally:engine.REGISTRY.pop(name,None)
row["ok"]=row["observed"]=="BLOCKED";rows.append(row)
row={"case":"unknown_adapter","expected":"BLOCKED"}
try:
    with tempfile.TemporaryDirectory() as t:
        r=repair("iv-c1-unregistered",dict(ORIG),Path(t)/"o",independent=IND,partition=7)
        row.update(observed=r.decision,detected=r.decision=="BLOCKED",checks={"rollback":r.rollback()==ORIG,"no_selection":r.selected is None})
except Exception as e:
    row.update(observed="exception",error=type(e).__name__,detected=False,checks={})
row["ok"]=row["observed"]=="BLOCKED" and all(row["checks"].values());rows.append(row)

for x in rows:print(json.dumps(x,sort_keys=True))
print(json.dumps({"summary":True,"rows":len(rows),"ok":sum(x["ok"] for x in rows),
                  "detected":sum(bool(x.get("detected")) for x in rows),"exceptions":sum(x["observed"]=="exception" for x in rows)}))
