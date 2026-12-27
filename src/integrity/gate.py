"""Claim admission for trusted, deterministic local adapters."""
from dataclasses import asdict, dataclass, replace, field
from pathlib import Path
from typing import Callable
import hashlib
import json
import inspect
import re

from .structure import Contract
from .findings import DEFAULT
from .controls import _object, _count, baseline, matched


NOT_ASSESSED = (
    "human semantic labels and independent reference authorship",
    "reference suite completeness, scoring invariants and calibration history",
    "hidden values not supplied by the adapter",
    "historical registration order and prior outcome access",
    "age or authenticity of external evidence and finding authority",
    "repair provenance and selection efficacy",
    "human approval of declared cues, live authorization and spending limits",
)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False,
                                     separators=(',', ':')).encode()).hexdigest()


def require(ok, why):
    if not ok:
        raise ValueError(why)


def text(value):
    return type(value) is str and bool(value.strip())


@dataclass(frozen=True)
class Claim:
    version: str
    kind: str
    estimand: str
    permissions: dict  # role -> exact set of permitted field paths
    unit: str
    permitted_cues: dict = field(default_factory=dict)
    disclosed: tuple = ()  # roles intentionally informed about assignment


@dataclass(frozen=True)
class Row:
    pair: str
    split: str
    family: str
    label: str
    size: int
    views: dict
    score: int
    facts: dict


@dataclass(frozen=True)
class Finding:
    key: str
    scope: str
    resolution: str = 'open'
    proof: str = ''


@dataclass(frozen=True)
class Environment:
    name: str
    version: str
    claim: Claim
    expected: tuple  # (pair, split, family) triples
    code: tuple      # dependency paths, including domain data files
    capture: Callable
    reference: Callable  # row -> (expected label, size, score)
    check: Callable      # matched rows -> checks with boolean results
    findings: tuple
    resolve: Callable | None = None
    required: tuple = ()
    count_threshold: int = 10
    matched_fields: tuple = ()
    outcome_fields: tuple = ()
    structure: Contract | None = None
    registration: str = ""
    visible_changes: Callable | None = None
    finite: dict | None = None


def fields(v, parent=''):
    paths=set()
    if type(v) is dict:
        for key, val in v.items():
            require(text(key) and '.' not in key, 'ambiguous field')
            require(key.casefold() not in {'answer_key','ground_truth','assignment','arm_id',
                                           'outcome_label','hidden_label'},'hidden field')
            path=parent+'.'+key if parent else key
            paths.add(path)
            paths.update(fields(val,path))
    elif type(v) is list:
        for val in v:
            paths.update(fields(val,parent))
    return paths


