import unittest
from semantics import system as s


def doc(rule, pre="Three contestants each have a signed integer score.", sample=True):
    return dict(
        id="illustration",
        documentation=pre
        + " "
        + rule
        + "\n"
        + (
            ">>> check({'p': 9, 'r': 0, 'y': 4}, 'p')\nTrue\n"
            ">>> check({'p': 9, 'r': 0, 'y': 4}, 'r')\nFalse\n"
            if sample
            else ""
        ),
        source="def check(scores: dict[str, int], name: str) -> bool:\n return False",
    )


class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.menu = s.load()

    def examine(self, x):
        m = s.prepare(x)
        return [s.value(m["joint"], {"x": 2, "b": 2, "t": 1}, c) for c in ("x", "b", "t")]

    def test_competitors(self):
        self.assertEqual(
            self.examine(doc("Any tied highest score qualifies.")), [True, True, False]
        )
        self.assertEqual(
            self.examine(doc("The maximum qualifies. Tied leaders are unspecified.")),
            [None, None, False],
        )
        self.assertEqual(
            self.examine(doc("The maximum qualifies. For ties choose the alphabetically last.")),
            [True, False, False],
        )
        self.assertEqual(
            self.examine(doc("Accept a score within 1 point of the highest.")), [True, True, True]
        )
        self.assertEqual(
            self.examine(doc("Accept the lowest. Ties are permitted.")), [None, None, None]
        )
        for d in [
            "No answer is defined.",
            "Choose the highest unless the host objects.",
            "Choose the highest or the lowest depending on a missing setting.",
        ]:
            x = s.prepare(doc(d))
            self.assertFalse(x["repairable"])

    def test_exploration(self):
        x = doc("Scores may be equal. Choose any greatest score.")
        m = s.prepare(x)
        self.assertEqual(m["domain"]["widths"], [3])
        self.assertFalse(m["domain"]["documented"])
        self.assertFalse(
            s.prepare(doc("Choose any greatest score.", sample=False))["domain"]["widths"]
        )
        for p in [
            "Exactly four contestants have signed integer totals.",
            "Only nonnegative integer scores are allowed.",
            "Exactly three lamps. Each score must be distinct.",
        ]:
            self.assertFalse(s.prepare(doc("Accept any highest score.", p))["domain"]["widths"])
        x = doc(
            "Choose all options with a maximum.", pre="The input contains exactly three options."
        )
        m = s.prepare(x)
        self.assertTrue(m["domain"]["documented"])
        self.assertEqual(m, s.prepare(dict(x, source=x["source"].replace("False", "True"))))

    def test_budget_and_repair(self):
        raw = doc(
            "Any tied highest score qualifies.", pre="The input contains exactly three options."
        )
        m = s.prepare(raw)
        z = s.freeze(m, self.menu, other=s.prepare(doc("Choose the smallest score.")))
        seen = []

        def grade(d, c):
            seen.append(c)
            return c == min(k for k in d if d[k] == max(d.values()))

        r = s.run(m, z, self.menu, grade)
        self.assertEqual(len(seen), len(s.METHODS) * 12)
        self.assertTrue(r["repair"])
        self.assertTrue(r["methods"]["existing"]["alarms"])
        self.assertEqual(r["methods"]["wrong_text"]["alarms"], [])
        for k, v in r["methods"].items():
            self.assertEqual(len(v["trace"]), 12, k)
            self.assertEqual(len(set((e["id"], e["candidate"]) for e in v["trace"])), 12, k)
        ok = s.run(m, z, self.menu, lambda d, c: d[c] == max(d.values()))
        self.assertIsNone(ok["repair"])

    def test_underidentified(self):
        ans = self.examine(doc("Accept a highest score. The tie rule is unknown."))
        self.assertEqual(ans, [None, None, False])
        x = doc("Only the highest qualifies, unless the order differs.")
        m = s.prepare(x)
        self.assertFalse(m["repairable"])
        z = s.freeze(m, self.menu, other=m)
        self.assertFalse(s.run(m, z, self.menu, lambda d, c: False)["repair"])

    def test_contract(self):
        m = s.prepare(
            doc(
                "Choose the smallest score. Any tied answer is valid.",
                pre="Each panel must contain three named options with integer scores.",
                sample=False,
            )
        )
        z = s.freeze(m, self.menu, other=m)
        self.assertTrue(m["domain"]["refs"])
        r = s.run(m, z, self.menu, lambda x, k: x[k] == min(x.values()))
        self.assertFalse(r["methods"]["existing"]["alarms"])
        self.assertTrue(r["methods"]["single"]["trace"][0]["proof"])

    def test_malformation(self):
        x = doc("All lowest options are allowed.")
        self.assertEqual(
            s.prepare(dict(x, source="def check():return True"))["domain"]["widths"], []
        )
