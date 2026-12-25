"""Additional inert whole-process checks. Run only in the isolated integrated checkout."""
import json
import os
import sys
import subprocess
import tempfile
from pathlib import Path

sys.path.insert(0,'.')
import verify
from integrity import gate, fixtures, controls
from integrity.findings import Findings


def run(*args):
    return subprocess.run([sys.executable,'-I','-B',*args],capture_output=True,text=True,timeout=80)


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def restart(path):
    reg=gate.Registry(Findings(path))
    env=fixtures.corrections()
    reg.register(env)
    calls=[]
    proof=json.loads(sys.stdin.read())
    result=reg.execute(env.name,proof,calls.append)
    print(json.dumps(dict(reasons=result['reasons'],dispatches=len(calls))))
    check('unresolved:reopened' in result['reasons'] and not calls,'restart leak')


def main():
    check(verify.intact(),'reference before')
    records={}
    for name in ('blind','informed','corrections'):
        proc=run('verify.py','audit',name)
        r=json.loads(proc.stdout)
        check(proc.returncode==(2 if name=='blind' else 0),name)
        records[name]={k:r[k] for k in ('decision','reasons','coverage','identity','baselines')}
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'store.json'
        store=Findings.create(path)
        env=fixtures.corrections()
        reg=gate.Registry(store)
        reg.register(env)
        evidence=reg.audit(env.name)
        check(evidence['decision']=='PASS','control')
        reg.record(env.name,gate.Finding('reopened',evidence['identity']))
        child=subprocess.run([sys.executable,'-I','-B',__file__,str(path)],
                             input=json.dumps(evidence),capture_output=True,text=True,timeout=30)
        check(child.returncode==0,'restart')
        records['restart']=json.loads(child.stdout)
    from measurement import classify
    from unittest.mock import patch
    reg=gate.Registry()
    reg.register(fixtures.corrections())
    for exc in (KeyError('probe'),ModuleNotFoundError('probe'),RuntimeError('probe')):
        calls=[]
        with patch('integrity.range_bridge.inspect_views',side_effect=exc):
            report=reg.execute('corrections',{},calls.append)
        status=classify(dict(report,admitted=False,expect_admit=False,sends=len(calls),audit='BLOCKED',
                             execute_reasons=report['reasons'],category=4),True)
        check(not calls and status in ('MISSING DEPENDENCY','INFRASTRUCTURE ERROR'),'exception credit')
        records[type(exc).__name__]=dict(status=status,sends=len(calls))
    check(verify.intact(),'reference after')
    print(json.dumps(records,indent=2))


if len(sys.argv)==2:
    restart(sys.argv[1])
else:
    main()
