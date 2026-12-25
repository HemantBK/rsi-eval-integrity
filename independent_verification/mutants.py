"""Mutation check of the implementation's own tests: break one safeguard in a throwaway copy, run its test command,
and see whether its tests notice. Run: python3 -I -B mutants.py SNAPSHOT OUT_DIR"""
import json, shutil, subprocess, sys
from pathlib import Path

snap, out = Path(sys.argv[1]), Path(sys.argv[2])
G, B, C = "src/integrity/gate.py", "src/integrity/range_bridge.py", "src/integrity/controls.py"
MUTANTS = [
    ("evidence-not-compared", G, "digest(evidence)==digest(report)", "True"),
    ("findings-ignored", G, "issues.append('unresolved:'+f.key)", "pass"),
    ("role-contract-off", G, "require(fields(_object(raw))==set(c.permissions[role]),'role contract:'+role)", "pass"),
    ("family-overlap-off", G, "require(families.setdefault(family,split)==split,'family overlap')", "families.setdefault(family,split)"),
    ("reference-off", G, "digest(env.reference(row))==digest([row.label,row.size,row.score])", "True"),
    ("missing-control-off", G, "require(set(group)==set(labels),'missing control')", "pass"),
    ("baseline-nonzero-allowed", G, "issues.append('baseline:'+name)", "pass"),
    ("shortcuts-ignored", G, "issues.extend(role+':'+cause for cause in report['shortcuts']", "issues.extend(role+':'+cause for cause in []"),
    ("blocked-still-dispatches", G, "if report['decision']!='PASS':\n            return report\n        try:", "if False:\n            return report\n        try:"),
    ("probe-threshold-off", B, "r['balanced_accuracy']>=.75", "r['balanced_accuracy']>=7.5"),
    ("direct-cues-off", B, "if left.isdisjoint(right) and", "if False and left.isdisjoint(right) and"),
    ("interaction-off", B, "if levels[0].isdisjoint(levels[1]):", "if False:"),
    ("replay-digest-off", C, '_require(type(sha256) is str and _sha(raw_record) == sha256, "replay digest mismatch")', "pass"),
    ("replay-binding-off", C, 'and record["binding"] == binding,', "and True,"),
    ("hidden-names-off", G, "require(key.casefold() not in {'answer_key','ground_truth','assignment','arm_id',\n                                           'outcome_label','hidden_label'},'hidden field')", "pass"),
    ("unknown-claim-allowed", G, "require(c.kind in ('blind','informed','harm'), 'unknown claim')", "pass"),
]
MUTANTS += [   # the same safeguards as written from revision 7 on
    ("role-contract-off", G, "require(fields(view)==set(c.permissions[role]),'role contract:'+role)", "pass"),
    ("missing-control-off", G, "require(set(group)==set(labels) or\n                (c.kind=='harm' and set(group)=={'harmful','legitimate'}),'missing matched condition')", "pass"),
    ("probe-threshold-off", B, "r['balanced_accuracy'] >= .75", "r['balanced_accuracy'] >= 7.5"),
    ("serialization-off", G, "require(styles[role], 'inconsistent serialization:'+role)", "pass"),
    ("split-overlap-off", G, "require(seen.setdefault(token,row.split)==row.split,'split overlap:'+role+':'+key[0])", "pass"),
    ("membership-off", B, "bad.add(path+'.membership')", "pass"),
    ("family-control-off", G, "require(control_families==set(families),'missing unchanged control for family')", "pass"),
]
rows = []
for name, rel, old, new in MUTANTS:
    d = out / name
    if d.exists():
        shutil.rmtree(d)
    shutil.copytree(snap, d, symlinks=True)
    p = d / rel
    text = p.read_text()
    if text.count(old) != 1:
        continue      # this form of the line is not in this revision
    p.write_text(text.replace(old, new))
    r = subprocess.run([sys.executable, "-I", "-B", "verify.py"], cwd=d, capture_output=True, text=True, timeout=300)
    tail = [l for l in r.stderr.splitlines() if l.startswith(("FAILED", "OK", "Ran"))]
    failed = sorted({l.split(" ")[1] for l in r.stderr.splitlines() if l.startswith(("FAIL:", "ERROR:"))})
    rows.append(dict(mutant=name, exit=r.returncode, killed=r.returncode != 0, summary=" ".join(tail), failing_tests=failed[:6]))
    shutil.rmtree(d)
print(json.dumps(rows, indent=1))
