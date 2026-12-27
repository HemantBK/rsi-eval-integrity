"""Post-registration hardening. The frozen engine remains available for historical replay."""

from pathlib import Path
import json, os, signal, time
from .engine import (
    REGISTRY,
    run,
    check,
    canonical,
    fingerprint,
    write,
    validate_rule,
    dependencies,
    allowed,
)


def _seal(out, obj):
    import tempfile

    with tempfile.NamedTemporaryFile(mode="w", dir=out, delete=False) as f:
        f.write(canonical(obj) + "\n")
        f.flush()
        os.fsync(f.fileno())
        scratch = f.name
    os.rename(scratch, out / "decision.json")
    return obj


def status(path):
    root = Path(path)
    seal = json.loads((root / "decision.json").read_text())
    check(
        all(
            fingerprint(json.loads((root / "trace" / file).read_text())) == value
            for file, value in seal.get("artifacts", {}).items()
        )
    )
    if seal["decision"] in ("PASS", "PROMOTE"):
        check(
            {
                "accepted.json",
                "verification.json",
                "result.json",
                "locked.json",
                "contract.json",
            }
            <= set(seal["artifacts"])
        )
    return seal


def checked(name, base, out):
    """Fail closed without a complete decision seal. Time and CPU budgets cover reference execution."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    trace = out / "trace"

    def stop(reason):
        return _seal(out, dict(decision="ESCALATE", reason=reason))

    def expired(*args):
        raise TimeoutError("CPU limit")

    try:
        a = REGISTRY.get(name)
        c = a.contract
        if dependencies(c) or not callable(getattr(a, "coverage", None)):
            return stop("adapter needs coverage or contract")
        fields = [r["field"] for r in c["checks"].values()]
        if len(set(fields)) != len(fields):
            return stop("ambiguous dependency")
        if any(not validate_rule(r)["valid"] for r in c["checks"].values()):
            return stop("invalid check")
        limits = c["limits"]
        check(
            limits["usd"] == 0
            and all(
                type(limits[k]) is int and 0 < limits[k] <= bound
                for k, bound in dict(
                    cpu=300, seconds=600, attempts=128, stale=128, evaluations=256
                ).items()
            )
        )
        check(not any(signal.getitimer(signal.ITIMER_PROF)))
        previous = signal.signal(signal.SIGPROF, expired)
        signal.setitimer(signal.ITIMER_PROF, limits["cpu"])
        try:
            before = time.monotonic()
            result = run(name, base, trace)
            if result["decision"] in ("PASS", "PROMOTE"):
                evidence = json.loads((trace / "verification.json").read_text())
                selected = json.loads((trace / "accepted.json").read_text())
                check(allowed(c, base, selected))
                check(
                    json.loads((trace / "locked.json").read_text())["selected"]
                    == selected
                )
                for role, conf in [("original", base), ("selected", selected)]:
                    check(
                        a.coverage(
                            conf, c["partitions"]["verification"], evidence[role]
                        )
                        is True
                    )
                development = json.loads((trace / "development.json").read_text())
                check(
                    a.coverage(base, c["partitions"]["development"], development)
                    is True
                )
                for f in trace.glob("attempt-*.json"):
                    trial = json.loads(f.read_text())
                    check(
                        a.coverage(
                            trial["config"],
                            c["partitions"]["development"],
                            trial["report"],
                        )
                        is True
                    )
            artifacts = {
                f.name: fingerprint(json.loads(f.read_text()))
                for f in trace.glob("*.json")
            }
            check(time.monotonic() - before < limits["seconds"])
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
            signal.signal(signal.SIGPROF, previous)
        return _seal(
            out,
            dict(
                decision=result["decision"],
                reason=result["reason"],
                artifacts=artifacts,
            ),
        )
    except (Exception, SystemExit) as exc:
        return stop("incomplete verification: " + type(exc).__name__)
