"""Optional Range adapter for bounded V3 repair. This never authorizes a run.

Requires trusted, deterministic V3 plugins, a fresh private output directory and
a POSIX main thread. Only the frozen original is available on failure. A promoted
copy needs a new claim audit, just like any other proposed configuration.
"""
from dataclasses import dataclass
import json
from pathlib import Path

from rsi_range.environment_audit.core import canonical, check, deadline, fingerprint, write
from rsi_range.environment_audit.v3 import engine, verified


@dataclass(frozen=True)
class RepairResult:
    decision: str
    reason: str
    _original: str
    _selected: str | None

    @property
    def selected(self):
        return None if self._selected is None else json.loads(self._selected)

    @property
    def candidate_version(self):
        return None if self.selected is None else "v3-" + fingerprint(self.selected)

    def rollback(self):
        """Recover the original configuration without approving it."""
        return json.loads(self._original)


def repair(name, original, out, *, independent, partition):
    """Run V3, then require a separate oracle on a third, unused partition.

    independent(config, partition) must return {check_name: bool} for every
    applicable check. The adapter author supplies the independent reference
    and guarantees disjoint source families. Distinct partition IDs alone
    cannot establish independence. Configuration and evidence are local JSON.
    """
    frozen = canonical(original)
    base = json.loads(frozen)
    out = Path(out)
    try:
        out.mkdir(mode=0o700, parents=True, exist_ok=False)
    except FileExistsError:
        return RepairResult('BLOCKED','fresh output required',frozen,None)
    folder = out / "v3"
    report = dict(name=name, original=fingerprint(base), usd=0)

    def finish(decision, reason, selected=None):
        report.update(decision=decision, reason=reason)
        if selected is not None:
            report["selected"] = fingerprint(selected)
        write(out / "repair.json", report)
        return RepairResult(decision, reason, frozen,
                            None if selected is None else canonical(selected))

    phase = "contract"
    try:
        adapter = engine.REGISTRY.get(name)
        contract = adapter.contract
        report["contract"] = fingerprint(contract)
        check(type(base) is dict and callable(independent))
        if set(contract['immutable']).intersection(contract['operations']):
            return finish('BLOCKED','protected field declared mutable')
        phase = 'independent partition'
        check(type(partition) in (str, int) and partition != "")
        parts = list(contract["partitions"].values())
        check(len(parts)>=2 and len(set(parts))==len(parts))
        check(not isinstance(partition,str) or partition.strip())
        check(str(partition) not in {str(p) for p in parts})
        report["partition"] = partition

        phase = "V3 verification"
        seal = verified.checked(name, base, folder)
        report["seal"] = fingerprint(seal)
        check(verified.status(folder) == seal)
        decision = seal["decision"]
        if decision not in ("PASS", "PROMOTE"):
            return finish("BLOCKED", seal["reason"])

        def read(file):
            value = json.loads((folder / "trace" / file).read_text())
            check(fingerprint(value) == seal["artifacts"][file])
            return value

        result = read("result.json")
        report["attempts"] = result["attempts"]
        selected = read("accepted.json")
        check(result["decision"] == decision)
        check(canonical(read("original.json")) == frozen)
        check(engine.allowed(contract, json.loads(frozen), selected))
        check((canonical(selected) == frozen) == (decision == "PASS"))
        check(not read("verification.json")["regressions"])

        phase = "independent verification"
        required = {k for k, rule in contract["checks"].items()
                    if rule["capability"] in contract["capabilities"]}
        with deadline(contract["limits"]["seconds"]):
            verdicts = independent(json.loads(canonical(selected)), partition)
        check(type(verdicts) is dict and required and set(verdicts) == required)
        check(all(type(v) is bool for v in verdicts.values()))
        report["independent"] = verdicts
        if not all(verdicts.values()):
            return finish("BLOCKED", "independent verification rejected candidate")
        phase = "artifact integrity"
        check(fingerprint(adapter.contract) == report["contract"] == adapter.commitment)
        check(verified.status(folder) == seal)
        return finish(decision, "offline verification only", selected)
    except (Exception, SystemExit) as exc:
        return finish("BLOCKED", f"{phase} failed ({type(exc).__name__})")