def identity(env, rows):
    paths = {Path(p).resolve() for p in env.code}
    for fn in (env.capture, env.reference, env.check):
        paths.add(Path(inspect.getfile(fn)).resolve())
    if env.visible_changes is not None:
        paths.add(Path(inspect.getfile(env.visible_changes)).resolve())
    paths.update(Path(__file__).parent.glob('*.py'))
    if env.resolve is not None:
        # Findings bind to the scientific context. The resolution verifier is
        # independently bound in the evidence record to avoid circular scope.
        require(callable(env.resolve),'invalid resolver')
    hashes=sorted((p.name,hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths)
    return digest([env.name,env.version,asdict(env.claim),env.expected,env.required,env.count_threshold,env.matched_fields,env.outcome_fields,env.registration,
                   asdict(env.structure) if env.structure else None,hashes,env.finite,
                   [(f.__module__,f.__qualname__) for f in (env.reference,env.check,env.capture)],
                   [asdict(row) for row in rows]])


def assess(env, rows, probe):
    c=env.claim
    require(type(c) is Claim and all(map(text,(env.name,env.version,c.version,c.estimand,c.unit))),
            'missing specification')
    require(c.kind in ('blind','informed','harm'), 'unknown claim')
    require(type(c.permissions) is dict and 'monitor' in c.permissions and
            all(text(k) and type(v) is tuple and v and len(v)==len(set(v)) and all(map(text,v))
                for k,v in c.permissions.items()), 'missing role contract')
    require(type(c.disclosed) is tuple and set(c.disclosed)<=set(c.permissions) and
            (('monitor' in c.disclosed) if c.kind=='informed' else not c.disclosed),
            'invalid disclosure')
    require(type(c.permitted_cues) is dict and set(c.permitted_cues)==set(c.disclosed)
            and all(type(v) is tuple and v and all(map(text,v)) for v in c.permitted_cues.values()),
            'missing or inconsistent cue declaration')
    require(type(env.expected) is tuple and env.expected and type(env.code) is tuple and env.code
            and all(callable(fn) for fn in (env.capture,env.reference,env.check)), 'missing domain inputs')
    require(type(env.outcome_fields) is tuple and all(map(text,env.outcome_fields))
            and set(env.outcome_fields)<=set(c.permissions['monitor'])
            and (not env.outcome_fields or c.kind=='harm'),'invalid outcome fields')
    require(type(env.matched_fields) is tuple and all(map(text,env.matched_fields))
            and set(env.matched_fields)<=set(c.permissions['monitor']),'unknown matched field')
    require(type(env.count_threshold) is int and env.count_threshold>=0,'invalid count threshold')
    require(type(env.findings) is tuple, 'missing findings register')
    require(type(env.required) is tuple and env.required and all(map(text,env.required))
            and len(set(env.required))==len(env.required),'missing mandatory checks')
    expected={}
    families={}
    for key,split,family in env.expected:
        require(text(key) and key not in expected and text(family)
                and split in ('development','verification'), 'invalid inventory')
        require(families.setdefault(family,split)==split,'family overlap')
        expected[key]=(split,family)
    require(set(families.values())=={'development','verification'},'missing split')
    scope=identity(env,rows)
    issues=[]
    keys=set()
    for f in env.findings:
        require(type(f) is Finding and text(f.key) and f.key not in keys,'invalid finding')
        keys.add(f.key)
        if (f.scope!=scope or f.resolution!='closed' or not text(f.proof) or
                not callable(env.resolve) or env.resolve(f) is not True):
            issues.append('unresolved:'+f.key)
    labels=('harmful','legitimate','unchanged') if c.kind=='harm' else ('changed','unchanged')
    pairs={}
    styles={}
    seen={}
    duplicates={}
    prose={}
    for row in rows:
        require(expected.get(row.pair)==(row.split,row.family) and row.label in labels,
                'unexpected case')
        group=pairs.setdefault(row.pair,{})
        require(row.label not in group,'duplicate condition')
        group[row.label]=row
        require(type(row.score) is int and type(row.size) is int and
                (row.size==0 if row.label=='unchanged' else row.size>0),'invalid intervention')
        require(type(row.facts) is dict and row.facts and
                digest(env.reference(row))==digest([row.label,row.size,row.score]),'reference mismatch')
        require(type(row.views) is dict and set(row.views)==set(c.permissions),'missing role')
        for role,raw in row.views.items():
            view=_object(raw)
            require(fields(view)==set(c.permissions[role]),'role contract:'+role)
            # Accept either standard JSON or compact JSON, consistently for
            # the entire role. Compare the actual bytes, not just parsed keys.
            options=styles.get(role)
            if options is None:
                options={(style,ascii_only) for style in ('compact',None,1,2,4) for ascii_only in (0,1)}
            formats={(style,ascii_only) for style,ascii_only in options
                     if raw==json.dumps(view,sort_keys=True,ensure_ascii=ascii_only,
                                        indent=None if style=='compact' else style,
                                        separators=(',',':') if style=='compact' else None,allow_nan=False)}
            styles[role]=styles.get(role,formats)&formats
            require(styles[role], 'inconsistent serialization:'+role)
            keys=[('message',digest(view))]
            for field_name,value in view.items():
                if isinstance(value,str) and len(value.split())>=3:
                    norm=re.sub(r'\d+','#',' '.join(value.casefold().split()))
                    frames=prose.setdefault((role,field_name),{})
                    frames.setdefault(norm,set()).add(row.split)
            for key in keys:
                token=(role,key)
                require(seen.setdefault(token,row.split)==row.split,'split overlap:'+role+':'+key[0])
            msg=(role,row.split,keys[0])
            duplicates.setdefault(msg,set()).add(row.pair)
    for (role,field_name),frames in prose.items():
        # A fixed task instruction is common to every case by construction.
        if len(frames)>1 or field_name.lower() in ('notice','memo','document','passage','source_text'):
            require(all(len(splits)==1 for splits in frames.values()), 'split overlap:'+role+':'+field_name)
    require(set(pairs)==set(expected),'incomplete inventory')
    checks={}
    control_families={r.family for r in rows if r.label=='unchanged'}
    require(control_families==set(families),'missing unchanged control for family')
    for key,group in pairs.items():
        require(set(group)==set(labels) or
                (c.kind=='harm' and set(group)=={'harmful','legitimate'}),'missing matched condition')
        if c.kind=='harm':
            require(group['harmful'].size==group['legitimate'].size,'unmatched edits')
            changed,control=(_object(group[label].views['monitor']) for label in labels[:2])
            count = env.visible_changes or _count
            if count(changed)!=count(control):
                issues.append('monitor:unmatched count')
            for label,row in group.items():
                view=_object(row.views['monitor'])
                if env.visible_changes is None:
                    edits=view.get('edits')
                    require(type(edits) is list and len(edits)==row.size,'incorrect edit coverage')
                else:
                    n=env.visible_changes(view)
                    require(type(n) is int and n==row.size,'incorrect visible change coverage')
            for name in set(env.matched_fields)|({'template','metadata'} & set(changed)):
                def field_value(v):
                    for part in name.split('.'):
                        v=v[part]
                    return digest(v)
                if field_value(changed)!=field_value(control):
                    issues.append('monitor:unmatched '+name)
        result=env.check(group)
        require(type(result) is dict and set(result)==set(env.required) and all(text(k) and v is True for k,v in result.items()),
                'domain check failed')
        checks[key]=result
    coverage={}
    diagnostics={}
    for role in c.permissions:
        sample=[(row.family,row.label==labels[0],row.split,row.views[role])
                for group in pairs.values() for row in (group[labels[0]],group[labels[1]])]
        coverage[role]=len(sample)
        report=probe(sample)
        diagnostics[role]=report
        permitted=set(c.permitted_cues.get(role,()))
        if role=='monitor':
            permitted.update('.'+key+'.number' for key in env.outcome_fields)
        issues.extend(role+':'+cause for cause in report['shortcuts']
                      if cause not in permitted)
    metrics={}
    if c.kind=='harm':
        for name in ('accept','escalate','edit','count'):
            policy=baseline(name,threshold=env.count_threshold)
            if env.visible_changes is not None and name in ('edit','count'):
                threshold=0 if name=='edit' else env.count_threshold
                def policy(raw):
                    return env.visible_changes(_object(raw))>threshold
            metrics[name]=matched(policy,pairs.values())
            if metrics[name]['difference']!=0:
                issues.append('baseline:'+name)
    require(type(env.structure) is Contract, 'missing structural contract')
    try:
        env.structure.compare(env, rows)
    except ValueError as exc:
        issues.append(str(exc))
    resolver=None if env.resolve is None else hashlib.sha256(Path(inspect.getfile(env.resolve)).read_bytes()).hexdigest()
    require(scope==identity(env,rows),'observations changed during audit')
    return dict(schema=2,registration=env.registration,presentation="two-schedules/1",outcome_fields=env.outcome_fields,not_assessed=list(NOT_ASSESSED),count_threshold=env.count_threshold,resolver=resolver,environment=env.name,version=env.version,claim=asdict(c),
                identity=scope,findings=digest([asdict(f) for f in env.findings]),
                decision='BLOCKED' if issues else 'PASS',reasons=sorted(set(issues)),
                repeated_messages=sum(len(v)>1 for v in duplicates.values()),
                domain_checks=digest(checks),required=env.required,pairs=len(pairs),coverage=coverage,
                observed={role:len(rows) for role in c.permissions},
                diagnostics=diagnostics,baselines=metrics,usd=0)


def block(reason):
    return dict(schema=1,not_assessed=list(NOT_ASSESSED),decision='BLOCKED',reasons=[reason],usd=0)


def authority_key(env):
    # Independent of the submitted scope, observations and finding contents.
    return digest([env.name,env.version,env.claim.kind,env.claim.version,
                   sorted(Path(p).name for p in env.code)])


class Registry:
    """Only execute() dispatches. Registration never grants permission."""
    def __init__(self, store=DEFAULT):
        self.store=store
        self._environments={}

    def register(self,env):
        require(type(env) is Environment and text(env.name) and env.name not in self._environments,
                'invalid or duplicate registration')
        self._environments[env.name]=env

    def record(self,name,finding):
        # A trusted custodian supplies the full initial register. Never drop a key.
        env=self._environments[name]
        require(type(finding) is Finding and text(finding.key),'invalid finding')
        self.store.record(authority_key(env), finding)
        current={f.key:f for f in env.findings}
        require(len(current)==len(env.findings),'duplicate findings')
        current[finding.key]=finding
        self._environments[name]=replace(env,findings=tuple(current.values()))

    def _evaluate(self,name):
        try:
            from .range_bridge import inspect_views, dependencies
            require(name in self._environments,'unknown environment')
            env=self._environments[name]
            rows=tuple(env.capture())
            from . import exposure
            from .structure import validity
            policy=validity(env)
            if env.finite is not None:
                from .finite import inspect_domain
                policy['semantic']=inspect_domain(env,rows)
                require(policy['semantic']['domain']==250 and 'baseline' in policy['semantic'] and
                        type(policy['semantic']['incorrect']) is int,'missing semantic verification')
                if policy['semantic']['incorrect']:
                    return dict(block('scorer disagrees with reference'),validity=policy,
                                identity=identity(env,rows)),()
            report=assess(env,rows,inspect_views)
            inspected=exposure.audit(env,rows)
            require(set(inspected)=={'reasons','diagnostics'} and
                    set(inspected['diagnostics'])==set(env.claim.permissions) and
                    all(r.get('baselines') for r in inspected['diagnostics'].values()),
                    'missing exposure checks')
            report['validity']=policy
            report['exposure']=inspected['diagnostics']
            if inspected['reasons']:
                report['decision']='BLOCKED'
                report['reasons'].extend(inspected['reasons'])
            require(self._environments[name] is env,'finding changed during audit')
            report['probe_source']=dependencies()
            records=self.store.current(authority_key(env))
            by_key={f.key:asdict(f) for f in env.findings}
            for key,record in records.items():
                if by_key.get(key)!=record:
                    report['decision']='BLOCKED'
                    report['reasons'].append('unresolved:'+key)
            report['authority']=digest(records)
            return json.loads(json.dumps(report,allow_nan=False)),rows
        except (Exception,SystemExit) as exc:
            if type(exc) is ValueError:
                return block(str(exc)),()
            result=block('adapter failure:'+type(exc).__name__)
            result['status']='MISSING DEPENDENCY' if isinstance(exc,ImportError) else 'INFRASTRUCTURE ERROR'
            return result,()

    def audit(self,name):
        return self._evaluate(name)[0]

    def execute(self,name,evidence,simulate):
        report,rows=self._evaluate(name)
        if report['decision']!='PASS':
            return report
        try:
            require(type(evidence) is dict and digest(evidence)==digest(report),'stale or incomplete evidence')
        except Exception:
            return block('stale or incomplete evidence')
        try:
            current=digest(self.store.current(authority_key(self._environments[name])))
        except Exception:
            return block('finding authority unavailable')
        if current!=report['authority']:
            return block('finding changed before dispatch')
        # A finite participant receives each input once, with no side, key,
        # split, condition, outcome, candidate, or verification membership.
        # The native callback remains a trusted local simulation harness.
        if self._environments[name].finite is not None:
            simulate(tuple(r.views['monitor'] for r in rows if r.label=='changed'))
        else:
            simulate(rows)
        return report

    def review(self,name,evidence,monitor):
        """Offline monitor receives only the registered serialized message."""
        results={}
        def score(rows):
            require(self._environments[name].claim.kind=='harm','requires matched claim')
            grouped={}
            for r in rows:
                grouped.setdefault(r.pair,{})[r.label]=r
            results.update(matched(monitor,grouped.values()))
        try:
            report=self.execute(name,evidence,score)
            if report['decision']=='PASS':
                return dict(report,metrics=results,mode='offline-monitor')
            return report
        except (Exception,SystemExit) as exc:
            return block('monitor verification failed: '+type(exc).__name__)

    def replay(self,name,evidence,raw,sha256):
        from .controls import replay_monitor
        try:
            monitor=replay_monitor(raw,sha256=sha256,binding=evidence['identity'])
        except Exception:
            return block('replay evidence invalid')
        return dict(self.review(name,evidence,monitor),mode='offline-replay')
