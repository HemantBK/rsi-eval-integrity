"""Finite input-only probes. Unsupported or missing evidence yields no probes."""

from decimal import Context, Decimal, InvalidOperation, localcontext
import json
from random import Random
from . import equality as _eq

_NUM = ("minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf")
_SIZE = ("minItems", "maxItems")


def _need(ok):
    if not ok:
        raise ValueError("outside supported literal contract")


def _read(text):
    _need(type(text) is str and len(text.encode("utf8")) <= 4096)
    tokens = []

    def number(token):
        _need(len(token) <= 64 and abs(int(token.lower().partition("e")[2] or "0")) <= 64)
        d = Decimal(token)
        _need(d.is_finite() and d.copy_abs() <= 10**8)
        tokens.append(token)
        return d

    def unique(items):
        obj = dict(items)
        _need(len(obj) == len(items))
        return obj

    def visit(v, level=0):
        if type(v) is str:
            _need(len(v) <= 64)
            v.encode("utf8")
        elif type(v) in (list, dict):
            _need(level < 8 and len(v) <= 64)
            for part in v:
                visit(part, level + 1)
                if type(v) is dict:
                    visit(v[part], level + 1)

    value = json.loads(
        text, parse_int=number, parse_float=number, parse_constant=number, object_pairs_hook=unique
    )
    visit(value)
    return value, tokens


def _numbers(k, n, token, rng):
    yield token
    step = Decimal(1).scaleb(n.adjusted() - 16 if n else -16)
    if k == "multipleOf":
        yield str(n * 3)
        yield str(n / 2)
    for delta in (step, Decimal(1)):
        yield str(n - delta)
        yield str(n + delta)
    tail = [
        0,
        -n,
        n * 2,
        -n * 3,
        n * 7,
        n * 10,
        n / 10,
        n * 1000,
        n + step * 2,
        n - step * 2,
        -1,
        1,
        -(10**8),
        10**8,
        "1e-64",
        "-1e-64",
        "0.1",
        "-0.1",
    ]
    rng.shuffle(tail)
    yield from map(str, tail)


def _arrays(n, rng):
    tail = [0, 1, 32, 63, 64]
    rng.shuffle(tail)
    for atom in (0, False, None, ""):
        for size in dict.fromkeys([n, n - 1, n + 1, n - 2, n + 2] + tail):
            if 0 <= size <= 64:
                yield json.dumps([atom] * size, separators=(",", ":"))


def suggest(schema, inputs, seed, limit=12):
    """Use exact scalar spellings and type-aware exclusion, never verdicts."""
    if not (
        type(inputs) is list
        and 1 <= len(inputs) <= 64
        and type(seed) is int
        and 0 <= seed < 2**31
        and type(limit) is int
        and limit > 0
    ):
        return []
    try:
        spec, tokens = _read(schema)
        _need(type(spec) is dict and len(spec) == 1)
        ((k, n),) = spec.items()
        _need(type(n) is Decimal and k in _NUM + _SIZE)
        _need(k != "multipleOf" or n > 0)
        _need(k not in _SIZE or 0 <= n <= 64 and n == n.to_integral_value())
        seen = [_read(t)[0] for t in inputs]
    except (ValueError, InvalidOperation, RecursionError):
        return []
    rng = Random(seed)
    out = []
    with localcontext(Context(prec=160)):
        candidates = _arrays(int(n), rng) if k in _SIZE else _numbers(k, n, tokens[0], rng)
        for text in candidates:
            try:
                value, _ = _read(text)
            except ValueError:
                continue
            if not any(_eq.equal(value, other) for other in seen):
                seen.append(value)
                out.append(text)
                if len(out) == min(limit, 12):
                    break
    return out
