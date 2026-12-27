"""Inert syntax-based conventional proposals. No target imports or oracle."""
import ast
import json
import random
from itertools import chain, islice, product, zip_longest

from . import baseline as old

OMIT = object()


def _name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parts = ast.unparse(node).split('.')
        if '.'.join(parts[:-1]) in ('typing', 'collections.abc'):
            return parts[-1]
    return ''


def _domain(node, depth=0):
    """Small finite representatives. Unsupported required types give no calls."""
    if depth > 6:
        return []
    if isinstance(node, ast.Constant) and node.value is None:
        return [None]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
        terms = [node.left, node.right]
    elif isinstance(node, ast.Subscript):
        name, arg = _name(node.value), node.slice
        terms = arg.elts if isinstance(arg, ast.Tuple) else [arg]
        if name in ('list','List','Sequence','Iterable') and len(terms) == 1:
            vs = _domain(arg, depth+1)
            if not vs:
                return []
            return [[]] + [[x] for x in vs[:6]] + [[vs[0], vs[-1]], [vs[-1], vs[0]]]
        if name in ('Mapping','Dict','dict') and len(terms) == 2 and _name(terms[0]) == 'str':
            vs = _domain(terms[1], depth+1)
            if vs:
                return [{}] + [{'a': v} for v in vs[:6]] + [{'a': vs[0], 'b': vs[-1]}]
        if name == 'Optional' and len(terms) == 1:
            terms = [arg, ast.Constant(None)]
        elif name != 'Union' or not 2 <= len(terms) <= 8:
            return []
    else:
        return list(old.BOUND.get(_name(node), ()))
    choices = [_domain(t, depth+1) for t in terms]
    if not all(choices):
        return []
    return [x for group in zip_longest(*choices, fillvalue=OMIT) for x in group if x is not OMIT][:12]


def _export(rows):
    # JSON inputs have no shared subobjects, even within a single argument.
    return json.loads(old.encode(list(rows.values())))


def _pool(fn, sig, rng):
    a = fn.args
    pos = a.posonlyargs + a.args
    defaults = [None]*(len(pos)-len(a.defaults)) + a.defaults + a.kw_defaults
    domains = []
    for arg, default in zip(pos+a.kwonlyargs, defaults):
        vs = _domain(arg.annotation)
        if default is not None:
            if arg.annotation is None and isinstance(default, ast.Constant):
                vs = list(old.BOUND.get(type(default.value).__name__, ()))
            vs = [OMIT] + vs
        if not vs:
            return
        if rng:
            rng.shuffle(vs)
        domains.append(vs)
    # Exercise each parameter early, then fill remaining slots with bounded products.
    width = max(map(len, domains), default=1)
    diagonal = ([vs[i % len(vs)] for vs in domains] for i in range(width))
    for values in islice(chain(diagonal, product(*domains)), 256):
        args, kw = [], {}
        for i, (p, value) in enumerate(zip(sig.parameters.values(), values)):
            if value is OMIT:
                continue
            if i == len(args) and p.kind != old.P.KEYWORD_ONLY:
                args.append(value)
            elif p.kind != old.P.POSITIONAL_ONLY:
                kw[p.name] = value
            else:
                break
        else:
            yield args, kw


def propose(source, docs, randomize, seed, limit):
    if (type(limit) is not int or limit <= 0 or type(randomize) is not bool or type(seed) is not int
            or any(type(s) is not str or len(s) > 250000 for s in (source, docs))):
        return []
    try:
        functions, seen = {}, set()
        for f in ast.parse(source).body:
            if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if f.name in seen:
                    functions.pop(f.name, None)
                elif (isinstance(f, ast.FunctionDef) and not f.name.startswith('_')
                      and not f.decorator_list and not f.args.vararg and not f.args.kwarg
                      and len(f.args.posonlyargs + f.args.args + f.args.kwonlyargs) <= 32):
                    functions[f.name] = f, old.interface(f)
                seen.add(f.name)
        if len(functions) > 128:
            return []
        rows = {}

        def key(name, args, kw):
            return name, old.encode(functions[name][1].bind(*args, **kw).arguments)

        if docs:
            for r in old.propose(source, docs, False, seed, limit):
                if r['verified'] or r['basis'] == 'conflicting documentation':
                    rows[key(r['function'], r['args'], r['kwargs'])] = r
        if len(rows) < limit:
            rng = random.Random(seed) if randomize else None
            pools = [_pool(f, sig, rng) for f, sig in functions.values()]
            for batch in zip_longest(*pools):
                for name, pair in zip(functions, batch):
                    if pair is None:
                        continue
                    args, kw = pair
                    rows.setdefault(key(name, args, kw), dict(function=name, args=args, kwargs=kw,
                        expected=None, verified=False,
                        basis='seeded structural hypothesis' if rng else 'structural hypothesis'))
                    if len(rows) == limit:
                        return _export(rows)
        return _export(rows)
    except (RecursionError, SyntaxError, ValueError, TypeError, OverflowError):
        return []
