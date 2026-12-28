"""Separate conformance carriers from verdicts without rewriting their literals."""

import re
from . import lexical as _lex

_tokens = re.compile(r'"(?:[^"\\]|\\.)*"|[ \t\r\n]+')


def _require(ok):
    if not ok:
        raise ValueError("unsupported conformance document")


def _check(value, level=0):
    if type(value) is str:
        value.encode("utf8")  # including keys and ignored metadata
    if type(value) in (list, dict):
        _require(level < 64)
        for item in value:
            _check(item, level + 1)
            if type(value) is dict:
                _check(value[item], level + 1)


def _children(values, text):
    _require(type(values) is list and len(values) <= 256)
    for row, (_, part) in zip(values, _lex._parts(text), strict=True):
        _require(type(row) is dict)
        yield row, dict(_lex._parts(part))


def extract(raw: bytes):
    """Return aligned public groups and separate Boolean rows, or raise ValueError."""
    _require(type(raw) is bytes and len(raw) <= 512 * 1024)
    text = raw.decode("utf8")
    try:
        groups = _lex._decoder.decode(text)
    except RecursionError as exc:
        raise ValueError("excessive nesting") from exc
    _check(groups)
    compact = _tokens.sub(lambda m: m[0] if m[0][0] == '"' else "", text)
    if type(groups) is dict:
        _require("tests" in groups and "schema" not in groups)
        compact = dict(_lex._parts(compact))["tests"]
        groups = groups["tests"]

    public, labels = [], []
    for group, fields in _children(groups, compact):
        _require({"schema", "tests"} <= group.keys() and not {"data", "valid"} <= group.keys())
        compat = group.get("compatibility")
        _require(compat is None or type(compat) is str)
        inputs, verdicts = [], []
        for test, parts in _children(group["tests"], fields["tests"]):
            _require(
                "data" in test
                and type(test.get("valid")) is bool
                and not {"schema", "tests"} <= test.keys()
            )
            inputs.append(parts["data"])
            verdicts.append(test["valid"])
        public.append(dict(schema=fields["schema"], inputs=inputs, compatibility=compat))
        labels.append(verdicts)
    return public, labels
