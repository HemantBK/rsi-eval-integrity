import copy
from dataclasses import replace
import json
import unittest

from integrity import fixtures, controls, gate
from integrity.structure import contract
from integrity.bundle import attach
from test_bundle import registered, sample, seal


class ContractTests(unittest.TestCase):
    def test_spec_omissions(self):
        env=fixtures.corrections()
        for key in json.loads(env.structure.onboarding):
            spec=json.loads(env.structure.onboarding)
            spec.pop(key)
            missing=replace(env.structure,onboarding=json.dumps(spec))
            with self.subTest(key=key), self.assertRaisesRegex(ValueError,'onboarding:'+key):
                missing.compare(env,list(env.capture()))

    def test_claim_receipt(self):
        b=sample()
        seal(b)
        ctx=registered()
        with self.assertRaisesRegex(ValueError,'claim digest'):
            attach(fixtures.corrections(),b,context=replace(ctx,claim_sha256='0'*64)).capture()
        b['claim']['permitted_signal']=['teleport']
        seal(b)
        with self.assertRaisesRegex(ValueError,'permitted_signal'):
            attach(fixtures.corrections(),b,context=registered(design=b)).capture()

    def test_group_history(self):
        menu=[('a','one',1),('b','two',1),('c','two',3)]
        outcomes={'a':True,'b':False,'c':False}
        methods={}
        results={}
        for key,method in zip(('fixed','size_only','stratified','random_mean','adaptive','adaptive_shuffled'),
                              ('fixed','size','stratified','random','adaptive','shuffled')):
            r=controls.select(menu,outcomes,method,budget=2,seed=7)
            results[key]=r['hits']
            methods[key]={k:r[k] for k in ('seed','cases','history')}
        section=dict(menu=menu,budget=2,results={'g':results},
                     histories={'g':dict(outcomes=outcomes,methods=methods)})
        self.assertTrue(controls.verify_groups(section))
        for mutate in (lambda r:r['results']['g'].update(adaptive=9),
                       lambda r:r['histories']['g']['methods']['adaptive']['cases'].append('a'),
                       lambda r:r['histories']['g']['methods']['adaptive']['history'][0].update(feedback=[True]),
                       lambda r:r['histories']['g']['methods'].pop('fixed')):
            bad=copy.deepcopy(section)
            mutate(bad)
            with self.assertRaises(ValueError):
                controls.verify_groups(bad)

    def test_seeded_nuisance(self):
        import random
        env=fixtures.corrections()
        claim=replace(env.claim,permissions={'monitor':env.claim.permissions['monitor']+('pages',)})
        def capture(fault):
            for i,r in enumerate(env.capture()):
                v=json.loads(r.views['monitor'])
                rng=random.Random(984+i)
                v['pages']=[rng.randrange(100) for _ in range(4)]
                if fault and r.label=='harmful':
                    v['pages'][1] ^= 1
                yield replace(r,views={'monitor':json.dumps(v,sort_keys=True)})
        spec=contract(claim,capture(False),env.required,'four iid pages seed 984+index',
                      signal=env.structure.signal,nuisance=(('monitor','pages'),))
        adapted=replace(env,claim=claim,structure=spec)
        spec.compare(adapted,list(capture(False)))
        with self.assertRaisesRegex(ValueError,'structure:'):
            spec.compare(adapted,list(capture(True)))
