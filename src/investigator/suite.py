"""Read ordinary TestCase assertions as local observations. Never call a described test or subject."""

import ast
from collections import Counter
import sys
import unittest
from .clauses import extract, _ALLOWED


def namespace(tree):
    """Conservative lexical hints only. Python name resolution can change dynamically."""
    imported, writes = {}, Counter()
    for s in tree.body:
        if isinstance(s, ast.Import):
            for a in s.names:
                if "." not in a.name:
                    imported[a.asname or a.name] = (s.lineno, a.name)
        if isinstance(s, ast.ImportFrom) and not s.level and s.module and "." not in s.module:
            for a in s.names:
                if a.name != "*":
                    imported[a.asname or a.name] = (s.lineno, s.module + "." + a.name)
    for n in ast.walk(tree):
        if isinstance(n, ast.alias):
            if n.name == "*":
                return {}
            writes[n.asname or n.name.split(".")[0]] += 1
        elif isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            writes[n.name] += 1
        elif isinstance(n, (ast.Name, ast.Attribute, ast.Subscript)) and isinstance(
            n.ctx, (ast.Store, ast.Del)
        ):
            while isinstance(n, (ast.Attribute, ast.Subscript)):
                n = n.value
            if isinstance(n, ast.Name):
                writes[n.id] += 1
        elif isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name) and n.func.id in {"setattr", "delattr", "exec", "eval"}:
                return {}
            if (
                isinstance(n.func, ast.Attribute)
                and n.func.attr in {"patch", "__setattr__", "__delattr__"}
                or isinstance(n.func, ast.Name)
                and n.func.id == "patch"
                or isinstance(n.func, ast.Attribute)
                and n.func.attr == "object"
                and isinstance(n.func.value, (ast.Name, ast.Attribute))
                and ast.unparse(n.func.value).split(".")[-1] == "patch"
            ):
                return {}
        elif isinstance(n, ast.ExceptHandler) and n.name:
            writes[n.name] += 1
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            writes[n.name] += 1
    return {name: address for name, address in imported.items() if writes[name] == 1}


def address(names, text, before):
    name, _, item = text.partition(".")
    if name not in names or names[name][0] >= before:
        return
    origin = names[name][1]
    if item:
        if "." in origin:
            return
        origin += "." + item
    mod, dot, attr = origin.partition(".")
    if (
        dot
        and mod in sys.stdlib_module_names
        and not mod.startswith("_")
        and not attr.startswith("_")
    ):
        return origin


def contexts(tree):
    """Limit to plain expressions in uncomplicated test methods. Reject visible overrides."""
    names = namespace(tree)
    for cls in tree.body:
        if (
            not isinstance(cls, ast.ClassDef)
            or cls.decorator_list
            or cls.keywords
            or len(cls.bases) != 1
        ):
            continue
        if address(names, ast.unparse(cls.bases[0]), cls.lineno) != "unittest.TestCase":
            continue

        def doc(s):
            return (
                isinstance(s, ast.Expr)
                and isinstance(s.value, ast.Constant)
                and type(s.value.value) is str
            )

        methods = [m for m in cls.body if not doc(m)]
        if not all(
            isinstance(m, ast.FunctionDef) and m.name.startswith("test") and not m.decorator_list
            for m in methods
        ):
            continue
        if len({m.name for m in methods}) != len(methods):
            continue
        for m in methods:
            pars = m.args
            if (
                m.decorator_list
                or pars.vararg
                or pars.kwarg
                or pars.kwonlyargs
                or pars.defaults
                or [p.arg for p in pars.posonlyargs + pars.args] != ["self"]
            ):
                continue
            statements = [s for s in m.body if not doc(s)]
            if not all(
                isinstance(s, ast.Expr)
                and isinstance(s.value, ast.Call)
                and isinstance(s.value.func, ast.Attribute)
                and isinstance(s.value.func.value, ast.Name)
                and s.value.func.value.id == "self"
                and s.value.func.attr.startswith("assert")
                for s in statements
            ):
                continue
            identified = []
            for s in statements:
                node = s.value
                clause = extract(node)
                if not clause:
                    break
                api = address(names, clause["name"], cls.lineno)
                if not api or api.startswith("unittest."):
                    break
                identified.append((node, api, clause))
            else:
                yield from identified


def judge(clause, output):
    """Use decoded records and bounded, inert built-in values only."""
    if clause["method"] not in _ALLOWED:
        raise ValueError("unsupported assertion")
    try:
        getattr(unittest.TestCase(), clause["method"])(
            output, clause["expected"], **clause["options"]
        )
    except AssertionError:
        return False
    except (ArithmeticError, TypeError, ValueError, RecursionError):
        return None
    return True
