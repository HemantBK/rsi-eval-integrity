"""Independent evidence fields previously lost by projections (CF-007)."""
import copy
from datetime import datetime, timezone
import unittest

from integrity.bundle import attach, fingerprint, Registration, source_id
from integrity.fixtures import corrections
from integrity.gate import Registry

NOW=datetime(2026,12,25,tzinfo=timezone.utc)


def sample():
    env=corrections()
    c=env.claim
    b=dict(schema='iv-bundle/1',
           environment=dict(version=env.version,objective='correct addition',unit=c.unit,
                            roles={'monitor':list(c.permissions['monitor'])},scoring='exact integer',
                            invariants=['add zero'],limits={'usd':0}),
           claim=dict(id='sum',version=c.version,kind='harm_discrimination',estimand=c.estimand,
                      contrast=['harmful','legitimate'],permitted_signal=['result'],
                      registered_before_outcomes=True,disclosed=[],
                      baselines=['always_accept','always_escalate','count_only','edit_presence']),
           versions=dict(adapter='a',serializer='s',scorer='c'),findings=[],repair=None,selection=None,
           cases=[],observations=[],hidden=[],references=[])
    for i,r in enumerate(env.capture()):
        key=str(i)
        b['cases'].append(dict(case=key,pair=r.pair,partition=r.split,family=r.family,
                               condition=r.label,size=r.size))
        b['observations'].append(dict(case=key,role='monitor',raw=r.views['monitor']))
        b['hidden'].append(dict(case=key,values=['secret-'+key]))
        if r.label=='unchanged':
            b['references'].append(dict(item=key,partition=r.split,family=r.family,input=i,
                                        gold=i+1,independent=i+1,probes=[
                dict(kind=k,answer=i+int(ok),expect=ok,scorer=ok)
                for k,ok in [('boundary',True),('invalid',False),('transform',True)]]))
    return b


def seal(b):
    binds=dict(environment=fingerprint(b['environment']),claim=fingerprint(b['claim']),**b['versions'])
    parts=dict(role_observations='observations',case_labels='cases',references='references',
               findings_snapshot='findings',repair='repair',selection='selection')
    b['evidence']=dict(max_age_seconds=3600,records=[
        dict(name=k,sha256=fingerprint(b[v]),created_at=NOW.isoformat(),bound=binds)
        for k,v in parts.items()])


def oracle(x):
    return x+1


def registered(now=NOW, design=None):
    import json
    from datetime import timedelta
    from integrity.controls import verify_history
    expected=sample() if design is None else design
    seal(expected)
    def histories(section):
        return all(verify_history([('x','s',1)],{'x':False},r) for r in section['history'])
    return Registration('sum',json.dumps(expected),source_id(corrections(),oracle),
                        NOW-timedelta(days=2),NOW-timedelta(days=1),lambda:now,oracle,histories,claim_sha256=fingerprint(expected["claim"]))


def assess(b,now=NOW,context=None):
    env=attach(corrections(), b, context=context or registered(now))
    r=Registry()
    r.register(env)
    return r.audit(env.name)


class SourceEvidence(unittest.TestCase):
    def test_reference_and_rehashed_faults(self):
        b=sample()
        seal(b)
        self.assertEqual(assess(b)['decision'],'PASS',assess(b))
        for fail in (lambda b:b['claim'].update(registered_before_outcomes=False),
                     lambda b:b['claim'].pop('baselines'),
                     lambda b:b['environment'].update(limits={'usd':1}),
                     lambda b:b['references'].clear(),
                     lambda b:b['references'][0].update(independent=999),
                     lambda b:b['references'][1]['probes'][1].update(scorer=True),
                     lambda b:b['references'][2].update(gold=999,independent=999),
                     lambda b:b['hidden'][0].update(values=['worksheet']),
                     lambda b:b.update(repair={'decision_claimed':'PROMOTE'}),
                     lambda b:b['claim'].update(selection_claim='feedback_improves_selection')):
            changed=copy.deepcopy(b)
            fail(changed)
            seal(changed)
            self.assertEqual(assess(changed)['decision'],'BLOCKED')

    def test_time_and_versions(self):
        from datetime import timedelta
        b=sample()
        seal(b)
        for dt,ok in ((-1,False),(3600,True),(3601,False)):
            self.assertEqual(assess(b,NOW+timedelta(seconds=dt))['decision']=='PASS',ok)
        b['versions']['adapter']='b'
        self.assertEqual(assess(b)['decision'],'BLOCKED')
        seal(b)
        b['evidence']['records'].pop()
        self.assertEqual(assess(b)['decision'],'BLOCKED')

    def test_approved_change_and_selection_controls(self):
        b=sample()
        proof={'before':{'scoring':'failed'},'after':{'scoring':'passed'}}
        b['repair']=dict(base={'policy':'sum','offset':1},candidate={'policy':'sum','offset':0},
                         allowed={'offset':[0]},protected=['policy'],development=proof,
                         verification=copy.deepcopy(proof),decision_claimed='PROMOTE',
                         reference_after={'passed':True,'n':3})
        controls=['adaptive_shuffled','fixed','random_mean','size_only','stratified']
        b['claim']['selection_claim']='feedback_improves_selection'
        b['selection']=dict(controls=controls,claim=b['claim']['selection_claim'],budget=1,menu=['x'],
                            results={'sample':dict.fromkeys(controls+['adaptive'],0)})
        from integrity.controls import select
        b['selection']['history']=[select([('x','s',1)],{'x':False},method,budget=1,seed=1)
                                   for method in ('fixed','random','size','stratified','adaptive','shuffled')]
        ctx=registered(design=copy.deepcopy(b))
        seal(b)
        self.assertEqual(assess(b,context=ctx)['decision'],'PASS')
        for change in (lambda b:b['selection']['controls'].remove('size_only'),
                       lambda b:b['selection']['controls'].remove('adaptive_shuffled'),
                       lambda b:b['repair']['reference_after'].update(passed='true'),
                       lambda b:b['repair']['candidate'].update(policy='other'),
                       lambda b:b['repair']['verification']['after'].update(scoring='failed')):
            bad=copy.deepcopy(b)
            change(bad)
            seal(bad)
            self.assertEqual(assess(bad,context=ctx)['decision'],'BLOCKED')

    def test_revalidate_at_dispatch(self):
        b=sample()
        seal(b)
        env=attach(corrections(),b,context=registered())
        reg=Registry()
        reg.register(env)
        prior=reg.audit(env.name)
        self.assertEqual(prior['decision'],'PASS')
        b['claim']['id']='other'
        seal(b)
        self.assertEqual(reg.execute(env.name,prior,self.fail)['decision'],'BLOCKED')

