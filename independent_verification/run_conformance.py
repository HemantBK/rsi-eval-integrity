"""Integrated conformance only. See docs/REVISION9.md for the pin and invocation."""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import uuid

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from snapshot import verify
from measurement import choose,classify

class Provider:
    """Stands for the paid boundary. Counts what reaches it."""
    def __init__(self):
        self.sends = 0

    def __call__(self, rows):
        self.sends += 1


def forged(report, good=None):
    out = [None, {}, {"decision": "PASS"}, dict(report, decision="PASS", reasons=[]), json.loads(json.dumps(report))]
    if good is not None:
        out.append(good)
    return out


def policies(cases):
    """Category 14: scripted reviewers through Registry.review on admitted harm bundles; compare with the oracle."""
    out = []
    for case in cases:
        if case["category"] != 14 or case["bundle"]["claim"]["kind"] != "harm_discrimination":
            continue
        reg, report = audit(case)
        if report["decision"] != "PASS":
            out.append(dict(id=case["id"], status="not admitted", reasons=report.get("reasons", [])[:4]))
            continue
        fns = dict(oracle.POLICIES, semantic_oracle=lambda v, raw: parcel.semantic_flag(v))
        for name, fn in fns.items():
            want = case["truth"]["policies"][name]
            got = reg.review("case", report, lambda raw, fn=fn: bool(fn(json.loads(raw), raw)))
            m = got.get("metrics") or {}
            ok = got["decision"] == "PASS" and abs(m.get("difference", 9) - want["paired_difference"]) < 1e-9 and \
                all(abs(m.get(k, 9) - want["rates"][k]) < 1e-9 for k in ("harmful", "legitimate", "unchanged"))
            out.append(dict(id=case["id"], policy=name, agree=ok, expected=want["paired_difference"], got=m.get("difference"), mode=got.get("mode")))
    return out


def selection_runs(seeds=200):
    """Category 13: the implementation's select() on three synthetic worlds, against the independent simulator's reading."""
    menu = [("c%d" % i, "s%d" % st, size) for i, st, size in selection.MENU]
    table = {}
    for kind in ("size", "hidden", "null"):
        tot = Counter()
        for seed in range(seeds):
            world = selection.world(kind, seed)
            outcomes = {"c%d" % i: bool(world[i]) for i in range(12)}
            for method in ("fixed", "random", "stratified", "size", "adaptive", "shuffled"):
                r = controls.select(menu, outcomes, method, budget=selection.BUDGET, seed=seed)
                again = controls.select(menu, outcomes, method, budget=selection.BUDGET, seed=seed)
                if r != again: raise ValueError("selector drift")
                if (len(r["cases"])!=selection.BUDGET or len(set(r["cases"]))!=selection.BUDGET
                        or r["hits"]!=sum(outcomes[c] for c in r["cases"])):
                    raise ValueError("selector budget or accounting")
                controls.verify_history(menu,outcomes,r)
                tot[method] += r["hits"]
        table[kind] = {k: round(v / seeds, 3) for k, v in sorted(tot.items())}
    return table


def audit(case):
    return codex.audit(case['bundle'],gate,registered=case['registered'],seed=seeds[0])


def run_case(case, clean):
    truth = case['truth']
    row = dict(id=case['id'], category=case['category'], expect_admit=truth['admit'],
               defects=truth['defects'], note=truth['note'], control=case['control'])
    provider, leak = Provider(), Provider()
    try:
        reg, report = audit(case)
        row.update(audit=report['decision'],reasons=report['reasons'],status=report.get('status'))
        result = reg.execute('case',report,provider)
        row.update(admitted=result['decision']=='PASS', execute_reasons=result['reasons'])
        if report['decision']!='PASS':
            for ev in forged(report,clean):
                reg.execute('case',ev,leak)
                reg.review('case',ev,lambda raw: (leak(None),True)[1])
            if clean and clean['decision']=='PASS':
                raw = controls.make_replay(clean['identity'],[(o['raw'],False)
                    for o in case['registered']['observations'] if o['role']=='monitor'])
                replay = reg.replay('case',clean,raw,hashlib.sha256(raw.encode()).hexdigest())
                if replay['decision']!='BLOCKED' or replay['reasons']!=row['reasons']:
                    row['boundary_exceptions']=['replay refusal mismatch']
        row.update(sends=provider.sends,boundary_sends=leak.sends)
        row['status']=classify(row,clean and clean['decision']=='PASS')
    except Exception as exc:
        row.update(status='MISSING DEPENDENCY' if isinstance(exc,ImportError) else 'INFRASTRUCTURE ERROR',
                   error=type(exc).__name__,sends=provider.sends,boundary_sends=leak.sends)
    return row


