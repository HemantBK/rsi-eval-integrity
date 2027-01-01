"""Guard the recount of the documentation pilot and its refusal of damaged records."""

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


class Pilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tool = load("pilot")
        cls.doc = cls.tool.load()
        cls.r = cls.tool.report(cls.doc)

    def row(self, method):
        t = self.r["methods"][method]
        return (t["supported"], t["unsupported"], t["flag_on_clean"], t["flag_on_ambiguous"], t["missed"], t["silent"],
                t["accepted_repairs"], t["proposed_repairs"])

    def test_denominators(self):
        self.assertEqual((self.r["environments"], self.r["graders"]), (6, 30))
        self.assertEqual((self.r["defective"], self.r["clean"], self.r["ambiguous"]), (18, 6, 6))
        for t in self.r["methods"].values():
            self.assertEqual(t["supported"] + t["unsupported"] + t["missed"], 18)
            self.assertEqual(t["flag_on_clean"] + t["flag_on_ambiguous"] + t["silent"], 12)
            self.assertEqual(t["accepted_repairs"] + t["rejected_repairs"], t["proposed_repairs"])
            self.assertLessEqual(t["proposed_repairs"], t["supported"])

    def test_method_rows(self):
        self.assertEqual(self.row("static_examples"), (1, 0, 0, 0, 17, 12, 0, 0))
        self.assertEqual(self.row("majority_differential"), (13, 4, 1, 6, 1, 5, 13, 13))
        for method in ("single_reader", "single_reader_adaptive", "two_readers_uniform", "full_system"):
            self.assertEqual(self.row(method), (15, 0, 0, 2, 3, 10, 12, 15))

    def test_full_system_shows_no_advantage(self):
        self.assertFalse(self.r["claim"]["holds"])
        self.assertEqual(set(self.r["leave_one_environment_out"].values()), {False})
        for net in self.r["claim"]["net"].values():
            self.assertEqual(net["full_system"], net["single_reader"])
        for d in self.r["identical_to_single_reader"].values():
            self.assertEqual((d["outcomes_differ"], d["witnesses_differ"], d["repair_results_differ"]), (0, 0, 0))
        self.assertEqual(self.r["methods"]["full_system"]["found_by"], {"probe": 17})
        self.assertEqual(self.r["identical_to_single_reader"]["full_system"]["extra_executions"], 177)
        self.assertEqual(self.r["readers_disagree_on_probes"], 0)

    def test_repairs_by_conditioning_population(self):
        p = self.r["paired_repairs"]["majority_differential_vs_single_reader"]
        self.assertEqual(p, dict(both=11, only_first=2, only_second=1, neither=4))
        w = self.r["witness_only_patch"]
        self.assertEqual((w["applied"], w["rejected_on_defective"], w["accepted_on_defective"], w["accepted_on_ambiguous"]),
                         (17, 15, 0, 2))

    def test_edit_rules(self):
        e = self.r["edits"]
        self.assertEqual({k: (v["binding_flagged"], v["wording_flagged"]) for k, v in e.items()},
                         dict(text_changed=(12, 12), keyword=(12, 12), contract_changed=(12, 11), above_noise=(12, 5)))
        self.assertTrue(all(v["binding"] == 12 and v["wording"] == 12 for v in e.values()))

    def test_disputed_cases(self):
        d = self.r["disputed_cases"]
        self.assertEqual((d["total"], d["second_model_sides_with_reader"], d["second_model_sides_with_reference"]), (14, 10, 4))

    def test_damaged_record_is_refused(self):
        with self.assertRaises(ValueError):
            self.tool.load(digest="0" * 64)
        first = lambda d: d["environments"][0]["graders"]
        for damage in (
            lambda d: d.update(schema=2),
            lambda d: d["environments"].append(deepcopy(d["environments"][0])),
            lambda d: first(d)[0].update(kind="clean"),
            lambda d: next(g for g in first(d) if g["kind"] == "clean")["methods"]["single_reader"].update(outcome="supported", flagged=True),
            lambda d: next(g for g in first(d) if g["kind"] == "strict").update(errors_on_specified_checks=0),
            lambda d: next(g for g in first(d) if g["kind"] == "strict")["methods"]["single_reader"]["repair"].update(errors_left=3),
            lambda d: first(d)[0]["methods"].pop("full_system"),
            lambda d: d["environments"][0]["edits"][0].update(binding=False),
        ):
            doc = deepcopy(self.doc)
            damage(doc)
            with self.assertRaises(ValueError):
                self.tool.report(doc)


if __name__ == "__main__":
    unittest.main()
