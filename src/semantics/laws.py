"""Finite hypotheses over complete integer score panels. Normative examples only."""

_RULES = ("all", "max", "min", "unique_max", "unique_min")


def _issue(scores):
    if (
        type(scores) is not dict
        or not 2 <= len(scores) <= 5
        or any(type(k) is not str or not k.strip() for k in scores)
        or any(v is not None and type(v) is not int for v in scores.values())
    ):
        return "invalid panel"
    return "missing measurement" if None in scores.values() else ""


def _allowed(rule, scores):
    if rule == "all":
        return sorted(scores)
    best = (max if rule.endswith("max") else min)(scores.values())
    winners = sorted(k for k, v in scores.items() if v == best)
    return [] if rule.startswith("unique_") and len(winners) > 1 else winners


def _fit(examples):
    if type(examples) is not list or not examples:
        return [], "no usable documentation"
    surviving = list(_RULES)
    for row in examples:
        if (
            type(row) is not dict
            or any(type(k) is not str for k in row)
            or row.keys() != {"scores", "candidate", "accepted"}
            or _issue(row["scores"])
            or type(row["candidate"]) is not str
            or row["candidate"] not in row["scores"]
            or type(row["accepted"]) is not bool
        ):
            return [], "invalid or incomplete documentation"
        surviving = [
            rule
            for rule in surviving
            if (row["candidate"] in _allowed(rule, row["scores"])) == row["accepted"]
        ]
    return surviving, "" if surviving else "contradiction or outside class"


def infer(examples, scores):
    """An empty eligible list is a unanimous empty set. None means abstention."""
    rules, reason = _fit(examples)
    reason = reason or _issue(scores)
    eligible = None
    if not reason:
        sets = {tuple(_allowed(rule, scores)) for rule in rules}
        if len(sets) == 1:
            eligible = list(sets.pop())
            reason = "agreement on this panel within supplied class only"
        else:
            reason = "surviving rules disagree"
    return dict(eligible=eligible, hypotheses=rules, uncertainty=reason)


def distinguish(examples, panels):
    """Return a maximally balanced split for a possible trusted documentation query."""
    rules, _ = _fit(examples)
    if len(rules) < 2 or type(panels) is not list:
        return None
    answer, best = None, 0
    for index, scores in enumerate(panels):
        if _issue(scores):
            continue
        allowed = [_allowed(rule, scores) for rule in rules]
        for candidate in scores:
            yes = sum(candidate in group for group in allowed)
            split = min(yes, len(rules) - yes)
            if split > best:
                best = split
                answer = dict(index=index, candidate=candidate)
    return answer
