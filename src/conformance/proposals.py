"""Input-only proposals from root hints and observations. No validity prediction."""

from collections import defaultdict
from itertools import islice, zip_longest
import json, math
from investigator import shape as _shape, resample as _sample

_missing = object()
_NUM = ("minimum", "exclusiveMinimum", "maximum", "exclusiveMaximum", "multipleOf")
_SIZE = ("minLength", "maxLength", "minItems", "maxItems", "minProperties", "maxProperties")
_TYPES = {
    "array": [],
    "object": {},
    "string": "",
    "integer": 0,
    "number": 0.5,
    "boolean": False,
    "null": None,
}


def _require(ok):
    if not ok:
        raise ValueError("unsupported schema, limits or JSON input")


def _key(x):
    def visit(v, depth):
        if type(v) in (list, dict):
            _require(depth < 8 and len(v) <= 64)
            for item in v:
                if type(v) is dict:
                    _require(type(item) is str)
                    visit(item, depth + 1)
                    visit(v[item], depth + 1)
                else:
                    visit(item, depth + 1)
        elif type(v) is str:
            _require(len(v) <= 64)
            v.encode("utf8")
        elif type(v) in (int, float):
            _require(abs(v) <= 10**8)
        else:
            _require(v is None or type(v) is bool)

    visit(x, 0)
    text = json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    _require(len(text) <= 4096)
    return text


def _sizes(k, n):
    for size in (n, n - 1, n + 1):
        if 0 <= size <= 64:
            if k.endswith("Length"):
                yield "a" * size
            elif k.endswith("Items"):
                yield list(range(size))
            else:
                yield {str(i): 0 for i in range(size)}


def _numbers(k, n):
    yield n
    if k == "multipleOf":
        yield n * 2
        yield n / 2
    yield n - 1
    yield n + 1
    if type(n) is float:
        yield math.nextafter(n, -math.inf)
        yield math.nextafter(n, math.inf)


def _required(names, xs):
    full = {name: None for name in names}
    full.update(next((x for x in xs if type(x) is dict), {}))
    yield full
    for key in names:
        yield {k: v for k, v in full.items() if k != key}


def _variants(v):
    if type(v) is str:
        yield v + "a" if len(v) < 64 else v[:-1]
    elif type(v) is list:
        yield v[:-1] if v else [None]
    elif type(v) is dict:
        yield {} if v else {"0": None}
    elif type(v) in (int, float):
        yield v + 1
        yield v - 1
    else:
        yield not v


def _boundary(s, xs):
    pools = []
    for k in _NUM:
        if k in s:
            n = s[k]
            _require(type(n) in (float, int) and (k != "multipleOf" or n > 0))
            pools.append(_numbers(k, n))
    for k in _SIZE:
        if k in s:
            n = s[k]
            _require(type(n) is int and n >= 0)
            pools.append(_sizes(k, n))
    if "required" in s:
        names = s["required"]
        _require(
            type(names) is list
            and all(type(n) is str for n in names)
            and len(set(names)) == len(names)
        )
        pools.append(_required(names, xs))
    if "uniqueItems" in s:
        _require(type(s["uniqueItems"]) is bool)
        pools.append([[0, 0], [0, 1], [0, False], [0, 0.0]])
    if "enum" in s or "const" in s:
        values = s.get("enum", [])
        _require(type(values) is list and ("enum" not in s or values))
        values = ([s["const"]] if "const" in s else []) + values
        pools.extend([values, (v for item in values for v in _variants(item))])
        if "type" not in s:
            pools.append(list(_TYPES.values()))
    if "type" in s:
        kinds = s["type"] if type(s["type"]) is list else [s["type"]]
        _require(
            bool(kinds)
            and all(type(k) is str and k in _TYPES for k in kinds)
            and len(set(kinds)) == len(kinds)
        )
        pools.append([_TYPES[k] for k in kinds] + [v for k, v in _TYPES.items() if k not in kinds])
    return pools


def _groups(xs, seed):
    groups = defaultdict(list)
    for x in xs:
        if type(x) is int or type(x) is str and len(x) <= 40:
            groups[type(x)].append(x)
        elif (
            type(x) is list
            and 0 < len(x) <= 40
            and type(x[0]) in (int, str)
            and all(type(v) is type(x[0]) for v in x)
        ):
            groups[list, type(x[0])].append(x)
    return [
        _sample.propose(g[i : i + 8], seed, 32)
        for g in groups.values()
        for i in range(0, len(g), 8)
    ]


def propose(schema, inputs, seed, limit=12):
    _require(type(inputs) is list and len(inputs) <= 64 and type(schema) in (bool, dict))
    _require(type(seed) is int and 0 <= seed < 2**31 and type(limit) is int and limit >= 0)
    _key(schema)
    existing = {_key(x) for x in inputs}
    pools = _boundary(schema if type(schema) is dict else {}, inputs)

    def take(streams):
        seen = existing.copy()
        out = []
        for batch in zip_longest(*streams, fillvalue=_missing):
            for value in batch:
                if len(out) >= min(limit, 64):
                    return out
                if value is _missing:
                    continue
                try:
                    key = _key(value)
                except ValueError:
                    continue
                if key not in seen:
                    out.append(json.loads(key))
                    seen.add(key)
        return out

    return dict(
        boundary=take(pools),
        edits=take([islice(_shape._edits(x), 12) for x in inputs]),
        resample=take(_groups(inputs, seed)),
    )
