"""One three-row integer table for the signed-order multiset contract."""


def make(width, required, candidate, distinct):
    """Return a fresh table or abstain with None outside the bounded language."""
    if type(width) is not int or width not in (2, 3) or type(distinct) is not bool:
        return None
    for keys in (required, candidate):
        if type(keys) is not list or len(keys) > width:
            return None
        if any(type(k) is not int or not -width <= k <= width or k == 0 for k in keys):
            return None
        if len(set(map(abs, keys))) != len(keys):
            return None
    if len(candidate) != width:
        return None

    zero = [0] * width
    other = zero.copy()
    for a, b in zip(required, candidate):
        if a != b:
            # Tie all earlier keys. The two writes agree for opposite signs on one key.
            other[abs(a) - 1] = 1 if a > 0 else -1
            other[abs(b) - 1] = -1 if b > 0 else 1
            break
    else:
        other[abs(candidate[-1]) - 1] = 1
    # Multiplicity is obligatory regardless of whether a candidate preserves it.
    return [zero, other, zero.copy()]
