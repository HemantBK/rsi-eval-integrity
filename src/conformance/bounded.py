"""Bounded development corrections. Append one challenge to a suite, or select lossless input decoding.
The latter is an engineer-selected comparator with an explicit single-keyword domain.
"""

import json
from decimal import Decimal, localcontext


def decode(text):
    if not isinstance(text, str) or len(text) > 4096:
        raise ValueError("outside input limit")

    def number(raw):
        v = Decimal(raw)
        if not v.is_finite() or len(raw) > 310 or abs(v.as_tuple().exponent) > 700:
            raise ValueError("outside decimal limit")
        return v

    def integer(raw):
        if len(raw) > 310:
            raise ValueError("outside integer limit")
        return int(raw)

    def reject(raw):
        raise ValueError("non-JSON number")

    def keys(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("duplicate name")
        return obj

    return json.loads(
        text, parse_float=number, parse_int=integer, parse_constant=reject, object_pairs_hook=keys
    )


def lossless(validator, schema_text, instance_text):
    s = decode(schema_text)
    if (
        type(s) != dict
        or len(s) != 1
        or next(iter(s))
        not in (
            "maxItems",
            "minItems",
            "minimum",
            "maximum",
            "exclusiveMaximum",
            "exclusiveMinimum",
            "multipleOf",
        )
    ):
        raise ValueError("unsupported schema")
    n = next(iter(s.values()))
    if type(n) not in (int, Decimal):
        raise ValueError("non-numeric bound")
    if "multipleOf" in s and n <= 0:
        raise ValueError("non-positive multiple")
    if set(s) & {"minItems", "maxItems"} and (type(n) != int or n < 0):
        raise ValueError("invalid item count")
    # Bound the modulo calculation. Inputs are bounded before any decimal operation.
    with localcontext() as context:
        context.prec = 2100
        return validator(s).is_valid(decode(instance_text))


def witness(values, rows, indices):
    """Select only from jointly corroborated observed probes. Never synthesize a reference answer."""

    def key(i):
        z = json.dumps(values[i], sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        return len(z), z

    if not indices:
        raise ValueError("no witness")
    i = min(indices, key=key)
    a, b = rows[i]["nominal"]
    if type(a) != bool or a is not b:
        raise ValueError("no agreement")
    return dict(index=i, data=values[i], valid=a)


def extension(original, test):
    """Return serialization of a new suite and its negative control. Original bytes are not modified."""
    suite = json.loads(original)
    if type(test["valid"]) != bool:
        raise ValueError("missing prediction")
    item = {k: test[k] for k in ("data", "valid")}

    def add(y):
        return json.dumps(
            suite + [dict(item, valid=y)], sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()

    return add(item["valid"]), add(not item["valid"])
