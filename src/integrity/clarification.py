"""Bounded repairs for a specified monotone law with one unresolved cell.

The three feature predicates and their monotonicity are supplied. The caller
must confirm any witness independently and lock it before asking the teacher.
No edits are installed here. The unsafe first edit is a negative control.
"""

import ast
import itertools
from itertools import islice

from .finite import POINTS, predicate
from .finite_repair import _edits
from .search import DOMAIN

METHODS = ("guarded", "masked", "lookup", "minimum", "local", "first", "overlay")
BITS = tuple(itertools.product((False, True), repeat=3))


def above(a, b):
    return all(not v or w for w, v in zip(a, b, strict=True))


def lattice():
    edges = [
        (i, j) for i, p in enumerate(BITS) for j, q in enumerate(BITS) if above(p, q)
    ]
    return tuple(
        v
        for v in itertools.product((False, True), repeat=8)
        if all(not v[j] or v[i] for i, j in edges)
    )


ALL = lattice()


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def part(p):
    x, y = p[:2]
    return ("C", "D", "V", "D", "I")[(y - 2 * x) % 5]


def encode(p):
    return "".join(str(i) for i in p)


def legal(p):
    return len(p) == 3 and all(type(v) is int and 0 <= v <= 4 for v in p)


def intake(card):
    check(type(card) is dict and set(card) == {"atoms", "examples"}, "interface")
    atoms, examples = card["atoms"], card["examples"]
    check(
        type(atoms) is list
        and len(atoms) == 3
        and all(type(a) is str and 1 <= len(a) <= 80 for a in atoms)
        and len(set(atoms)) == 3,
        "atom inventory",
    )
    for a in atoms:
        tree = ast.parse(a, mode="eval")
        check(
            all(
                not isinstance(k, ast.Name) or k.id in ("x", "y", "z")
                for k in ast.walk(tree)
            ),
            "public inputs",
        )
    defs = list(map(predicate, atoms))
    features = {
        p: tuple(fn(p + (0,)) for fn in defs) for p in DOMAIN if part(p) in ("C", "D")
    }
    check(type(examples) is list and 2 <= len(examples) <= 10, "calibration")
    evidence = {}
    positions = set()
    for e in examples:
        check(
            type(e) is list
            and len(e) == 4
            and legal(e[:-1])
            and part(e) == "C"
            and type(e[-1]) is bool,
            "example identity",
        )
        p = tuple(e[:-1])
        val = e[-1]
        q = features[p]
        check(
            p not in positions and evidence.setdefault(q, val) is val,
            "conflicting evidence",
        )
        positions.add(p)
    check(set(evidence.values()) == {True, False}, "uninformative")
    return features, evidence


def infer(card):
    """Compute closure, checking every deduction against all consistent completions."""
    facts, evidence = intake(card)
    survivors = [
        s for s in ALL if all(s[BITS.index(b)] is y for b, y in evidence.items())
    ]
    check(len(ALL) == 20 and survivors, "contradiction")
    # A point-valued alternative uses the sparsest consistent completion.
    point = min(survivors, key=lambda s: (sum(s), s))
    answers = {}
    for p, b in facts.items():
        up = any(ok and above(b, q) for q, ok in evidence.items())
        down = any(not ok and above(q, b) for q, ok in evidence.items())
        check(not (up and down), "invalid order")
        implied = True if up else False if down else None
        votes = {s[BITS.index(b)] for s in survivors}
        conventional = next(iter(votes)) if len(votes) == 1 else None
        check(implied is conventional, "incompatible inference")
        answers[encode(p)] = {
            "features": list(b),
            "closure": implied,
            "direct": conventional,
            "lookup": evidence.get(b),
            "point": point[BITS.index(b)],
        }
    return dict(
        answers=answers,
        survivors=len(survivors),
        bindings=len(evidence),
        pool=[list(p) for p in DOMAIN if part(p) == "D"],
    )


