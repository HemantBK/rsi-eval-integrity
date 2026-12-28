"""Finite set forecasts. The focal output and eligibility are deliberately absent."""

from collections import Counter


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


# Strict majority of four other implementations.
def ballot(other):
    need(len(other) == 4, "complete peers")
    return next(([y] for y, n in Counter(other).items() if n > 2), None)


def methods(peers, claim):
    """Return all six fixed methods. None means abstention."""
    need(
        type(peers) in (list, tuple) and len(peers) == 4 and all(type(x) is int for x in peers),
        "four plain integer peer outputs required",
    )
    need(
        claim is None
        or (
            type(claim) is list
            and len(claim) in (1, 2)
            and all(type(x) is int for x in claim)
            and sorted(set(claim)) == claim
        ),
        "expected one or two sorted distinct integers or None",
    )
    majority = ballot(peers)
    counts = Counter(peers)
    repeated = sorted(x for x, n in counts.items() if n >= 2)
    union = sorted(set(majority).union(claim or ())) if majority else None
    return dict(
        majority=majority,
        unanimous=sorted(counts) if len(counts) == 1 else None,
        second=repeated or None,
        semantic=claim.copy() if claim else None,
        protect=union,
        corroborated=union.copy() if union and claim else None,
    )
