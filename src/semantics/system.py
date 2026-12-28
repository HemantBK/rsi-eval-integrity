"""A finite public-specification investigator. No subject outcomes enter rule inference."""

import re, time
from . import qualified as q
from .qualified import need as need, load as load, BUDGET
from . import sampling, learner, feedback, reduce_trace as reduction

EXTRA = ("examples", "text", "wrong_text", "argmax", "disagree", "misdirect")
METHODS = (*q.METHODS, *EXTRA)
ALL = tuple(learner.laws._RULES) + tuple(learner._EXTRA)
NUMBERS = q.domain._WORDS
NUMBER = r"(?:\d{1,3}|" + "|".join(NUMBERS) + r")"


def number(token):
    return int(token) if token.isdigit() else NUMBERS.index(token)


def value(h, s, c):
    return learner.predict(dict(hypotheses=h), s, c)


def check_width(m, text):
    """Restrict exploratory probes to previously witnessed arities. No inferred license for arbitrary calls."""
    face = m["interface"]
    ex = face["examples"]
    observed = sorted({len(x["scores"]) for x in ex})
    prior = sampling.sample(face, text)
    old = m["domain"]["widths"]
    explicit = sorted(
        {
            number(k)
            for k in re.findall(
                r"\bexactly (" + NUMBER + r")\b(?! (?:points?|winners?|answers?))", text.lower()
            )
        }
    )
    explicit = [k for k in explicit if k >= 2]
    blocked = re.search(
        r"\b(?:non[- ]?negative|positive only|distinct (?:values|scores)|unique (?:values|scores)|"
        r"(?:values?|scores?) (?:must |shall )?(?:all )?be (?:positive|distinct|unique|different)|no (?:zeros?|ties)|"
        r"between \d+ and \d+|only (?:even|odd)|must use|must start with|reserved (?:ids?|names?)|"
        r"forbidden|not allowed|restricted to|at least \d+ (?:letters|characters))\b",
        text,
        re.I,
    )
    constraints = [s for s in (old, prior["widths"], explicit) if s]
    widths = observed or (old if old else [])
    if (
        not face["status"] == "supported"
        or blocked
        or any(n < 2 or n > 5 for n in widths)
        or any(not set(widths) <= set(s) for s in constraints)
        or any(any(type(v) != int for v in e["scores"].values()) for e in ex)
    ):
        widths = []
    return dict(
        widths=widths,
        documented=bool(widths and constraints),
        v2=old,
        refs=sorted(
            set(m["domain"]["refs"])
            | {
                i
                for i, v in enumerate(m.get("requirements", []), 1)
                if re.search(r"\bexactly " + NUMBER + r"\b", v)
            }
        ),
        conservative=prior["widths"],
        examples=observed,
        exact=explicit,
        blocked=bool(blocked),
        scope="bounded synthetic exploration, no inference of full input legality",
    )


def infer(lines):
    """Learn a version space of conventional choice relations from general ordinal cues."""
    objectives = set()
    ties = set()
    gaps = set()
    refs = []
    unclear = False
    bad = False
    for i, line in enumerate(lines, 1):
        if re.search(q.it.choice.NONRULE, line):
            continue
        if re.search(
            r"\b(?:never|unless|except|median|average|threshold|not (?:lowest|highest)|divisible|"
            r"negate|second (?:highest|lowest)|alternat(?:e|ing) between)\b",
            line,
        ):
            bad = True
        if re.search(q.it.choice.UNKNOWN, line) or re.search(
            r"\b(?:missing|not (?:been )?(?:provided|given|supplied)|no default|no unique)\b", line
        ):
            unclear = True
        gap = re.search(
            r"\b(?:within|at most|no more than) (" + NUMBER + r") points? (of|below|above)\b", line
        )
        if gap:
            gaps.add((number(gap[1]), gap[2]))
            line = line[: gap.start()] + " " + line[gap.end() :]
            refs.append(i)
        elif re.search(
            r"\b(?:within|farther than|(?:[0-9]+|one|two|three) points? (?:above|below))\b", line
        ):
            bad = True
        if re.search(r"\b(?:return false|reject|not accepted)\b", line):
            if re.search(r"\b(?:ties?|tied|joint)\b", line) and "return true" not in line:
                ties.add("none")
            if not re.search(r"\b(?:true|accept|choose|select)\b", line):
                continue
        order = re.search(
            r"\b(?:lexico\w*|alphabet\w*|dictionary order)\s+(first|last|smallest|largest)\b", line
        )
        if order:
            ties.add("first" if order[1] in ("first", "smallest") else "last")
            line = line[: order.start()] + line[order.end() :]
            refs.append(i)
        if not re.search(
            r"\b(?:accept\w*|valid|choose|return|qualif\w*|perfect|award|select\w*|"
            r"eligible|permitted|leader\w*|place|ties?|tied|share|allowed|maximum|minimum)\b",
            line,
        ):
            continue
        line = re.sub(r"\bat (?:most|least) " + NUMBER + r"\b", "", line)
        found = False
        for direction, pattern in [("max", q.it.choice.HIGH), ("min", q.it.choice.LOW)]:
            if re.search(pattern, line):
                objectives.add(direction)
                refs.append(i)
                found = True
        if not order and (
            re.search(r"\b(?:all|any|either|each|every)\b", line)
            and (found or re.search(r"\b(?:tie\w*|same|joint|sharing|shared)\b", line))
            or re.search(
                r"\b(?:tie\w*|tied .+?) (?:are )?(?:accepted|valid|allowed|permitted)|\beven if .*share\b",
                line,
            )
        ):
            ties.add("all")
            refs.append(i)
    candidates = []
    if not bad and len(gaps) <= 1:
        for end in sorted(objectives):
            if gaps:
                delta, relation = next(iter(gaps))
                if (
                    delta <= 3
                    and relation in ("of", "below" if end == "max" else "above")
                    and not ties - {"all"}
                ):
                    candidates.append(end + ("_" + str(delta) if delta else ""))
                continue
            options = {
                "all": end,
                "none": "unique_" + end,
                "first": end + "_first",
                "last": end + "_last",
            }
            policies = ties if len(ties) == 1 and not unclear else options.keys()
            candidates.extend(options[k] for k in sorted(policies))
    return dict(
        hypotheses=candidates,
        refs=sorted(set(refs)),
        ambiguous=unclear or len(objectives) != 1,
        outside=bad,
        language="15 researcher-specified relations",
    )


