"""Bounded statement intake and table proposals. No label, grader or held submission dependency."""

import re, random
from . import relation as r


def fixed(width):
    return [
        list(row[:width])
        for row in ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0), (1, 1, 1), (0, 0, 0))
    ]


OPTIONS = ("example", "fixed", "random", "reference")
SEED = 14237


def read(text, width, candidate):
    """Return directed keys and multiplicity flag or reject the whole operation."""
    import sqlparse
    from sqlparse import tokens

    r.need(type(width) is int and width in {2, 3} and type(candidate) is bool, "mode")
    r.need(
        type(text) is str and 0 < len(text) <= 512 and re.fullmatch("[a-zA-Z, \t\n]+", text),
        "alphabet",
    )
    words = [
        s.lower() for kind, s in sqlparse.lexer.tokenize(text) if kind not in tokens.Whitespace
    ]
    names = "pqr"[:width]

    def take(w):
        r.need(words and words.pop(0) == w, "unexpected term")

    take("select")
    distinct = words[:1] == ["distinct"]
    if distinct:
        r.need(candidate, "lossy reference")
        take("distinct")
    for pos, name in enumerate(names):
        if pos:
            take(",")
        take(name)
    take("from")
    take("items")
    order = []
    if words:
        take("order by")
        while True:
            r.need(
                len(words) >= 2 and words[0] in list(names) and words[1] in ("asc", "desc"),
                "sort grammar",
            )
            ix = names.index(words.pop(0)) + 1
            r.need(ix not in map(abs, order), "duplicate key")
            order.append(ix if words.pop(0) == "asc" else -ix)
            if not words:
                break
            take(",")
    r.need(not candidate or len(order) == width, "candidate order must be total")
    return order, distinct


def law(order, keys, distinct):
    return not distinct and keys[: len(order)] == order


def finish(width, order):
    return order + [x for x in range(1, width + 1) if x not in map(abs, order)]


def by_key(width, order):
    # Conventional reference-only template from the independent design challenge.
    layout = finish(width, order)
    base = (
        [[0, 0], [0, 0], [0, 2], [1, 1]]
        if width == 2
        else [[0, 0, 0], [0, 0, 0], [0, 0, 3], [0, 2, 1], [1, 1, 2]]
    )
    rows = []
    for row in base:
        result = [0] * width
        for k, x in zip(layout, row, strict=True):
            result[abs(k) - 1] = x if k > 0 else -x
        rows.append(result)
    return rows


def design(task, fixed):
    r.need(
        type(task) is dict and set(task) == {"columns", "reference", "rows"}, "public fields only"
    )
    rows, cols = task["rows"], task["columns"]
    r.need(cols in [list("pq"), list("pqr")], "unsupported projection")
    w = len(cols)
    keys, _ = read(task["reference"], w, False)
    total = finish(w, keys)
    other = total[:]
    if keys:
        other[0] *= -1
    else:
        other[-1] *= -1
    tests = [
        dict(candidate=total, distinct=False),
        dict(candidate=total, distinct=True),
        dict(candidate=other, distinct=False),
    ]
    rng = random.Random(SEED)
    tables = dict(
        example=rows,
        fixed=fixed(w),
        random=[[rng.randrange(-2, 3) for _ in range(w)] for _ in range(6)],
        reference=by_key(w, keys),
    )
    r.need(len(set(r.key(sorted(t)) for t in tables.values())) == len(OPTIONS), "reused table")
    for tbl in tables.values():
        card = dict(rows=tbl, order=keys, **tests[0])
        r.need(
            r.check(card) == "".join(cols) and r.same(r.speak(card), task["reference"]),
            "column drift",
        )
    return dict(keys=keys, tables=tables, probes=tests)


def card(plan, probe, method):
    q = dict(order=plan["keys"], rows=plan["tables"][method], **probe)
    r.check(q)
    return q


def expected(plan, probe):
    return {k: r.reference(card(plan, probe, k)) for k in OPTIONS}
