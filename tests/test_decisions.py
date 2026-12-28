from copy import deepcopy
import inspect, json, unittest
from investigator import designer as d, decisions as rule
from integrity.observations import checked_score


def add(x, y):
    if x < 0:
        return str(x + y)
    return x - y if y < 0 else x + y


SOURCE = inspect.getsource(add)
DOC = "For two signed integers return their sum as an integer or its decimal string."


def plans():
    def case(x, y):
        return dict(function="add", args=[x, y], kwargs={}, want=x + y, trace=None, basis=DOC)

    raw = dict(hypotheses="Signed addition", tests=[case(-1, 2), case(1, -2), case(1, 2)])
    rows, errors = d.decode(d.parse_output(d.js(raw).encode()), d.functions(SOURCE), 0)
    if errors:
        raise AssertionError("unexpected decode failure")
    frozen = [
        dict(
            id=r["id"],
            call=r["call"],
            claims=[
                dict(
                    status="defined",
                    confidence="high",
                    citation=DOC,
                    alternatives=[r["want"], str(r["want"])],
                )
            ],
        )
        for r in rows
    ]
    return rows, frozen


def experiment():
    rows, forecasts = plans()
    pin = rule.freeze(SOURCE, DOC, forecasts)
    raw = [d.js(r) for r in rows]
    delivered = json.loads(d.js(rows))
    d.check_plan(rows, delivered)
    observed = []

    def run(text):
        r = json.loads(text)
        c = r["call"]
        observed.append(
            dict(
                id=r["id"],
                call=c,
                observed={"value": add(*c["args"])},
                replay={"value": add(*c["args"])},
            )
        )
        return True

    checked_score(raw, [d.js(r) for r in delivered], run)
    return forecasts, pin, observed


def score(f, p, o, w=2, c=3):
    return rule.assess(SOURCE, DOC, f, p, o, witness=w, control=c)


def comparison():
    f, p, o = experiment()
    naive = [
        r["id"] for r, a in zip(o, f) if r["observed"]["value"] != a["claims"][0]["alternatives"][0]
    ]
    # Separate pre-execution misspecification, never substitute its pin for p.
    flawed = plans()[1]
    flawed[0]["claims"][0]["alternatives"] = [1]
    other_pin = rule.freeze(SOURCE, DOC, flawed)
    _, _, repeat = experiment()
    return dict(
        pin=p,
        forecasts=f,
        observations=o,
        naive=naive,
        guard=score(f, p, o),
        alternative=score(f, p, o, 1),
        no_control=score(f, p, o, c=0),
        incomplete_claim=dict(
            forecasts=flawed,
            pin=other_pin,
            observations=repeat,
            false_alarm=score(flawed, other_pin, repeat, 1),
        ),
    )


class Regression(unittest.TestCase):
    def test_freeze(self):
        f, p, o = experiment()
        self.assertEqual(rule.freeze(SOURCE, DOC, json.loads(d.js(f))), p)
        for source, docs in [(SOURCE + " ", DOC), (SOURCE, DOC + " ")]:
            self.assertEqual(
                rule.assess(source, docs, f, p, o, witness=2, control=3)["decision"], "ABSTAIN"
            )
        for key, value in [("alternatives", [3]), ("citation", DOC + " "), ("confidence", "low")]:
            changed = deepcopy(f)
            changed[1]["claims"][0][key] = value
            self.assertEqual(score(changed, p, o)["decision"], "ABSTAIN")
        f[0]["outcome"] = 1
        with self.assertRaises(ValueError):
            rule.freeze(SOURCE, DOC, f)
        for v in (float("inf"), float("nan"), (1,), {3: True}):
            a = plans()[1]
            a[0]["claims"][0]["alternatives"] = [v]
            with self.assertRaises(ValueError):
                rule.freeze(SOURCE, DOC, a)

    def test_alternatives(self):
        data = comparison()
        self.assertEqual(data["naive"], [1, 2])
        self.assertEqual(data["alternative"]["decision"], "ABSTAIN")
        self.assertEqual(data["guard"]["decision"], "SUPPORTED")
        self.assertEqual(data["incomplete_claim"]["false_alarm"]["decision"], "SUPPORTED")
        self.assertEqual(
            [r["status"] for r in data["guard"]["rows"]], ["MATCH", "DISCREPANCY", "MATCH"]
        )
        f, p, o = experiment()
        changed = deepcopy(f)
        claim = changed[1]["claims"][0]
        changed[1]["claims"].append(dict(claim, alternatives=claim["alternatives"][::-1]))
        self.assertEqual(
            score(changed, rule.freeze(SOURCE, DOC, changed), o)["decision"], "SUPPORTED"
        )
        o[0]["observed"] = o[0]["replay"] = {"value": True}
        self.assertEqual(score(f, p, o, 1)["decision"], "SUPPORTED")
        o[0]["replay"] = {"value": 1}
        self.assertEqual(score(f, p, o, 1)["decision"], "ABSTAIN")

    def test_unknown(self):
        f, p, o = experiment()
        base = f[1]["claims"][0]
        for claims in (
            [],
            [dict(base, status="ambiguous")],
            [dict(base, confidence="low")],
            [dict(base, citation="signed integers")],
            [dict(base, alternatives=[])],
            [base, dict(base, alternatives=[3])],
            [dict(base, status="outside", alternatives=[])],
        ):
            changed = deepcopy(f)
            changed[1]["claims"] = claims
            result = score(changed, rule.freeze(SOURCE, DOC, changed), o)
            self.assertEqual(result["decision"], "ABSTAIN")
            self.assertEqual(
                result["rows"][1]["status"],
                "OUTSIDE" if claims and claims[0]["status"] == "outside" else "ABSTAIN",
            )
        for v in (
            None,
            {},
            {"error": "failed"},
            {"raised": "ValueError"},
            {"value": float("inf")},
            {"value": 1, "error": "failed"},
        ):
            wrong = deepcopy(o)
            wrong[1].update(observed=v, replay=v)
            self.assertEqual(score(f, p, wrong)["decision"], "ABSTAIN")

    def test_decision(self):
        f, p, o = experiment()
        self.assertEqual(score(f, p, o)["decision"], "SUPPORTED")
        for idx in (0, 1, 2):
            tampered = deepcopy(o)
            tampered[idx]["call"]["args"][0] += 1
            self.assertEqual(score(f, p, tampered)["decision"], "ABSTAIN")
        failed = deepcopy(o)
        failed[2]["replay"] = {"value": -1}
        self.assertEqual(score(f, p, failed)["decision"], "ABSTAIN")
        for cid in (0, 2, 44, True):
            self.assertEqual(score(f, p, o, c=cid)["decision"], "ABSTAIN")
        for missing in ([], o[:-1], o[::-1], o + [o[1]]):
            self.assertEqual(score(f, p, missing)["decision"], "ABSTAIN")
        f[2]["call"] = o[2]["call"] = dict(function="add", args=[], kwargs={"x": 1.0, "y": -2})
        self.assertEqual(score(f, rule.freeze(SOURCE, DOC, f), o)["decision"], "ABSTAIN")
        views = [d.js(r) for r in plans()[0]]
        called = []
        with self.assertRaises(ValueError):
            checked_score(views, views[:-1] + ["{}"], called.append)
        self.assertFalse(called)