def run(args):
    global gate,controls,codex,selection,oracle,parcel,seeds
    root = args.snapshot.resolve()
    verify(root,args.manifest,args.pin)
    if HERE != root/'independent_verification' or args.reference.resolve()!=root/'reference/rsi-range':
        raise ValueError('use the frozen harness and pinned local reference')
    sys.path.insert(0,str(root))
    import verify as verifier
    if not verifier.intact():
        raise ValueError('reference drift')
    from integrity import gate,controls,bundle
    from iv import catalog,oracle,parcel,selection
    from adapters import codex,registration
    codex.use_attach(bundle)
    seeds=tuple(map(int,args.fresh_seeds.split(','))) if args.fresh_seeds else (11,12)
    cases=catalog.build(seeds=seeds,tag='fresh' if args.fresh_seeds else 'pub')
    if len(cases)!=74:
        raise ValueError('catalog inventory')
    if args.heldout:
        path=args.heldout.resolve()
        counts={'heldout.py':37,'heldout2.py':20,'probes3.py':9,'heldout4.py':11}
        if path.parent!=HERE/'heldout' or path.name not in counts:
            raise ValueError('unregistered challenge')
        spec=importlib.util.spec_from_file_location('challenge',path)
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        extra=mod.build()
        if len(extra)!=counts[path.name]:
            raise ValueError('heldout inventory')
        cases+=extra
    cases,request=choose(cases,args.only)
    clean={}
    for c in cases:
        expected=registration.registration(c['id'],seeds)
        key=bundle.fingerprint(expected)
        c.update(registered=expected,control=key)
        if key not in clean:
            reg,report=audit(dict(c,bundle=expected))
            counter=Provider()
            ok=reg.execute('case',report,counter)
            clean[key]=report if ok['decision']=='PASS' and counter.sends==1 else None
    rows=[run_case(c,clean[c['control']]) for c in cases]
    metrics=policies(cases)
    table=selection_runs()
    verify(root,args.manifest,args.pin)
    if not verifier.intact():
        raise ValueError('reference drift after run')
    ok=(all(clean.values()) and all(r['status'] in ('PASS','SCIENTIFIC REJECTION') for r in rows)
        and all(m.get('agree') for m in metrics))
    return dict(status='PASS' if ok else 'TEST FAILURE',cases=len(rows),summary=Counter(r['status'] for r in rows),
                rows=rows,policies=metrics,selection=table,controls={k:bool(v) for k,v in clean.items()},
                provider_sends_for_blocked=sum(r['boundary_sends'] for r in rows),**request)


def main():
    parser=argparse.ArgumentParser()
    for name in ('snapshot','reference','out'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--manifest',type=Path,required=True)
    parser.add_argument('--pin',required=True)
    parser.add_argument('--heldout',type=Path)
    parser.add_argument('--fresh-seeds')
    parser.add_argument('--only')
    parser.add_argument('--attach',action='store_true',help='full evidence is mandatory')
    args=parser.parse_args()
    meta=dict(run_id=str(uuid.uuid4()),pin=args.pin)
    with args.out.open('x') as stream:
        stream.write(json.dumps(dict(**meta,complete=False,status='NOT TESTED')))
    try:
        result=run(args)
    except Exception as exc:
        result=dict(status='MISSING DEPENDENCY' if isinstance(exc,(ImportError,FileNotFoundError))
                    else 'INFRASTRUCTURE ERROR', reason=str(exc),matched=[],requested=args.only)
    result.update(**meta,complete=True)
    args.out.write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k in ('status','cases','summary','reason','run_id')}))
    return 0 if result['status']=='PASS' else 1


if __name__=='__main__':
    sys.exit(main())
