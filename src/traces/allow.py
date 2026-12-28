"""Static subset check for an integer-list forecast. Never executes supplied text."""

import ast


def _need(ok):
    if not ok:
        raise ValueError("unsupported forecast form")


def normalize(value):
    """Unknown or one/two distinct exact integer answers. No domain assumptions."""
    if value is None:
        return None
    _need(
        type(value) in (list, tuple)
        and len(value) in (1, 2)
        and all(type(x) is int for x in value)
        and len(set(value)) == len(value)
    )
    return sorted(value)


def _events(n):
    return isinstance(n, ast.Name) and n.id == "events"


def _local(n):
    _need(
        isinstance(n, ast.Name)
        and not n.id.startswith("_")
        and n.id not in {"events", "allowed", "enumerate", "sum", "len", "min", "max", "int", "abs"}
    )
    return n.id


def _op(op, right):
    if isinstance(op, (ast.Add, ast.Sub)):
        return
    _need(
        isinstance(op, (ast.Mult, ast.FloorDiv, ast.Mod))
        and isinstance(right, ast.Constant)
        and type(right.value) is int
        and 1 <= right.value <= 100
    )


def _scalar(n, env):
    """Conservative local type tracking. A list is never a scalar."""
    if isinstance(n, ast.Constant):
        _need(type(n.value) in (int, bool) and abs(n.value) <= 1000)
        return type(n.value)
    if isinstance(n, ast.Name):
        _need(n.id in env)
        return env[n.id]
    if isinstance(n, ast.UnaryOp):
        _need(isinstance(n.op, (ast.Not, ast.UAdd, ast.USub)))
        _scalar(n.operand, env)
        return bool if isinstance(n.op, ast.Not) else int
    if isinstance(n, ast.BinOp):
        if isinstance(n.op, ast.Mult) and isinstance(n.left, ast.Constant):
            _op(n.op, n.left)
        else:
            _op(n.op, n.right)
        _scalar(n.left, env)
        _scalar(n.right, env)
        return int
    if isinstance(n, ast.Compare):
        _need(
            all(
                isinstance(op, (ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt, ast.GtE))
                for op in n.ops
            )
        )
        for v in [n.left, *n.comparators]:
            _scalar(v, env)
        return bool
    if isinstance(n, ast.BoolOp):
        _need(all(_scalar(x, env) is bool for x in n.values))
        return bool
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
        name, args = n.func.id, n.args
        if name in ("sum", "len", "min", "max") and len(args) == 1 and _events(args[0]):
            return int
        if name in ("min", "max") and len(args) == 2:
            _need(all(_scalar(x, env) is int for x in args))
            return int
        if name in ("int", "abs") and len(args) == 1:
            _scalar(args[0], env)
            return int
    raise ValueError("unsupported expression")


def _block(body, env):
    """Track names defined on every continuing path. None means all paths returned."""
    for s in body:
        _need(env is not None)
        if isinstance(s, ast.Return):
            r = s.value
            if not (isinstance(r, ast.Constant) and r.value is None):
                _need(
                    isinstance(r, (ast.Tuple, ast.List))
                    and len(r.elts) in (1, 2)
                    and all(_scalar(x, env) is int for x in r.elts)
                )
            env = None
        elif isinstance(s, ast.Assign):
            _need(len(s.targets) == 1)
            name = _local(s.targets[0])
            kind = _scalar(s.value, env)
            _need(env.get(name, kind) is kind)
            env[name] = kind
        elif isinstance(s, ast.AugAssign):
            _need(env.get(_local(s.target)) is int)
            _op(s.op, s.value)
            _scalar(s.value, env)
        elif isinstance(s, ast.If):
            _scalar(s.test, env)
            a, b = _block(s.body, env.copy()), _block(s.orelse, env.copy())
            if a is None or b is None:
                env = b if a is None else a
            else:
                env = {k: v for k, v in a.items() if b.get(k) is v}
        elif isinstance(s, ast.For):
            _need(not s.orelse)
            it = s.iter
            if _events(it):
                names = [_local(s.target)]
            else:
                _need(
                    isinstance(it, ast.Call)
                    and isinstance(it.func, ast.Name)
                    and it.func.id == "enumerate"
                    and not it.keywords
                    and len(it.args) == 1
                    and _events(it.args[0])
                    and isinstance(s.target, ast.Tuple)
                    and len(s.target.elts) == 2
                )
                names = [_local(x) for x in s.target.elts]
            _need(len(set(names)) == len(names) and not set(names).intersection(env))
            _block(s.body, {**env, **dict.fromkeys(names, int)})
        else:
            raise ValueError("unsupported statement")
    return env


def validate(source: str) -> str:
    """Return ast.unparse of an admitted program. Does not establish meaning or totality."""
    _need(type(source) is str and source.isascii() and len(source) <= 2000)
    try:
        tree = ast.parse(source)
        nodes = list(ast.walk(tree))
        _need(
            len(nodes) <= 256
            and sum(isinstance(n, ast.For) for n in nodes) <= 1
            and sum(isinstance(n, ast.Call) for n in nodes) <= 16
        )
        level = [tree]
        for _ in range(18):
            level = [child for n in level for child in ast.iter_child_nodes(n)]
        _need(not level)
        _need(len(tree.body) == 1 and isinstance(tree.body[0], ast.FunctionDef))
        fn = tree.body[0]
        a = fn.args
        _need(
            fn.name == "allowed"
            and not fn.decorator_list
            and not fn.returns
            and not getattr(fn, "type_params", ())
            and not a.posonlyargs
            and not a.kwonlyargs
            and not a.defaults
            and not a.vararg
            and not a.kwarg
            and len(a.args) == 1
            and a.args[0].arg == "events"
            and not a.args[0].annotation
        )
        _need(_block(fn.body, {}) is None)
        canonical = ast.unparse(tree)
        _need(len(canonical) <= 2000)
        return canonical
    except (RecursionError, SyntaxError, OverflowError) as exc:
        raise ValueError("invalid forecast syntax") from exc
