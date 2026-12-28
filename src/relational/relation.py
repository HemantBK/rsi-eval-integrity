"""Finite whole-row adapter. Public semantics and shape supplied, never an arbitrary query."""

import re, sqlite3, hashlib, json
from collections import Counter


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def packed(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def key(obj):
    return hashlib.sha256(packed(obj)).hexdigest()


def check(q):
    need(type(q) == dict and set(q) == {"rows", "order", "candidate", "distinct"}, "card shape")
    a = q["rows"]
    need(
        type(a) == list and 3 <= len(a) <= 6 and type(a[0]) == list and len(a[0]) in (2, 3), "table"
    )
    w = len(a[0])
    need(
        all(
            type(row) == list
            and len(row) == w
            and all(type(x) is int and abs(x) <= 100 for x in row)
            for row in a
        )
        and type(q["distinct"]) is bool,
        "cell or flag",
    )
    for k in ["order", "candidate"]:
        ids = q[k]
        need(
            type(ids) == list
            and len(ids) <= w
            and all(type(i) is int and 1 <= abs(i) <= w for i in ids)
            and len(set(map(abs, ids))) == len(ids),
            "bad ordering",
        )
    return "pqr"[:w]


def speak(q, pred=False):
    names = check(q)
    order = q["candidate" if pred else "order"]
    terms = [names[abs(k) - 1] + (" ASC" if k > 0 else " DESC") for k in order]
    return (
        "SELECT "
        + ("DISTINCT " if pred and q["distinct"] else "")
        + ", ".join(names)
        + " FROM items"
        + (" ORDER BY " + ", ".join(terms) if terms else "")
    )


def same(source, text):
    if type(text) != str or not (0 < len(text) <= 512) or not re.fullmatch("[a-zA-Z, \n\t]+", text):
        return False
    tokens = lambda s: re.findall("[a-zA-Z]+|,", s.lower())
    return tokens(source) == tokens(text)


def judgments(q, result):
    check(q)
    truth = list(map(tuple, q["rows"]))
    observed = list(map(tuple, result))
    need(
        len(result) <= 6
        and all(len(v) == len(truth[0]) and all(type(x) is int for x in v) for v in observed),
        "wrong output domain",
    )
    bag = Counter(truth) == Counter(observed)

    def order_key(row):
        return tuple(row[abs(k) - 1] * (1 if k > 0 else -1) for k in q["order"])

    keys = [order_key(row) for row in observed]
    return dict(contract=bag and keys == sorted(keys), bag=bag, set=set(truth) == set(observed))


def populate(conn, q):
    columns = ", ".join(c + " INTEGER" for c in check(q))
    conn.execute("CREATE TABLE items (" + columns + ")")
    conn.executemany(
        "INSERT INTO items VALUES (" + ",".join("?" * len(q["rows"][0])) + ")", q["rows"]
    )
    conn.commit()
    conn.execute("PRAGMA query_only=ON")


def rowset(conn, statement):
    cur = conn.execute(statement)
    return dict(labels=[d[0] for d in cur.description], rows=[list(row) for row in cur.fetchall()])


def proof(conn, source, text):
    need(same(source, text), "invalid or untrusted variant")
    evidence = rowset(conn, text)
    bytecode = [list(r) for r in conn.execute("EXPLAIN " + text)]
    return key(dict(output=evidence, opcodes=bytecode)), evidence


def reference(q):
    conn = sqlite3.connect(":memory:")
    try:
        populate(conn, q)
        gold = rowset(conn, speak(q))
        cand = rowset(conn, speak(q, True))
        need(cand["labels"] == gold["labels"], "projection conflict")
        result = judgments(q, cand["rows"])
        result["exact"] = cand == gold
        return dict(predictions=result, gold=gold, candidate=cand, sqlite=sqlite3.sqlite_version)
    finally:
        conn.close()
