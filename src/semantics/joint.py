"""Finite contradiction witnesses. Scope and policy fixedness must come from outside."""

from itertools import combinations


def audit(predictions, observed, fixed=False):
    """Shortest, then lexically earliest zero-based row list, or None on no proof."""
    if (
        type(fixed) is not bool
        or type(predictions) is not list
        or type(observed) is not list
        or not 1 <= len(predictions) == len(observed) <= 12
        or any(type(x) is not bool for x in observed)
        or any(
            type(row) is not list
            or not 1 <= len(row) <= 15
            or len(row) != len(predictions[0])
            or any(type(x) is not bool for x in row)
            for row in predictions
        )
    ):
        return None
    support = [
        {j for j, value in enumerate(row) if value == answer}
        for row, answer in zip(predictions, observed)
    ]
    for i, allowed in enumerate(support):
        if not allowed:
            return [i]
    if fixed and not set.intersection(*support):
        for size in range(2, len(support) + 1):
            for indices in combinations(range(len(support)), size):
                if not set.intersection(*(support[i] for i in indices)):
                    return list(indices)
    return None
