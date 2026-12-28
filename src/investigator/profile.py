"""Optional invocation hint from already parsed observations. No execution."""

import ast
import json

_KINDS = ("int", "str", "list[int]", "list[str]")


def _shape(x, kind):
    scalar = int if kind in ("int", "list[int]") else str
    if kind in ("int", "str"):
        return type(x) is scalar
    return type(x) is list and all(type(v) is scalar for v in x)


def _key(value):
    # The intake supplies JSON literals. Preserve type distinctions for conflicts.
    return json.dumps(value, sort_keys=True, allow_nan=False, ensure_ascii=False).encode("utf8")


def infer(source, examples, rejected, fit):
    """Only the caller-supplied pure fit predicate is invoked on inputs."""
    if (
        type(source) is not str
        or len(source) > 16384
        or type(rejected) is not list
        or rejected
        or type(examples) is not list
        or not 2 <= len(examples) <= 8
    ):
        return None
    try:
        tree = ast.parse(source, type_comments=True)
        (fn,) = tree.body
        if (
            not isinstance(fn, ast.FunctionDef)
            or fn.name.startswith("_")
            or fn.decorator_list
            or fn.returns
            or fn.type_comment
            or tree.type_ignores
            or getattr(fn, "type_params", ())
        ):
            return None
        (body,) = fn.body
        if not (
            isinstance(body, ast.Pass)
            or isinstance(body, ast.Expr)
            and isinstance(body.value, ast.Constant)
            and body.value.value is Ellipsis
        ):
            return None
        a = fn.args
        (arg,) = a.posonlyargs + a.args
        if arg.annotation or arg.type_comment or a.kwonlyargs or a.vararg or a.kwarg or a.defaults:
            return None

        labels, lines, values = {}, [], []
        compatible = list(_KINDS)
        for row in examples:
            if type(row) is not dict or row.keys() != {"args", "kwargs", "expected", "line"}:
                return None
            args, kw, line = row["args"], row["kwargs"], row["line"]
            if (
                type(args) is not list
                or type(kw) is not dict
                or type(line) is not int
                or line < 1
                or line in lines
            ):
                return None
            if len(args) == 1 and not kw:
                x = args[0]
            elif not args and not a.posonlyargs and kw.keys() == {arg.arg}:
                x = kw[arg.arg]
            else:
                return None
            if not any(_shape(x, k) for k in _KINDS):
                return None
            key, label = _key(x), _key(row["expected"])
            if labels.setdefault(key, label) != label:
                return None
            lines.append(line)
            values.append(x)
            compatible = [k for k in compatible if fit(x, k) is True]
        if len(labels) < 2 or len(compatible) != 1:
            return None
        (kind,) = compatible
        if not all(_shape(x, kind) for x in values):
            return None
        return dict(name=fn.name, param=arg.arg, kind=kind, lines=sorted(lines))
    except Exception:
        # Malformed records, unsupported syntax or a failed fit are insufficient evidence.
        return None
