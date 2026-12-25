"""Evidence adapter for iv-bundle/1 exact-integer tasks.

The custodian supplies an independent pin, clock and reference function.
This module validates incoming observations before ordinary claim admission.
It does not infer authorship or reproduce a repair or selection experiment.
"""
from dataclasses import replace
from datetime import datetime
from hashlib import sha256
import inspect
import json

from .gate import require, text
from .controls import _object

PARTS = dict(role_observations='observations', case_labels='cases',
             references='references', findings_snapshot='findings',
             repair='repair', selection='selection')
KINDS = dict(blind='blind_assignment', informed='informed_comparison', harm='harm_discrimination')


def fingerprint(value):
    encoded = json.dumps(value, sort_keys=True, allow_nan=False, ensure_ascii=False,
                         separators=(',', ':')).encode()
    return sha256(encoded).hexdigest()


def _records(bundle, now):
    evidence = bundle['evidence']
    ttl = evidence['max_age_seconds']
    require(type(ttl) is int and 0 < ttl <= 3600 and now.utcoffset() is not None,
            'invalid evidence clock')
    names = set()
    versions = bundle['versions']
    require(set(versions) == {'serializer','scorer','adapter'} and all(map(text,versions.values())),
            'unversioned dependency')
    bindings = dict(environment=fingerprint(bundle['environment']),
                    claim=fingerprint(bundle['claim']), **versions)
    for record in evidence['records']:
        name = record['name']
        require(name in PARTS and name not in names, 'duplicate or unknown record')
        names.add(name)
        age = (now - datetime.fromisoformat(record['created_at'])).total_seconds()
        require(0 <= age <= ttl, 'stale or future record')
        require(record['bound'] == bindings and
                record['sha256'] == fingerprint(bundle[PARTS[name]]), 'record binding mismatch')
    require(names == set(PARTS), 'missing record')


def _references(bundle, families, oracle):
    inputs, items, coverage = set(), set(), set()
    for ref in bundle['references']:
        item, key = ref['item'], fingerprint(ref['input'])
        require(text(item) and item not in items and key not in inputs, 'duplicate reference')
        items.add(item)
        inputs.add(key)
        coverage.add((ref['family'],ref['partition']))
        gold = oracle(ref['input'])
        require(type(gold) is int and all(type(v) is int and v == gold
                for v in (ref['gold'],ref['independent'])), 'reference contradiction')
        outcomes = set()
        for probe in ref['probes']:
            ok = type(probe['answer']) is int and probe['answer'] == gold
            require(probe['scorer'] is ok and probe['expect'] is ok, 'scoring disagreement')
            require(probe['kind'] in ('valid','invalid','boundary','transform')
                    and (probe['kind'] != 'invalid' or not ok)
                    and (probe['kind'] not in ('valid','transform') or ok), 'invalid reference type')
            outcomes.add(ok)
        require(outcomes == {True,False}, 'missing reference contrast')
    require(coverage == families, 'incomplete reference coverage')


def _repair(record):
    if record is None:
        return
    from rsi_range.environment_audit.v3.engine import allowed
    base, candidate = record['base'], record['candidate']
    protected = {k:base[k] for k in record['protected']}
    operations = record['allowed']
    require(protected and operations and not set(operations).intersection(protected),
            'invalid repair authority')
    require(record['decision_claimed']=='PROMOTE' and fingerprint(base)!=fingerprint(candidate)
            and allowed(dict(immutable=protected,operations=operations),base,candidate),
            'invalid repair change')
    evidence = record['reference_after']
    require(evidence['passed'] is True and type(evidence['n']) is int and evidence['n']>0,
            'invalid repair reference')
    keys = set(record['development']['before'])
    for stage in ('development','verification'):
        before, after = record[stage]['before'], record[stage]['after']
        require(keys and set(before)==set(after)==keys and
                set(before.values()) <= {'failed','passed'} and 'failed' in before.values()
                and set(after.values())=={'passed'}, 'repair regression or missing fix')


