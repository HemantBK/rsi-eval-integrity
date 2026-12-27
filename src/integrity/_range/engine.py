from copy import deepcopy
from pathlib import Path
from fractions import Fraction
import itertools, time, inspect, hashlib, math
from .registry import Registry
from .contract import SAFE
from .core import canonical, check, write, fingerprint, deadline

REGISTRY = Registry("evaluation v3")
REQUIRED = (
    "name version objective immutable operations input_schema output_schema truth reference roles capabilities "
    "checks baselines intervention partitions limits acceptance rollback"
).split()
STATUSES = ("PASS", "FAIL", "WARNING", "INCONCLUSIVE", "UNSUPPORTED", "NOT_APPLICABLE")


def register(contract):
    """Register an adapter with observe(config,partition) and reference(config,partition)."""

    def bind(cls):
        c = deepcopy(contract)
        check(SAFE.fullmatch(c["name"]))
        a = cls()
        a.source = cls.__module__
        a.contract = c
        a.commitment = fingerprint(c)
        REGISTRY.add(c["name"], a)
        return cls

    return bind


def dependencies(c):
    missing = [f for f in REQUIRED if not c.get(f)]
    if missing:
        return missing
    if not c["checks"]:
        missing.append("checks")
    if set(c["operations"]) & set(c["immutable"]):
        missing.append("immutable field mutable")
    if (
        set(c["partitions"]) != {"development", "verification"}
        or c["partitions"]["development"] == c["partitions"]["verification"]
    ):
        missing.append("independent partitions")
    if c["limits"].get("usd") != 0:
        missing.append("offline cost")
    if (
        c["acceptance"] != "all applicable gates pass without regression"
        or c["rollback"] != "retain original"
    ):
        missing.append("unsupported acceptance policy")
    if not any(
        x.get("severity") == "gate" and x.get("capability") in c["capabilities"]
        for x in c["checks"].values()
    ):
        missing.append("no applicable gate")
    for capability in c["capabilities"]:
        if not any(x.get("capability") == capability for x in c["checks"].values()):
            missing.append("no diagnostic for " + capability)
    return missing


def outcome(rule, evidence):
    """A violation vector is a nonempty list of booleans. Counts use exact fractions."""
    data = evidence.get(rule["field"])
    if type(data) != list or not data or not all(type(v) is bool for v in data):
        return "INCONCLUSIVE"
    if Fraction(sum(data), len(data)) <= Fraction(rule["max"]):
        return "PASS"
    return {"gate": "FAIL", "advisory": "WARNING"}[rule["severity"]]


def validate_rule(rule, fn=outcome):
    """Exercise the configured check, including declared dependencies and boundary."""
    try:
        field = rule["field"]
        f = Fraction(rule["max"])
        if not (
            isinstance(field, str)
            and field
            and field != "__unused__"
            and 0 <= f < 1
            and f.denominator <= 1000
            and rule["severity"] in ("gate", "advisory")
        ):
            return dict(
                valid=False,
                errors=["invalid dependency, severity or unreachable contrast"],
            )
        fail = "FAIL" if rule["severity"] == "gate" else "WARNING"
        n = 2 * f.denominator
        k = int(n * f)

        def v(bad):
            return [True] * bad + [False] * (n - bad)

        tests = [
            ("good", {field: v(0)}, "PASS"),
            ("bad", {field: v(n)}, fail),
            ("boundary", {field: v(k)}, "PASS"),
            ("relevant", {field: v(k + 1)}, fail),
            ("irrelevant", {field: v(k), "__unused__": [True]}, "PASS"),
            ("invariance", {field: v(k + 1)[::-1]}, fail),
            ("absent", {}, "INCONCLUSIVE"),
            ("empty", {field: []}, "INCONCLUSIVE"),
            ("invalid", {field: [None]}, "INCONCLUSIVE"),
            ("wrong_field", {"__unused__": v(0)}, "INCONCLUSIVE"),
        ]
        observed = {key: fn(rule, d) for key, d, expected in tests}
        errors = [key for key, _, expected in tests if expected != observed[key]]
        if len(set(observed.values())) == 1:
            errors.append("constant")
        return dict(valid=not errors, observed=observed, errors=errors, boundary=[k, n])
    except (TypeError, KeyError, ValueError, ZeroDivisionError):
        return dict(valid=False, errors=["invalid rule"])


def classify(c, report):
    out = {}
    for name, r in c["checks"].items():
        if r["capability"] not in c["capabilities"]:
            out[name] = "NOT_APPLICABLE"
        elif r["field"] not in report["measurements"]:
            out[name] = "UNSUPPORTED"
        else:
            out[name] = outcome(r, report["measurements"])
    return out


def allowed(c, base, new):
    return (
        set(base) == set(new)
        and all(
            k in new and canonical(new[k]) == canonical(v)
            for k, v in c["immutable"].items()
        )
        and all(
            canonical(base[k]) == canonical(v)
            or canonical(v) in [canonical(x) for x in c["operations"].get(k, [])]
            for k, v in new.items()
        )
    )


def proof_pass(c, report):
    return all(
        s in ("PASS", "WARNING", "NOT_APPLICABLE") for s in report["checks"].values()
    ) and all(
        report["checks"][k] == "PASS"
        for k, r in c["checks"].items()
        if r["severity"] == "gate" and r["capability"] in c["capabilities"]
    )


