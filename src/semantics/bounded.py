"""One opt-in comparison for trusted deterministic callables. Nothing is installed."""

from types import MethodType


def _snapshot(rows, excluded=()):
    if type(rows) is not list or not rows:
        raise ValueError("missing cases")
    result, seen, panels = [], set(), {}
    for row in rows:
        if (
            type(row) is not dict
            or any(type(k) is not str for k in row)
            or row.keys() != {"scores", "candidate", "accepted"}
        ):
            raise ValueError("bad record")
        s, k, y = row["scores"], row["candidate"], row["accepted"]
        if (
            type(s) is not dict
            or type(k) is not str
            or type(y) is not bool
            or any(type(a) is not str or not a.strip() for a in s)
            or any(b is not None and type(b) is not int for b in s.values())
            or k not in s
        ):
            raise ValueError("bad case")
        ordered = tuple(s.items())
        key = tuple(sorted(ordered))
        if key in excluded or (key, k) in seen:
            raise ValueError("reused panel or duplicate case")
        seen.add((key, k))
        panels[key] = panels.get(key, 0) + int(y)
        result.append((ordered, k, y))
    return tuple(result), panels


def assess(original, proposed, cases, independent):
    """Test a single supplied change. Count attempts even on exceptions."""
    counts = dict(
        original=0,
        proposed=0,
        replay=0,
        discovery_defects=0,
        discovery_errors=0,
        independent_multi=0,
        independent_errors=0,
    )
    requests = 0
    baseline = []

    def run(fn, row, phase, reverse=False):
        items, candidate, _ = row
        expected = items[::-1] if reverse else items
        data = dict(expected)
        counts[phase] += 1
        verdict = fn(data, candidate)
        if (
            type(verdict) is not bool
            or any(type(k) is not str for k in data)
            or any(v is not None and type(v) is not int for v in data.values())
            or tuple(data.items()) != expected
        ):
            raise ValueError("invalid evaluation")
        return verdict

    def finish(status, reason, restore=False):
        restored = None
        if restore:
            restored = True
            for row, verdict in reversed(baseline):
                try:
                    if run(original, row, "replay") != verdict:
                        restored = False
                except (Exception, SystemExit):
                    restored = False
            if not restored:
                status, reason = "abstain", "original replay unstable after " + reason
        return dict(
            status=status,
            reason=reason,
            counts=counts,
            restored=restored,
            independent_calls=requests,
            calls=counts["original"] + counts["proposed"] + counts["replay"],
        )

    if not all(map(callable, (original, proposed, independent))):
        return finish("abstain", "callable required")
    try:
        initial, panels = _snapshot(cases)
    except ValueError:
        return finish("abstain", "invalid discovery cases")

    for stage in ("discovery", "independent"):
        if stage == "discovery":
            rows = initial
        else:
            requests += 1
            try:
                rows, held = _snapshot(independent(), panels)
            except (Exception, SystemExit):
                return finish("abstain", "invalid or overlapping independent evidence", True)
            counts["independent_multi"] = sum(n >= 2 for n in held.values())
            if not counts["independent_multi"] or all(y for _, _, y in rows):
                return finish("abstain", "missing multiple-valid panel or negative", True)
        clean = set()
        try:
            for row in rows:
                observed = run(original, row, "original")
                baseline.append((row, observed))
                if observed == row[2]:
                    clean.add(observed)
                elif stage == "discovery":
                    counts["discovery_defects"] += 1
        except (Exception, SystemExit):
            return finish("abstain", "invalid original verdict", stage == "independent")
        if stage == "discovery":
            if not counts["discovery_defects"]:
                return finish("abstain", "no demonstrated defect")
            if len(clean) != 2:
                return finish("abstain", "clean positive and negative required")
            for grader in (original, proposed):
                if independent is grader or (
                    type(independent) is type(grader) is MethodType
                    and independent.__self__ is grader.__self__
                    and independent.__func__ is grader.__func__
                ):
                    return finish("abstain", "grader cannot provide its own verification")
        errors = stage + "_errors"
        try:
            for reverse in (False, True):
                for row in rows:
                    counts[errors] += run(proposed, row, "proposed", reverse) != row[2]
        except (Exception, SystemExit):
            return finish("rollback", "invalid proposal on " + stage, True)
        if counts[errors]:
            return finish("rollback", stage + " counterexample", True)
    return finish("accepted", "supplied cases and order checks passed")
