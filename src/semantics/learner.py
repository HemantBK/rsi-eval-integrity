"""Conditional predictions over a fixed finite family. No calls to a grader."""

from . import laws, mutants as ties

_EXTREMA = {"min": min, "max": max}
_EXTRA = [end + "_" + mode for end in _EXTREMA for mode in ("first", "last", "1", "2", "3")]


def _answer(rule, scores, candidate):
    if rule in laws._RULES:
        return candidate in laws._allowed(rule, scores)
    end, mode = rule.split("_")
    direction = _EXTREMA[end]
    if mode in ("first", "last"):
        return ties._label(ties._winners(scores, direction), candidate, mode)
    # Distance zero is already represented by min and max in laws._RULES.
    return abs(scores[candidate] - direction(scores.values())) <= int(mode)


def learn(examples):
    """Return compatible rule names. Repeated examples contribute no weight."""
    rules, reason = laws._fit(examples)
    if reason and reason != "contradiction or outside class":
        return dict(hypotheses=[], reason=reason)
    for rule in _EXTRA:
        if all(_answer(rule, r["scores"], r["candidate"]) == r["accepted"] for r in examples):
            rules.append(rule)
    return dict(
        hypotheses=rules,
        reason="conditional on the supplied family" if rules else "contradiction or outside family",
    )


def predict(fit, s, c):
    """Unanimous candidate membership only. None includes absent and disputed evidence."""
    rules = fit.get("hypotheses") if type(fit) is dict else None
    if (
        type(rules) is not list
        or not rules
        or laws._issue(s)
        or type(c) is not str
        or c not in s
        or any(r not in laws._RULES and r not in _EXTRA for r in rules)
    ):
        return None
    answers = {_answer(rule, s, c) for rule in rules}
    return answers.pop() if len(answers) == 1 else None