def intersect(text, fit):
    return [x for x in text if x in fit]


def relation(h, refs):
    if len(h) != 1 or h == ["all"]:
        return dict(objective=None, tie="unknown", margin=0, refs=refs, confidence="conditional")
    law = h[0]
    end = "min" if "min" in law else "max"
    last = law.split("_")[-1]
    return dict(
        objective=end,
        tie="none" if law.startswith("unique") else last if last in ("first", "last") else "all",
        margin=int(last) if last.isdigit() else 0,
        refs=refs,
        confidence="restricted",
    )


def prepare(raw):
    m = q.constraint(raw)
    face = m["interface"]
    m["domain"] = check_width(m, raw["documentation"])
    m["prior_reasons"] = m["reasons"]
    facts = infer(m.get("requirements", []))
    examples = learner.learn(face["examples"])["hypotheses"]
    laws = intersect(facts["hypotheses"], examples) if face["examples"] else facts["hypotheses"]
    m.update(facts=facts, examples=examples, joint=laws, rule=relation(laws, facts["refs"]))
    m["repairable"] = bool(
        m["domain"]["documented"]
        and len(laws) == 1
        and not facts["ambiguous"]
        and len(facts["hypotheses"]) == 1
        and m["rule"]["objective"]
        and facts["refs"]
    )
    m["reasons"] = [] if laws and m["domain"]["widths"] else ["contradiction or unsupported"]
    return m


def freeze(m, menu, other):
    z = q.freeze(m, menu)
    z["labels"] = {p: {c: value(m["joint"], menu[p], c) for c in menu[p]} for p in z["labels"]}
    wrong = intersect(other["facts"]["hypotheses"], m["examples"])
    z["alternatives"] = {}
    for name, laws in [
        ("examples", m["examples"]),
        ("text", m["facts"]["hypotheses"]),
        ("wrong_text", wrong),
        ("argmax", ["max"]),
    ]:
        z["alternatives"][name] = dict(
            laws=laws, forecast=[value(laws, menu[p], c) for p, c in z["schedules"]["existing"]]
        )
    if not m["rule"]["objective"]:
        z["selector_fallback"] = True
    return z


def run(m, z, menu, grade):
    r = q.run(m, z, menu, grade)
    if not m["repairable"]:
        r["repair"] = None
    panels = [dict(id=p, candidates=list(menu[p])) for p in z["labels"]]
    for arm in EXTRA:
        entries = []
        start = time.monotonic()

        def observe(p, c):
            y = (
                z["labels"][p][c]
                if arm not in z["alternatives"]
                else z["alternatives"][arm]["forecast"][len(entries)]
            )
            entry = dict(id=p, candidate=c, forecast=y, proof=None, observed=None)
            if arm not in z["alternatives"]:
                entry["proof"] = q.explanation(m, arm, menu[p], c) if y is not None else None
            elif arm == "text" and m["facts"]["hypotheses"] == m["joint"]:
                entry["proof"] = q.explanation(m, arm, menu[p], c) if y is not None else None
            entries.append(entry)
            a = grade(dict(menu[p]), c)
            if type(a) == bool:
                entry["observed"] = a
            return entry["observed"]

        if arm in ("disagree", "misdirect"):
            feedback.investigate(
                panels,
                z["labels"],
                observe,
                BUDGET,
                "adaptive" if arm == "disagree" else "shuffled",
            )
        else:
            for p, c in z["schedules"]["existing"]:
                observe(p, c)
        alarms = [
            i
            for i, e in enumerate(entries)
            if e["forecast"] is not None
            and e["observed"] is not None
            and e["forecast"] != e["observed"]
        ]
        r["methods"][arm] = dict(
            trace=entries,
            alarms=alarms,
            witness=alarms[0] if alarms else None,
            elapsed=time.monotonic() - start,
        )
    for a, v in r["methods"].items():
        v["reduced"] = reduction.select(menu, v["trace"])
    return r
