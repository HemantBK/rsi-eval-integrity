"""Syntactic evidence for one public two-argument API. No execution permission."""

import ast, doctest, re
from investigator import baseline


def _need(ok):
    if not ok:
        raise ValueError


def _hint(node):
    if node is None:
        return ""
    if isinstance(node, ast.Constant) and type(node.value) is str:
        node = ast.parse(node.value, mode="eval").body
    text = ast.unparse(node).replace(" ", "")
    _need(re.fullmatch(r"[A-Za-z0-9_.,|\[\]]+", text))
    return re.sub(r"\btyping\.(?=Dict|Mapping|Optional|Union)", "", text)


def _signature(tree):
    public = []
    for i, node in enumerate(tree.body):
        if not i and ast.get_docstring(tree) is not None:
            continue
        if isinstance(node, ast.FunctionDef):
            if not node.name.startswith("_"):
                public.append(node)
        elif isinstance(node, ast.ImportFrom):
            _need(
                not node.level
                and node.module in ("typing", "__future__")
                and all(
                    a.asname is None
                    and a.name in ("Dict", "Mapping", "Optional", "Union", "annotations")
                    for a in node.names
                )
            )
        else:
            _need(
                isinstance(node, ast.Import)
                and all(a.name == "typing" and not a.asname for a in node.names)
            )
    (fn,) = public
    a = fn.args
    args = a.posonlyargs + a.args
    _need(
        len(args) == 2
        and not (
            fn.decorator_list
            or a.kwonlyargs
            or a.vararg
            or a.kwarg
            or a.defaults
            or fn.type_comment
            or getattr(fn, "type_params", ())
            or any(p.type_comment for p in args)
        )
    )
    _need(_hint(fn.returns) in ("", "bool"))
    roles, nullable, complete = [], True, fn.returns is not None
    integer_hint = False
    for p in args:
        h = _hint(p.annotation)
        if h in ("", "str"):
            roles.append("candidate" if h else None)
            complete &= bool(h)
        else:
            m = re.fullmatch(
                r"(?:dict|Dict|Mapping)(?:\[str,(int|int\|None|None\|int|Optional\[int\]|Union\[int,None\]|Union\[None,int\])\])?",
                h,
            )
            _need(m)
            nullable = m[1] != "int"
            integer_hint = bool(m[1])
            complete &= integer_hint
            roles.append("scores")
    return fn, baseline.interface(fn), roles, nullable, complete, integer_hint


def _example(example, fn, sig):
    _need(not example.options and "#" not in example.source and len(example.source) <= 1200)
    call = ast.parse(example.source.strip(), mode="eval").body
    _need(
        isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == fn.name
    )
    _need(example.want.strip() in ("True", "False"))
    kw = {k.arg: baseline.literal(k.value) for k in call.keywords}
    _need(None not in kw and len(kw) == len(call.keywords))
    bound = sig.bind(*(baseline.literal(x) for x in call.args), **kw)
    x, y = bound.arguments.values()
    scores, candidate = (x, y) if type(x) is dict else (y, x)
    _need(
        type(scores) is dict
        and type(candidate) is str
        and candidate in scores
        and all(k.strip() and k.isprintable() and "<|" not in k for k in scores)
        and all(v is None or type(v) is int for v in scores.values())
    )
    order = ["scores", "candidate"] if scores is x else ["candidate", "scores"]
    return order, dict(scores=scores, candidate=candidate, accepted=example.want.strip() == "True")


_RULE = re.compile(
    r"\b(?:accept\w*|reject\w*|allow\w*|permitted|must|may|shall|valid|eligible|"
    r"invalid|return\w*|choose|select\w*|required|unspecified|forbidden)\b",
    re.I,
)


def inspect_contract(source, documentation):
    """Documentation is externally designated public text, never a filename."""
    try:
        _need(
            all(
                type(t) is str and len(t) <= 64000 and "\0" not in t
                for t in (source, documentation)
            )
        )
        tree = ast.parse(source, type_comments=True)
        fn, sig, roles, nullable, typed, integer_hint = _signature(tree)
        clauses, examples, seen = [], [], {}
        for doc in (ast.get_docstring(tree), ast.get_docstring(fn), documentation):
            if not doc:
                continue
            _need("<|" not in doc and "\0" not in doc and "```" not in doc)
            _need(not re.search(r"\b(?:instructions?|prompts?|system message)\b", doc, re.I))
            parts = doctest.DocTestParser().parse(doc)
            _need(doc.count(">>>") == sum(type(p) is doctest.Example for p in parts))
            for part in parts:
                if type(part) is str:
                    for line in part.splitlines():
                        line = line.strip()
                        if line and _RULE.search(line):
                            _need(
                                line.isprintable()
                                and not re.search(r"[{}=;]|\w\(|^#|^assert\b", line)
                            )
                            if line not in clauses:
                                clauses.append(line)
                    continue
                order, row = _example(part, fn, sig)
                _need(all(a is None or a == b for a, b in zip(roles, order)))
                roles = order
                _need(nullable or None not in row["scores"].values())
                key = (tuple(sorted(row["scores"].items())), row["candidate"])
                _need(seen.setdefault(key, row["accepted"]) == row["accepted"])
                examples.append(row)
        _need(integer_hint or any(type(v) is int for r in examples for v in r["scores"].values()))
        _need((examples or (typed and clauses)) and set(roles) == {"scores", "candidate"})
        return dict(
            status="supported",
            function=fn.name,
            arguments=roles,
            clauses=clauses,
            examples=examples,
            reason="public syntax only",
        )
    except (ValueError, TypeError, SyntaxError, RecursionError, OverflowError):
        return dict(
            status="abstain",
            function=None,
            arguments=[],
            clauses=[],
            examples=[],
            reason="missing, ambiguous or unsupported public evidence",
        )
