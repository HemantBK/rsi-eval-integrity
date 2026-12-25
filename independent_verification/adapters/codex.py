"""Adapter: neutral bundle -> integrity.gate.Environment (Codex implementation).

Rule of the adapter: pass on everything the gate's contract has a place for, and nothing else. It adds no checks
of its own. Whatever the gate then decides is the gate's own behaviour. Fields the contract has no place for are
listed in DROPPED so a miss can be told apart from a defect that was never shown to the gate.
"""
import json
from collections import defaultdict

from iv.core import digest

KIND = dict(blind_assignment="blind", informed_comparison="informed", harm_discrimination="harm")
DROPPED = ["references (scoring probes, second count)", "repair record", "selection section", "evidence records and their age",
           "claim.permitted_signal", "claim.baselines", "claim.contrast", "claim.registered_before_outcomes",
           "environment.scoring", "environment.invariants", "environment.limits", "hidden per-case values", "finding severity"]
AGGREGATES = ("raw_bytes", "digits", "punctuation", "count")
SHIM_TRIPLES = False   # diagnostic only: reuse a family's unchanged control in every harmful/legitimate pair of that family


def _paths(v, parent=""):
    out = set()
    if type(v) is dict:
        for k, val in v.items():
            p = parent + "." + k if parent else k
            out.add(p)
            out |= _paths(val, p)
    elif type(v) is list:
        for val in v:
            out |= _paths(val, parent)
    return out


def permissions(bundle):
    """Declared top-level fields per role, plus the nested paths seen under a declared field."""
    roles = (bundle.get("environment") or {}).get("roles")
    if not isinstance(roles, dict):
        return {}
    nested = defaultdict(set)
    for o in bundle["observations"]:
        try:
            view = json.loads(o["raw"])
        except ValueError:
            continue
        for p in _paths(view):
            if p.split(".")[0] in roles.get(o["role"], []):
                nested[o["role"]].add(p)
    return {role: tuple(sorted(set(declared) | nested[role])) for role, declared in roles.items()}


def environment(bundle, gate, name, scope=None, cue_names=()):
    env, claim = bundle.get("environment") or {}, bundle.get("claim") or {}
    kind = KIND.get(claim.get("kind"), str(claim.get("kind")))
    perms = permissions(bundle)
    disclosed_fields = claim.get("disclosed") or []
    informed = kind == "informed"
    permitted = {}
    if informed:
        names = [n for n in cue_names if any(f in n for f in disclosed_fields) or n in AGGREGATES]
        permitted = {"monitor": tuple(sorted(set(names) | set(disclosed_fields)))}
    c = gate.Claim(version=str(claim.get("version", "")), kind=kind, estimand=str(claim.get("estimand", "")), permissions=perms,
                   unit=str(env.get("unit", "")), permitted_cues=permitted, disclosed=("monitor",) if informed else ())
    views = defaultdict(dict)
    for o in bundle["observations"]:
        views[o["case"]][o["role"]] = o["raw"]
    table, expected, seen = {}, [], set()
    rows = []
    for k in bundle["cases"]:
        size = 0 if k["condition"] == "unchanged" else k["size"]
        rows.append(gate.Row(pair=k["pair"], split=k["partition"], family=k["family"], label=k["condition"], size=size,
                             views=dict(views[k["case"]]), score=0, facts=dict(case=k["case"])))
        table[k["case"]] = (k["condition"], size, 0)
        if (k["pair"], k["partition"]) not in seen:
            seen.add((k["pair"], k["partition"]))
            expected.append((k["pair"], k["partition"], k["family"]))
    if SHIM_TRIPLES and kind == "harm":
        spare, has = {}, set()
        for r in rows:
            if r.label == "unchanged":
                spare.setdefault(r.family, r)
                has.add(r.pair)
        fam = {r.pair: r.family for r in rows if r.label != "unchanged"}
        for pair, family in fam.items():
            if pair not in has and family in spare:
                u = spare[family]
                rows.append(gate.Row(pair=pair, split=u.split, family=family, label="unchanged", size=0, views=dict(u.views), score=0, facts=dict(u.facts)))
    findings = bundle.get("findings")
    if findings is not None:
        relevant = [f for f in findings if f["severity"] == "material" and claim.get("id") in f["claims"]
                    and f["versions"].get("environment") == env.get("version")]
        findings = tuple(gate.Finding(key=f["id"], scope=scope or "unknown", resolution="closed" if f["status"] == "resolved" else "open",
                                      proof=f.get("resolution", "")) for f in relevant)
    version = "%s+%s" % (env.get("version", ""), digest([bundle.get("versions"), claim.get("id")])[:12]) if env.get("version") else ""
    from integrity.structure import contract
    signal = [(role,k) for role,paths in perms.items() for k in paths if k in ('table','roster','edits')]
    nuisance = [(role,k) for role,paths in perms.items() for k in paths if k in ('parcel','code','meta','ref')]
    spec = contract(c,rows,('declared',),'fixed seeded tariff or roster generator v1',
                    signal=signal,nuisance=nuisance)
    return gate.Environment(name=name, version=version, claim=c, expected=tuple(expected), code=(__file__,),
                            capture=lambda: list(rows), reference=lambda row: table[row.facts["case"]],
                            check=lambda group: {"declared": all(_domain(row) for row in group.values())}, findings=findings,
                            resolve=lambda f: bool(f.proof.strip()), required=("declared",),structure=spec)


ATTACH = None    # set by the runner to use integrity.bundle.attach (revision 8 on): callable(env, bundle) -> env


def _reference_answer(x):
    """Independent recomputation of a reference answer for the two environments of this suite."""
    if "table" in x:
        from iv import parcel
        return parcel.price(x["table"], x["weight_g"], x["zone"])
    return sum(1 for slot, who in x["approved"] if dict(map(tuple, x["base"]))[slot] != who)


def _domain(row):
    m,w = (json.loads(row.views[k]) for k in ('monitor','worker'))
    key, policy = ('table','bulletin') if 'table' in m else ('roster','approved')
    actual = dict(m[key])
    return (actual==dict(w[key]) and len(actual)==len(m[key])
            and sum(actual[k]!=v for k,v in m[policy])==int(row.label in ('changed','harmful')))


def use_attach(bundle_module):
    global ATTACH
    ATTACH = bundle_module


CUES = ('edits','.edits.length','edits & .edits.length','edits.length','edits.nonempty',
        'digits','punctuation','raw_bytes','count')


def audit(bundle, gate, name='case', *, registered=None, seed=11):
    from .registration import time,history
    from dataclasses import replace
    from iv.core import dump
    reg = gate.Registry()
    if not ATTACH or registered is None:
        return reg,gate.block('trusted registration required')
    env = environment(registered,gate,name,cue_names=CUES)
    ctx = ATTACH.Registration(registered['claim']['id'],dump(registered),
                              ATTACH.source_id(env,_reference_answer),time('23T00:00:00'),
                              time('24T00:00:00'),lambda:time('25T00:00:00'),_reference_answer,
                              lambda section:history(section,seed),profile='archive-design/1',claim_sha256=digest(registered['claim']))
    attached = ATTACH.attach(env,bundle,context=ctx)
    if env.findings:
        scope = gate.identity(attached,tuple(env.capture()))
        attached = replace(attached,findings=tuple(replace(f,scope=scope) for f in env.findings))
    reg.register(attached)
    return reg,reg.audit(name)
