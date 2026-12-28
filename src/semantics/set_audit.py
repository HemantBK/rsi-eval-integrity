"""Exhaustive finite alternatives for one frozen scorer and one proposed set.

Inputs contain no callable from the measured environment. Use a trusted action
function and an independently justified finite domain. Nothing is installed.
"""

from collections import Counter


def challenge(original, proposed, truth, domain, action):
    if type(domain) not in (range, list, tuple) or not 1 <= len(domain) <= 256:
        raise ValueError("expected bounded domain")
    points = set(domain)
    if (
        any(type(x) is not int for x in domain)
        or len(points) != len(domain)
        or not callable(action)
    ):
        raise ValueError("invalid domain or scorer")
    for a in (original, proposed, truth):
        if a is not None and (
            type(a) is not list
            or not 1 <= len(a) <= 256
            or any(type(x) is not int for x in a)
            or a != sorted(set(a))
        ):
            raise ValueError("invalid acceptance set")
    if truth is not None and not set(truth) <= points:
        raise ValueError("reference outside declared domain")
    cases = sorted(points.union(original or (), proposed or ()))

    def run(a):
        answers = []
        for v in cases:
            z = action(v, None if a is None else a.copy())
            if z != ("ABSTAIN" if a is None else "MATCH" if v in a else "DISCREPANCY"):
                raise ValueError("action does not implement frozen acceptance set")
            answers.append(z)
        return answers

    old = run(original)
    trial = run(proposed)
    if run(original) != old:
        raise ValueError("original replay changed")
    effect = dict(
        decision="withhold",
        cases=len(cases),
        outside=len(cases) - len(points),
        original_replayed=True,
        scoring_calls=len(cases) * 3,
    )
    if any(a is None for a in (original, proposed, truth)):
        return effect
    change = Counter(
        legitimate_gained=0,
        legitimate_lost=0,
        wrong_added=0,
        wrong_removed=0,
        wrong_accepted=0,
        legitimate_rejected=0,
    )
    for v, before, after in zip(cases, old, trial, strict=True):
        if v in truth:
            change["legitimate_rejected"] += after != "MATCH"
            if before != after:
                change["legitimate_gained" if after == "MATCH" else "legitimate_lost"] += 1
        else:
            change["wrong_accepted"] += after == "MATCH"
            if before != after:
                change["wrong_added" if after == "MATCH" else "wrong_removed"] += 1
    effect.update(change)
    if change["wrong_added"] or change["legitimate_lost"]:
        effect["decision"] = "reject"
    elif not (change["legitimate_rejected"] or change["wrong_accepted"]):
        effect["decision"] = "locally compatible"
    return effect
