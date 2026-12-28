"""Bounded proposals from observed literals. No claim of domain validity."""

from collections import deque
from itertools import product
from random import Random


def propose(inputs, seed, limit):
    """Return fresh arguments only. Invalid or exhausted input gives no proposals."""
    if (
        type(seed) is not int
        or not 0 <= seed < 2**31
        or type(limit) is not int
        or not 0 < limit <= 32
        or type(inputs) is not list
        or not 1 <= len(inputs) <= 8
    ):
        return []
    kind = type(inputs[0])
    if kind not in (int, str, list) or any(type(v) is not kind for v in inputs):
        return []
    rng = Random(seed)
    out = []
    if kind is int:
        low = min(inputs)
        width = max(inputs) - low + 1
        start = rng.randrange(width)
        for i in range(min(width, limit + len(inputs))):
            value = low + (start + i) % width
            if value not in inputs:
                out.append(value)
                if len(out) == limit:
                    break
        return out

    if any(len(v) > 40 for v in inputs):
        return []
    if kind is list:
        types = {type(a) for v in inputs for a in v}
        if len(types) > 1 or not types <= {int, str}:
            return []
    atoms = sorted({a for v in inputs for a in v})
    sizes = sorted(set(map(len, inputs)))
    rng.shuffle(atoms)
    rng.shuffle(sizes)
    pools = deque(product(atoms, repeat=n) for n in sizes)
    while pools and len(out) < limit:
        pool = pools.popleft()
        item = next(pool, None)
        if item is None:
            continue
        pools.append(pool)
        value = "".join(item) if kind is str else list(item)
        if value not in inputs:
            out.append(value)
    return out
