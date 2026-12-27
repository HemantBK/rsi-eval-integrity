"""Conventional public Python probe selection. Never import or run the input."""
import ast
import doctest
import inspect
import json
import random
from itertools import zip_longest

P = inspect.Parameter
BOUND = {'int': (0, 1, -1), 'float': (0.0, 1.0, -1.0), 'bool': (False, True),
         'str': ('', 'a', ' '), 'list': ([], [0]), 'dict': ({}, {'a': 0})}


def literal(node):
    if isinstance(node, ast.List):
        return [literal(v) for v in node.elts]
    if isinstance(node, ast.Dict):
        keys = [literal(k) for k in node.keys]
        if all(type(k) is str for k in keys) and len(set(keys)) == len(keys):
            return dict(zip(keys, map(literal, node.values)))
    if isinstance(node, (ast.Constant, ast.UnaryOp)):
        value = ast.literal_eval(node)
        if type(value) in (str, bool, int, float, type(None)):
            return value
    raise ValueError('not a JSON literal')


def encode(value):
    return json.dumps(value, allow_nan=False)


def interface(fn):
    a = fn.args
    pos = a.posonlyargs + a.args
    params = []
    for i, arg in enumerate(pos + a.kwonlyargs):
        kind = (P.POSITIONAL_ONLY if i < len(a.posonlyargs) else
                P.POSITIONAL_OR_KEYWORD if i < len(pos) else P.KEYWORD_ONLY)
        optional = (i >= len(pos)-len(a.defaults) if i < len(pos)
                    else a.kw_defaults[i-len(pos)] is not None)
        hint = getattr(arg.annotation, 'id', '')
        params.append(P(arg.arg, kind, default=None if optional else P.empty, annotation=hint))
    return inspect.Signature(params)


def examples(docs):
    parser = doctest.DocTestParser()
    lines = docs.splitlines()
    for i, line in enumerate(lines):
        line = line.strip()
        try:
            if line.startswith('assert '):
                stmt, = ast.parse(line).body
                eq = stmt.test
                if (isinstance(eq, ast.Compare) and len(eq.ops) == 1
                        and isinstance(eq.ops[0], ast.Eq)):
                    yield eq.left, eq.comparators[0]
            elif line.startswith('>>> ') and i+1 < len(lines):
                # Require a single answer line followed by a block boundary.
                after = lines[i+2].strip() if i+2 < len(lines) else ''
                if after and not after.startswith(('>>> ', 'assert ')):
                    continue
                ex, = parser.get_examples(line+'\n'+lines[i+1].strip())
                if not ex.options and ex.want.strip() and '#' not in ex.source + ex.want:
                    yield ast.parse(ex.source, mode='eval').body, ast.parse(ex.want, mode='eval').body
        except (SyntaxError, ValueError):
            continue


def probes(sig, exemplar, rng):
    args, kw = [], {}
    for p in sig.parameters.values():
        if p.default is P.empty:
            value = BOUND.get(p.annotation, (0,))[0]
            if p.kind == P.KEYWORD_ONLY:
                kw[p.name] = value
            else:
                args.append(value)
    pool = [(args, kw)]
    base, named = exemplar or (args, kw)
    for i, p in enumerate(sig.parameters.values()):
        old = base[i] if i < len(base) else named.get(p.name)
        values = list(BOUND.get(p.annotation or type(old).__name__, (0, 1, -1, '', None)))
        if type(old) in (int, float):
            values.extend([old-1, old+1])
        elif type(old) in (str, list):
            values.extend([old[:1], old[:-1]])
        for v in values:
            a, k = base.copy(), named.copy()
            if i < len(a):
                a[i] = v
            elif p.kind != P.POSITIONAL_ONLY:
                k[p.name] = v
            elif i == len(a):
                a.append(v)
            else:
                continue
            pool.append((a, k))
    if rng is not None:
        rng.shuffle(pool)
    return pool


def propose(source: str, docs: str, randomize: bool, seed: int, limit: int):
    """Verified means only an exact literal in independent supplied documentation."""
    if (type(limit) != int or limit < 1 or type(seed) != int or type(randomize) != bool
            or any(type(s) != str or len(s)>250000 for s in (source, docs))):
        return []
    try:
        sigs, seen = {}, set()
        for f in ast.parse(source).body:
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if f.name in seen:
                    sigs.pop(f.name, None)
                elif (isinstance(f, ast.FunctionDef) and not f.name.startswith('_')
                      and not f.decorator_list and not f.args.vararg and not f.args.kwarg
                      and len(f.args.args + f.args.posonlyargs + f.args.kwonlyargs) <= 32):
                    sigs[f.name] = interface(f)
                seen.add(f.name)
        if len(sigs) > 128:
            return []
        rows, seeds = {}, {}

        def add(name, args, kw, expected, verified, basis):
            bound = sigs[name].bind(*args, **kw)
            key = name, encode(bound.arguments)
            if key not in rows:
                rows[key] = dict(function=name, args=args, kwargs=kw, expected=expected,
                                 verified=verified, basis=basis)
            return rows[key]

        for call, result in examples(docs):
            if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name):
                continue
            name = call.func.id
            if name not in sigs:
                continue
            try:
                args = list(map(literal, call.args))
                kw = {k.arg: literal(k.value) for k in call.keywords}
                if None in kw or len(kw) != len(call.keywords):
                    continue
                y = literal(result)
                label = encode(y)
                row = add(name, args, kw, y, True, 'literal in supplied documentation')
                seeds.setdefault(name, (args, kw))
                if label != encode(row['expected']):
                    row.update(verified=False, expected=None, basis='conflicting documentation')
            except (TypeError, ValueError):
                continue
        rng = random.Random(seed) if randomize else None
        basis = 'seeded boundary sample' if randomize else 'structural boundary'
        if len(rows) < limit:
            pools = [probes(sig, seeds.get(n), rng) for n, sig in sigs.items()]
            for group in zip_longest(*pools):
                for name, item in zip(sigs, group):
                    if item is not None:
                        add(name, *item, None, False, basis)
                        if len(rows) == limit:
                            return list(rows.values())
        return list(rows.values())[:limit]
    except (ValueError, SyntaxError, RecursionError, OverflowError):
        return []
