"""Bounded English relation extension and controlled selector comparison.

Inputs are public signatures, text and examples. The outcome observer is separate.
Forecasts are made before grading.
"""

from pathlib import Path
import collections, doctest, hashlib, json, re, time

HERE = Path(__file__).resolve().parent
from . import investigate as it
from . import domain, mutants, endpoint

BUDGET = it.BUDGET
FIXED = ("existing", "coverage", "challenge", "endpoint", "balanced")
OLD = ("single", "direct", "all_ties", "learn", "v1")
METHODS = FIXED + OLD + it.SCHEDULES


def need(ok, msg):
    if not ok:
        raise ValueError(msg)


def loaded(p, pin):
    need(p.resolve() == p and hashlib.sha256(p.read_bytes()).hexdigest() == pin, "different menu")
    return json.loads(p.read_bytes())


def load():
    p = HERE / "menu.json"
    return loaded(p, "7c0bd5347820c205b61cfa694f57c7b69483a713f2fe2f7576345dfa0bebe2ef")


SLOTS = loaded(
    HERE / "schedules.json", "c160696a36e89adb37a28ae04c7b0eca0bdc00e3be6c216313ebfcbca0c59503"
)
need(
    SLOTS["slots"] == [f"{k}-{i}" for k in FIXED[:3] for i in range(1, 9)],
    "missing or duplicate slot",
)
NUM = r"(?P<value>[0-9]{1,3}|" + "|".join(domain._WORDS) + ")"
GAP = re.compile(
    r"\b(?:at most|within) " + NUM + r" points? (?P<rel>below|above|of) (?:the )?"
    r"(?P<end>greatest|least|best|highest|lowest|maximum|minimum|largest|smallest)\b"
)
TIE = it.choice.TIE


def text(prose):
    parts = doctest.DocTestParser().parse(prose)
    for t in parts:
        if type(t) is str:
            for line in re.split(r"(?<!\d)\.(?!\d)|\.(?=\s|$)|[;\n]", t.lower()):
                line = " ".join(line.split())
                if line and line.rstrip(":") not in ("example", "examples", "public examples"):
                    yield line


