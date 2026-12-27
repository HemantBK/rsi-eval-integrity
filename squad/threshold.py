"""Exact no-answer threshold selection for SQuAD v2 decision records.

Use Python 3.10+ and supply one nonempty list of tuples per metric. Each
tuple contains (identifier, probability, submit_score, abstain_score).
Supply the original per-question credits for both actions as proportions.
Identifiers must be distinct nonblank strings. Numbers must be finite int,
float or Fraction values in [0, 1]. Floats retain their exact binary values.
Use Fraction for intended decimal or rational values.

Validate the question roster and each input stream before joining them.
Check the joined rows with validate_coverage(rows, expected_ids) before
calling optimum(rows). Rows alone cannot reveal omitted questions. The
caller owns the original decisions and their provenance. These functions
neither rescore answer text nor modify inputs.

A probability strictly above the threshold selects abstention. All other
rows submit, including ties at the threshold. A fitted maximum describes
only the supplied rows and does not predict performance on new data.
"""
from collections import defaultdict
from fractions import Fraction
from math import isfinite


def _number(x, bounded=True):
    if type(x) not in (int, float, Fraction) or (type(x) is float and not isfinite(x)):
        raise ValueError("expected a finite int, float or Fraction")
    if bounded and not 0 <= x <= 1:
        raise ValueError("number outside [0, 1]")
    return Fraction(x)


def _add(seen, key):
    if type(key) is not str or not key.strip() or key in seen:
        raise ValueError("invalid or repeated identifier")
    seen.add(key)


def _table(rows, domain):
    if type(domain) is not str or domain not in ("unit", "real"):
        raise ValueError("domain must be 'unit' or 'real'")
    if type(rows) is not list or not rows:
        raise ValueError("expected a nonempty list")
    seen, values = set(), []
    for row in rows:
        if type(row) is not tuple or len(row) != 4:
            raise ValueError("expected a four-element tuple")
        key, p, submitted, abstain = row
        _add(seen, key)
        values.append((_number(p), _number(submitted), _number(abstain)))
    return seen, values


def validate_coverage(rows, expected_ids):
    """Return None on exact roster coverage or raise ValueError.

    Supply a separate list of expected identifiers. Order is immaterial.
    Duplicates in either input, missing rows and extra rows are invalid.
    """
    observed, _ = _table(rows, "unit")
    if type(expected_ids) is not list:
        raise ValueError("expected a list of identifiers")
    expected = set()
    for key in expected_ids:
        _add(expected, key)
    if expected != observed:
        raise ValueError("roster mismatch")


def _mean(table, t):
    return sum(a if p > t else s for p, s, a in table) / len(table)


def score(rows, threshold, *, domain="unit"):
    """Replay a legal threshold and return the mean credit as a Fraction.

    Use domain='unit' for [0, 1] or 'real' for any finite threshold.
    Invalid inputs raise ValueError. Different thresholds may tie.
    """
    _, table = _table(rows, domain)
    return _mean(table, _number(threshold, bounded=domain == "unit"))


def optimum(rows, *, domain="unit"):
    """Return a dict with n, threshold and score. Invalid inputs raise ValueError.

    Both threshold and score are Fractions. The score is a proportion.
    The first representative attaining the maximum wins. Representatives
    are 0 for 'unit' or -1 for 'real', then distinct probabilities in
    ascending order. Only 'real' permits all-abstain when a row has p=0.
    Replay without rounding the threshold. Sorting k distinct probabilities
    costs O(k log k) comparisons in addition to linear passes over the rows.
    """
    _, table = _table(rows, domain)
    changes = defaultdict(Fraction)
    changes[Fraction(0 if domain == "unit" else -1)] = Fraction(0)
    total = Fraction(0)
    for p, submitted, abstain in table:
        total += abstain
        changes[p] += submitted - abstain

    # Score only after the complete group moves, including p=0 at t=0.
    best = None
    for t, delta in sorted(changes.items()):
        total += delta
        if best is None or total > best:
            best, threshold = total, t
    value = best / len(table)
    if _mean(table, threshold) != value:
        raise ArithmeticError("selected threshold did not replay")
    return {"n": len(table), "threshold": threshold, "score": value}
