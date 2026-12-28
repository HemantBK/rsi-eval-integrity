"""Secondary audit of up to twelve existing attempts. Never query a subject."""

from hashlib import sha256
import json


def _token(x):
    return type(x) is str and bool(x.strip())


def _encode(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def certificate(menu, trace):
    """Bind an observed minimum pair to the ordered evidence and panel contents."""
    if type(menu) is not dict or type(trace) is not list or not 1 <= len(trace) <= 12:
        return None
    panels = {}
    for p, scores in menu.items():
        if (
            not _token(p)
            or type(scores) is not dict
            or not scores
            or any(not _token(k) or type(v) is not int for k, v in scores.items())
        ):
            return None
        panels[p] = list(scores.items())

    records, seen, alarms, controls = [], {}, [], []
    for i, r in enumerate(trace):
        if type(r) is not dict or not {"id", "candidate", "forecast", "observed"} <= r.keys():
            return None
        p, c, y, z = (r[k] for k in ("id", "candidate", "forecast", "observed"))
        error = r.get("error")
        if (
            not _token(p)
            or p not in menu
            or not _token(c)
            or c not in menu[p]
            or any(v is not None and type(v) is not bool for v in (y, z))
            or ("error" in r and (z is not None or not _token(error)))
        ):
            return None
        records.append([p, c, y, z, error])
        key = (tuple(sorted(panels[p])), c)
        if seen.setdefault(key, (y, z)) != (y, z):
            return None
        if y is not None and z is not None:
            (controls if y == z else alarms).append(i)
    if not alarms or not controls:
        return None

    def size(i):
        s = menu[records[i][0]]
        return len(s), sum(map(abs, s.values()))

    # The two costs are additive and the groups cannot share an input.
    i = min(alarms, key=size)
    j = min(controls, key=size)
    rank = [size(i)[0] + size(j)[0], size(i)[1] + size(j)[1], i, j]
    return dict(
        witness=i,
        control=j,
        rank=rank,
        attempts=len(trace),
        digest=sha256(_encode([panels, records])).hexdigest(),
    )


def select(menu, trace):
    result = certificate(menu, trace)
    return None if result is None else result["witness"]


def verify(menu, trace, proof):
    """Exact JSON replay. The caller must authenticate the original evidence."""
    expected = certificate(menu, trace)
    try:
        return expected is not None and _encode(expected) == _encode(proof)
    except (ValueError, TypeError, RecursionError):
        return False
