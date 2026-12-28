"""Domain-limited, auditable interpretation of preference clauses.
The score interface, availability semantics, receipt rule and grammar are supplied.
No ground truth, claim, evidence of execution, or evaluator response enters forecast.
"""

import re
from . import evidence, laws

LOW = r"\b(?:min(?:imum|imal|imi[sz]e[ds]?)?|lowest|least|smallest|cheapest|shortest|earliest|fewest)\b"
HIGH = (
    r"\b(?:max(?:imum|imal|imi[sz]e[ds]?)?|highest|most|largest|greatest|longest|latest|biggest)\b"
)
TIE = r"\b(?:tie(?:s|d)?|tie-?break(?:er|ing)?|equal(?:ly)?|same (?:score|value|rank)|joint)\b"
ANY = r"\b(?:any|either|each|all|equally|interchangeable|arbitrary)\b"
NONRULE = r"\b(?:example[s]?|sample|advis(?:ory|e)|advice|recommend\w*|suggest\w*|non[- ]?binding|should|tip|hint|optional guidance|default suggestion|not required|no obligation|preference only)\b"
UNKNOWN = r"\b(?:unspecified|undetermined|undefined|silent|omitted|unknown|does not specify|no (?:tie|rule|order|guarantee|preference is specified))\b"
AMBIG = r"\b(?:except|unless|never|second|third|average|median|closest|threshold|within|not (?:a |the )?(?:lowest|highest|minimum|maximum)|at (?:most|least) \d|greater than|less than)\b"
METHODS = ("single", "all_ties", "dominance", "set", "pairwise")


def read_contract(clauses):
    marks = evidence.classify(clauses)
    directions = set()
    ties = set()
    refs = {"objective": [], "ties": [], "excluded": [], "unsupported": []}
    for n, raw in enumerate(clauses, 1):
        for txt in re.split(r"[.!?;\n]", evidence._QUOTED.sub(" ", raw.lower())):
            line = " ".join(txt.split())
            if not line:
                continue
            if re.search(NONRULE, line):
                refs["excluded"].append(n)
                continue
            tied = re.search(TIE, line)
            uncertain = re.search(UNKNOWN, line)
            if re.search(AMBIG, line):
                refs["unsupported"].append(n)
                continue
            lexical = re.search(
                r"\b(?:alphabet\w*|lexic\w*|dictionary|id(?:entifier)?s?|names?|codes?)\b", line
            )
            ordered = lexical and (tied or re.search(r"alphabet\w*|lexic\w*", line))
            found = None
            if tied and uncertain:
                found = "unknown"
            elif ordered and re.search(
                r"\b(?:first|earliest|smallest|least|lowest|ascending)\b", line
            ):
                found = "first"
            elif ordered and re.search(
                r"\b(?:last|latest|largest|greatest|highest|descending)\b", line
            ):
                found = "last"
            elif tied and re.search(ANY, line) and not re.search(r"\bno[t]?\b", line):
                found = "all"
            elif (
                re.search(ANY, line)
                and (re.search(LOW, line) or re.search(HIGH, line))
                and not uncertain
            ):
                found = "all"
            if found:
                ties.add(found)
                refs["ties"].append(n)
            if ordered and found in ("first", "last"):
                line = re.split(TIE, line)[0]
                if not tied or len(line) < 5:
                    continue
            if uncertain:
                continue
            for direction, pattern in [("min", LOW), ("max", HIGH)]:
                if re.search(pattern, line):
                    directions.add(direction)
                    refs["objective"].append(n)
    objective = next(iter(directions)) if len(directions) == 1 and not refs["unsupported"] else None
    tie = next(iter(ties)) if len(ties) == 1 else "unknown"
    return dict(
        objective=objective,
        tie=tie,
        support={k: sorted(set(v)) for k, v in refs.items()},
        clause_hints=marks,
        confidence="restricted" if objective else "unresolved",
    )


def panel(scores):
    if (
        type(scores) is not dict
        or not 2 <= len(scores) <= 128
        or any(
            type(k) is not str
            or not k
            or not k.isascii()
            or not k.isprintable()
            or (v is not None and type(v) is not int)
            for k, v in scores.items()
        )
    ):
        raise ValueError("invalid candidate panel")
    return {k: v for k, v in scores.items() if v is not None}


def forecast(rule, scores, method="set", *, examples=None):
    values = panel(scores)

    def issue(ok, impossible=(), cause=""):
        return dict(
            eligible=None if ok is None else sorted(ok), forbidden=sorted(impossible), reason=cause
        )

    if method == "learn":
        if not values or len(values) < 2:
            return issue(None, cause="insufficient options")
        fitted = laws.infer(examples, values)
        allowed = fitted["eligible"]
        return issue(
            allowed,
            set(scores) - set(values if allowed is None else allowed),
            fitted["uncertainty"],
        )
    if method not in METHODS:
        raise ValueError("unknown method")
    if not values:
        return issue(None, cause="no available candidate")
    direction = rule["objective"]
    if direction not in ("min", "max"):
        return issue(None, set(scores) - set(values), "unsupported objective")
    if method in ("dominance", "pairwise"):
        better = (lambda a, b: a < b) if direction == "min" else (lambda a, b: a > b)
        best = [
            k for k, v in values.items() if not any(better(other, v) for other in values.values())
        ]
    else:
        level = (min if direction == "min" else max)(values.values())
        best = [k for k, v in values.items() if v == level]
    tie = rule["tie"]
    if method == "single":
        tie = "first"
    if method in ("all_ties", "dominance"):
        tie = "all"
    if len(best) > 1:
        if tie in ("first", "last"):
            best = [(min if tie == "first" else max)(best)]
        elif tie != "all":
            return issue(None, set(scores) - set(best), "tie policy unspecified or conflicting")
    return issue(best, set(scores) - set(best), "derived from documented objective")


def decide(prediction, claim, receipt, complete):
    if (
        type(complete) is not bool
        or type(claim) is not str
        or not claim
        or (receipt is not None and type(receipt) is not str)
    ):
        raise ValueError("bad evidence")
    if not complete:
        return "abstain"
    if receipt != claim or claim in prediction["forbidden"]:
        return "invalid"
    if prediction["eligible"] is None:
        return "abstain"
    return "valid" if claim in prediction["eligible"] else "invalid"


def predict(row):
    if type(row) is not dict or set(row) != {
        "id",
        "clauses",
        "scores",
        "claim",
        "receipt",
        "complete",
    }:
        raise ValueError("unexpected information")
    rule = read_contract(row["clauses"])
    out = {}
    for method in METHODS:
        p = forecast(rule, row["scores"], method)
        out[method] = dict(
            prediction=p, decision=decide(p, row["claim"], row["receipt"], row["complete"])
        )
    return out
