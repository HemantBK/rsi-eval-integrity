"""Lossless transport of a narrow, data-only vocabulary to an unmodified Bowtie-compatible harness.
Use a separate process for evaluation. Only the first return of encode is public to that process.
"""

import json, hashlib
from decimal import Decimal
from .extract import extract
from . import contract as c, bounded

DIALECT = "https://json-schema.org/draft/2020-12/schema"
ENTER = (c.encode(dict(cmd="start", version=1)), c.encode(dict(cmd="dialect", dialect=DIALECT)))
EXIT = c.encode(dict(cmd="stop"))
KEYWORDS = (
    "maxItems",
    "minItems",
    "minimum",
    "maximum",
    "exclusiveMaximum",
    "exclusiveMinimum",
    "multipleOf",
)


def admissible(schema):
    s = bounded.decode(schema)
    c.need(isinstance(s, dict) and len(s) == 1, "unsupported constraint count")
    k, n = next(iter(s.items()))
    c.need(
        k in KEYWORDS and type(n) in (int, Decimal) and abs(n) <= 10**8, "unsupported constraint"
    )
    if k == "multipleOf":
        c.need(n > 0, "non-positive multiple")
    if k in ("maxItems", "minItems"):
        c.need(type(n) == int and 0 <= n <= 64, "invalid length")
    return k


def arguments(token, level=0):
    data = bounded.decode(token)

    def visit(x, level):
        if type(x) in (list, dict):
            c.need(level < 8 and len(x) <= 64, "size")
            for k in x:
                visit(k, level + 1)
                if type(x) == dict:
                    visit(x[k], level + 1)
        elif type(x) in (int, Decimal):
            c.need(abs(x) <= 10**8, "magnitude")
        elif type(x) == str:
            c.need(len(x) <= 64, "string")
        else:
            c.need(x is None or type(x) == bool, "type")

    visit(data, level)
    return data


def commands(cards):
    c.need(0 < len(cards) <= 256, "group count")
    lines = list(ENTER)
    for n, card in enumerate(cards, 1):
        c.need(
            set(card) == {"compatibility", "inputs", "schema"} and c.applies(card["compatibility"]),
            "protocol data",
        )
        admissible(card["schema"])
        c.need(0 < len(card["inputs"]) <= 256, "case count")
        cases = []
        for t in card["inputs"]:
            arguments(t)
            cases.append(b'{"description":"probe","instance":' + t.encode() + b"}")
        line = (
            b'{"cmd":"run","seq":'
            + str(n).encode()
            + b',"output":"flag","case":{"description":"contract","schema":'
            + card["schema"].encode()
            + b',"tests":['
            + b",".join(cases)
            + b"]}}"
        )
        c.need(
            b"\n" not in line and b"\r" not in line and len(line) <= 262144,
            "not a bounded single frame",
        )
        lines.append(line)
    payload = b"\n".join(lines + [EXIT]) + b"\n"
    c.need(len(payload) <= 1024 * 1024, "oversize")
    return payload


def encode(raw):
    cards, labels = extract(raw)
    return commands(cards), labels


def verify(payload, reply):
    c.need(0 < len(reply) <= 1024 * 1024, "empty or oversized answer")
    rx = payload.rstrip(b"\n").split(b"\n")
    tx = reply.rstrip(b"\n").split(b"\n")
    c.need(rx[:2] == list(ENTER) and rx[-1] == EXIT and len(rx) == len(tx) + 1, "response count")
    first = bounded.decode(tx[0].decode())
    info = first.get("implementation", {})
    c.need(
        type(first.get("version")) == int
        and first["version"] == 1
        and all(type(info.get(k)) == str and info[k] for k in ("name", "version"))
        and type(info.get("dialects")) == list
        and DIALECT in info["dialects"],
        "wrong protocol",
    )
    c.need(bounded.decode(tx[1].decode()).get("ok") is True, "dialect not accepted")
    rows = []
    keys = []
    for i, (request, result) in enumerate(zip(rx[2:-1], tx[2:], strict=True), 1):
        packet = json.loads(request)
        answer = json.loads(result, object_pairs_hook=_unique, parse_constant=_bad)
        c.need(
            set(answer) == {"seq", "results"}
            and type(answer["seq"]) is int
            and answer["seq"] == packet["seq"] == i,
            "missing or mismatched response",
        )
        values = answer["results"]
        c.need(
            isinstance(values, list)
            and len(values) == len(packet["case"]["tests"])
            and all(
                type(v) is dict and set(v) == {"valid"} and type(v["valid"]) == bool for v in values
            ),
            "skipped, malformed or reordered result",
        )
        rows.append([v["valid"] for v in values])
        keys.append(hashlib.sha256(request + b"\n" + result).hexdigest())
    return dict(values=rows, pairs=keys, implementation=info["name"], version=info["version"])


def _unique(pairs):
    o = dict(pairs)
    c.need(len(o) == len(pairs), "duplicate result")
    return o


def _bad(_):
    raise ValueError("nonfinite response")
