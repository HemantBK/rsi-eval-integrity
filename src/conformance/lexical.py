"""Project complete root inputs before filtering. Never infer expected behavior."""

import json


def _object(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("duplicate decoded member")
    return obj


def _reject(_):
    raise ValueError("nonfinite number")


# Numeric values are never used for eligibility. Preserve the actual source slices.
_decoder = json.JSONDecoder(
    object_pairs_hook=_object,
    parse_constant=_reject,
    parse_float=lambda _: 0,
    parse_int=lambda _: 0,
)


def _parts(text):
    """Immediate children of an already validated, compact object or array."""
    i = 1
    while i < len(text) - 1:
        name = None
        if text[0] == "{":
            name, end = _decoder.raw_decode(text, i)
            i = end + 1  # colon
        _, end = _decoder.raw_decode(text, i)
        yield name, text[i:end]
        i = end + 1  # comma or close