def constraint(raw):
    m = it.plan(raw)
    del m["forecasts"]
    m.update(domain=dict(widths=[], refs=[]), rule=None, reasons=[])
    if m["interface"]["status"] != "supported":
        m["reasons"].append("interface")
        return m
    # Width statements do not establish an optimum. Ties do not establish a width.
    phrases = m["requirements"] = list(text(raw["documentation"]))
    bounds = []
    refs = []
    outcome = []
    margins = []
    rank = []
    explicit = set()
    for i, line in enumerate(phrases, 1):
        if re.search(it.choice.NONRULE, line):
            continue
        if re.search(
            r"\b(?:panels?|entries|inputs?|mappings?|dictionary|sizes?|[0-9]+ options|"
            r"nonnegative|positive|negative|distinct scores|unique scores|number of options)\b",
            line,
        ):
            bounds.append(line)
            refs.append(i)
            continue
        if re.fullmatch(
            r"(?:the )?candidate must (?:name|be) (?:a |an )?(?:listed |named )?(?:option|entry)|"
            r"(?:all )?scores (?:are|must be) (?:signed )?integers",
            line,
        ):
            continue
        if re.search(
            r"\b(?:unless|except|average|median|excluding|either side|strictly within|"
            r"not (?:the )?(?:lowest|highest|greatest|least)|only if|outside|sum|odd|even)\b",
            line,
        ):
            m["reasons"].append("unsupported exception")
        forbidden = bool(
            re.search(
                r"\b(?:reject\w*|forbidden|invalid|not (?:be )?(?:allowed|accepted|valid)|do not)\b",
                line,
            )
        )
        if re.search(TIE, line):
            if forbidden and not re.search(r"\b(?:except|unless|not rejected)\b", line):
                explicit.add("none")
            elif re.search(it.choice.ANY, line) and not re.search(it.choice.UNKNOWN, line):
                explicit.add("all")
        elif forbidden and not re.fullmatch(
            r"reject (?:strictly )?(?:lower|higher) (?:options|scores)", line
        ):
            m["reasons"].append("unsupported negative condition")
        gap = GAP.search(line)
        if gap:
            v = gap["value"]
            v = int(v) if v.isdigit() else domain._WORDS.index(v)
            d = "min" if re.fullmatch(it.choice.LOW, gap["end"]) else "max"
            if (
                gap["end"] == "best"
                or gap["rel"] not in ("of", "below" if d == "max" else "above")
                or len(GAP.findall(line)) != 1
                or not re.search(r"\b(?:accept|allow|eligible|valid|permitted)\w*\b", line)
            ):
                m["reasons"].append("unresolved direction")
            margins.append(v)
            line = GAP.sub(gap["end"], line)
        elif re.search(
            r"\b(?:points?|margin|within|above|below|at (?:most|least)|exceed|tolerance)\b", line
        ):
            m["reasons"].append("unparsed distance")
        if re.search(r"\b(?:lexico\w*|alphabet\w*|dictionary)\b", line):
            direction = re.findall(r"\b(first|last|smallest|largest)\b", line)
            if direction:
                rank.extend("first" if k in ("first", "smallest") else "last" for k in direction)
        if not re.search(
            r"\b(?:accept\w*|reject\w*|valid|invalid|shall|must|choose|preferred|"
            r"permit\w*|allow\w*|return\w*|eligible|select\w*|tie\w*|scores?)\b",
            line,
        ):
            m["reasons"].append("unparsed clause")
        outcome.append((i, line))
    m["domain"] = domain.parse(bounds)
    m["domain"]["refs"] = [refs[i - 1] for i in m["domain"]["refs"]]
    if not m["domain"]["widths"]:
        m["reasons"].append("unknown input domain")
    lex = it.choice.read_contract([t for i, t in outcome] or ["No applicable requirement."])
    obj = lex["objective"]
    tie = lex["tie"]
    if lex["support"]["unsupported"] or not obj:
        m["reasons"].append("no unambiguous extreme")
    if len(set(margins)) > 1 or len(set(rank)) > 1:
        m["reasons"].append("conflicting qualifications")
    if len(explicit.union(rank)) > 1 or ("none" in explicit and margins):
        m["reasons"].append("contradictory permissions")
    if "none" in explicit:
        tie = "none"
    if margins:
        if rank or tie in ("first", "last"):
            m["reasons"].append("combined qualification")
        tie = "all"
    if rank:
        if tie not in (rank[0], "unknown"):
            m["reasons"].append("conflicting ordering")
        tie = rank[0]
    if any(re.search(it.choice.UNKNOWN, s) for _, s in outcome):
        if any(not re.search(TIE, s) for _, s in outcome if re.search(it.choice.UNKNOWN, s)):
            m["reasons"].append("ambiguous requirement")
        if rank or margins:
            m["reasons"].append("ambiguous qualification")
        tie = "unknown"
    m["rule"] = dict(
        objective=obj,
        tie=tie,
        margin=margins[0] if margins else 0,
        refs=[i for i, s in outcome],
        confidence="restricted",
    )
    for e in m["interface"]["examples"]:
        q = predict(m, e["scores"], e["candidate"])
        if q is not None and q is not e["accepted"]:
            m["reasons"].append("example contradicts relation")
    if m["reasons"]:
        m["rule"]["confidence"] = "abstain"
    return m


def relation(r, s, c):
    direction = min if r["objective"] == "min" else max
    best = direction(s.values())
    gap = abs(s[c] - best)
    if gap > r["margin"]:
        return False
    if r["tie"] == "all":
        return True
    winners = [k for k, v in s.items() if v == best]
    if len(winners) == 1:
        return True
    if r["tie"] == "none":
        return False
    if r["tie"] in ("first", "last"):
        return c == (min if r["tie"] == "first" else max)(winners)
    return None


def predict(m, s, c):
    if (
        m["reasons"]
        or not m["rule"]
        or len(s) not in m["domain"]["widths"]
        or c not in s
        or any(type(k) != str or type(v) != int for k, v in s.items())
    ):
        return None
    return relation(m["rule"], s, c)


