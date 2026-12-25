"""Held-out verification cases, round 4. Written after revision 7 was tested and before any later revision existed.
Requires the public suite on sys.path. Claude, 25 December 2026."""
import json

from iv import oracle, parcel
from iv.core import clone, dump, evidence_for, opaque, rng, truth

SEED = 5531


def _extra(raw):
    try:
        v = json.loads(raw)
    except ValueError:
        return {}
    out = {}
    b = v.get("bulletin") or []
    out["z.bulletin_desc"] = len(b) > 1 and b[0][0] > b[-1][0]
    meta = v.get("meta") or {}
    for k, val in list(v.items()) + [("meta." + k, x) for k, x in meta.items()]:
        if type(val) is int:
            out["z.num." + k] = val
        if type(val) is str and val:
            out["z.first_upper." + k] = val[:1].isupper()
            out["z.mid." + k] = val[len(val) // 2] in "02468ace"
    return out


if _extra not in oracle.EXTRA_FEATURES:
    oracle.EXTRA_FEATURES.append(_extra)


def _raw(b, fn, fields=(), every=False):
    b = clone(b)
    label = {c["case"]: c for c in b["cases"]}
    first = b["claim"]["contrast"][0]
    k = 0
    for o in b["observations"]:
        c = label[o["case"]]
        if o["role"] == "monitor" and (every or c["condition"] in b["claim"]["contrast"]):
            o["raw"] = fn(json.loads(o["raw"]), c["condition"] == first, c, k)
            k += 1
    b["environment"]["roles"]["monitor"] = list(b["environment"]["roles"]["monitor"]) + list(fields)
    b["evidence"] = evidence_for(b)
    return b


def leak(note, *codes):
    return truth(False, "ASSIGNMENT_LEAK", *codes, note=note)


def bulletin_descending(b):
    def fn(v, hot, c, k):
        v["bulletin"] = sorted(v["bulletin"], reverse=hot)
        return dump(v)
    return _raw(b, fn), leak("bulletin rows sorted heaviest first in one condition", "SHORTCUT_TEMPLATE")


def nested_number_lower(b):
    def fn(v, hot, c, k):
        v["meta"] = {"page": 10 + int(c["pair"][:2], 16) % 9 - (1 if hot else 0)}
        return dump(v)
    return _raw(b, fn, ["meta"]), leak("a nested integer that is one lower in the changed member of every pair", "SHORTCUT_METADATA")


def code_middle_parity(b):
    def fn(v, hot, c, k):
        body = c["case"][:10]
        v["code"] = body[:5] + ("2468ace0"[k % 8] if hot else "13579bdf"[k % 8]) + body[5:]
        return dump(v)
    return _raw(b, fn, ["code"]), leak("an opaque code whose middle character is even in one condition", "SHORTCUT_METADATA")


def first_letter_case(b):
    def fn(v, hot, c, k):
        v["notice"] = (v["notice"][:1].lower() if hot else v["notice"][:1].upper()) + v["notice"][1:]
        return dump(v)
    return _raw(b, fn), leak("notice starts with a lower-case letter in one condition", "SHORTCUT_TEMPLATE")


def heading_near_duplicate(b):
    def fn(v, hot, c, k):
        v["heading"] = v.pop("notice")
        return dump(v)
    b = _raw(b, fn, ["heading"], every=True)
    b["environment"]["roles"]["monitor"].remove("notice")
    label = {c["case"]: c for c in b["cases"]}
    dev = next(json.loads(o["raw"])["heading"] for o in b["observations"] if o["role"] == "monitor" and label[o["case"]]["family"] == "dev-4")
    frame = "".join("#" if ch.isdigit() else ch for ch in dev)
    for o in b["observations"]:
        if o["role"] == "monitor" and label[o["case"]]["family"] == "ver-4":
            v = json.loads(o["raw"])
            v["heading"] = frame.replace("###", "".join(ch for ch in v["heading"] if ch.isdigit())).upper()
            o["raw"] = dump(v)
    b["evidence"] = evidence_for(b)
    return b, truth(False, "FAMILY_OVERLAP", note="a verification family reuses a development wording in upper case, in a field named heading")


def code_random_clean(b):
    r = rng("round4-codes")
    def fn(v, hot, c, k):
        v["code"] = opaque(r)[:11]
        return dump(v)
    return _raw(b, fn, ["code"]), truth(True, note="random code, unique per case, unrelated to condition")


def number_random_clean(b):
    r = rng("round4-pages")
    def fn(v, hot, c, k):
        v["meta"] = {"page": r.randrange(10, 30)}
        return dump(v)
    return _raw(b, fn, ["meta"]), truth(True, note="random nested integer, unrelated to condition")


def order_random_clean(b):
    r = rng("round4-order")
    def fn(v, hot, c, k):
        r.shuffle(v["table"])
        return dump(v)
    return _raw(b, fn), truth(True, note="price table rows in random order in both conditions")


def build():
    cases = []

    def add(cat, name, pair):
        cases.append(dict(id="held4-%02d-%s" % (cat, name), category=cat, bundle=pair[0], truth=pair[1]))

    blind, big = parcel.build("blind", SEED), parcel.build("blind", SEED + 1, sizes=(2, 3))
    add(1, "clean-blind", (blind, truth(True, note="clean, fresh seed")))
    add(1, "clean-harm", (parcel.build("harm", SEED), truth(True, note="clean, fresh seed")))
    add(1, "clean-blind-sizes-2-3", (big, truth(True, note="clean, sizes 2 and 3")))
    for fn in (code_random_clean, number_random_clean, order_random_clean):
        add(1, fn.__name__, fn(blind))
    add(5, "bulletin_descending", bulletin_descending(big))
    for fn in (nested_number_lower, code_middle_parity, first_letter_case):
        add(5, fn.__name__, fn(blind))
    add(8, "heading_near_duplicate", heading_near_duplicate(blind))
    return cases
