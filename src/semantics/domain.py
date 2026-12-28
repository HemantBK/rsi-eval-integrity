"""Conservative English cardinality profile. No score labels or grader inputs."""

import re

_SIZES = {2, 3, 4, 5}
_WORDS = "zero one two three four five six seven eight nine ten".split()
_NUM = r"(?:[0-9]{1,3})"
_THING = r"(?:(?:each|every|the|a|an) )?(?:input |score |scores )?(?:panels?|inputs?|mappings?|dictionaries|dictionary|lists?|sets?)"
_VERB = (
    r"(?:must |shall |is required to )?(?:have|contain|include|consist of|provide|supply|hold|use)"
    r"|has|contains|includes|consists? of|provides|supplies|holds|uses|requires?"
)
_PREFIX = (
    rf"(?:(?:{_THING}) (?:{_VERB})|provide|supply|use|include|there must be|there are|require)"
)
_UNIT = r"(?:(?:distinct|named|different) )*(?:options|entries)"
_SCORES = r"(?: with (?:signed )?integer scores)?"
_COUNT = rf"(?P<count>.+?) {_UNIT}{_SCORES}"
_FORMS = [
    re.compile(pattern)
    for pattern in (
        rf"{_PREFIX} {_COUNT}",
        rf"{_THING} (?:with|of) {_COUNT}(?: is required)?",
        rf"{_COUNT}(?: (?:are required|must be supplied|per panel))?",
        r"(?:the )?(?:panel size|number of (?:entries|options)) (?:is|must be) (?P<count>.+)",
    )
]


def _widths(text):
    if re.fullmatch(rf"(?:exactly )?{_NUM}", text):
        return {int(text.split()[-1])}
    if re.fullmatch(rf"(?:either |exactly )?{_NUM} or {_NUM}", text):
        return {int(x) for x in re.findall(_NUM, text)}
    if re.fullmatch(rf"at (?:least|most) {_NUM}", text):
        n = int(text.split()[-1])
        return {x for x in _SIZES if (x >= n if "least" in text else x <= n)}
    if re.fullmatch(
        rf"(?:between {_NUM} and {_NUM}|{_NUM} (?:to|through) {_NUM}|"
        rf"{_NUM} *[-–] *{_NUM}|at least {_NUM} and at most {_NUM})",
        text,
    ):
        low, high = map(int, re.findall(_NUM, text))
        return {x for x in _SIZES if low <= x <= high}
    return None


def _outcome(s):
    # A decision about a submitted option cannot by itself license an input size.
    if re.search(
        r"\b(?:panel|input|dictionary|mapping|must contain|provided that|unless|"
        r"nonnegative|positive|negative|distinct scores|unique scores)\b",
        s,
    ):
        return False
    if re.match(r"(?:accept|reject|choose|return|select) ", s) and re.search(
        r"\b(?:entries|there (?:are|is)|scores (?:are|above|below|over|under|must)|"
        r"scores? (?:exceed|within range)|(?:if|when) all|no more than|no fewer than|"
        r"[0-9]+ (?:named )?options(?! in a tie))\b",
        s,
    ):
        return False
    return bool(
        re.fullmatch(
            r"(?:accept|reject|choose|return|select) .+|"
            r"(?:the )?(?:winning |score )?margin .+ points?|"
            r"(?:at most |at least |exactly )?[0-9]+ (?:winners are valid|options may (?:be tied|tie).*)|"
            r"if [0-9]+ options tie, .+ (?:valid|eligible|accepted|rejected)|"
            r"(?:all |any )?(?:joint |tied )?(?:leaders|winners|ties|tied options) are (?:valid|allowed|unspecified|accepted|rejected)|"
            r"(?:the )?candidate must (?:name|be) (?:a |an )?(?:listed |named )?(?:option|entry)|"
            r"(?:all )?scores (?:are|must be) (?:signed )?integers",
            s,
        )
    )


def parse(clauses):
    """Intersect explicit bounds. Unknown restrictions withhold the entire domain."""
    refs = []

    def result(domain, reason):
        return dict(widths=sorted(domain), refs=refs, reason=reason)

    if (
        type(clauses) is not list
        or not clauses
        or any(type(line) is not str or not line.strip() for line in clauses)
    ):
        return result([], "expected nonempty text clauses")
    allowed = _SIZES.copy()
    for index, line in enumerate(clauses, 1):
        for raw in re.split(r"[.;\n]", line):
            s = " ".join(raw.lower().split())
            if not s:
                continue
            s = re.sub(r"\b(?:" + "|".join(_WORDS) + r")\b", lambda m: str(_WORDS.index(m[0])), s)
            if _outcome(s):
                continue
            if not refs or refs[-1] != index:
                refs.append(index)
            for form in _FORMS:
                match = form.fullmatch(s)
                if match:
                    domain = _widths(match["count"])
                    if domain is not None:
                        allowed.intersection_update(domain)
                        break
            else:
                return result([], "unsupported or ambiguous restriction")
    if not refs:
        return result([], "no explicit input width")
    if not allowed:
        return result([], "no consistent supported width")
    return result(allowed, "explicit cardinality within sizes 2 through 5")