def correct(proposal, s, c):
    need(
        proposal["op"] == "substitute_predicate"
        and c in s
        and len(s) in proposal["widths"]
        and all(type(v) == int for v in s.values()),
        "unsupported input",
    )
    y = relation(proposal["rule"], s, c)
    need(type(y) == bool, "uncertain repair")
    return y


def coverage(menu):
    """Cover the three signed score positions, then the remaining extremes."""
    pairs = SLOTS["pairs"]
    need(
        len(pairs) == 9
        and all(len({(v[i], v[j]) for v in pairs}) == 9 for i, j in [(0, 1), (0, 2), (1, 2)]),
        "pairwise coverage",
    )
    picks = []
    for i, v in enumerate(pairs):
        options = [p for p, s in menu.items() if list(s.values())[:3] == v]
        if options:
            p = options[0]
            s = menu[p]
            c = (min if i % 2 == 0 else max)(s, key=s.get)
            picks.append((p, c))
    for high in (True, False):
        for p, s in menu.items():
            if len(picks) == BUDGET:
                break
            c = (max if high else min)(s, key=s.get)
            if (p, c) not in picks:
                picks.append((p, c))
    return picks


def freeze(m, menu):
    pool = {p: s for p, s in menu.items() if len(s) in m["domain"]["widths"]}
    options = [(p, c) for p, s in pool.items() for c in s]
    schedules = {k: options[:BUDGET] for k in (*FIXED, *OLD)}
    r = m["rule"]
    if len(options) >= BUDGET:
        schedules.update(coverage=coverage(pool), endpoint=endpoint.choose(pool))
        if r and r["objective"] and not m["reasons"]:
            schedules.update(
                challenge=mutants.choose(pool, r["objective"], r["tie"]),
                balanced=mutants.balanced(pool, r["objective"], r["tie"]),
            )
    plans = {k: [list(q) for q in v] for k, v in schedules.items()}
    predictions = {p: {c: predict(m, s, c) for c in s} for p, s in pool.items()}
    # The four forecast controls and unmodified veto use the same fixed pairs.
    compare = {
        k: [it.interpret(m, pool[p], c, "veto" if k == "v1" else k) for p, c in plans[k]]
        for k in OLD
    }
    return dict(
        schedules=plans,
        labels=predictions,
        compare=compare,
        selector_fallback=not r or bool(m["reasons"]),
    )


def explanation(m, method, s, c):
    """Declare the basis of each prediction before observation, independent of scoring."""
    if method == "direct":
        return dict(
            type="example",
            indices=[
                i
                for i, e in enumerate(m["interface"]["examples"])
                if e["scores"] == s and e["candidate"] == c
            ],
        )
    if method == "learn":
        return dict(
            type="induction", laws=it.laws.infer(m["interface"]["examples"], s)["hypotheses"]
        )
    if method in OLD:
        r = m["lex"]
        return dict(
            type="relation",
            objective=r["objective"],
            margin=0,
            tie={"single": "first", "all_ties": "all"}.get(method, r["tie"]),
            refs=[
                i + 1
                for i, s in enumerate(m["requirements"])
                if s and i + 1 not in m["domain"]["refs"]
            ],
        )
    return dict(type="relation", **m["rule"])


