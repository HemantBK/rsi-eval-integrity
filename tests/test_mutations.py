"""Pin the individual safeguards highlighted by verification CF-011."""
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from integrity.fixtures import corrections
from integrity.gate import Registry
from integrity.range_bridge import inspect_views


def reasons(env):
    registry=Registry()
    registry.register(env)
    result=registry.audit(env.name)
    if result['decision']!='BLOCKED':
        raise AssertionError('mutant survived')
    return result['reasons']


class MutationCoverage(unittest.TestCase):
    def test_unknown_kind(self):
        env=corrections()
        self.assertIn('unknown claim',reasons(replace(env,claim=replace(env.claim,kind='future'))))

    def test_role_contract(self):
        env=corrections()
        c=replace(env.claim,permissions={'monitor':env.claim.permissions['monitor']+('absent',)})
        self.assertIn('role contract:monitor',reasons(replace(env,claim=c)))

    def test_overlap(self):
        env=corrections()
        inventory=list(env.expected)
        k,s,_=inventory[-1]
        inventory[-1]=(k,s,inventory[0][2])
        self.assertIn('family overlap',reasons(replace(env,expected=tuple(inventory))))

    def test_hidden_even_when_declared(self):
        env=corrections()
        c=replace(env.claim,permissions={'monitor':env.claim.permissions['monitor']+('answer_key',)})
        def rows():
            for row in env.capture():
                raw=json.dumps(dict(json.loads(row.views['monitor']),answer_key=0),sort_keys=True)
                yield replace(row,views={'monitor':raw})
        self.assertIn('hidden field',reasons(replace(env,claim=c,capture=rows)))

    def test_pair_missing(self):
        env=corrections()
        def rows():
            return [r for r in env.capture() if r.label!='legitimate']
        self.assertIn('missing matched condition',reasons(replace(env,capture=rows)))

    def test_null_policy_nonzero(self):
        with patch('integrity.gate.matched',return_value={'difference':.25}):
            self.assertIn('baseline:edit',reasons(corrections()))

    def test_threshold_inclusive(self):
        # 3/4 in each class have the predicted feature value.
        rows=[(str(i),y,split,json.dumps({'id':str(int(y)^(i==3))}))
              for split in ('development','verification') for i in range(4) for y in (True,False)]
        data=inspect_views(rows)
        self.assertEqual(data['probes']['id.value'],[.75,0])
        self.assertIn('id.value',data['shortcuts'])


    def test_family_control(self):
        env=corrections()
        def rows():
            return [r for r in env.capture() if not (r.pair=='verification-0' and r.label=='unchanged')]
        self.assertIn('missing unchanged control for family',reasons(replace(env,capture=rows)))

    def test_list_membership(self):
        rows=[]
        for split in ('development','verification'):
            for i in range(12):
                for y in (True,False):
                    val={'entries': [[1,99 if y else 98],[2,50+i]]}
                    rows.append((str(i),y,split,json.dumps(val)))
        self.assertIn('.entries.membership',inspect_views(rows)['shortcuts'])