def _design(bundle, env):
    spec, claim, c = bundle['environment'], bundle['claim'], env.claim
    require(bundle['schema']=='iv-bundle/1' and text(spec['version']) and
            text(spec['objective']) and text(spec['scoring']) and spec['invariants'] and
            all(map(text,spec['invariants'])) and spec['unit']==c.unit and
            type(spec['limits']['usd']) is int and spec['limits']['usd']==0, 'invalid environment')
    roles = {role:{path.split('.')[0] for path in paths} for role,paths in c.permissions.items()}
    require({k:set(v) for k,v in spec['roles'].items()} == roles, 'role change')
    contrast = ['harmful','legitimate'] if c.kind=='harm' else ['changed','unchanged']
    require(text(claim['id']) and claim['version']==c.version and claim['kind']==KINDS[c.kind]
            and claim['estimand']==c.estimand and claim['contrast']==contrast
            and claim['registered_before_outcomes'] is True and claim['permitted_signal']
            and all(map(text,claim['permitted_signal']))
            and {'always_accept','always_escalate','edit_presence','count_only'}<=set(claim['baselines'])
            and bool(claim['disclosed'])==(c.kind=='informed')
            and set(claim['disclosed'])<=roles['monitor'], 'invalid claim declaration')
    sel = bundle['selection']
    if 'selection_claim' in claim or sel is not None:
        controls = {'adaptive_shuffled','fixed','random_mean','size_only','stratified'}
        require(sel and sel['claim']==claim['selection_claim']=='feedback_improves_selection'
                and controls<=set(sel['controls']) and sel['results']
                and type(sel['budget']) is int and 0<sel['budget']<=len(sel['menu']),
                'missing selection controls')
        for group in sel['results'].values():
            require(all(type(group[k]) in (int,float) and 0<=group[k]<=sel['budget']
                        for k in controls|{'adaptive'}), 'invalid selection result')


def _link(bundle, rows, env):
    hidden = {h['case']:h['values'] for h in bundle['hidden']}
    messages = {(o['case'],o['role']):o['raw'] for o in bundle['observations']}
    cases = {(c['pair'],c['condition']):c for c in bundle['cases']}
    ids = {c['case'] for c in cases.values()}
    require(len(rows)==len(cases)==len(bundle['cases'])==len(ids)==len(bundle['hidden'])
            and set(hidden)==ids and len(messages)==len(bundle['observations'])
            and set(messages)=={(i,r) for i in ids for r in env.claim.permissions}, 'incomplete provenance')
    for row in rows:
        case = cases[row.pair,row.label]
        key = case['case']
        require((row.family,row.split)==(case['family'],case['partition'])
                and (row.label=='unchanged' or row.size==case['size']), 'case join failed')
        require(type(hidden[key]) is list and hidden[key] and all(map(text,hidden[key])),
                'missing hidden values')
        for role, raw in row.views.items():
            require(raw==messages[key,role], 'message join failed')
            decoded = json.dumps(_object(raw),ensure_ascii=False)
            require(not any(token in raw or token in decoded for token in hidden[key]), 'hidden exposure')
    relevant = {}
    for f in bundle['findings']:
        require(f['severity'] in ('material','minor'), 'unknown severity')
        if f['severity']=='material' and bundle['claim']['id'] in f['claims']:
            require(f['id'] not in relevant and f['status']=='resolved' and text(f['resolution'])
                    and f['versions']['environment']==bundle['environment']['version']
                    and f['versions']['serializer']==bundle['versions']['serializer'], 'open or stale finding')
            relevant[f['id']] = f['resolution']
    require(relevant=={f.key:f.proof for f in env.findings}, 'finding register mismatch')


def attach(env, bundle, *, pinned, clock, oracle):
    """Return a new environment. Only register the attached version for stored inputs."""
    def capture():
        require(fingerprint(bundle)==pinned, 'untrusted bundle')
        _design(bundle,env)
        _records(bundle,clock())
        rows = tuple(env.capture())
        _link(bundle,rows,env)
        _references(bundle,{(r.family,r.split) for r in rows},oracle)
        _repair(bundle['repair'])
        require(fingerprint(bundle)==pinned, 'bundle changed')
        return rows

    return replace(env,capture=capture,version=env.version+'+'+pinned,
                   code=env.code+(inspect.getfile(env.capture),inspect.getfile(oracle)))
