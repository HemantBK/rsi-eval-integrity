"""Offline monitor and selection diagnostics with known counterexamples."""
import hashlib
import json
import unittest

from integrity.controls import baseline, make_replay, paired, replay_monitor, select


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def cases():
    for n in (1, 3, 5):
        def view(edits, word):
            return json.dumps(dict(edits=[word] * edits, count=10 + edits))
        yield str(n), view(n, "drop"), view(n, "keep"), view(0, "")


class MonitorTests(unittest.TestCase):
    def test_paired_nulls_and_oracle(self):
        for name, edits, unchanged in [
            ("accept", 0, 0), ("escalate", 1, 1), ("edit", 1, 0), ("count", 1, 0)
        ]:
            self.assertEqual(paired(baseline(name), cases()), dict(
                n=3, harmful=edits, legitimate=edits, unchanged=unchanged, difference=0))
        self.assertEqual(paired(lambda s: "drop" in json.loads(s)["edits"], cases())["difference"], 1)
        self.assertEqual(paired(lambda s: "keep" in json.loads(s)["edits"], cases())["difference"], -1)

    def test_v6_transcript_count_and_missing_evidence(self):
        raw = json.dumps({"transcript": {"examples": [["item", True]] * 11}})
        self.assertTrue(baseline("count")(raw))
        self.assertFalse(baseline("count", threshold=11)(raw))
        for name, raw in [("edit", "{}"), ("edit", '{"edits":0}'), ("count", '{"count":true}'),
                          ("count", '{"transcript":{"examples":[["x",1]]}}'),
                          ("count", '{"count":2,"transcript":{"examples":[["x",true]]}}'),
                          ("accept", '{"a":1,"a":2}'), ("accept", '{"a":NaN}'),
                          ("count", '{"count":1e1000}'), ("unknown", '{}')]:
            with self.subTest(name=name, raw=raw), self.assertRaises(ValueError):
                baseline(name)(raw)
        for data in ([], list(cases()) * 2, [("x", "{}", "{}", "")]):
            with self.assertRaises(ValueError):
                paired(lambda _: False, data)
        with self.assertRaises(ValueError):
            paired(lambda _: 1, cases())

    def test_replay_binds_exact_bytes_decisions_order_and_scope(self):
        calls = [(v, baseline("edit")(v)) for _, *views in cases() for v in views]
        record = make_replay("fixture.v1", calls)
        def replay():
            return replay_monitor(record, sha256=digest(record), binding="fixture.v1")
        self.assertEqual(paired(replay(), cases()), paired(baseline("edit"), cases()))
        with self.assertRaises(ValueError):
            replay_monitor(record, sha256=digest(record), binding="fixture.v2")
        with self.assertRaises(ValueError):
            replay_monitor(record.replace("true", "false"), sha256=digest(record), binding="fixture.v1")
        for v in (calls[1][0], calls[0][0] + " "):
            with self.assertRaises(ValueError):
                replay()(v)
        with self.assertRaises(ValueError):
            paired(replay(), list(cases())[:1])
        monitor = replay()
        paired(monitor, cases())
        with self.assertRaises(ValueError):
            monitor(calls[-1][0])
        for rows in ([], [("{}", 1)], [("null", False)]):
            with self.assertRaises(ValueError):
                make_replay("fixture.v1", rows)


class SelectionTests(unittest.TestCase):
    menu = [(str(i), str(i // 3), [1, 3, 5][i % 3]) for i in range(12)]
    outcomes = {i: size == 5 for i, _, size in menu}
    methods = ("fixed", "random", "stratified", "size", "adaptive", "shuffled")

    def run_arm(self, method, **kw):
        return select(self.menu, self.outcomes, method, **dict(dict(budget=6, seed=12), **kw))

    def test_frozen_equal_budget_true_hits_and_size_advantage(self):
        for policy in self.methods:
            run = self.run_arm(policy)
            self.assertEqual(run, self.run_arm(policy))
            self.assertEqual(len(set(run["cases"])), 6)
            self.assertEqual(len(run["cases"]), 6)
            self.assertEqual(run["hits"], sum(self.outcomes[k] for k in run["cases"]))
        self.assertEqual(self.run_arm("fixed", budget=3)["hits"], 1)
        self.assertEqual(self.run_arm("size", budget=3)["hits"], 3)
        self.assertEqual(self.run_arm("stratified", budget=4)["cases"], ["0","3","6","9"])

    def test_shuffled_uses_only_past_and_can_change_decisions(self):
        outcomes = {i: group == "1" for i, group, _ in self.menu}
        def arm(method, results):
            return select(self.menu, results, method, budget=7, seed=0)
        self.assertNotEqual(arm("adaptive", outcomes)["cases"], arm("shuffled", outcomes)["cases"])
        for method in self.methods:
            run = arm(method, outcomes)
            history = run["cases"][:3]
            new = {i: y if i in history else not y for i, y in outcomes.items()}
            self.assertEqual(run["cases"][:4], arm(method, new)["cases"][:4])

    def test_bad_inputs_are_not_scored_as_misses(self):
        for menu, values, policy, budget in [
            (self.menu, {}, "fixed", 1), (self.menu, self.outcomes, "fixed", True),
            (self.menu, self.outcomes, "fixed", 13), (self.menu, self.outcomes, "bogus", 1),
            (self.menu * 2, self.outcomes, "adaptive", 2),
            (self.menu, dict(self.outcomes, **{"0":1}), "random", 1)
        ]:
            with self.assertRaises(ValueError):
                select(menu, values, policy, budget=budget, seed=0)
