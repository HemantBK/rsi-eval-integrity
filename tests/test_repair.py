"""Exercise real V3 proposal, coverage and held-out verification on synthetic inputs."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from examples.oversight_pilot.v3 import common
from rsi_range.environment_audit.v3 import engine
from integrity.repair import repair


def fixture(name, *, regress=False, operations=None, coverage=True):
    contract = common.contract(
        name, "identity", {"offset": [0]} if operations is None else operations,
        ["reader"], {"identity": common.gate(), "scale": common.gate()},
        ["integer"], ["integer"], "offset", ["zero"], parts=(2, 3),
    )

    @engine.register(contract)
    class Offset:
        def observe(self, config, x):
            offset = config["offset"]
            return {"measurements": {
                "identity": [x + offset != x],
                "scale": [regress and x == 3 and offset == 0],
            }}

        def reference(self, config, x):
            return {"passed": x == x + config["offset"], "n": 1}

        def coverage(self, config, x, report):
            return coverage and report["measurements"] == self.observe(config, x)["measurements"]

    return name


def independent(config, x):
    return {"identity": config["offset"] == 0, "scale": x * 2 == x + x}


class RepairTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name) / "verification"
        self.original = {"policy": "identity", "offset": 9}
        self.name = self._testMethodName
        self.addCleanup(engine.REGISTRY.pop, self.name, None)

    def check(self, *, callback=independent, partition=7, **kw):
        return repair(fixture(self.name, **kw), self.original, self.folder,
                      independent=callback, partition=partition)

    def test_repair_and_rollback(self):
        result = self.check()
        self.assertEqual(result.decision, "PROMOTE")
        self.assertEqual(result.selected["offset"], 0)
        result.selected["offset"] = 500
        self.assertEqual(result.selected["offset"], 0)
        self.assertEqual(self.original["offset"], 9)
        self.original["offset"] = 8
        self.assertEqual(result.rollback()["offset"], 9)
        evidence = json.loads((self.folder / "repair.json").read_text())
        self.assertEqual(evidence["decision"], "PROMOTE")
        self.assertEqual(evidence["partition"], 7)
        self.assertEqual(evidence["attempts"], 1)

    def test_clean_without_repair(self):
        self.original["offset"] = 0
        result = self.check()
        self.assertEqual(result.decision, "PASS")
        self.assertEqual(result.selected, self.original)

    def test_heldout_regression(self):
        result = self.check(regress=True)
        self.assertEqual(result.decision, "BLOCKED")
        self.assertIsNone(result.selected)
        self.assertEqual(result.rollback(), self.original)
        self.assertIn("verification failed", result.reason)

    def test_protected_change(self):
        result = self.check(operations={"policy": ["ignore"]})
        self.assertEqual(result.decision, "BLOCKED")
        self.assertIsNone(result.selected)

    def test_coverage_failure(self):
        self.assertEqual(self.check(coverage=False).decision, "BLOCKED")

    def test_reused_partition(self):
        self.assertEqual(self.check(partition=3).decision, "BLOCKED")

    def test_incomplete_independent(self):
        result = self.check(callback=lambda c, x: {"identity": True})
        self.assertEqual(result.decision, "BLOCKED")

    def test_independent_failure(self):
        def check(config, partition):
            self.assertEqual(partition, 7)
            return {"identity": True, "scale": False}
        result = self.check(callback=check)
        self.assertEqual(result.decision, "BLOCKED")
        self.assertIn("independent", result.reason)
        self.assertEqual(result.rollback(), self.original)

    def test_verifier_exception(self):
        def check(config, partition):
            raise ValueError("unavailable")
        self.assertEqual(self.check(callback=check).decision, "BLOCKED")

    def test_postseal_mutation(self):
        def check(config, partition):
            (self.folder / "v3" / "trace" / "accepted.json").write_text("{}")
            return independent(config, partition)
        self.assertEqual(self.check(callback=check).decision, "BLOCKED")

    def test_outside_operation_set(self):
        result = self.check(operations={"offset": [5, 6]})
        self.assertEqual(result.decision, "BLOCKED")
        self.assertIsNone(result.selected)

    def test_exhausted_attempt_budget(self):
        # The only valid candidate lies beyond this contract's 16-attempt cap.
        result = self.check(operations={"offset": list(range(11, 28)) + [0]})
        self.assertEqual(result.decision, "BLOCKED")
        trace = json.loads((self.folder / "v3/trace/result.json").read_text())
        self.assertEqual(trace["attempts"], 12)  # stale limit fires first

    def test_invalid_partition(self):
        self.assertEqual(self.check(partition=None).decision, "BLOCKED")

    def test_unknown_adapter(self):
        result = repair("unknown-offline-contract", self.original, self.folder,
                        independent=independent, partition=7)
        self.assertEqual(result.decision, "BLOCKED")
        self.assertEqual(result.rollback(), self.original)

    def test_existing_output_preserved(self):
        self.folder.mkdir()
        sentinel=self.folder/'existing'
        sentinel.write_text('keep')
        result=self.check()
        self.assertEqual(result.decision,'BLOCKED')
        self.assertIsNone(result.selected)
        self.assertEqual(result.rollback(),self.original)
        self.assertEqual(sentinel.read_text(),'keep')
        self.assertEqual(list(self.folder.iterdir()),[sentinel])
