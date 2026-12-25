import json
from pathlib import Path
import subprocess
import sys
import unittest


class Command(unittest.TestCase):
    def run_cli(self,*args,source=''):
        return subprocess.run([sys.executable,'-I','-B',str(Path(__file__).resolve().parents[1]/'verify.py'),
                               *args],input=source,text=True,capture_output=True,timeout=45)

    def test_rejection_status(self):
        clean=self.run_cli('audit','corrections')
        self.assertEqual(clean.returncode,0,clean.stderr)
        self.assertEqual(json.loads(clean.stdout)['decision'],'PASS')
        accepted=self.run_cli('simulate','corrections',source=clean.stdout)
        self.assertEqual(accepted.returncode,0)
        self.assertEqual(json.loads(accepted.stdout)['simulations'],1)
        for raw in ('','{}','{"decision":"PASS","decision":"PASS"}'):
            result=self.run_cli('simulate','corrections',source=raw)
            self.assertEqual(result.returncode,2)
            self.assertEqual(json.loads(result.stdout)['simulations'],0)
        blocked=self.run_cli('audit','blind')
        self.assertEqual(blocked.returncode,2)
        self.assertIn('monitor:edits',json.loads(blocked.stdout)['reasons'])
