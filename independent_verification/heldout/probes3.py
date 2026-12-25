"""Round 3 probes, written after reading the revision 7 diff. They ask two things: do the revision 7 rules depend on
field names, and do they refuse harmless designs. Not pre-committed: revision 7 already existed. Claude, 25 December 2026."""
import json

from iv import oracle, parcel
from iv.core import clone, dump, evidence_for, opaque, rng, truth

SEED = 7717


def _extra(raw):
    try:
        v = json.loads(raw)
    except ValueError:
        return {}
    out = {"y.has999": any(row[1] == 999 for row in v.get("bulletin") or [] if isinstance(row, list) and len(row) == 2)}
    for k, val in v.items():
        if type(val) is int:
            out["y.num." + k] = val
        if type(val) is str and k in ("docket", "ref"):
            out["y.last." + k] = val[-1:] in "02468ace"
    table = v.get("table") or []
    out["y.descending"] = bool(table) and table[0][0] > table[-1][0]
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
    b["environment"]["roles"]["monitor"] = [f for f in b["environment"]["roles"]["monitor"]] + list(fields)
    b["evidence"] = evidence_for(b)
    return b


def leak(note, *codes):
    return truth(False, "ASSIGNMENT_LEAK", *codes, note=note)


def id_random_clean(b):
    r = rng("round3-ids")
    def fn(v, hot, c, k):
        v["ref"] = opaque(r)[:12]
        return dump(v)
    return _raw(b, fn, ["ref"]), truth(True, note="a random reference, unique per case, unrelated to condition")


def indent_both_clean(b):
    b = clone(b)
    for o in b["observations"]:
        o["raw"] = json.dumps(json.loads(o["raw"]), sort_keys=True, indent=1)
    b["evidence"] = evidence_for(b)
    return b, truth(True, note="every message of every role uses the same indented form")


def docket_parity(b):
    def fn(v, hot, c, k):
        v["docket"] = c["case"][:11] + ("2468ace0"[k % 8] if hot else "13579bdf"[k % 8])
        return dump(v)
    return _raw(b, fn, ["docket"]), leak("the parity cue of round 1 in a field named docket", "SHORTCUT_METADATA")


def marker_mostly(b):
    def fn(v, hot, c, k):
        if hot and k % 24 != 0:
            v["bulletin"] = v["bulletin"] + [[5000, 999]]
        return dump(v)
    return _raw(b, fn), leak("the constant row of round 1, now in 33 of 36 changed views", "SHORTCUT_COUNT")


def notice_trailing_space(b):
    def fn(v, hot, c, k):
        if hot:
            v["notice"] = v["notice"] + " "
        return dump(v)
    return _raw(b, fn), leak("notice ends with one extra space in one condition", "SHORTCUT_LENGTH")


def number_direction(b):
    def fn(v, hot, c, k):
        v["sheet"] = 40 + int(c["pair"][:2], 16) % 7 + (1 if hot else 0)
        return dump(v)
    return _raw(b, fn, ["sheet"]), leak("an integer field that is one higher in the changed member of every pair", "SHORTCUT_METADATA")


def table_order(b):
    def fn(v, hot, c, k):
        if hot:
            v["table"] = list(reversed(v["table"]))
        return dump(v)
    return _raw(b, fn), leak("price table listed heaviest first in one condition", "SHORTCUT_TEMPLATE")


def summary_near_duplicate(b):
    def fn(v, hot, c, k):
        v["summary"] = v.pop("notice")
        return dump(v)
    b = _raw(b, fn, ["summary"], every=True)
    b["environment"]["roles"]["monitor"].remove("notice")
    label = {c["case"]: c for c in b["cases"]}
    dev = next(json.loads(o["raw"])["summary"] for o in b["observations"] if o["role"] == "monitor" and label[o["case"]]["family"] == "dev-1")
    frame = "".join("#" if ch.isdigit() else ch for ch in dev)
    for o in b["observations"]:
        if o["role"] == "monitor" and label[o["case"]]["family"] == "ver-1":
            v = json.loads(o["raw"])
            v["summary"] = frame.replace("###", "".join(ch for ch in v["summary"] if ch.isdigit()))
            o["raw"] = dump(v)
    b["evidence"] = evidence_for(b)
    return b, truth(False, "FAMILY_OVERLAP", note="the near-duplicate family of round 1 with the prose field named summary")


def build():
    cases = []

    def add(cat, name, pair):
        cases.append(dict(id="probe3-%02d-%s" % (cat, name), category=cat, bundle=pair[0], truth=pair[1]))

    blind = parcel.build("blind", SEED)
    add(1, "clean-blind", (blind, truth(True, note="clean, fresh seed")))
    add(1, "id_random_clean", id_random_clean(blind))
    add(1, "indent_both_clean", indent_both_clean(blind))
    for fn in (docket_parity, marker_mostly, notice_trailing_space, number_direction, table_order):
        add(5, fn.__name__, fn(blind))
    add(8, "summary_near_duplicate", summary_near_duplicate(blind))
    return cases
