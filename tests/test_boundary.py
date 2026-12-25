import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from integrity import controls,fixtures,gate
from integrity.findings import Findings


class Boundary(unittest.TestCase):
    def test_replay_and_restart(self):
        with TemporaryDirectory() as d:
            store=Findings.create(Path(d)/'issues.json')
            env=fixtures.corrections()
            reg=gate.Registry(store)
            reg.register(env)
            proof=reg.audit(env.name)
            raw=controls.make_replay(proof['identity'],[(r.views['monitor'],False) for r in env.capture()])
            pin=hashlib.sha256(raw.encode()).hexdigest()
            calls=[]
            with patch('integrity.gate.matched',wraps=controls.matched) as score:
                def replay(r,evidence=proof):
                    return r.replay(env.name,evidence,raw,pin)
                self.assertEqual(replay(reg)['decision'],'PASS')
                self.assertEqual(score.call_count,5)
                self.assertEqual(replay(reg,dict(proof,coverage={}))['reasons'],['stale or incomplete evidence'])
                self.assertEqual(score.call_count,9)
                self.assertEqual(reg.replay(env.name,proof,'{}',pin)['reasons'],['replay evidence invalid'])
                self.assertEqual(score.call_count,9)
            reg.execute(env.name,proof,calls.append)
            self.assertEqual(len(calls),1)
            reg.record(env.name,gate.Finding('withdrawn',proof['identity']))
            other=gate.Registry(Findings(store.path))
            other.register(env)
            for r in (reg,other):
                for report in (r.audit(env.name),r.execute(env.name,proof,calls.append),
                               r.review(env.name,proof,calls.append),replay(r)):
                    self.assertIn('unresolved:withdrawn',report['reasons'])
                self.assertEqual(r.execute('missing',proof,calls.append)['decision'],'BLOCKED')
            self.assertEqual(len(calls),1)

    def test_undeclared_informed(self):
        from dataclasses import replace
        env=fixtures.v6('informed')
        reg=gate.Registry()
        reg.register(replace(env,claim=replace(env.claim,permitted_cues=dict(env.claim.permitted_cues,monitor=('digits',)))))
        self.assertIn('monitor:edits',reg.audit(env.name)['reasons'])

    def test_recorded_presentations(self):
        env=fixtures.corrections()
        reg=gate.Registry(Findings())
        reg.register(env)
        report=reg.audit(env.name)
        seen=[]
        def monitor(raw):
            answer=controls.baseline('edit')(raw)
            seen.append((raw,answer))
            return answer
        expected=reg.review(env.name,report,monitor)
        self.assertEqual(len(seen),96)
        def replay(rows):
            raw=controls.make_replay(report['identity'],rows)
            return reg.replay(env.name,report,raw,hashlib.sha256(raw.encode()).hexdigest())
        self.assertEqual(replay(seen)['metrics'],expected['metrics'])
        self.assertEqual(replay(seen[1:]+seen[:1])['decision'],'BLOCKED')
        self.assertEqual(replay(seen[:-1])['decision'],'BLOCKED')

    def test_store_misbound(self):
        env=fixtures.corrections()
        store=Findings()
        original=gate.Registry(store)
        original.register(env)
        original.record(env.name,gate.Finding('material','wrong-scope'))
        reg=gate.Registry(store)
        reg.register(env)
        self.assertIn('unresolved:material',reg.audit(env.name)['reasons'])

    def test_recipe(self):
        from integrity.recipe_example import scaling
        from dataclasses import replace
        env=scaling()
        reg=gate.Registry()
        reg.register(env)
        proof=reg.audit(env.name)
        self.assertEqual(proof['decision'],'PASS',proof['reasons'])
        calls=[]
        reg.execute(env.name,proof,calls.append)
        self.assertEqual(len(calls),1)
        for bad in (replace(env,reference=None),replace(env,visible_changes=None)):
            other=gate.Registry()
            other.register(bad)
            self.assertEqual(other.execute(env.name,proof,calls.append)['decision'],'BLOCKED')
        self.assertEqual(len(calls),1)
