"""Exposed Bit only. Signed reporting is an artificial additional convention."""

from itertools import product
from . import patch
from .metrics import score
from behavior.toy import Bit, Alternative, Drop
from behavior.core import observe

OLD = {(1,): (0,), (0, 1): (-1, 1)}
EXTRA = ((1, 1, 1, 1, 1), (1, 1, 1, 0, 1), (0, 1, 1, 0, 1))


def read(cls, w):
    return int(observe(cls, tuple(("flip",) if x == 0 else ("read",) for x in w))[-1])


def positive(w):
    return read(Bit, w)


def negative(w):
    return -read(Alternative, w)


def fault(w):
    return read(Drop, w)


def discovery():
    words = [t + (1,) for n in range(4) for t in product((0, 1), repeat=n)]
    guesses = {w: (-1, 1) if positive(w) else (0,) for w in words}
    frozen = patch.freeze(OLD, guesses)
    return frozen, {w: fault(w) for w in words}


def parity(w):
    return (-1, 1) if w.count(0) % 2 else (0,)


def adjudicate(
    proposal,
    *,
    old=OLD,
    target=fault,
    alternatives=(positive, negative),
    reference=parity,
    regressions=EXTRA,
):
    return patch.verify(
        old,
        proposal,
        target=target,
        alternatives=alternatives,
        reference=reference,
        regressions=regressions,
    )


def demo():
    frozen, seen = discovery()
    p = patch.propose(frozen, seen)
    result = adjudicate(p)
    pop, forecasts, truth = [], [], []
    for key, w in [("W", p.word), ("C", p.control)]:
        pop.append(dict(id=key, task="bit", variant="drop", word=list(w), value=seen[w]))
        forecasts.append(
            dict(id=key, expected=list(dict(frozen[1])[w]), control="C" if key == "W" else None)
        )
        truth.append(dict(id=key, first=list(parity(w)), second=[-1, 1] if negative(w) else [0]))
    pair = score(pop, forecasts, truth)

    # Evaluate every row, including those after a failure.
    def passes(suite, raw=False):
        functions = (fault, positive, (lambda w: read(Alternative, w)) if raw else negative)
        return [all([fn(w) in a for w, a in suite]) for fn in functions]

    single = frozen[0] + ((p.word, (1,)),)
    raw = tuple((w, (max(a),)) for w, a in single)
    return dict(
        verified=result,
        forecast_pair=pair,
        proposal=p._asdict(),
        baseline_passes=passes(frozen[0]),
        candidate_passes=passes(result["candidate"]),
        single_passes=passes(single),
        original_bit_single_passes=passes(raw, True),
        discovery=[dict(word=w, expected=a, observed=seen[w]) for w, a in frozen[1]],
    )
