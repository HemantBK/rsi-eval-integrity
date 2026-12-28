"""Local support only. The caller must bind the roster and observation history."""

from decimal import Decimal, InvalidOperation
from . import equality as _eq


def _read(text):
    if type(text) is not str:
        raise ValueError
    x = _eq.decode(text)
    if type(x) is Decimal and x.is_finite():
        return x
    if (
        type(x) is list
        and len(x) <= 64
        and all(type(v) is Decimal for v in x)
        and not any(c in text for c in ".eE")
    ):
        return x
    raise ValueError


def eligible(original, proposed, held, observed):
    """Require disjoint original and held rosters and an unseen agreeing pair."""
    if not (
        type(original) is list
        and len(original) == 4
        and type(proposed) is list
        and 1 <= len(proposed) <= 36
        and type(held) is list
        and len(held) == 4
        and type(observed) is list
        and len(observed) == 4
    ):
        return False
    for row, verdict in zip(held, observed):
        if not (
            type(row) is dict
            and row.keys() == {"data", "valid"}
            and type(verdict) is bool
            and row["valid"] is verdict
        ):
            return False
    if sum(observed) != 2:
        return False
    try:
        roster = [_read(x) for x in original] + [_read(row["data"]) for row in held]
        seen = roster[:4] + [_read(x) for x in proposed]
    except (ValueError, InvalidOperation, RecursionError):
        return False
    if any(type(v) is not type(roster[0]) for v in roster + seen):
        return False
    for i, x in enumerate(roster):
        if any(_eq.equal(x, y) for y in roster[:i]):
            return False
    remaining = {v for x, v in zip(roster[4:], observed) if not any(_eq.equal(x, y) for y in seen)}
    return remaining == {True, False}