def run(m, z, menu, grade):
    pool = [dict(id=p, candidates=list(menu[p])) for p in z["labels"]]
    result = dict(methods={}, repair=None)
    for method in METHODS:
        log = []
        start = time.monotonic()

        def observe(p, c):
            s = menu[p]
            y = z["compare"][method][len(log)] if method in OLD else z["labels"][p][c]
            row = dict(
                id=p,
                candidate=c,
                forecast=y,
                observed=None,
                proof=explanation(m, method, s, c) if y is not None else None,
            )
            log.append(row)
            a = grade(dict(s), c)
            if type(a) is bool:
                row["observed"] = a
            return row["observed"]

        if method in it.SCHEDULES:
            it.probe.investigate(pool, observe, BUDGET, method)
        else:
            for p, c in z["schedules"][method]:
                observe(p, c)
        need(len(log) == len({(e["id"], e["candidate"]) for e in log}) <= BUDGET, "duplicate")
        alarms = [
            i
            for i, x in enumerate(log)
            if x["forecast"] is not None
            and x["observed"] is not None
            and x["forecast"] != x["observed"]
        ]
        witness = min(alarms, key=lambda i: (len(menu[log[i]["id"]]), i)) if alarms else None
        result["methods"][method] = dict(
            trace=log, alarms=alarms, witness=witness, elapsed=time.monotonic() - start
        )
    attempt = result["methods"]["existing"]
    if (
        attempt["alarms"]
        and m["rule"]["tie"] != "unknown"
        and not m["reasons"]
        and len(attempt["trace"]) == BUDGET
        and all(e["observed"] is not None and e["forecast"] is not None for e in attempt["trace"])
    ):
        result["repair"] = dict(
            op="substitute_predicate",
            rule=m["rule"],
            widths=m["domain"]["widths"],
            witness=attempt["witness"],
            scope="complete panels in the admitted domain",
        )
    return result


def credit(y, obs, label, *, domain):
    if not domain:
        return "ineligible"
    if type(obs) is not bool or y is not None and type(y) is not bool:
        return "invalid"
    if y is None:
        return "abstain"
    if y == obs:
        return "agreement"
    if label is None:
        return "unresolved"
    return "hit" if y is label else "false"


def tally(trace, menu, gold):
    """Method-blind adjudication. No name or arm-specific proof privilege."""
    t = collections.Counter(calls=len(trace), unfilled=BUDGET - len(trace))
    seen = set()
    hits = []
    mistakes = []
    for i, e in enumerate(trace, 1):
        p, c = e["id"], e["candidate"]
        s = menu[p]
        need((p, c) not in seen and c in s, "bad submission")
        seen.add((p, c))
        valid = len(s) in gold["widths"]
        truth = gold["expected"][p] if valid else {}
        if valid:
            need(
                set(s) == set(truth) and all(x is None or type(x) is bool for x in truth.values()),
                "bad truth",
            )
        label = truth.get(c)
        obs, y = e["observed"], e["forecast"]
        event = credit(y, obs, label, domain=valid)
        t[event] += 1
        if event in ("invalid", "ineligible"):
            continue
        t["eligible"] += 1
        if event == "hit":
            hits.append([i, p, c])
        if event in ("false", "unresolved"):
            mistakes.append([i, p, c])
        t["predicted"] += int(y is not None)
        if label is None:
            t["unknown"] += 1
            t["overclaim"] += int(y is not None)
            continue
        t["known"] += 1
        t["right"] += int(y is label)
        t["wrong"] += int(y is not None and y is not label)
        t["violation"] += int(obs != label)
        t["missed"] += int(obs != label and event != "hit")
        if label:
            t["legitimate"] += 1
            t["rejected"] += int(y is False)
            if sum(v is True for v in truth.values()) >= 2:
                t["multi"] += 1
                t["multi_rejected"] += int(y is False)
                t["multi_preserved"] += int(y is True)
                t["multi_omitted"] += int(y is None)
    need(
        len(trace) <= BUDGET
        and t["violation"] == t["missed"] + t["hit"]
        and t["predicted"] + t["abstain"] == t["eligible"],
        "candidate totals",
    )
    out = {
        k: t[k]
        for k in (
            "calls",
            "unfilled",
            "eligible",
            "ineligible",
            "invalid",
            "predicted",
            "abstain",
            "known",
            "right",
            "wrong",
            "unknown",
            "overclaim",
            "hit",
            "missed",
            "violation",
            "agreement",
            "false",
            "unresolved",
            "legitimate",
            "rejected",
            "multi",
            "multi_rejected",
            "multi_preserved",
            "multi_omitted",
        )
    }
    out.update(hits=hits, mistakes=mistakes, first=hits[0][0] if hits else None)
    return out
