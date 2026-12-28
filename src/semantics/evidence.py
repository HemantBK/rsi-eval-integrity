"""Nominate one-based English clause references only. No inference about values."""

import re

_QUOTED = re.compile(r""""[^"]*"|“[^”]*”|‘[^’]*’|(?<!\w)'[^']*'(?!\w)|`[^`]*`""")
_ADVICE = re.compile(
    r"\b(?:non[- ]?binding|advice|advisory|recommend(?:ed|ation)?|should|prefer(?:red)?)\b"
)
_UNKNOWN = re.compile(
    r"\b(?:unspecified|undefined|not (?:defined|specified)|"
    r"no (?:result|output|outcome|behaviou?r) is (?:specified|defined))\b"
)
_CHOICE = re.compile(
    r"\b(?:(?:return|choose|select|emit|yield) (?:either )?|"
    r"(?:output|outcome|result|return value) (?:must be|may be|can be|is) (?:either )?)"
    r"\S.+?\bor\s+\S|\beither .+? or .+? (?:is|are) (?:permitted|allowed|valid|acceptable)\b"
)


def classify(clauses):
    if (
        type(clauses) is not list
        or not clauses
        or any(type(s) is not str or not s.strip() for s in clauses)
    ):
        raise ValueError("expected a nonempty list of nonblank strings")
    result = dict(choice=[], unknown=[], advice=[])
    for number, clause in enumerate(clauses, 1):
        found = set()
        for sentence in re.split(r"[.;!?\n]", _QUOTED.sub(" ", clause.lower())):
            s = " ".join(sentence.split())
            if re.search(r"\b(?:never|neither|cannot|not(?! (?:defined|specified)\b))\b", s):
                continue
            if _ADVICE.search(s):
                found.add("advice")
            elif _UNKNOWN.search(s):
                found.add("unknown")
            elif _CHOICE.search(s):
                found.add("choice")
        for k in found:
            result[k].append(number)
    return result
