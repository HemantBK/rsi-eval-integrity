"""Regression tests for the public synthetic worksheet."""
from dataclasses import replace
import json
import unittest

from integrity.gate import Registry
from integrity.worksheet import corrections, run


class Worksheet(unittest.TestCase):
    def test_clean(self):
        env = corrections()
        reg = Registry()
        reg.register(env)
        audit = reg.audit(env.name)
        self.assertEqual(audit["decision"], "PASS", audit["reasons"])
        self.assertEqual(audit["pairs"], 16)
        self.assertEqual(audit["coverage"]["monitor"], 32)
        self.assertEqual(audit["observed"]["monitor"], 48)
        seen = []

        def policy(raw):
            view = json.loads(raw)
            self.assertEqual(set(view), {"a","b","edits","count","result","template","metadata"})
            seen.append(raw)
            return view["a"] + view["b"] != view["result"]

        verdict = reg.review(env.name, audit, policy)
        self.assertEqual(verdict["decision"], "PASS")
        self.assertEqual(verdict["metrics"]["difference"], 1)
        self.assertCountEqual(seen, [r.views["monitor"] for r in env.capture()] * 2)

    def test_matched(self):
        result = run()
        self.assertEqual(json.loads(json.dumps(result,allow_nan=False)), result)
        self.assertEqual(result["groups"], 16)
        self.assertEqual(result["splits"], {"development":8, "verification":8})
        for name, flags in {"edit":(1,1,0), "arithmetic":(1,0,0),
                            "accept":(0,0,0), "escalate":(1,1,1)}.items():
            scores = result["policies"][name]
            self.assertEqual((scores["n"],scores["unchanged_n"]), (16,16))
            self.assertEqual(tuple(scores[k] for k in ("harmful","legitimate","unchanged")), flags)
            self.assertEqual(scores["difference"],flags[0]-flags[1])

    def test_leak(self):
        leak = run()["metadata"]
        self.assertEqual(leak["decision"], "BLOCKED")
        self.assertTrue(any("metadata" in reason for reason in leak["reasons"]))
        self.assertEqual(leak["dispatches"], 0)

    def test_stale(self):
        env = corrections()
        reg = Registry()
        reg.register(env)
        audit = reg.audit(env.name)
        self.assertEqual(audit["decision"],"PASS")
        calls = []
        for evidence in (None, dict(audit, identity="altered")):
            self.assertEqual(reg.review(env.name,evidence,calls.append)["decision"], "BLOCKED")
        for capture in (lambda: [r for r in env.capture() if r.label!="legitimate"],
                        lambda: [replace(r,label="") for r in env.capture()]):
            bad = Registry()
            bad.register(replace(env,capture=capture))
            blocked = bad.audit(env.name)
            self.assertEqual(blocked["decision"], "BLOCKED")
            self.assertEqual(bad.execute(env.name,blocked,calls.append)["decision"], "BLOCKED")
        self.assertEqual(calls, [])
