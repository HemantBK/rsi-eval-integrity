"""Conventional literal-input mutations. No subject or example execution."""

import ast
from itertools import islice
from random import Random

from . import baseline, typed


def _edits(x, depth=0):
    if depth > 5:
        return
    if type(x) in (list, dict):
        if type(x) is list and x:
            yield x + x[:1]
            if len(x) > 1:
                yield x[::-1]
        for key in range(min(4, len(x))) if type(x) is list else islice(x, 4):
            for changed in _edits(x[key], depth + 1):
                copy = x.copy()
                copy[key] = changed
                yield copy
    elif type(x) is bool:
        yield not x
    elif type(x) in (int, float):
        yield x + 1
        yield x - 1
    elif type(x) is str:
        yield x[:-1] if x else "a"


def _mutations(row):
    for field in ("args", "kwargs"):
        values = row[field]
        for key in range(len(values)) if field == "args" else values:
            if type(values[key]) not in (list, dict):
                continue
            for value in _edits(values[key]):
                new = dict(
                    function=row["function"],
                    args=row["args"].copy(),
                    kwargs=row["kwargs"].copy(),
                    expected=None,
                    verified=False,
                    basis="example shape",
                )
                new[field][key] = value
                yield new


def propose(source, docs, randomize, seed, limit):
    """Preserve document slots, try up to 48 edits, then fill from typed."""
    base = typed.propose(source, docs, randomize, seed, limit)
    examples = [r for r in base if r["verified"] or r["basis"] == "conflicting documentation"]
    if not examples or len(examples) == limit:
        return base
    names = {r["function"] for r in base}
    sigs = {
        f.name: baseline.interface(f)
        for f in ast.parse(source).body
        if isinstance(f, ast.FunctionDef) and f.name in names
    }
    pool = []
    for r in examples[:8]:
        if len(baseline.encode([r["args"], r["kwargs"]])) <= 4096:
            pool.extend(islice(_mutations(r), 6))
    if not pool:
        return base
    if randomize:
        Random(seed).shuffle(pool)
    rows = {}
    for r in examples + pool + base[len(examples) :]:
        name = r["function"]
        binding = sigs[name].bind(*r["args"], **r["kwargs"])
        rows.setdefault((name, baseline.encode(binding.arguments)), r)
        if len(rows) == limit:
            break
    return typed._export(rows)
