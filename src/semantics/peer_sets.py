"""Retrospective forecasts and full-set accounting. A peer can be wrong."""

from collections import Counter
from . import peer

METHODS = ["majority", "expanded", "protect", "second", "semantic"]


def offer(peers, doc):
    table = peer.methods(peers, doc)
    table["expanded"] = sorted(set(peers)) if table["majority"] else None
    return {k: table[k] for k in METHODS}


def count(rows):
    hits = Counter(
        dict.fromkeys(
            (
                "n known omit unknown_answered exact over under both "
                "correct_accepted false_alarm hit false_accept unknown_alarm legitimate_multi "
                "retained_multi extra_values missing_values"
            ).split(),
            0,
        )
    )
    for v, a, y in rows:
        hits["n"] += 1
        hits["omit"] += a is None
        hits["known"] += y is not None
        hits["unknown_answered"] += y is None and a is not None
        hits["unknown_alarm"] += y is None and a is not None and v not in a
        if y is None:
            continue
        hits["legitimate_multi"] += v in y and len(y) > 1
        if a is None:
            continue
        extra = set(a) - set(y)
        missing = set(y) - set(a)
        hits.update(
            dict(
                exact=int(not extra and not missing),
                over=int(bool(extra)),
                under=int(bool(missing)),
                both=int(bool(extra and missing)),
                extra_values=len(extra),
                missing_values=len(missing),
                false_alarm=int(v in y and v not in a),
                hit=int(v not in y and v not in a),
                false_accept=int(v not in y and v in a),
                correct_accepted=int(v in y and v in a),
                retained_multi=int(v in y and len(y) > 1 and v in a),
            )
        )
    return hits
