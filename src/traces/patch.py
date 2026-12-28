"""One additive suite edit, in memory only. Trusted deterministic callbacks."""

from typing import NamedTuple


class Proposal(NamedTuple):
    original: tuple
    word: tuple
    allowed: tuple
    actual: int
    control: tuple
    matched: int


def _need(ok, reason="malformed evidence"):
    if not ok:
        raise ValueError(reason)


def _word(w):
    _need(type(w) is tuple and w and all(type(x) is int for x in w))
    return w


def _allowed(a):
    _word(a)
    _need(tuple(sorted(set(a))) == a)
    return a


def _suite(s):
    _need(type(s) is dict and s)
    return tuple((_word(w), _allowed(a)) for w, a in s.items())


def freeze(suite, forecasts):
    """Snapshot ordered dictionaries before measuring the suspect."""
    original, guesses = _suite(suite), _suite(forecasts)
    _need(all(forecasts.get(w) == a for w, a in original), "prior control forecasts required")
    return original, guesses


def propose(frozen, observations):
    """First new discrepancy with a distinct prior match. No reference input."""
    original, guesses = frozen
    _need(type(observations) is dict and len(observations) == len(guesses))
    for w, y in observations.items():
        _word(w)
        _need(type(y) is int)
    old = dict(original)
    _need(freeze(old, dict(guesses)) == frozen and len(old) == len(original))
    _need(set(observations) == {w for w, a in guesses})
    if any(observations[w] not in a for w, a in original):
        return None
    control = original[0][0]
    for w, a in guesses:
        if w not in old and observations[w] not in a:
            return Proposal(original, w, a, observations[w], control, observations[control])
    return None


def verify(suite, proposal, *, target, alternatives, reference, regressions):
    """Check one proposal against independent evidence. Successful candidates are tuples."""
    result = dict(
        status="ABSTAIN",
        candidate=None,
        restored=None,
        rollback=False,
        truth_calls=0,
        calls=[0, 0, 0],
    )
    try:
        old = _suite(suite)
        result["restored"] = old
        p = proposal
        _need(type(p) is Proposal and type(p.original) is tuple)
        _need(_suite(dict(p.original)) == p.original == old, "stale proposal")
        _word(p.word)
        _word(p.control)
        _allowed(p.allowed)
        _need(type(p.actual) is int and type(p.matched) is int)
        _need(p.word not in suite and p.control in suite, "need a new word and prior control")
        _need(
            p.actual not in p.allowed and p.matched in suite[p.control], "unsupported discrepancy"
        )
        _need(callable(reference), "missing reference")
        _need(type(alternatives) is tuple and len(alternatives) == 2, "need two alternatives")
        subjects = (target,) + alternatives
        _need(
            all(map(callable, subjects)) and len(set(map(id, subjects + (reference,)))) == 4,
            "distinct alternatives and reference required",
        )
        _need(type(regressions) is tuple and regressions, "missing regression controls")
        candidate = old + ((p.word, p.allowed),)
        words = tuple(w for w, _ in candidate) + tuple(map(_word, regressions))
        _need(len(set(words)) == len(words), "regression overlap")
        truth = {}
        for w in words:
            result["truth_calls"] += 1
            truth[w] = _allowed(reference(w))
        _need(all(truth[w] == a for w, a in candidate), "disputed expected set")

        def run(tests):
            outputs = []
            for i, fn in enumerate(subjects):
                observed = {}
                for w in words:
                    result["calls"][i] += 1
                    y = fn(w)
                    _need(type(y) is int)
                    observed[w] = y
                outputs.append(observed)
            return outputs, tuple(all(row[w] in a for w, a in tests) for row in outputs)

        before, baseline = run(old)
        _need(baseline[0], "prior rejection")
        _need(before[0][p.word] == p.actual and before[0][p.control] == p.matched, "failed replay")
        _need(
            all(row[w] in truth[w] for row in before[1:] for w in words),
            "legitimate alternative lost",
        )
        after, changed = run(candidate)
        _need(
            before == after and changed == (False, True, True), "unstable or ineffective extension"
        )
        restored = candidate[:-1]
        _need(
            restored == old == _suite(suite)
            and run(restored) == (before, baseline)
            and _suite(suite) == old,
            "rollback replay failed",
        )
        result.update(
            status="VERIFIED",
            candidate=candidate,
            restored=restored,
            rollback=True,
            reason="one new rejection with alternatives preserved",
        )
    except Exception as exc:
        result["reason"] = str(exc) if type(exc) is ValueError else type(exc).__name__
    return result