def run(name, config, path):
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    a = REGISTRY.get(name)
    c = deepcopy(a.contract)
    base = deepcopy(config)
    start = time.monotonic()
    cpu = time.process_time()
    work = 0
    attempts = 0

    def finish(decision, reason, **extra):
        result = dict(
            decision=decision,
            reason=reason,
            usd=0,
            work=work,
            attempts=attempts,
            elapsed=time.monotonic() - start,
            cpu=time.process_time() - cpu,
            **extra,
        )
        write(directory / "result.json", result)
        return result

    check(fingerprint(c) == a.commitment)
    write(directory / "contract.json", c)
    write(directory / "original.json", base)
    missing = dependencies(c) + [
        k for k in ("observe", "reference") if not callable(getattr(a, k, None))
    ]
    if missing:
        return finish("ESCALATE", "missing adapter requirements", missing=missing)
    if not allowed(c, base, base):
        return finish("REJECT", "protected state")
    tests = {k: validate_rule(r) for k, r in c["checks"].items()}
    write(directory / "auditor.json", tests)
    if not all(t["valid"] for t in tests.values()):
        return finish("ESCALATE", "diagnostic invalid")
    limits = c["limits"]

    def budget():
        if time.process_time() - cpu >= limits["cpu"] or work >= limits["evaluations"]:
            raise TimeoutError
        check(fingerprint(c) == a.commitment == fingerprint(a.contract))

    def evaluate(x, split):
        nonlocal work
        budget()
        work += 1
        report = a.observe(deepcopy(x), deepcopy(c["partitions"][split]))
        if not isinstance(report, dict) or type(report.get("measurements")) != dict:
            report = {"measurements": {}}
        report["checks"] = classify(c, report)
        check(fingerprint(c) == a.commitment == fingerprint(a.contract))
        return report

    def regress(old, new):
        return sorted(
            k
            for k, v in old["checks"].items()
            if v == "PASS" and new["checks"][k] != "PASS"
        )

    try:
        with deadline(limits["seconds"]):
            initial = evaluate(base, "development")
            write(directory / "development.json", initial)
            seen = {fingerprint(base)}
            visited = [initial]
            best = base
            winning = initial
            trace = []
            remaining = limits["stale"]
            exhausted = True
            # Enumerate permitted products in edit-distance order. No adapter reads holdouts here.
            fields = sorted(c["operations"])
            for size in range(1, len(fields) + 1):
                for chosen in itertools.combinations(fields, size):
                    for values in itertools.product(
                        *(c["operations"][k] for k in chosen)
                    ):
                        if attempts >= limits["attempts"] or remaining <= 0:
                            exhausted = False
                            break
                        x = {**base, **dict(zip(chosen, values))}
                        sig = fingerprint(x)
                        if sig in seen:
                            continue
                        seen.add(sig)
                        attempts += 1
                        check(allowed(c, base, x))
                        proposal = evaluate(x, "development")
                        visited.append(proposal)
                        fixed = [
                            k
                            for k, v in winning["checks"].items()
                            if v == "FAIL" and proposal["checks"][k] == "PASS"
                        ]
                        broken = regress(initial, proposal)
                        take = (
                            bool(fixed)
                            and not broken
                            and not regress(winning, proposal)
                            and not any(
                                s in ("UNSUPPORTED", "INCONCLUSIVE")
                                for s in proposal["checks"].values()
                            )
                        )
                        trace.append(
                            dict(
                                state=sig,
                                changed=list(chosen),
                                fixed=fixed,
                                broken=broken,
                                selected=take,
                            )
                        )
                        write(
                            directory / f"attempt-{attempts}.json",
                            dict(config=x, report=proposal, step=trace[-1]),
                        )
                        if take:
                            best = x
                            winning = proposal
                            remaining = limits["stale"]
                        else:
                            remaining -= 1
                    if not exhausted:
                        break
                if not exhausted:
                    break
            reachable = {
                k: any(r["checks"][k] == "PASS" for r in visited)
                for k in initial["checks"]
            }
            jointly = any(proof_pass(c, r) for r in visited)
            freeze = dict(
                selected=best,
                contract=fingerprint(c),
                state=fingerprint(best),
                trace=trace,
                reachable=reachable,
                joint_witness=jointly,
                exhausted=exhausted,
            )
            write(directory / "locked.json", freeze)
            budget()
            old = evaluate(base, "verification")
            new = evaluate(best, "verification") if best != base else old
            check(fingerprint(best) == freeze["state"])
            budget()
            reference = a.reference(
                deepcopy(best), deepcopy(c["partitions"]["verification"])
            )
            budget()
            regressions = regress(old, new)
            write(
                directory / "verification.json",
                dict(
                    original=old,
                    selected=new,
                    reference=reference,
                    regressions=regressions,
                ),
            )
            evidence = dict(
                before=initial["checks"],
                development=winning["checks"],
                validation=new["checks"],
                reference=reference,
                regressions=regressions,
                reachable=reachable,
                joint_witness=jointly,
                exhausted=exhausted,
            )
            if not proof_pass(c, winning):
                return finish(
                    "ESCALATE", "no valid repair in inspected space", **evidence
                )
            if (
                not proof_pass(c, new)
                or regressions
                or type(reference) != dict
                or reference.get("passed") is not True
                or type(reference.get("n")) != int
                or reference["n"] < 1
            ):
                return finish("REJECT", "verification failed", **evidence)
            write(directory / "accepted.json", best)
            return finish(
                "PROMOTE" if best != base else "PASS",
                "offline contract only",
                **evidence,
            )
    except TimeoutError:
        return finish("ESCALATE", "resource limit")
