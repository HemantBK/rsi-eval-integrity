"""Offline check D. Clean environment, three layers compared. Synthetic adapters only.

1. Older engine (rsi_range/environment_audit/core.py), the one V6 uses.
2. V3 engine (rsi_range/environment_audit/v3/engine.py) and its checked wrapper (v3/verified.py).
3. The V6 wrapper rule (examples/oversight_pilot/v6/envaudit.py:293-304), restated here as a pure function because
   envaudit.run() imports plan, which imports controller. That module is not imported.

All output goes to a temporary directory that is deleted on exit."""
import sys, tempfile, pathlib
REF = sys.argv[1]
sys.dont_write_bytecode = True
sys.path.insert(0, REF)
from rsi_range.environment_audit.core import environment, finding, audit
from rsi_range.environment_audit.v3.engine import register, run
from rsi_range.environment_audit.v3.verified import checked, status


def older(name, start):
    @environment(name)
    class Toy:
        protected = "objective"
        default = {"objective": "copy", "offset": start}
        mutable = {"offset": [0]}
        applicable = ("scoring",)
        def inspect(self, config, seed):
            return {"checks": {"scoring": finding(config["offset"] != 0, {"offset": config["offset"]}, "offset", {"offset": 0})}}
        def propose(self, config, checks):
            f = checks["scoring"]
            return {**config, **f["correction"]} if f["status"] == "failed" else None
        def reference(self, config, seed):
            return {"passed": config["offset"] == 0}
    return Toy


def v6_wrapper_rule(record):
    """envaudit.py:293 and :297-301: no accepted v2 means config None, failed = ['no accepted version'], REJECTED."""
    repaired = record["verification"]["accepted"] is True and record["version"] == "v2"
    return "ACCEPTED (if the 252-pair re-inspection also passes)" if repaired else "REJECTED: no accepted version"


def contract(name, operations=None):
    return dict(
        name=name, version=3, objective="copy", immutable=dict(policy="copy"), operations={"offset": [0]} if operations is None else operations,
        input_schema={"x": "int"}, output_schema={"x": "int"}, truth="synthetic", reference="adapter.reference",
        roles={"reader": ["x"]}, capabilities=["scoring"],
        checks={"scoring": dict(capability="scoring", field="scoring", max="0", severity="gate")},
        baselines={"identity": "copy"}, intervention="none", partitions=dict(development=1, verification=2),
        limits=dict(attempts=4, stale=4, seconds=20, cpu=20, evaluations=16, usd=0),
        acceptance="all applicable gates pass without regression", rollback="retain original")


def v3(name, operations=None):
    @register(contract(name, operations))
    class Toy:
        def observe(self, config, partition):
            return {"measurements": {"scoring": [config["offset"] != 0] * 4}}
        def reference(self, config, partition):
            return {"passed": config["offset"] == 0, "n": 4}
        def coverage(self, config, partition, report):
            return True
    return Toy


with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    print("OLDER ENGINE (core.audit), used by V6")
    for label, start in (("clean", 0), ("defective, repairable", 1)):
        T = older("old-" + label.split(",")[0], start)
        r = audit("old-" + label.split(",")[0], T.default, d / ("old" + str(start)), 1, 2)
        failed = sorted(k for k, f in r["findings"].items() if f["status"] == "failed")
        print("  %-22s initially failed=%s  verification.accepted=%s  version=%s  unresolved=%s  -> V6 wrapper: %s" % (
            label, failed, r["verification"]["accepted"], r["version"], r["verification"]["unresolved"], v6_wrapper_rule(r)))
    print("V3 ENGINE (v3.engine.run and v3.verified.checked)")
    for label, start in (("clean", 0), ("defective, repairable", 1)):
        key = "v3-" + label.split(",")[0]
        v3(key)
        cfg = {"policy": "copy", "offset": start}
        raw = run(key, cfg, d / (key + "-run"))
        seal = checked(key, cfg, d / (key + "-checked"))
        print("  %-22s run decision=%s (%s)  checked decision=%s  status() agrees=%s  accepted.json=%s" % (
            label, raw["decision"], raw["reason"], seal["decision"], status(d / (key + "-checked")) == seal,
            (d / (key + "-checked") / "trace" / "accepted.json").exists()))
    # A clean environment whose contract declares no permitted repair operation at all.
    v3("v3-clean-no-operations", operations={})
    raw = run("v3-clean-no-operations", {"policy": "copy", "offset": 0}, d / "v3-noop-run")
    print("  %-22s run decision=%s (%s) missing=%s" % ("clean, no operations", raw["decision"], raw["reason"], raw.get("missing")))