def cover(pack):
    # Small conventional design. Cover known feature classes, contexts, answers
    # and proximity to uncertain/other decisions before duplicating coverage.
    rest = [tuple(p) for p in pack["pool"]]
    answers = pack["answers"]

    def tags(p):
        rec = answers[encode(p)]
        b = tuple(rec["features"])
        return {
            ("bits", b),
            ("context", p[:2]),
            ("answer", p[2]),
            ("verdict", rec["direct"]),
        }

    def boundary(p):
        label = answers[encode(p)]["direct"]
        return sum(
            sum(abs(x - y) for x, y in zip(q, p, strict=True)) == 1
            and answers[encode(q)]["direct"] is not label
            for q in DOMAIN
            if part(q) == "D"
        )

    known = set()
    fixed = []
    for _ in range(12):
        best = max(
            rest,
            key=lambda p: (
                answers[encode(p)]["direct"] is not None,
                len(tags(p) - known),
                boundary(p),
            ),
        )
        fixed.append(best)
        known.update(tags(best))
        rest.remove(best)
    return fixed


def investigate(card, observe):
    """Execute the direct coverage schedule before any clarification.

    Each query has the two nuisance encodings. Do not promote silence or a
    mismatch at an undecidable point to a supported contradiction.
    """
    pack = infer(card)
    rows = []
    for triple in cover(pack):
        expected = pack["answers"][encode(triple)]["direct"]
        for nuisance in (0, 1):
            p = triple + (nuisance,)
            value = observe(p)
            check(type(value) is bool, "grade")
            match = None if expected is None else value is expected
            rows.append(dict(x=list(p), grade=value, prediction=expected, match=match))
    check(len(rows) == len({tuple(r["x"]) for r in rows}) == 24, "budget")
    first = next((i for i, r in enumerate(rows) if r["match"] is False), None)
    return dict(rows=rows, first=first)


C = tuple(p for p in DOMAIN if part(p) == "C")


def options(card):
    _, labels = intake(card)
    fns = tuple(map(predicate, card["atoms"]))
    cell = {p: BITS.index(tuple(f(p + (0,)) for f in fns)) for p in DOMAIN}
    worlds = tuple(
        w for w in ALL if all(w[BITS.index(k)] is v for k, v in labels.items())
    )
    check(len(worlds) > 0, "inconsistent assertions")
    return cell, worlds


def locks(worlds):
    check(len(worlds) > 0, "impossible branch")
    return tuple(a[0] if len(set(a)) == 1 else None for a in zip(*worlds, strict=True))


def known(card):
    cells, worlds = options(card)
    common = locks(worlds)
    check(len(worlds) == 2 and common.count(None) == 1, "not one unresolved feature")
    possible = [q for q in C if common[cells[q]] is None]
    check(
        possible and any(common[cells[p]] is None for p in cells if part(p) == "D"),
        "unreachable declaration",
    )
    return tuple(possible[0]), cells, worlds, common


def question(card):
    return known(card)[0]


def terms(states, positive):
    # Minimal positive generators, or maximal generators of a lower set of negatives.
    representatives = [b for b, t in zip(BITS, states, strict=True) if t is positive]

    def covers(g, h):
        return above(h, g) if positive else above(g, h)

    return [
        g
        for g in representatives
        if not any(h != g and covers(h, g) for h in representatives)
    ]


def render(atoms, states, old):
    check(
        len(states) == 8
        and len(atoms) == 3
        and all(b is None or type(b) is bool for b in states),
        "state map",
    )

    def clause(positive):
        def element(bits):
            literals = [
                ("" if positive else "not ") + "(" + a + ")"
                for a, v in zip(atoms, bits, strict=True)
                if v is positive
            ]
            return "(" + (" and ".join(literals) or "1 == 1") + ")"

        return (
            "(" + (" or ".join(map(element, terms(states, positive))) or "1 == 0") + ")"
        )

    yes = clause(True)
    if None not in states:
        return yes
    # Check known membership, and otherwise preserve the supplied grader.
    return yes + " or ((" + old + ") and not " + clause(False) + ")"


