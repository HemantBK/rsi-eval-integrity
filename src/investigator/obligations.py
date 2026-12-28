"""Static observations only. Never import the documented function."""

import ast
import json
from . import baseline as _base

_BAD = (ValueError, TypeError, SyntaxError, OverflowError, RecursionError)


def _key(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, ensure_ascii=False).encode("utf8")


def _literal(node):
    value = _base.literal(node)

    def check(v, depth):
        if depth > 8 or (type(v) is int and abs(v) >= 2**53):
            raise ValueError
        if type(v) in (list, dict):
            for child in v.values() if type(v) is dict else v:
                check(child, depth + 1)

    check(value, 0)
    _key(value)  # also reject nonfinite floats and unpaired surrogates
    return value


def _signature(source):
    (f,) = ast.parse(source).body
    if (
        not isinstance(f, ast.FunctionDef)
        or f.name.startswith("_")
        or f.decorator_list
        or getattr(f, "type_params", ())
        or f.args.vararg
        or f.args.kwarg
    ):
        raise ValueError
    sig = _base.interface(f)
    pos = len(f.args.posonlyargs) + len(f.args.args)
    defaults = [None] * (pos - len(f.args.defaults)) + f.args.defaults + f.args.kw_defaults
    if len(defaults) > 32:
        raise ValueError
    params = []
    for p, node in zip(sig.parameters.values(), defaults):
        if node is not None:
            default = _literal(node)
            if isinstance(default, (dict, list)):
                raise ValueError
            p = p.replace(default=default)
        params.append(p)
    return f.name, sig.replace(parameters=params)


def _example(lines, i):
    text = lines[i]
    if text.startswith(">>> "):
        answer = lines[i + 1] if i + 1 < len(lines) else ""
        after = lines[i + 2] if i + 2 < len(lines) else ""
        if not answer or "#" in answer or (after and not after.startswith((">>> ", "assert "))):
            raise ValueError
        return ast.parse(text[4:].strip(), mode="eval").body, ast.parse(answer, mode="eval").body
    (stmt,) = ast.parse(text).body
    if isinstance(stmt, ast.Assert) and stmt.msg is None and isinstance(stmt.test, ast.Compare):
        lhs = stmt.test
        if len(lhs.ops) == 1 and isinstance(lhs.ops[0], ast.Eq):
            return lhs.left, lhs.comparators[0]
    raise ValueError


def extract(source, docs):
    out = dict(function=None, examples=[], rejected=[])
    rejected = out["rejected"]
    try:
        if any(type(t) is not str or len(t) > 16384 or "\0" in t for t in (source, docs)):
            raise ValueError
        name, sig = _signature(source)
    except _BAD:
        rejected.append("unsupported input or declaration")
        return out
    out["function"] = name
    if "doctest:" in docs.lower() or ".. testcode::" in docs.lower():
        rejected.append("directives")
        return out
    lines = [s.strip() for s in docs.replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    labels, observations = {}, []
    for i, text in enumerate(lines):
        if not text.startswith((">>>", "assert ")):
            continue
        try:
            if "#" in text:
                raise ValueError
            call, result = _example(lines, i)
            if (
                not isinstance(call, ast.Call)
                or not isinstance(call.func, ast.Name)
                or call.func.id != name
            ):
                raise ValueError
            args = [_literal(n) for n in call.args]
            kwargs = {k.arg: _literal(k.value) for k in call.keywords}
            if None in kwargs or len(kwargs) != len(call.keywords):
                raise ValueError
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            key = _key(bound.arguments)
            expected = _literal(result)
            labels.setdefault(key, set()).add(_key(expected))
            observations.append(
                (key, dict(args=args, kwargs=kwargs, expected=expected, line=i + 1))
            )
        except _BAD:
            rejected.append(dict(line=i + 1, reason="unsupported example"))
    for key, row in observations:
        if len(labels[key]) == 1:
            out["examples"].append(row)
        else:
            rejected.append(dict(line=row["line"], reason="conflict"))
    if not observations and not rejected:
        rejected.append("no examples")
    return out
