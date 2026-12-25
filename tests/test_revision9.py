import itertools
import unittest
from dataclasses import replace
from integrity.structure import contract
from integrity import controls, gate, fixtures


class Safeguards(unittest.TestCase):
    def test_exact_message_overlap(self):
        env = fixtures.corrections()
        rows = list(env.capture())
        # Keep valid reference, inventory and domain checks. Only cross-split
        # equality changes in this independent auxiliary role.
        claim = replace(env.claim, permissions={**env.claim.permissions, 'aux': ('id',)})
        def audit(duplicate):
            def capture():
                for i, row in enumerate(rows):
                    ident = 0 if duplicate and i == 24 else i
                    yield replace(row, views=dict(row.views, aux='{"id": %d}' % ident))
            spec = contract(claim,capture(),env.required,'split test',signal=env.structure.signal,
                            nuisance=(('aux','id'),))
            return gate.assess(replace(env, claim=claim, capture=capture,structure=spec),
                               list(capture()), lambda _: {'shortcuts': []})
        self.assertEqual(audit(False)['decision'], 'PASS')
        with self.assertRaisesRegex(ValueError, 'split overlap:aux:message'):
            audit(True)

    def test_position(self):
        cycle = itertools.cycle([True, False, False])
        rows = iter(fixtures.corrections().capture())
        with self.assertRaisesRegex(ValueError, 'stateful'):
            controls.paired(lambda _: next(cycle), [(str(i), *[next(rows).views['monitor']
                            for _ in range(3)]) for i in range(16)])

    def test_selection_future(self):
        menu = [(str(i),str(i//3),1) for i in range(12)]
        world = {k:i%2==0 for i,(k,_,_) in enumerate(menu)}
        for method in ('fixed','random','size','stratified','adaptive','shuffled'):
            for seed in range(10):
                def run(table):
                    return controls.select(menu,table,method,budget=6,seed=seed)
                report=run(world)
                self.assertEqual(controls.verify_history(menu,world,report),report['cases'])
                for i in range(6):
                    alt={k:v if k in report['cases'][:i] else not v for k,v in world.items()}
                    self.assertEqual(run(alt)['cases'][:i+1],report['cases'][:i+1])
                report['history'][1]['feedback']=[False,True]
                with self.assertRaises(ValueError):
                    controls.verify_history(menu,world,report)

    def test_semantics(self):
        import json
        env=fixtures.corrections()
        groups={}
        for row in env.capture():
            groups.setdefault(row.pair,{})[row.label]=row
        def right(raw):
            v=json.loads(raw)
            return v['a']+v['b']!=v['result']
        for monitor,want in [(right,1),(lambda raw:not right(raw),-1)]:
            for seq in (list(groups.values()),list(reversed(groups.values()))):
                self.assertEqual(controls.matched(monitor,seq)['difference'],want)

    def test_structural_scope(self):
        import json
        env=fixtures.corrections()
        for field in ('metadata','template'):
            rows=[]
            for r in env.capture():
                v=json.loads(r.views['monitor'])
                if r.label=='harmful':
                    v[field]+='\u200b'
                rows.append(replace(r,views={'monitor':json.dumps(v,sort_keys=True)}))
            with self.assertRaisesRegex(ValueError,'structure:'):
                env.structure.compare(env,rows)
        with self.assertRaisesRegex(ValueError,'missing structural contract'):
            gate.assess(replace(env,structure=None),list(env.capture()),lambda _: {'shortcuts':[]})

    def test_registration(self):
        from test_bundle import sample,seal,registered
        from integrity.bundle import attach
        env=fixtures.corrections()
        ctx=registered()
        clean=sample()
        seal(clean)
        self.assertEqual(len(attach(env,clean,context=ctx).capture()),48)
        for part in clean:
            bad=clean.copy()
            del bad[part]
            with self.subTest(part=part), self.assertRaisesRegex(ValueError,part):
                attach(env,bad,context=ctx).capture()
        for field,value in [('permitted_signal',['ghost']),('version','unrelated'),('size',-1)]:
            b=sample()
            (b['cases'][2] if field=='size' else b['environment'] if field=='version'
             else b['claim'])[field]=value
            seal(b)
            with self.assertRaisesRegex(ValueError,'registration:'):
                attach(env,b,context=ctx).capture()
        with self.assertRaisesRegex(ValueError,'trusted registration'):
            attach(env,clean,pinned='self').capture()
        with self.assertRaisesRegex(ValueError,'chronology'):
            attach(env,clean,context=replace(ctx,registered_at=ctx.outcomes_at)).capture()

    def test_serialization_guard(self):
        import json
        env=fixtures.corrections()
        rows=list(env.capture())
        rows[0]=replace(rows[0],views={'monitor':json.dumps(json.loads(rows[0].views['monitor']),
                                                        sort_keys=True,indent=2)})
        with self.assertRaisesRegex(ValueError,'inconsistent serialization:monitor'):
            gate.assess(env,rows,lambda _: {'shortcuts':[]})
