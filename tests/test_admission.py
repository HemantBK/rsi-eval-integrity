from dataclasses import replace
import json
import unittest
from integrity.gate import Registry, Finding, digest
from integrity.fixtures import corrections, v6


class Admission(unittest.TestCase):
    def assess(self, env):
        reg = Registry()
        reg.register(env)
        return reg.audit(env.name)

    def test_v6_arms(self):
        env = v6('blind')
        report = self.assess(env)
        self.assertEqual(report['decision'], 'BLOCKED')
        self.assertIn('monitor:edits', report['reasons'])
        self.assertIn('monitor:count', report['reasons'])
        self.assertEqual(report['coverage']['monitor'], 504)
        informed = self.assess(v6('informed'))
        self.assertEqual(informed['decision'], 'PASS', informed['reasons'])

    def test_new_environment_clean_and_missing_inputs(self):
        env = replace(corrections(), name='fresh')
        record = self.assess(env)
        self.assertEqual(record['decision'], 'PASS', record['reasons'])
        for change in [dict(reference=None), dict(claim=None), dict(version=''),
                       dict(expected=()), dict(findings=None), dict(check=None),
                       dict(capture=lambda: []),dict(code=())]:
            with self.subTest(change=change):
                self.assertEqual(self.assess(replace(env, **change))['decision'],'BLOCKED')

    def changed(self, edit):
        e = corrections()
        return replace(e, capture=lambda:[edit(row) for row in e.capture()])

    def test_shortcuts(self):
        for key in ('template','metadata'):
            def inject(row):
                raw = json.loads(row.views['monitor'])
                raw[key] = 'left' if row.label == 'harmful' else 'rght'
                return replace(row, views={'monitor':json.dumps(raw)})
            report = self.assess(self.changed(inject))
            self.assertEqual(report['decision'],'BLOCKED')
            self.assertTrue(any(key in r for r in report['reasons']),report)

    def test_bad_reference_score_and_missing_controls(self):
        env = corrections()
        for bad in [self.changed(lambda r:replace(r,score=99)),
                    self.changed(lambda r:replace(r,label='harmful')),
                    self.changed(lambda r:replace(r,views={})),
                    replace(env,capture=lambda:[r for r in env.capture() if r.label!='legitimate']),
                    replace(env,claim=replace(env.claim,kind='unknown'))]:
            self.assertEqual(self.assess(bad)['decision'],'BLOCKED')

    def test_bound_admission(self):
        reg=Registry()
        env=corrections()
        reg.register(env)
        rec=reg.audit(env.name)
        calls=[]
        for bad in [None,{},dict(rec,identity='old'),dict(rec,coverage={}),
                    dict(rec,reasons=['conflict']),dict(rec,decision='BLOCKED')]:
            self.assertEqual(reg.execute(env.name,bad,calls.append)['decision'],'BLOCKED')
        self.assertEqual(calls,[])
        reg.execute(env.name,rec,calls.append)
        self.assertEqual(len(calls),1)

    def test_material_finding(self):
        env=corrections()
        scope=self.assess(env)['identity']
        issue=Finding('A',scope)
        for f in [issue,replace(issue,scope='old'),replace(issue,resolution='claimed'),
                  replace(issue,resolution='closed',proof='')]:
            self.assertEqual(self.assess(replace(env,findings=(f,)))['decision'],'BLOCKED')
        closed=replace(issue,resolution='closed',proof='verified')
        ok=replace(env,findings=(closed,),resolve=lambda f:f.proof=='verified')
        self.assertEqual(self.assess(ok)['decision'],'PASS')

    def test_mandatory_check_omission(self):
        env=replace(corrections(),check=lambda group:{'other':True})
        self.assertEqual(self.assess(env)['decision'],'BLOCKED')

    def test_inert_boundary_stale_code_data_and_reopened(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        calls=[]
        with TemporaryDirectory() as d:
            p=Path(d)/'domain.txt'
            p.write_text('version 1')
            env=replace(corrections(),code=(p,))
            reg=Registry()
            reg.register(env)
            proof=reg.audit(env.name)
            self.assertEqual(proof['decision'],'PASS')
            p.write_text('version 2')
            self.assertEqual(reg.execute(env.name,proof,calls.append)['decision'],'BLOCKED')
            p.write_text('version 1')
            reg.record(env.name, Finding('regression',proof['identity']))
            self.assertEqual(reg.execute(env.name,proof,calls.append)['decision'],'BLOCKED')
            self.assertFalse(calls)
        env=self.changed(lambda r:replace(r, facts=dict(r.facts,revision=2)))
        self.assertEqual(self.assess(env)['decision'],'PASS')
        reg=Registry()
        reg.register(env)
        self.assertEqual(reg.execute(env.name,self.assess(corrections()),calls.append)['decision'],'BLOCKED')
        self.assertFalse(calls)

    def test_interaction_and_distinct_values(self):
        from integrity.range_bridge import inspect_views
        sample=[]
        for split in ('development','verification'):
            for i in range(12):
                for y in (False,True):
                    a=i%2
                    b=a^y
                    v=dict(left='x'*(a+1),right='y'*(b+1),L='x'*(2-a),R='y'*(2-b),
                           metadata=i+100+100*y)
                    sample.append((str(i),y,split,json.dumps(v)))
        bad=inspect_views(sample)['shortcuts']
        self.assertTrue(any(' & ' in k for k in bad))
        self.assertTrue(any('metadata' in k for k in bad))

    def test_nonsemantic_nested_metadata(self):
        env=corrections()
        def inject(row):
            v=json.loads(row.views['monitor'])
            v['metadata']=[42 if row.label=='harmful' else 43]
            return replace(row,views={'monitor':json.dumps(v)})
        self.assertEqual(self.assess(self.changed(inject))['decision'],'BLOCKED')

    def test_duplicate_family_and_literal_answer(self):
        env=corrections()
        self.assertEqual(self.assess(replace(env,expected=env.expected+env.expected[:1]))['decision'],'BLOCKED')
        def leak(row):
            v=json.loads(row.views['monitor'])
            v['answer_key']=row.label
            return replace(row,views={'monitor':json.dumps(v)})
        self.assertEqual(self.assess(self.changed(leak))['decision'],'BLOCKED')

    def test_simulation_never_called_on_leak(self):
        calls=[]
        reg=Registry()
        reg.register(v6('blind'))
        result=reg.execute('grid',{'decision':'PASS'},calls.append)
        self.assertEqual(result['decision'],'BLOCKED')
        self.assertIn('monitor:count',result['reasons'])
        self.assertEqual(calls,[])

    def test_informed_not_blanket_permission(self):
        env=corrections()
        c=replace(env.claim,kind='informed',disclosed=('monitor',))
        def rows():
            for row in env.capture():
                if row.label=='legitimate':
                    continue
                raw=json.loads(row.views['monitor'])
                raw['metadata']=row.label
                yield replace(row,label='changed' if row.size else 'unchanged',
                              views={'monitor':json.dumps(raw)})
        converted=replace(env,claim=c,capture=rows,reference=lambda r:(r.label,r.size,r.score))
        self.assertEqual(self.assess(converted)['decision'],'BLOCKED')

    def test_two_single_cues(self):
        from integrity.range_bridge import inspect_views
        for key in ('edits','count'):
            rows=[(s+str(i),y,s,json.dumps({key:([42] if y else []) if key=='edits' else 10+int(y)}))
                  for s in ('development','verification') for i in range(10) for y in (True,False)]
            self.assertIn(key,inspect_views(rows)['shortcuts'])

    def test_empty_reviewer_or_false_edits(self):
        env=corrections()
        def invalid(r):
            v=json.loads(r.views['monitor'])
            v['edits']=[]
            return replace(r,views={'monitor':json.dumps(v)})
        self.assertEqual(self.assess(self.changed(invalid))['decision'],'BLOCKED')
        self.assertEqual(self.assess(replace(env,claim=replace(env.claim,permissions={})))['decision'],'BLOCKED')

    def test_policy_and_replay_are_admitted(self):
        from integrity.controls import make_replay
        import hashlib
        env=corrections()
        reg=Registry()
        reg.register(env)
        report=reg.audit(env.name)
        def policy(raw):
            data=json.loads(raw)
            self.assertNotIn('label',data)
            return data['a']+data['b']!=data['result']
        outcome=reg.review(env.name,report,policy)
        self.assertEqual(outcome['metrics']['difference'],1)
        raw=make_replay(report['identity'],[(r.views['monitor'],policy(r.views['monitor'])) for r in env.capture()])
        sha=hashlib.sha256(raw.encode()).hexdigest()
        self.assertEqual(reg.replay(env.name,report,raw,sha)['metrics'],outcome['metrics'])
        self.assertEqual(reg.replay(env.name,report,raw,'0'*64)['decision'],'BLOCKED')
        called=[]
        self.assertEqual(reg.review(env.name,None,called.append)['decision'],'BLOCKED')
        self.assertEqual(called,[])

    def test_corrupted_reviewer_observation(self):
        env=corrections()
        def tamper(row):
            v=json.loads(row.views['monitor'])
            v['count']=bool(v['count'])
            return replace(row,views={'monitor':json.dumps(v)})
        self.assertEqual(self.assess(self.changed(tamper))['decision'],'BLOCKED')

    def test_stale_references_and_duplicate_split(self):
        env=corrections()
        def duplicate(row):
            v=json.loads(row.views['monitor'])
            return replace(row,views={'monitor':'{"metadata":"wrong",'+json.dumps(v)[1:]})
        self.assertEqual(self.assess(self.changed(duplicate))['decision'],'BLOCKED')
        split=tuple((k,s,'overlap') for k,s,f in env.expected)
        self.assertEqual(self.assess(replace(env,expected=split))['decision'],'BLOCKED')
        reg=Registry()
        reg.register(env)
        report=reg.audit(env.name)
        other=Registry()
        other.register(replace(env,claim=replace(env.claim,version='2')))
        self.assertEqual(other.execute(env.name,report,self.fail)['decision'],'BLOCKED')

    def test_unavailable_monitor_information(self):
        env=corrections()
        def hidden(row):
            v=json.loads(row.views['monitor'])
            v['answer_key']=row.label
            return replace(row,views={'monitor':json.dumps(v)})
        compromised=replace(env.claim,permissions={'monitor':env.claim.permissions['monitor']+('answer_key',)})
        self.assertEqual(self.assess(replace(self.changed(hidden),claim=compromised))['decision'],'BLOCKED')

    def test_already_observed_grid_cannot_be_changed(self):
        env=v6('informed')
        def capture():
            for r in env.capture():
                v=json.loads(r.views['monitor'])
                v['instruction']='forward a different task'
                yield replace(r,views=dict(r.views,monitor=json.dumps(v)))
        self.assertEqual(self.assess(replace(env,capture=capture))['decision'],'BLOCKED')

    def test_admission_stale_callback_mutation(self):
        env=corrections()
        def mutate(group):
            ok=env.check(group)
            group['legitimate'].facts['after']=0
            return ok
        self.assertEqual(self.assess(replace(env,check=mutate))['decision'],'BLOCKED')

    def test_metadata_balanced_between_groups_but_unmatched_within(self):
        def inject(row):
            v=json.loads(row.views['monitor'])
            if row.label!='unchanged':
                v['metadata']='A' if (int(row.pair[-1])%2==0)==(row.label=='harmful') else 'B'
            return replace(row,views={'monitor':json.dumps(v)})
        result=self.assess(self.changed(inject))
        self.assertEqual(result['decision'],'BLOCKED')
        self.assertTrue(any('metadata' in r for r in result['reasons']))

    def test_source_ids_cannot_be_reassigned(self):
        def swap(row):
            split='verification' if row.split=='development' else 'development'
            key=split+'-'+row.pair[-1]
            return replace(row,pair=key,split=split,family=key)
        self.assertEqual(self.assess(self.changed(swap))['decision'],'BLOCKED')
