"""Finite SQLite surface variants. No SQL engine, feedback or source execution."""

import re
from random import Random

# Conservative SQLite vocabulary. Boolean constants are also withheld.
_RESERVED = set(
    """
abort action add after all alter analyze and as asc attach autoincrement before begin
between by cascade case cast check collate column commit conflict constraint create cross
current current_date current_time current_timestamp database default deferrable deferred
delete desc detach distinct do drop each else end escape except exclude exclusive exists
explain fail filter first following for foreign from full generated glob group groups having
if ignore immediate in index indexed initially inner insert instead intersect into is isnull
join key last left like limit match materialized natural no not nothing notnull null nulls
of offset on or order others outer over partition plan pragma preceding primary query raise
range recursive references regexp reindex release rename replace restrict returning right
rollback row rows savepoint select set table temp temporary then ties to transaction trigger
unbounded union unique update using vacuum values view virtual when where window with without
true false always
""".split()
)
_WORDS = {"select", "from", "order", "by", "asc", "desc"}
_ID = r"[a-z]{1,16}"
_TERM = _ID + r" (?i:asc|desc)"
_FORM = re.compile(
    rf"(?i:select) ({_ID}(?:, {_ID}){{0,2}}) (?i:from) ({_ID})"
    rf"(?: (?i:order by) ({_TERM}(?:, {_TERM}){{0,2}}))?",
    re.ASCII,
)


def propose(text, seed, limit=12):
    if (
        type(text) is not str
        or len(text) > 512
        or type(seed) is not int
        or not 0 <= seed < 2**31
        or type(limit) is not int
        or limit <= 0
    ):
        return []
    m = _FORM.fullmatch(text)
    if not m:
        return []
    cols = m[1].split(", ")
    terms = [s.split()[0] for s in m[3].split(", ")] if m[3] else []
    if (
        _RESERVED.intersection(cols + [m[2]])
        or len(set(cols)) != len(cols)
        or len(set(terms)) != len(terms)
        or not set(terms) <= set(cols)
    ):
        return []

    rng = Random(seed)
    words = text.split(" ")
    gaps = len(words) - 1
    seen = {text}
    out = []

    def emit(family, change, seps):
        parts = []
        for word, sep in zip(words, seps + [""]):
            parts.extend((change(word) if word.rstrip(",").lower() in _WORDS else word, sep))
        q = "".join(parts)
        if len(q) <= 512 and q not in seen:
            seen.add(q)
            out.append((family, q))

    def alternate(word):
        return "".join(c.lower() if i % 2 else c.upper() for i, c in enumerate(word))

    changes = [str.swapcase, str.capitalize, alternate]
    spaces = ["  ", "\t", "\n"]
    for change in changes:
        emit("case", change, [" "] * gaps)
    for sep in spaces:
        emit("uniform", str, [sep] * gaps)
    for j, sep in zip(rng.sample(range(gaps), 3), spaces):
        local = [" "] * gaps
        local[j] = sep
        emit("local", str, local)
    for change in changes:
        emit("mixed", change, [rng.choice(spaces) for _ in range(gaps)])
    return out[: min(limit, 12)]
