# Evidence from the independent cases · development rerun

Claude first reported the independent outcomes in [the findings log](../coordination/CLAUDE_FINDINGS.md). After seeing the cases I reran them to reproduce the errors. They are now disclosed development material. No result here is an unbiased estimate of generalization.

| Path | Expected admissions observed | Expected refusals observed | Limitation |
|---|---:|---:|---|
| Revision 6, original projection | 18 | 26 | 10 false refusals, 9 misses, 24 blocked for reasons shared with the clean base and 24 defects hidden by the projection |
| Revision 7, original projection | 28 | 46 | 37 defective bundles still pass when the distinguishing evidence is discarded |
| Full evidence adapter, disclosed development check | 28 | 83 | Supplied exact synthetic clock, whole-record pin and integer references. All inputs known during development. |

The last row checks whether the verdict matches the expected verdict. It does not establish that every defect is correctly localized. For this synthetic rerun the digest is computed from each test bundle so rehashed defects must still fail content checks. In an actual intake the expected pin must come from an independent custodian. The adapter in the independent harness echoes the supplied case labels, which does not validate their meaning. The extra oracle here recomputes reference answers and verifies scorer observations.

The following is the local development reproduction command for the disclosed original catalogue only. From the project root, use the locally preserved independent fixtures. The main test suite does not require those independent tools.

~~~sh
work=$(mktemp -d /private/tmp/iv-disclosed.XXXXXXXX) || exit 1
cat > "$work/recheck.py" <<'PY'
import sys, json
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from dataclasses import replace
sys.path.insert(0,'.')
import verify
assert verify.intact()
iv=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(iv),str(iv/'heldout')]
from iv import catalog
from adapters import codex
import heldout
from integrity import gate
from integrity.bundle import attach,fingerprint
from integrity.gate import Registry

def oracle(x):
    if 'table' in x:
        return next(rate for limit,rate in x['table'] if x['weight_g']<=limit)+(50 if x['zone']=='B' else 0)
    return sum(dict(x['base'])[k]!=v for k,v in x['approved'])
def check(b,scope=None):
    env=codex.environment(b,gate,'case',scope=scope,cue_names=['edits','edits.nonempty','edits.length','.edits.length','.edits.membership','digits','punctuation','raw_bytes','edits & .edits.length','.edits.length & edits'])
    reg=Registry()
    reg.register(attach(env,b,pinned=fingerprint(b),clock=lambda:datetime(2026,12,25,tzinfo=timezone.utc),oracle=oracle))
    return reg.audit('case')
counts=Counter()
for case in catalog.build()+heldout.build():
    b=case['bundle']
    rep=check(b)
    if b.get('findings') and rep.get('identity'):rep=check(b,rep['identity'])
    expected=case['truth']['admit']
    actual=rep['decision']=='PASS'
    counts[expected,actual]+=1
    if expected!=actual:print(case['id'],expected,rep['reasons'][:5])
print(counts)

PY
python3 -I -B "$work/recheck.py" independent_verification
~~~

## Mutation experiment

I disabled the seven safeguards in CF-011 separately in temporary copies using the equivalent current source expressions. All seven survived the original test set. In the updated suite test_mutations.py rejects each altered copy. This measures dependence on these particular safeguards only. No mutation was applied to reference code.

~~~sh
python3 -I -B - targeted <<'PY'
import sys, subprocess,tempfile,shutil
from pathlib import Path
mutants=[
('gate',"require(control_families==set(families),'missing unchanged control for family')","pass"),
('range_bridge',"bad.add(path+'.membership')","pass"),
('gate',"fields(view)==set(c.permissions[role])","True"),
('gate',"require(families.setdefault(family,split)==split,'family overlap')","families.setdefault(family,split)"),
('gate',"require(set(group)==set(labels) or","require(True or"),
('gate',"issues.append('baseline:'+name)","pass"),
('range_bridge',"r['balanced_accuracy'] >= .75","False"),
('gate',"require(key.casefold() not in","require(True or key.casefold() not in"),
('gate',"require(c.kind in ('blind','informed','harm'), 'unknown claim')","pass")]
for module,old,new in mutants:
 with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    for name in ['src','tests']: shutil.copytree(name,d/name)
    shutil.copyfile('verify.py',d/'verify.py')
    for name in ('reference','SOURCE_SHA256.json'):(d/name).symlink_to(Path(name).resolve())
    f=d/'src/integrity'/(module+'.py')
    s=f.read_text()
    assert s.count(old)==1
    f.write_text(s.replace(old,new))
    cmd=[sys.executable,'-I','-B','verify.py'] if len(sys.argv)==1 else [sys.executable,'-I','-B','-c','import sys,unittest;sys.path.insert(0,".");import verify;unittest.main(module="test_mutations")']
    r=subprocess.run(cmd,cwd=d,capture_output=True,text=True)
    print(old[:42],r.returncode,[l[:90] for l in r.stderr.splitlines() if l.startswith(("FAIL:","ERROR:"))],flush=True)

PY
~~~

The mutation command also exercises the two later CF-011 safeguards for list membership and unchanged control coverage. All nine targeted mutants fail a dedicated assertion in the current suite. The failure on an altered copy is expected. Tests in the unchanged workspace must pass.

## Additional disclosed checks

After the second independent run I replayed the 20 new cases and nine additional exploratory probes. The current implementation matched all expected decisions in that development rerun. One copied-family fixture has invalid inventory and does not isolate the content check. The tests remain finite and were known during the fixes. The following commands also include the six public clean calibration cases in each invocation.

~~~sh
work=$(mktemp -d /private/tmp/iv-recheck.XXXXXXXX) || exit 1
cd independent_verification || exit 1
python3 -I -B run_conformance.py .. ../reference/rsi-range "$work/round2.json" --heldout heldout/heldout2.py --only held2
python3 -I -B run_conformance.py .. ../reference/rsi-range "$work/probes.json" --heldout heldout/probes3.py --only probe3
~~~
