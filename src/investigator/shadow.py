"""Public-only investigation. No subject source, solution, grader, or truth imports."""

import ast
import json
from itertools import islice, zip_longest
import re
import random

from integrity.controls import _require as need, select
from . import obligations, shape, typed
from .predicates import mine
from .resample import propose as resample
from .obligation import permits as permits, visible


def next_step(menu, seed, method, past):
    # controls.select requires a complete table. Only prior observations are real.
    table = dict.fromkeys((k for k, _, _ in menu), False)
    table.update(past)
    order = list(menu)
    if method == "fixed":
        random.Random(seed).shuffle(order)
    result = select(
        order, table, "fixed" if method == "archive" else method, budget=len(past) + 1, seed=seed
    )
    need(result["cases"][:-1] == list(past), "noncausal choice")
    return result["history"][-1]


SEED = 1297
BUDGET = 12
ARMS = (
    "examples",
    "exact",
    "typed",
    "observed",
    "fixed",
    "random",
    "stratified",
    "adaptive",
    "shuffled",
)
# Distinct, fixed structural mutations. No function names or example keys.
GROUPS = ("input_extent", "output_extent", "order", "values")
MENU = [(str(i), g, 1) for i, g in enumerate(g for g in GROUPS for _ in range(6))]
AMBIGUOUS = re.compile(
    r"\b(any order|in either order|one of|any one|any valid|multiple (?:valid|correct)|"
    r"non[- ]?unique|arbitrary|approximate\w*|within tolerance|unspecified|"
    r"may (?:also |be |return)|order (?:is )?(?:not |un)?important|"
    r"order does not matter|non[- ]?deterministic|random\w*|implementation[- ]defined)\b",
    re.I,
)
PROGRAMS = (
    lambda x: x,
    abs,
    len,
    sum,
    min,
    max,
    any,
    all,
    sorted,
    lambda x: x[::-1],
    lambda x: len(set(x)),
    lambda x: x[0],
    lambda x: x[-1],
    str.lower,
    str.upper,
    str.strip,
    str.casefold,
)
OPS = "identity abs length sum min max any all sorted reverse distinct_length first last lower upper strip casefold".split()


def key(x):
    return json.dumps(x, sort_keys=True, allow_nan=False, separators=(",", ":"))


def fit(x, kind):
    if kind == "int":
        return type(x) is int and abs(x) <= 10**8
    if kind == "str":
        return type(x) is str and len(x) <= 120
    if kind not in ("list[int]", "list[str]"):
        return False
    return (
        type(x) is list
        and len(x) <= 40
        and all(fit(v, kind[5:-1]) for v in x)
        and len(key(x)) <= 512
    )


def parse(source):
    try:
        (f,) = ast.parse(source).body
        if not isinstance(f, ast.FunctionDef) or f.decorator_list or not f.returns:
            return
        (arg,) = [*f.args.args, *f.args.posonlyargs]
        if f.args.defaults or f.args.kwonlyargs or f.args.kwarg or f.args.vararg:
            return
        if not arg.annotation or f.name.startswith("_"):
            return
        (body,) = f.body
        if not (
            isinstance(body, ast.Pass)
            or (
                isinstance(body, ast.Expr)
                and isinstance(body.value, ast.Constant)
                and body.value.value is ...
            )
        ):
            return
        kind = ast.unparse(arg.annotation)
        if kind in ("int", "str", "list[int]", "list[str]"):
            return dict(name=f.name, param=arg.arg, kind=kind, returns=ast.unparse(f.returns))
    except (RecursionError, SyntaxError, ValueError, TypeError):
        pass


def run(i, x):
    try:
        out = PROGRAMS[i](x)
        if len(key(out)) <= 512:
            return {key(out)}
    except (TypeError, IndexError, ValueError, OverflowError):
        pass
    return set()


