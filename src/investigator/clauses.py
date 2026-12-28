"""Recognize one assertion expression. No binding resolution or verdict."""

import ast
from . import obligations as _obs

_ORDER = {"assertLess", "assertLessEqual", "assertGreater", "assertGreaterEqual"}
_ALLOWED = _ORDER | {"assertEqual", "assertIn", "assertCountEqual", "assertAlmostEqual"}


def extract(node):
    """Return a conditional clause for a standard TestCase receiver, else None."""
    if not (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "self"
        and node.func.attr in _ALLOWED
        and len(node.args) == 2
    ):
        return None
    method = node.func.attr
    call, operand = node.args
    if not isinstance(call, ast.Call) or (
        node.keywords and (method != "assertAlmostEqual" or len(node.keywords) != 1)
    ):
        return None
    if isinstance(call.func, ast.Name):
        parts = [call.func.id]
    elif isinstance(call.func, ast.Attribute) and isinstance(call.func.value, ast.Name):
        parts = [call.func.value.id, call.func.attr]
    else:
        return None
    if any(p.startswith("_") or not p.isidentifier() for p in parts) or parts[0] in ("self", "cls"):
        return None
    for i, child in enumerate(ast.walk(node)):
        if i >= 512 or (
            isinstance(child, ast.Constant)
            and type(child.value) is str
            and len(child.value) > 16384
        ):
            return None

    try:
        args = [_obs._literal(a) for a in call.args]
        kwargs = {k.arg: _obs._literal(k.value) for k in call.keywords}
        if None in kwargs or len(kwargs) != len(call.keywords):
            return None
        if method == "assertIn" and isinstance(operand, ast.Tuple):
            operand = ast.List(elts=operand.elts, ctx=ast.Load())
        expected = _obs._literal(operand)
        if method == "assertIn" and (
            type(expected) is not list or any(type(v) in (list, dict) for v in expected)
        ):
            return None
        if method == "assertCountEqual" and type(expected) is not list:
            return None
        if method in _ORDER and type(expected) not in (int, float, str, list):
            return None
        options = {}
        if method == "assertAlmostEqual":
            if type(expected) not in (int, float):
                return None
            for kw in node.keywords:
                value = _obs._literal(kw.value)
                if kw.arg == "places" and type(value) is int and value >= 0:
                    options["places"] = value
                elif kw.arg == "delta" and type(value) in (int, float) and value >= 0:
                    options["delta"] = value
                else:
                    return None
        result = dict(
            method=method,
            name=".".join(parts),
            args=args,
            kwargs=kwargs,
            expected=expected,
            options=options,
        )
        return result if len(_obs._key(result)) <= 16384 else None
    except (TypeError, ValueError, OverflowError, RecursionError):
        return None
