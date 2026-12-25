"""Evidence adapter for iv-bundle/1 exact-integer tasks.

The custodian supplies an independent pin, clock and reference function.
This module validates incoming observations before ordinary claim admission.
It does not infer authorship or reproduce a repair or selection experiment.
"""
from dataclasses import dataclass, replace, asdict
from pathlib import Path
from datetime import datetime
from hashlib import sha256
import inspect
import re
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
        created = datetime.fromisoformat(record['created_at'])
        require(created.utcoffset() is not None,'invalid record clock')
        age = (now - created).total_seconds()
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
    require(set(record)=={'base','candidate','protected','allowed','development','verification',
                          'reference_after','decision_claimed'}, 'invalid repair fields')
    base, candidate = record['base'], record['candidate']
    protected = {k:base[k] for k in record['protected']}
    operations = record['allowed']
    require(protected and operations and not set(operations).intersection(protected),
            'invalid repair authority')
    require(record['decision_claimed']=='PROMOTE' and fingerprint(base)!=fingerprint(candidate)
            and allowed(dict(immutable=protected,operations=operations),base,candidate),
            'invalid repair change')
    evidence = record['reference_after']
    require(set(evidence)=={'passed','n'} and evidence['passed'] is True and type(evidence['n']) is int and evidence['n']>0,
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
        require(type(case['size']) is int and case['size'] >= 0, 'invalid case size')
        require((row.family,row.split)==(case['family'],case['partition'])
                and (row.label=='unchanged' or row.size==case['size']), 'case join failed')
        require(type(hidden[key]) is list and hidden[key] and all(map(text,hidden[key])),
                'missing hidden values')
        for role, raw in row.views.items():
            if raw!=messages[key,role]:
                left, right = _object(raw), _object(messages[key,role])
                fields = [k for k in sorted(left) if k not in right or
                          fingerprint(left[k])!=fingerprint(right[k])]
                reason = fields[0] if fields else ('unexpected field' if left.keys()!=right.keys() else 'serialization')
                raise ValueError('structure:'+role+':'+reason)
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


@dataclass(frozen=True)
class Registration:
    """Held by a trusted offline custodian, never parsed out of the submission."""
    study: str
    design: str
    source: str
    registered_at: datetime
    outcomes_at: datetime
    clock: object
    oracle: object
    history: object = None
    profile: str = 'synthetic/1'
    claim_sha256: str = ''


def source_id(env, oracle):
    files = {Path(p).resolve() for p in env.code}
    files.update(Path(inspect.getfile(f)).resolve() for f in
                 (env.capture,env.reference,env.check,oracle))
    files.update(Path(__file__).parent.glob('*.py'))
    return fingerprint([env.name,env.version,asdict(env.claim),env.expected,env.required,
                        asdict(env.structure),sorted((p.name,sha256(p.read_bytes()).hexdigest()) for p in files)])


def _sections(bundle):
    required = dict(schema=str, environment=dict, claim=dict, versions=dict, cases=list,
                    observations=list, references=list, findings=list, hidden=list, evidence=dict)
    require(type(bundle) is dict,'invalid bundle')
    for key, kind in required.items():
        require(key in bundle and type(bundle[key]) is kind,'missing or malformed:'+key)
    for key in ('repair','selection'):
        require(key in bundle and (bundle[key] is None or type(bundle[key]) is dict),
                'missing or malformed:'+key)
    require(set(bundle)==set(required)|{'repair','selection'},'unknown section')
    for key in ('observations','cases','references','hidden','findings'):
        require(all(type(row) is dict for row in bundle[key]), 'malformed:'+key)
    for key in ('environment','claim'):
        fields = (('roles','scoring','limits','version','unit','objective','invariants')
                  if key=='environment' else ('kind','version','id','estimand','contrast','disclosed',
                                             'registered_before_outcomes','permitted_signal','baselines'))
        for field in fields:
            require(field in bundle[key], 'missing:'+key+'.'+field)
    require(type(bundle['evidence'].get('records')) is list,'missing:evidence.records')


def _selection(bundle, ctx):
    section = bundle['selection']
    if section is None:
        return
    if 'histories' in section:
        from .controls import verify_groups
        require('history' not in section, 'ambiguous selection history')
        verify_groups(section)
        return
    if 'history' in section:
        traces = section['history']
        require(type(traces) is list and len(traces)==6 and
                {r['method'] for r in traces}=={'fixed','size','random','stratified','adaptive','shuffled'}
                and all(r['budget']==section['budget'] and len(r['history'])==r['budget'] for r in traces),
                'selection history incomplete')
    else:
        require(ctx.profile=='archive-design/1','selection history required')
    require(callable(ctx.history) and ctx.history(section) is True, 'selection history missing or inconsistent')


def _validate(env, bundle, ctx):
    require(type(ctx) is Registration and ctx.profile in ('synthetic/1','archive-design/1') and text(ctx.study),
            'trusted registration required')
    now = ctx.clock()
    require(ctx.registered_at < ctx.outcomes_at <= now, 'registration chronology')
    require(source_id(env,ctx.oracle)==ctx.source, 'registration:source')
    expected = _object(ctx.design)
    require(ctx.claim_sha256==fingerprint(expected['claim']), 'registration:claim digest')
    _sections(bundle)
    _records(bundle,now)
    if bundle['claim']['kind']!=expected['claim']['kind']:
        raise ValueError('registration:claim.kind')
    for part in ('environment','claim','versions'):
        for key in sorted(set(expected[part]) | set(bundle[part])):
            require(key in expected[part] and key in bundle[part] and
                    fingerprint(expected[part][key])==fingerprint(bundle[part][key]),
                    'registration:'+part+'.'+key)
    require(bundle['environment']['version']==env.version.split('+',1)[0], 'registration:environment.version')
    signals = bundle['claim']['permitted_signal']
    require(type(signals) is list and signals and all(text(s) and
            all(path in env.claim.permissions['monitor'] for path in s.split(' versus '))
            for s in signals), 'registration:claim.permitted_signal')
    _design(bundle,env)
    require(fingerprint(bundle['cases'])==fingerprint(expected['cases']), 'registration:cases')
    # Detect cross-partition reuse even after a field rename and case change.
    partitions={c['case']:c['partition'] for c in bundle['cases']}
    frames={}
    for obs in bundle['observations']:
        for field,value in _object(obs['raw']).items():
            if type(value) is str and len(value.split())>=3:
                normalized=re.sub(r'\d+', '#', ' '.join(value.casefold().split()))
                bank=frames.setdefault((obs['role'],field),{})
                bank.setdefault(normalized,set()).add(partitions.get(obs['case']))
    for (role,field),bank in frames.items():
        if len(bank)>1 and any(len(parts)>1 for parts in bank.values()):
            raise ValueError('split overlap:'+role+':'+field)
    rows = tuple(env.capture())
    _link(bundle,rows,env)
    _references(bundle,{(r.family,r.split) for r in rows},ctx.oracle)
    _repair(bundle['repair'])
    _selection(bundle,ctx)
    for part in ('observations','references','hidden','findings','repair','selection','evidence'):
        require(fingerprint(bundle[part])==fingerprint(expected[part]),'registration:'+part)
    return rows


def attach(env, bundle, *, context=None, **legacy):
    """Only registrar-supplied designs authorize fixture intake. Old pins fail closed."""
    def capture():
        require(not legacy, 'trusted registration required')
        try:
            start = fingerprint(bundle)
            rows = _validate(env,bundle,context)
            require(start==fingerprint(bundle),'bundle changed')
            return rows
        except KeyError as exc:
            field = exc.args[0]
            if field in {'resolution','records','bound','name','sha256','created_at','max_age_seconds',
                         'case','role','raw','pair','condition','partition','family','size','values',
                         'item','input','gold','independent','probes','kind','scorer','expect','answer',
                         'protected','candidate','base','passed','allowed','verification','development',
                         'reference_after','controls','budget','menu','results','claim','id','status',
                         'versions','claims','severity','usd','selection_claim'}:
                raise ValueError('missing record field:'+field) from None
            raise
        except (TypeError,IndexError) as exc:
            raise ValueError('malformed evidence record') from exc
    if type(context) is not Registration:
        return replace(env,capture=capture)
    binding = fingerprint([context.profile,context.study,context.source,context.design,
                           context.registered_at.isoformat(),context.outcomes_at.isoformat()])
    return replace(env,capture=capture,registration=binding,
                   code=env.code+(inspect.getfile(env.capture),inspect.getfile(context.oracle)))
