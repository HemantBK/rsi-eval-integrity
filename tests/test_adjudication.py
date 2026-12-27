"""Test the mechanical nomination rule on an exposed, developer-written example."""
from copy import deepcopy
from inspect import getsource
import json
import unittest

from investigator import designer as d
from investigator.judge import assess


def add(x: int, y: int):
    return x - y if y < 0 else x + y


def submitted():
    source = getsource(add)
    docs = ">>> add(3, -7)\n-4\n>>> add(4, 1)\n5\n"
    proposed = d.conventional(source, docs, False, 101)
    d.check_plan(deepcopy(proposed), proposed)
    for item in proposed:
        c = item["call"]
        if c["function"] != "add" or c["kwargs"] or len(c["args"]) != 2:
            raise ValueError("unexpected function")
        item["observed"] = dict(value=add(*c["args"]))
    vote = d.rationale(proposed)
    rows = []
    for item in proposed:
        q = d.row_inputs(item)
        args = q["call"]["args"]
        q.update(observed=item["observed"], replay=dict(value=add(*args)),
                 truth=dict(status="defined", family="primary", expected=sum(args),
                            basis="sum of the signed integers"))
        rows.append(q)
    return source, rows, vote


class Adjudication(unittest.TestCase):
    def test_documented_obligation(self):
        source, rows, vote = submitted()
        result = assess(rows, vote)
        d.prior_check(source, rows, result, vote)
        self.assertTrue(result["success"])
        self.assertEqual(vote["witness"], 1)
        self.assertEqual(vote["control"], 2)
        # A claim against the working control must be counted, not silently dropped.
        decision = assess(rows, dict(vote, witness=2, control=1))
        self.assertTrue(decision["false_alarm"])
        for delta in [dict(predicted=False), dict(want=10), dict(replay=dict(value=-4)),
                      dict(truth=dict(status="ambiguous"))]:
            self.assertFalse(assess([dict(rows[0], **delta)] + rows[1:], vote)["success"])
        late = dict(rows[0], id=9)
        later = dict(vote, witness=9)
        decision = assess(rows + [late], later)
        d.prior_check(source, rows + [late], decision, later)
        self.assertFalse(decision["success"])
        self.assertTrue(decision["unresolved"])

    def test_syntax_and_missing_argument(self):
        with self.assertRaises(ValueError):
            d.call("add({1}, 2)", {"add"})
        item = dict(function="add", args=[1], kwargs={}, want=1, trace=1, basis="argument count")
        obj = dict(hypotheses="example", tests=[item]*4)
        text = json.dumps(obj).encode()
        with self.assertRaises(ValueError):
            d.parse_output(text[:-2])
        admitted, errors = d.decode(d.parse_output(text), {"add"}, 0)
        self.assertFalse(errors)
        self.assertIsNone(d.normalized(getsource(add), admitted[0]["call"]))
        self.assertEqual(len(admitted), 4)
        self.assertEqual(d.decode({}, {"add"}, 0)[0], [])