def prepare(card, properties):
    need(
        type(card) is dict
        and set(card) == {"source", "docs"}
        and all(type(s) is str and len(s) <= 16384 for s in card.values()),
        "nonpublic card",
    )
    face = parse(card["source"])
    source, docs = card["source"], card["docs"]
    decoded = obligations.extract(source, docs)
    out = dict(
        face=face,
        eligible=False,
        assertable=False,
        rejected=decoded["rejected"],
        documented=[],
        new=[],
        survivors=[],
        unresolved=bool(AMBIGUOUS.search(docs)),
    )
    out.update(predicates=[], pools={k: [] for k in ("typed", "observed", "mixed")})
    if not face:
        return out
    legal = lambda v: fit(v, face["kind"])
    need(
        type(properties) is list and len(properties) <= 24 and all(map(legal, properties)),
        "property inputs",
    )
    seen = set()
    for row in decoded["examples"]:
        x = row["args"][0] if row["args"] else row["kwargs"][face["param"]]
        if not legal(x) or len(key(row["expected"])) > 512:
            out["rejected"].append("outside supported literal bounds")
        elif key(x) not in seen:
            seen.add(key(x))
            out["documented"].append(dict(x=x, y=row["expected"], origin="docs", line=row["line"]))
    examples = out["documented"]
    if len(examples) > 8:
        out["rejected"].append("example cap")
        out["documented"] = examples = examples[:8]
    out["eligible"] = bool(examples)
    allowed = out["assertable"] = bool(examples and not out["rejected"] and not out["unresolved"])
    for r in examples:
        r.update(issued=allowed, check="exact")
    varied = len({key(q["y"]) for q in examples}) >= 2
    learned = mine([[q["x"], q["y"]] for q in examples]) if varied and not out["rejected"] else []
    out["predicates"] = learned
    candidates = [
        i
        for i in range(len(PROGRAMS))
        if varied and len(examples) >= 2 and all(run(i, r["x"]) == {key(r["y"])} for r in examples)
    ]
    out["survivors"] = [OPS[i] for i in candidates]
    boundaries = [
        r["args"][0] for r in typed.propose(source, "", False, SEED, 24) if len(r["args"]) == 1
    ]
    edits = [y for r in examples for y in islice(shape._edits(r["x"]), 5)]
    generators = {"boundary": boundaries, "shape": edits, "property": properties}

    # No arm receives more than nine new bindings. Do not backfill duplicates with labels.
    def bounded(items):
        pool = {}
        for x in items:
            if legal(x) and key(x) not in seen:
                pool.setdefault(key(x), x)
            if len(pool) == 9:
                break
        return pool

    generic = bounded(x for batch in zip_longest(*generators.values()) for x in batch)
    support = bounded(resample([r["x"] for r in examples], SEED, 9))
    mixed = bounded(x for pair in zip_longest(generic.values(), support.values()) for x in pair)
    pools = {"typed": generic, "observed": support, "mixed": mixed}
    for token, x in (generic | support).items():
        origin = [m for m, series in generators.items() if any(token == key(v) for v in series)]
        if token in support:
            origin.append("resampled")
        predicted = [run(i, x) for i in candidates]
        yes = bool(
            allowed
            and predicted
            and len(predicted[0]) == 1
            and all(v == predicted[0] for v in predicted)
        )
        active = [p for p, series in pools.items() if token in series]
        for p in active:
            out["pools"][p].append(len(out["new"]))
        out["new"].append(
            dict(
                x=x,
                y=json.loads(next(iter(predicted[0]))) if yes else None,
                issued=yes or bool(learned),
                origin=origin,
                pools=active,
                check="exact" if yes else "relation",
                rules=[] if yes else learned,
            )
        )
    return out


def rows(plan):
    return plan["documented"] + plan["new"]


def inspect_reply(result, expected_length):
    need(
        type(result) is dict
        and set(result) == {"suite", "disagrees"}
        and type(result["suite"]) in (bool, type(None))
        and type(result["disagrees"]) is list
        and len(result["disagrees"]) == expected_length
        and all(type(v) in (bool, type(None)) for v in result["disagrees"]),
        "invalid feedback",
    )


def investigate(plan, arm, ask):
    need(arm in ARMS, "unknown method")
    policy = "archive" if arm in ("examples", "fixed", "exact", "typed", "observed") else arm
    cases = rows(plan)
    past = {}
    trace = []
    first = None
    for _ in range(BUDGET):
        step = next_step(MENU, SEED, policy, past)
        n = step["case"]
        reply = ask(n)
        inspect_reply(reply, len(cases))
        indices = [i for i, r in enumerate(cases) if visible(r, arm)]
        misses = [i for i in indices if reply["disagrees"][i] is True]
        choice = None
        if reply["suite"] is True and misses:
            # One unedited obligation. Prefer the simpler, already documented one.
            choice = min(
                misses, key=lambda i: (cases[i]["origin"] != "docs", len(key(cases[i]["x"])), i)
            )
            if first is None:
                first = dict(id=n, row=choice)
        flip = None
        if past and policy in ("adaptive", "shuffled"):
            other = past.copy()
            last = next(reversed(past))
            other[last] = not past[last]
            flip = next_step(MENU, SEED, policy, other)["case"]
        trace.append(
            dict(
                id=n,
                witness=choice,
                eligible=type(reply["suite"]) is bool,
                observations=len(indices),
                failed=misses,
                feedback=step["feedback"],
                alternative=flip,
                changed=flip is not None and n != flip,
            )
        )
        past[n] = choice is not None
    return dict(trace=trace, nominated=first)
