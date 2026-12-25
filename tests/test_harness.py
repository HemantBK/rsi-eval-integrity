import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import subprocess
import measurement
import mutants
import snapshot


class Harness(unittest.TestCase):
    def test_mutation_credit(self):
        expected=['example.Check.test_x','example.Check.test_y']
        good=dict(status='TEST FAILURE',tests=expected,ran=2,complete=True,failures=expected[:1],errors=[],skipped=[])
        def run(data,code=1):
            with patch('mutants.subprocess.run',return_value=subprocess.CompletedProcess([],code,data)):
                return mutants.measure('.',expected,['test_x'])
        self.assertTrue(run(json.dumps(good))['killed'])
        for bad in ('','{}','{"status":','FAILED','ModuleNotFoundError'):
            self.assertEqual(run(bad)['status'],'INFRASTRUCTURE ERROR')
        for diff in (dict(ran=0),dict(tests=expected[:1]),dict(complete=False),dict(errors=['bad']),
                     dict(skipped=['x']),dict(failures=expected[1:]),dict(status='MISSING DEPENDENCY')):
            self.assertFalse(run(json.dumps(dict(good,**diff)))['killed'])
        with patch('mutants.subprocess.run',side_effect=subprocess.TimeoutExpired('x',1)):
            self.assertEqual(mutants.measure('.',expected)['status'],'TIMEOUT')

    def test_no_false_credit(self):
        row=dict(admitted=False,expect_admit=False,sends=0,audit='BLOCKED',
                 reasons=['scoring disagreement'],execute_reasons=['scoring disagreement'],category=2)
        self.assertEqual(measurement.classify(row,True),'SCIENTIFIC REJECTION')
        self.assertEqual(measurement.classify(row,False),'INCONCLUSIVE')
        for delta in (dict(status='MISSING DEPENDENCY'),dict(status='INFRASTRUCTURE ERROR'),
                      dict(reasons=['KeyError']),dict(boundary_sends=1),dict(category=7)):
            self.assertNotEqual(measurement.classify(dict(row,**delta),True),'SCIENTIFIC REJECTION')

    def test_controls_and_ids(self):
        cases=[dict(id='a',category=1),dict(id='b',category=2)]
        self.assertEqual(measurement.choose(cases,'b')[1],
                         dict(requested=['b'],matched=['b'],added_controls=['a']))
        for query in ('','unknown','b,typo','b,b'):
            with self.assertRaises(ValueError):
                measurement.choose(cases,query)
        with self.assertRaises(ValueError):
            measurement.choose(cases*2,None)

    def test_snapshot(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            for name in ('src','tests','independent_verification'):
                (root/name).mkdir()
            for name in ('verify.py','verification.json'):
                (root/name).touch()
            manifest=root/'manifest.json'
            manifest.write_text(json.dumps(dict(files=snapshot.inventory(root))))
            pin=hashlib.sha256(manifest.read_bytes()).hexdigest()
            snapshot.verify(root,manifest,pin)
            with self.assertRaises(ValueError):
                snapshot.verify(root,manifest,'wrong')
            for name in ('tests/extra.py','verify.py'):
                file=root/name
                file.write_text('drift')
                with self.assertRaises(ValueError):
                    snapshot.verify(root,manifest,pin)
                file.unlink()
            with self.assertRaises(FileNotFoundError):
                snapshot.verify(root,manifest,pin)
