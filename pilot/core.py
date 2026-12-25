"""Offline registry. Registrars are trusted, submitted plans are data only."""
import hashlib,json
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
def canonical(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)

def sha(x):
    return hashlib.sha256(canonical(x).encode()).hexdigest()

def need(ok,why):
    if not ok:
        raise ValueError(why)

def sources():
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
            for folder in ('pilot','validation','src/integrity')
            for p in sorted((ROOT/folder).rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}

def proposal(adapter,request):
    need(request==adapter.request and canonical(request)==canonical(adapter.request),'unsupported objective or environment')
    rows=adapter.build()
    need(rows and len(rows)==request['budget'],'budget')
    need(len({r['id'] for r in rows})==len(rows),'duplicate')
    splits={s:sorted({r['family'] for r in rows if r['split']==s}) for s in ('development','verification')}
    need(all(splits.values()) and not set.intersection(*map(set,splits.values())),'partition overlap')
    need(all(r['split'] in splits for r in rows),'partition')
    checks=['unique','family disjoint','independent truth','controls','rendering',*adapter.diagnostics]
    need(adapter.diagnostics and callable(adapter.verify) and callable(adapter.truth),'adapter')
    return json.loads(canonical(dict(schema='comparative/1',claim=request['objective'],
        request=request,question=adapter.question,roles=['respondent','scorer'],
        visibility={'respondent':request['observations'],'scorer':['response','reference']},
        conditions=adapter.conditions,truth=adapter.rule,transformations=adapter.transforms,
        metrics=adapter.metrics,diagnostics=checks,source=sources(),partitions=splits,
        generator=adapter.__name__,scorer=adapter.scorer,execution=request['execution'],
        cases=rows,controls=adapter.controls,risks=adapter.risks,
        decisions=['construct validity','cost ceiling','independent custody'],
        authority='offline only')))

def compare(plan,expected):
    need(type(plan) is dict,'missing specification')
    for k in expected:
        need(k in plan and canonical(plan[k])==canonical(expected[k]),'spec:'+k)
    need(plan.keys()==expected.keys(),'unknown field')

class Gate:
    def __init__(self,adapters):
        self.adapters={a.request['environment']:a for a in adapters}

    def audit(self,plan,receipt,findings):
        need(type(plan) is dict and type(plan.get('request')) is dict,'missing evidence')
        a=self.adapters.get(plan['request'].get('environment'))
        need(a is not None,'unknown environment')
        expected=proposal(a,a.request)
        compare(plan,expected)
        need(type(receipt) is str and sha(plan)==receipt,'missing or stale registration')
        need(findings==[],'material or missing findings')
        for row in plan['cases']:
            need(canonical(a.truth(row))==canonical(row['answer']),'truth mismatch')
        report=a.verify(plan['cases'])
        need(report.get('controls') is True,'clean controls')
        return report
