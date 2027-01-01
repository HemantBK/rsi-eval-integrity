"""Guard the December comparison archive and the two installed-tool observations."""

from copy import deepcopy
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    path = ROOT / "research" / (name + ".py")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load("comparisons")
        cls.doc = cls.tool.load()

    def test_no_credited_gain(self):
        result = self.tool.report(self.doc)
        self.assertEqual((result["studies"], result["blocked"]), (25, 9))
        self.assertEqual(result["tally"]["search"], dict(gain=0, fragile=1, tie=7, loss=5))
        self.assertEqual(result["tally"]["reader"], dict(gain=0, fragile=1, tie=3, loss=4))
        self.assertEqual(result["isolation"]["unverified"], dict(gain=0, fragile=0, tie=2, loss=1))
        self.assertEqual(set(self.tool.leave_one_out(self.doc).values()), {0})

    def test_fragile_gain_is_never_credited(self):
        doc = deepcopy(self.doc)
        row = next(s for s in doc["studies"] if s["id"] == "substitution-effects")
        self.assertEqual(self.tool.outcome(row), "fragile")
        row.pop("robust")
        self.assertEqual(self.tool.outcome(row), "gain")

    def test_malformed_archive_is_refused(self):
        with self.assertRaises(ValueError):
            self.tool.load(digest="0" * 64)
        for damage in (
            lambda d: d["studies"][0]["investigator"].update(value=13),
            lambda d: d["studies"][0].pop("limit"),
            lambda d: d["studies"].append(deepcopy(d["studies"][0])),
            lambda d: d["studies"][-1].update(of=3),
            lambda d: d["studies"][0].update(isolation="blind"),
            lambda d: d["blocked"][0].update(cause=""),
            lambda d: d.update(schema=2),
        ):
            doc = deepcopy(self.doc)
            damage(doc)
            with self.assertRaises(ValueError):
                self.tool.report(doc)


class Installed(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load("installed")
        cls.result = cls.tool.report()

    def test_builtin_doubles_accept_invalid_calls(self):
        built, plain = self.result["doubles"]["builtin"], self.result["doubles"]["python"]
        self.assertEqual((built["invalid"], built["native_invalid_rejected"]), (32, 32))
        self.assertEqual((built["false_pass"], built["affected"], built["variadic_display"]), (32, 8, 8))
        self.assertEqual((plain["false_pass"], plain["false_reject"], plain["variadic_display"]), (0, 0, 0))
        self.assertEqual(built["left"], dict(full=0, count=8, reject=0))
        self.assertEqual(built["lost"], dict(full=0, count=0, reject=8))

    def test_full_guard_keeps_python_controls(self):
        plain = self.result["doubles"]["python"]
        self.assertEqual((plain["left"]["full"], plain["lost"]["full"]), (0, 0))
        self.assertTrue(self.tool.binds(self.tool.numeric_a, (1, 2), {}))
        self.assertFalse(self.tool.binds(self.tool.numeric_a, (), {"x": 1, "y": 2}))

    def test_conflicting_tolerances(self):
        almost = self.result["conflict"]["assertAlmostEqual"]
        negated = self.result["conflict"]["assertNotAlmostEqual"]
        self.assertEqual(almost, dict(equal_return=3, equal_type_error=0, unequal_return=0, unequal_type_error=6))
        self.assertEqual(negated, dict(equal_return=0, equal_type_error=3, unequal_return=0, unequal_type_error=6))


if __name__ == "__main__":
    unittest.main()
