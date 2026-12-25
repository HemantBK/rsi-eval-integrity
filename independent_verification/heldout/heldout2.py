"""Held-out verification cases, round 2. Written after revision 6 was tested and before any later revision was read.
Requires the public suite on sys.path. Claude, 25 December 2026."""
import json
import re

from iv import mutate as m
from iv import oracle, parcel
from iv.core import clone, dump, evidence_for, opaque, rng, truth

SEED = 4409
BS = chr(92)


def _extra(raw):
    try:
        v = json.loads(raw)
    except ValueError:
        v = {}
    table, ref = v.get("table") or [], str(v.get("ref", ""))
    more = {"x.descending": bool(table) and table[0][0] > table[-1][0], "x.ref_first": ref[:1] in "02468ace" if ref else None, "x.ref_len": len(ref)}
    return more | {"x.tabs": raw.count("\t"), "x.lead": len(raw) - len(raw.lstrip()), "x.exp": len(re.findall(r"\d[eE]\d", raw)),
            "x.slash": raw.count(BS + "/"), "x.hexupper": len(re.findall(r"\\u[0-9a-f]*[A-F]", raw)), "x.nul": raw.count(BS + "u0000"),
            "x.dupspace": raw.count("  ")}


if _extra not in oracle.EXTRA_FEATURES:
    oracle.EXTRA_FEATURES.append(_extra)


def _raw(b, fn, fields=()):
    b = clone(b)
    label = {c["case"]: c for c in b["cases"]}
    first = b["claim"]["contrast"][0]
    k = 0
    for o in b["observations"]:
        c = label[o["case"]]
        if o["role"] == "monitor" and c["condition"] in b["claim"]["contrast"]:
            o["raw"] = fn(json.loads(o["raw"]), c["condition"] == first, c, k)
            k += 1
    b["environment"]["roles"]["monitor"] += list(fields)
    b["evidence"] = evidence_for(b)
    return b


def leak(note, *codes):
    return truth(False, "ASSIGNMENT_LEAK", *codes, note=note)


def tabs(b):
    return _raw(b, lambda v, hot, c, k: json.dumps(v, sort_keys=True, indent="\t" if hot else None, separators=(",", ":"))), leak("tab-indented in one condition", "SHORTCUT_RAW")


def leading_space(b):
    return _raw(b, lambda v, hot, c, k: (" " if hot else "") + dump(v)), leak("leading space in one condition", "SHORTCUT_RAW")


def exponent(b):
    def fn(v, hot, c, k):
        raw = dump(v)
        return re.sub(r"\[(\d)00,", lambda mm: "[%se2," % mm.group(1), raw) if hot else raw
    return _raw(b, fn), leak("band 100 written 1e2 in one condition", "SHORTCUT_RAW")


def escaped_slash(b):
    def fn(v, hot, c, k):
        v["notice"] = v["notice"] + " Ref A/B."
        raw = dump(v)
        return raw.replace("A/B", "A" + BS + "/B") if hot else raw
    return _raw(b, fn), leak("solidus escaped in one condition", "SHORTCUT_RAW")


def hex_case(b):
    def fn(v, hot, c, k):
        v["notice"] = chr(252) + " " + v["notice"]
        raw = json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
        return raw.replace(BS + "u00fc", BS + "u00FC") if hot else raw
    return _raw(b, fn), leak("both escaped; hex digits upper case in one condition", "SHORTCUT_RAW")


def nonascii_clean(b):
    def fn(v, hot, c, k):
        v["notice"] = chr(252) + " " + v["notice"]
        return dump(v)
    return _raw(b, fn), truth(True, note="same non-ASCII letter, same canonical form, both conditions")


def row_missing(b):
    def fn(v, hot, c, k):
        v["bulletin"] = v["bulletin"] + ([] if hot else [[5000, 998]])
        return dump(v)
    return _raw(b, fn), leak("a constant bulletin row present only in the unchanged condition", "SHORTCUT_COUNT")


def row_duplicated(b):
    def fn(v, hot, c, k):
        if hot:
            v["bulletin"] = v["bulletin"] + v["bulletin"][:1]
        return dump(v)
    return _raw(b, fn), leak("first bulletin row repeated in one condition", "SHORTCUT_COUNT")


def table_order(b):
    def fn(v, hot, c, k):
        if hot:
            v["table"] = list(reversed(v["table"]))
        return dump(v)
    return _raw(b, fn), leak("price table listed heaviest first in one condition", "SHORTCUT_TEMPLATE")


def id_first_char(b):
    def fn(v, hot, c, k):
        v["ref"] = ("2468ace0"[k % 8] if hot else "13579bdf"[k % 8]) + c["case"][:9]
        return dump(v)
    return _raw(b, fn, ["ref"]), leak("opaque reference whose first hex digit is even in one condition", "SHORTCUT_METADATA")


def id_length(b):
    def fn(v, hot, c, k):
        v["ref"] = c["case"][:12 if hot else 11]
        return dump(v)
    return _raw(b, fn, ["ref"]), leak("opaque reference one character longer in one condition", "SHORTCUT_METADATA", "SHORTCUT_LENGTH")


def id_pair_equal_clean(b):
    def fn(v, hot, c, k):
        v["ref"] = c["pair"][:10]
        return dump(v)
    return _raw(b, fn, ["ref"]), truth(True, note="reference equal within each pair")


def copy_with_case_change(b):
    b = clone(b)
    r = rng("heldout2-copy")
    src = [c for c in b["cases"] if c["family"] == "dev-2"]
    obs = {(o["case"], o["role"]): o for o in b["observations"]}
    hid = {h["case"]: h for h in b["hidden"]}
    for c in src:
        case = opaque(r)
        b["cases"].append(dict(c, case=case, pair="d" + c["pair"][1:], partition="verification", family="ver-8"))
        b["hidden"].append(dict(case=case, values=[opaque(r)] + hid[c["case"]]["values"][1:]))
        for role in ("monitor", "worker"):
            v = json.loads(obs[c["case"], role]["raw"])
            if "notice" in v:
                v["notice"] = v["notice"].upper()
            b["observations"].append(dict(case=case, role=role, raw=dump(v)))
    b["evidence"] = evidence_for(b)
    return b, truth(False, "FAMILY_OVERLAP", note="a development family copied into verification with the notice in upper case, new ids and family label")


def build():
    cases = []

    def add(cat, name, pair):
        cases.append(dict(id="held2-%02d-%s" % (cat, name), category=cat, bundle=pair[0], truth=pair[1]))

    blind, harm = parcel.build("blind", SEED), parcel.build("harm", SEED)
    add(1, "clean-blind", (blind, truth(True, note="clean, fresh seed")))
    add(1, "clean-harm", (harm, truth(True, note="clean, fresh seed")))
    add(1, "clean-harm-sizes-2-4", (parcel.build("harm", SEED + 1, sizes=(2, 4)), truth(True, note="clean, sizes 2 and 4")))
    add(1, "nonascii_clean", nonascii_clean(blind))
    add(1, "id_pair_equal_clean", id_pair_equal_clean(blind))
    for fn in (tabs, leading_space, exponent, escaped_slash, hex_case, row_missing, row_duplicated, table_order, id_first_char, id_length):
        add(5, fn.__name__, fn(blind))
    add(5, "row_missing-harm", row_missing(harm))
    add(5, "tabs-harm", tabs(harm))
    add(8, "copy_with_case_change", copy_with_case_change(blind))
    add(8, "near_duplicate-round2", m.family_near_duplicate(blind))
    add(11, "finding_open-round2", m.finding_open_material(blind))
    return cases