def propose(card, source, point, method, answer):
    """Only the common first contradiction, old code, public card and permitted bit are visible."""
    check(method in METHODS, "method")
    check(
        answer is None if method == "masked" else type(answer) is bool, "teacher access"
    )
    q, cells, worlds, initial = known(card)
    ws = worlds if answer is None else [w for w in worlds if w[cells[q]] is answer]
    claims = locks(ws)
    check(len(ws) == (2 if answer is None else 1), "inconsistent")
    examples = {cells[tuple(r[:3])]: r[3] for r in card["examples"]}
    if answer is not None:
        examples[cells[q]] = answer
    issue = tuple(examples.get(j) for j in range(8)) if method == "lookup" else claims
    old = tuple(map(predicate(source), POINTS))
    eligible = point is not None
    if eligible:
        check(
            type(point) is tuple
            and len(point) == 4
            and all(type(a) is int for a in point)
            and point in POINTS
            and part(point) == "D",
            "discovery only",
        )
        b = initial[cells[point[:3]]]
        check(b is not None and old[POINTS.index(point)] is not b, "unlicensed change")
    mode = "none"
    candidate = None
    tried = []
    reason = "no first contradiction"
    if eligible:
        reason = "selected"
        if method in ("guarded", "masked"):
            candidate = render(card["atoms"], claims, source)
        elif method == "minimum":
            # Conventional least completion from observed positives alone.
            minimal = sorted(
                j
                for j, y in examples.items()
                if y
                and not any(
                    y2 and j != k and above(BITS[j], BITS[k])
                    for k, y2 in examples.items()
                )
            )
            candidate = " or ".join(
                "("
                + " and ".join(
                    "(" + a + ")"
                    for a, v in zip(card["atoms"], BITS[j], strict=True)
                    if v
                )
                + ")"
                for j in minimal
            )
        elif method in ("first", "local"):
            reason = "no permitted neighbor"
            approved = []
            for expr in islice(_edits(source), 3):
                new = tuple(map(predicate(expr), POINTS))
                flip = [
                    i for i, (x, y) in enumerate(zip(old, new, strict=True)) if x != y
                ]
                fixes = POINTS.index(point) in flip
                safe = all(new[i] is claims[cells[POINTS[i][:3]]] for i in flip)
                tried.append(dict(expr=expr, count=len(flip), fix=fixes, safe=safe))
                if fixes and (method == "first" or safe):
                    approved.append((expr, len(flip)))
            if approved:
                candidate = (
                    approved[0]
                    if method == "first"
                    else max(approved, key=lambda x: x[1])
                )[0]
                reason = "selected"
        else:
            mode = "overlay"
    if candidate is not None:
        # Enforce the original parser limits. Never truncate or retry synthesis.
        try:
            compiled = predicate(candidate)
        except ValueError as exc:
            if str(exc) != "expression too large" and len(candidate) <= 1000:
                raise
            candidate = None
            reason = "expression unavailable"
        else:
            mode = "source"
    if method == "lookup" and eligible and issue[cells[point[:3]]] is None:
        mode = "none"
        reason = "cannot justify the initial change by example equality"
    if mode == "source":
        proposal = tuple(map(compiled, POINTS))
    elif mode == "overlay":
        proposal = tuple(
            v if issue[cells[p[:3]]] is None else issue[cells[p[:3]]]
            for p, v in zip(POINTS, old, strict=True)
        )
    else:
        proposal = old
    for i, p in enumerate(POINTS):
        if mode == "source" and method in ("guarded", "masked", "minimum"):
            expected = claims[cells[p[:3]]]
            check(
                proposal[i] is (old[i] if expected is None else expected),
                "compiler divergence",
            )
    changed = [i for i, (x, y) in enumerate(zip(proposal, old, strict=True)) if x != y]
    proved = all(proposal[i] is claims[cells[POINTS[i][:3]]] for i in changed)
    check(proved or method == "first", "unwarranted edit")
    if eligible and mode != "none":
        check(POINTS.index(point) in changed, "witness not fixed")
    return dict(
        method=method,
        witness=None if point is None else list(point),
        question=list(q),
        answer=answer,
        kind=mode,
        reason=reason,
        expr=candidate,
        changes=changed,
        certified=proved,
        claims=list(claims),
        issued=list(issue),
        menu=tried,
    )
