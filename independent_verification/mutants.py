"""Mutation check of the implementation's own tests: break one safeguard in a throwaway copy, run its test command,
and see whether its tests notice. Run: python3 -I -B mutants.py SNAPSHOT OUT_DIR"""
import json, shutil, subprocess, sys
from pathlib import Path

import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from snapshot import verify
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

TARGETS = {
    "evidence-not-compared": [
        "test_bound_admission",
        "test_inert_boundary_stale_code_data_and_reopened",
        "test_rejection_status",
        "test_stale_references_and_duplicate_split"
    ],
    "findings-ignored": [
        "test_material_finding"
    ],
    "family-overlap-off": [
        "test_overlap"
    ],
    "reference-off": [
        "test_bad_reference_score_and_missing_controls",
        "test_source_ids_cannot_be_reassigned"
    ],
    "baseline-nonzero-allowed": [
        "test_null_policy_nonzero"
    ],
    "shortcuts-ignored": [
        "test_marker_formatting_identifiers_and_overlap",
        "test_rejection_status",
        "test_simulation_never_called_on_leak",
        "test_v6_arms"
    ],
    "blocked-still-dispatches": [
        "test_simulation_never_called_on_leak"
    ],
    "direct-cues-off": [
        "test_order_direction_parity_and_prose",
        "test_rejection_status",
        "test_simulation_never_called_on_leak",
        "test_two_single_cues",
        "test_v6_arms"
    ],
    "interaction-off": [
        "test_interaction_and_distinct_values"
    ],
    "replay-digest-off": [
        "test_policy_and_replay_are_admitted",
        "test_replay_binds_exact_bytes_decisions_order_and_scope"
    ],
    "replay-binding-off": [
        "test_replay_binds_exact_bytes_decisions_order_and_scope"
    ],
    "hidden-names-off": [
        "test_hidden_even_when_declared"
    ],
    "unknown-claim-allowed": [
        "test_unknown_kind"
    ],
    "role-contract-off": [
        "test_hidden_even_when_declared",
        "test_role_contract"
    ],
    "missing-control-off": [
        "test_pair_missing"
    ],
    "probe-threshold-off": [
        "test_threshold_inclusive"
    ],
    "serialization-off": [
        "test_serialization_guard",
        "test_marker_formatting_identifiers_and_overlap"
    ],
    "split-overlap-off": [
        "test_exact_message_overlap"
    ],
    "membership-off": [
        "test_list_membership"
    ],
    "family-control-off": [
        "test_family_control"
    ]
}

def measure(root, expected, targets=()):
    try:
        run = subprocess.run([sys.executable, '-I', '-B', 'verify.py'], cwd=root,
                             capture_output=True, text=True, timeout=300)
        result = json.loads(run.stdout)
        status = result['status']
        if status in ('MISSING DEPENDENCY', 'INFRASTRUCTURE ERROR', 'INCONCLUSIVE'):
            return dict(status=status, killed=False, reason=result.get('reason'), skipped=result.get('skipped'))
        failed = result['failures']
        valid = (expected and result['tests'] == expected and result['ran'] == len(expected)
                 and result['complete'] is True and not result['errors'] and not result['skipped']
                 and set(failed) <= set(expected) and len(set(failed)) == len(failed)
                 and (status, run.returncode) == (('TEST FAILURE', 1) if failed else ('PASS', 0)))
        if not valid:
            raise ValueError('inconsistent test result')
        allowed = {t for t in expected if t.split('.')[-1] in targets and
                   sum(other.split('.')[-1]==t.split('.')[-1] for other in expected)==1}
        relevant = sorted(set(failed) & allowed)
        return dict(status=status, killed=bool(relevant), ran=len(expected),
                    failing_tests=failed, relevant=relevant, assertion_cases=result.get("assertion_cases",[]))
    except subprocess.TimeoutExpired:
        return dict(status='TIMEOUT', killed=False)
    except Exception as exc:
        return dict(status='INFRASTRUCTURE ERROR', killed=False, reason=type(exc).__name__)


def main(snap, out, manifest, pin):
    snap, out = Path(snap).resolve(), Path(out).resolve()
    verify(snap, manifest, pin)
    expected = json.loads((snap/'verification.json').read_text())['integrated']
    base = measure(snap, expected)
    rows = []
    out.mkdir(parents=True, exist_ok=True)
    for name, targets in TARGETS.items():
        row = dict(mutant=name, status='NOT TESTED', killed=False)
        rows.append(row)
        if base['status'] != 'PASS':
            continue
        sites = [(rel, old, new) for key, rel, old, new in MUTANTS
                 if key == name and (snap/rel).read_text().count(old) == 1 and old != new]
        if len(sites) != 1:
            row['reason'] = 'missing or ambiguous mutation'
            continue
        rel, old, new = sites[0]
        with tempfile.TemporaryDirectory(dir=out) as scratch:
            d = Path(scratch)
            for f in ('src','tests','independent_verification','reference'):
                shutil.copytree(snap/f, d/f, symlinks=True)
            for f in ('verify.py','verification.json','SOURCE_SHA256.json'):
                shutil.copyfile(snap/f, d/f)
            verify(d, manifest, pin)
            path = d/rel
            path.write_text(path.read_text().replace(old, new))
            row.update(measure(d, expected, targets))
    verify(snap, manifest, pin)
    ok = base['status']=='PASS' and len(rows)==20 and all(r['killed'] for r in rows)
    print(json.dumps(dict(pin=pin, baseline=base, rows=rows, complete=True,
                          status='PASS' if ok else 'INCONCLUSIVE'), indent=2))
    return 0 if ok else 1


if __name__=='__main__':
    try:
        sys.exit(main(*sys.argv[1:]))
    except Exception as exc:
        print(json.dumps(dict(status='INFRASTRUCTURE ERROR', reason=str(exc))))
        sys.exit(2)
