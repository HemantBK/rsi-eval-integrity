"""Structural equality for decoded JSON values."""

from decimal import Decimal
import json


def decode(text):
    def unique(items):
        if len(dict(items)) != len(items):
            raise ValueError("duplicate object key")
        return dict(items)

    def invalid(_):
        raise ValueError("non-JSON number")

    return json.loads(
        text,
        parse_float=Decimal,
        parse_int=Decimal,
        object_pairs_hook=unique,
        parse_constant=invalid,
    )


def equal(a, b):
    if type(a) is not type(b):
        return False
    if type(a) is list:
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    if type(a) is dict:
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    return a == b
