"""Conditional adjudication for a frozen ordered batch of investigator calls.

Before execution, retain freeze(source, docs, forecasts) in independent custody.
A forecast is {id, call, claims}. Each claim supplies status (defined, outside,
or ambiguous), confidence ('high' required), citation (one whole documentation
line), and alternatives (an exhaustive list of allowed JSON results).
After execution, assess against the same inputs and the prior digest. Supply
ordered {id, call, observed, replay} records. Only stable {value: ...} counts.
A supported nomination is conditional on the supplied claims, not proof of
their correctness, completeness, timing or independent authorship.
"""

from collections import Counter
from hashlib import sha256

from .designer import check_plan, functions, js, normalized
from .judge import _json, _same


def _fields(x, keys):
    return type(x) is dict and set(x) == set(keys.split())


def freeze(source, docs, forecasts):
    """Return a reproducible SHA256 pin. Reject malformed pre-execution records."""
    if type(source) is not str or type(docs) is not str or type(forecasts) is not list:
        raise ValueError("invalid batch")
    _json(forecasts)
    seen = set()
    for f in forecasts:
        if (
            not _fields(f, "id call claims")
            or type(f["id"]) is not int
            or f["id"] <= 0
            or f["id"] in seen
            or not _fields(f["call"], "function args kwargs")
            or type(f["claims"]) is not list
            or any(not _fields(c, "status confidence citation alternatives") for c in f["claims"])
        ):
            raise ValueError("invalid forecast")
        seen.add(f["id"])
    return sha256(js(["decisions/1", source, docs, forecasts]).encode()).hexdigest()


def _status(claims, lines, row):
    if not claims:
        return "ABSTAIN", "missing claims"
    interpretations = set()
    for c in claims:
        quote, values = c["citation"], c["alternatives"]
        if c["confidence"] != "high" or not (
            type(quote) is str and quote.strip() and quote in lines
        ):
            return "ABSTAIN", "weak or uncited claim"
        if type(values) is not list or not (
            (c["status"] == "defined" and values) or (c["status"] == "outside" and not values)
        ):
            return "ABSTAIN", "underspecified or invalid claim"
        interpretations.add(frozenset(map(js, values)))
    if len(interpretations) != 1:
        return "ABSTAIN", "conflicting claims"
    allowed = interpretations.pop()
    if not allowed:
        return "OUTSIDE", "excluded by cited domain"
    observed = row["observed"]
    if not _fields(observed, "value") or not _same(observed, row["replay"]):
        return "ABSTAIN", "missing, failed or unstable output"
    if js(observed["value"]) in allowed:
        return "MATCH", "declared alternative"
    return "DISCREPANCY", "outside declared alternatives"


def assess(source, docs, forecasts, pin, observations, *, witness=None, control=None):
    """Return per-call findings and a decision on one pair. No caller code runs."""

    def stop(reason):
        return dict(decision="ABSTAIN", reason=reason, rows=[])

    try:
        if type(pin) is not str or pin != freeze(source, docs, forecasts):
            return stop("stale or missing commitment")
        _json(observations)
        if type(observations) is not list or any(
            not _fields(r, "id call observed replay") for r in observations
        ):
            return stop("incomplete observation records")

        def view(batch):
            return [dict(id=r["id"], call=r["call"]) for r in batch]

        check_plan(view(forecasts), view(observations))
        names = functions(source)
        lines = set(docs.splitlines())
        keys = []
        for f in forecasts:
            c = f["call"]
            valid = (
                type(c["function"]) is str
                and c["function"] in names
                and type(c["args"]) is list
                and type(c["kwargs"]) is dict
            )
            keys.append(normalized(source, c) if valid else None)
        counts = Counter(keys)
        rows, index = [], {}
        for f, r, key in zip(forecasts, observations, keys, strict=True):
            if key is None or counts[key] != 1:
                status, reason = "ABSTAIN", "unsupported or repeated input"
            else:
                status, reason = _status(f["claims"], lines, r)
            rows.append(dict(id=f["id"], status=status, reason=reason))
            index[f["id"]] = status, f["call"]["function"]
        if (
            type(witness) is type(control) is int
            and witness in index
            and control in index
            and index[witness][0] == "DISCREPANCY"
            and index[control] == ("MATCH", index[witness][1])
        ):
            return dict(
                decision="SUPPORTED", reason="distinct same-function control matched", rows=rows
            )
        return dict(
            decision="ABSTAIN", reason="no supported discrepancy and control pair", rows=rows
        )
    except (TypeError, ValueError, SyntaxError, OverflowError, RecursionError):
        return stop("invalid evidence or batch drift")
