"""Propose widths only for the public score-map contract. No subject execution."""

import ast, doctest, re
from . import domain
from investigator.baseline import literal

# Leave all other prose to the cardinality parser, except its open-ended outcome
# prefixes. Those could hide restrictions such as "Reject repeated scores".
_OUTPUT = re.compile(
    r"(?:choose|select|accept|reject) (?:the |an? )?(?:option|candidate) with the (?:highest|lowest) score|"
    r"return (?:true|false) (?:if|when) the candidate has the (?:highest|lowest) score|"
    r"(?:each|every) (?:named )?option has a signed integer score|"
    r"(?:the )?(?:mapping|dictionary) maps (?:option )?names to signed integers"
)


def _clause(s):
    s = " ".join(s.lower().split())
    if _OUTPUT.fullmatch(s):
        return ""
    if re.fullmatch(r"(?:the )?(?:winning |score )?margin (?:is |must be )?[0-9]+ points?", s):
        return ""
    if re.search(r"\bmargin\b|\boptions may (?:tie|be tied)", s):
        raise ValueError("unresolved margin or tie restrictions")
    if re.match(r"(?:accept|reject|choose|return|select|if)\b", s):
        raise ValueError("unresolved condition")
    s = re.sub(r"\b(?:score map|ballot|roster)\b", "mapping", s)
    s = re.sub(r"\b(?:alternatives|candidates|option names)\b", "options", s)
    s = re.sub(r"\bprecisely\b", "exactly", s)
    s = re.sub(r"\b(?:a minimum of|no fewer than)\b", "at least", s)
    return re.sub(r"\b(?:a maximum of|no more than)\b", "at most", s)


def _need(ok):
    if not ok:
        raise ValueError("unsupported or conflicting evidence")


def _key(scores, candidate, accepted):
    _need(
        type(scores) is dict
        and type(candidate) is str
        and candidate in scores
        and type(accepted) is bool
        and 2 <= len(scores) <= 5
        and all(type(k) is str and k.strip() and type(v) is int for k, v in scores.items())
    )
    return (tuple(sorted(scores.items())), candidate), accepted


def _read(info, text):
    _need(
        type(info) is dict
        and info.get("status") == "supported"
        and info["arguments"] in (["scores", "candidate"], ["candidate", "scores"])
        and type(info["clauses"]) is list
        and type(info["examples"]) is list
        and type(text) is str
        and len(text) <= 64000
    )
    seen = {}
    for r in info["examples"]:
        key, answer = _key(r["scores"], r["candidate"], r["accepted"])
        _need(seen.setdefault(key, answer) == answer)
    clauses = list(info["clauses"])
    parts = doctest.DocTestParser().parse(text)
    _need(text.count(">>>") == sum(isinstance(p, doctest.Example) for p in parts))
    for p in parts:
        if isinstance(p, str):
            clauses.append(p)
            continue
        call = ast.parse(p.source.strip(), mode="eval").body
        _need(
            isinstance(call, ast.Call)
            and isinstance(call.func, ast.Name)
            and call.func.id == info["function"]
            and p.want.strip() in ("True", "False")
        )
        x, y = [literal(a) for a in call.args + [k.value for k in call.keywords]]
        scores, candidate = (x, y) if type(x) is dict else (y, x)
        key, answer = _key(scores, candidate, p.want.strip() == "True")
        _need(seen.get(key) is answer)
    lines = [_clause(s) for c in clauses for s in re.split(r"[.;\n]", c) if s.strip()]
    return [s for s in lines if s], {len(keys) for keys, _ in seen}


def sample(interface, documentation):
    """Use inspect_contract's output and the same complete public prose."""
    try:
        clauses, observed = _read(interface, documentation)
        result = domain.parse(clauses)
        if result["widths"] and not observed.issubset(result["widths"]):
            return dict(widths=[], basis="abstain", reason="example outside stated widths")
        return dict(
            widths=result["widths"],
            basis="explicit prose" if result["widths"] else "abstain",
            reason=result["reason"],
        )
    except (KeyError, TypeError, SyntaxError, ValueError, OverflowError, RecursionError):
        return dict(
            widths=[], basis="abstain", reason="unsupported condition or inconsistent evidence"
        )
