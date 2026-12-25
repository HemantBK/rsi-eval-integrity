"""Offline check B. Can a clean environment pass core.audit without a repair? Synthetic toy adapter."""
import sys, tempfile, pathlib
REF = sys.argv[1]
sys.dont_write_bytecode = True
sys.path.insert(0, REF)
from rsi_range.environment_audit.core import environment, finding, audit

@environment("synthetic-clean")
class Clean:
    protected = "objective"
    default = {"objective": "copy", "offset": 0}
    mutable = {"offset": [0]}
    applicable = ("scoring",)
    def inspect(self, config, seed):
        return {"checks": {"scoring": finding(config["offset"] != 0, {"offset": config["offset"]}, "offset", {"offset": 0})}}
    def propose(self, config, checks):
        return None
    def reference(self, config, seed):
        return {"passed": True}

with tempfile.TemporaryDirectory() as d:
    r = audit("synthetic-clean", Clean.default, pathlib.Path(d) / "run", 1, 2)
    print("initial scoring status:", r["findings"]["scoring"]["status"])
    print("verification accepted:", r["verification"]["accepted"], "| version:", r["version"], "| unresolved:", r["verification"]["unresolved"])
    print("v2.json written:", (pathlib.Path(d) / "run" / "v2.json").exists())
