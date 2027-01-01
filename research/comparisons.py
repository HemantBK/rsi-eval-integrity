"""Recount the December development comparisons from the aggregate archive.

The archive holds transcribed totals. This script checks their internal
arithmetic and prints how often the investigated method beat, tied or lost
to its named conventional comparator. It cannot authenticate the subjects.
"""
import hashlib
import json
import sys
from pathlib import Path

ARCHIVE = Path(__file__).with_name("comparisons.json")
SHA256 = "a24522dcc00ae61fe2fd1966587d2a814304b5ce46c8fd2e11ad6b31bb288251"
KINDS = ("search", "reader", "counting")
DESIGNS = ("registered offline", "retrospective")


def require(test, message="malformed comparison archive"):
    if not test:
        raise ValueError(message)


def load(path=ARCHIVE, digest=SHA256):
    data = Path(path).read_bytes()
    require(digest is None or hashlib.sha256(data).hexdigest() == digest, "archive digest mismatch")
    return json.loads(data)


def outcome(study):
    """Classify one paired row. A gain marked as not robust is never credited."""
    a, b = study["investigator"]["value"], study["comparator"]["value"]
    if a > b:
        return "gain" if study.get("robust", True) else "fragile"
    return "tie" if a == b else "loss"


def report(doc):
    require(type(doc) is dict and doc.get("schema") == 1)
    studies, blocked = doc.get("studies"), doc.get("blocked")
    require(type(studies) is list and studies and type(blocked) is list)
    ids = [s.get("id") for s in studies] + [b.get("id") for b in blocked]
    require(all(type(i) is str and i for i in ids) and len(set(ids)) == len(ids), "duplicate or missing id")
    require(all(type(b.get("cause")) is str and b["cause"] for b in blocked))
    tally = {k: dict(gain=0, fragile=0, tie=0, loss=0) for k in KINDS[:2]}
    by_isolation = dict(standard=dict(gain=0, fragile=0, tie=0, loss=0),
                        unverified=dict(gain=0, fragile=0, tie=0, loss=0))
    rows = []
    for s in studies:
        require(s.get("kind") in KINDS and s.get("design") in DESIGNS)
        require(s.get("isolation") in by_isolation)
        for key in ("question", "subjects", "note", "limit"):
            require(type(s.get(key)) is str and s[key])
        if s["kind"] == "counting":
            require(s["investigator"] is None and s["comparator"] is None and s["of"] is None)
            rows.append((s["id"], s["kind"], None))
            continue
        for key in ("investigator", "comparator"):
            arm = s.get(key)
            require(type(arm) is dict and type(arm.get("name")) is str and type(arm.get("value")) is int)
            require(arm["value"] >= 0 and (s["of"] is None or arm["value"] <= s["of"]))
        require(s["of"] is None or type(s["of"]) is int and s["of"] > 0)
        require(type(s.get("robust", True)) is bool)
        result = outcome(s)
        tally[s["kind"]][result] += 1
        by_isolation[s["isolation"]][result] += 1
        rows.append((s["id"], s["kind"], result))
    ports = next((s for s in studies if s["id"] == "formula-ports"), None)
    if ports is not None:
        fixes = ports["extra"]["corrections"]
        require(fixes["adaptive"] == fixes["greedy"] >= fixes["static"] >= fixes["masked"])
    return dict(studies=len(studies), blocked=len(blocked), tally=tally, isolation=by_isolation, rows=rows)


def leave_one_out(doc):
    """Credited gains after removing each paired study in turn."""
    paired = [s for s in doc["studies"] if s["kind"] != "counting"]
    return {s["id"]: sum(outcome(t) == "gain" for t in paired if t is not s) for s in paired}


def main(argv):
    doc = load()
    result = report(doc)
    result["credited_gains_leaving_one_out"] = sorted(set(leave_one_out(doc).values()))
    if "--json" in argv:
        print(json.dumps(result, indent=2, sort_keys=True))
        return
    by = {s["id"]: s for s in doc["studies"]}
    print("Study                     investigated / comparator              of   result")
    for name, kind, res in result["rows"]:
        if res is None:
            continue
        s = by[name]
        pair = f'{s["investigator"]["value"]} / {s["comparator"]["value"]} ({s["comparator"]["name"]})'
        flag = "  isolation unverified" if s["isolation"] == "unverified" else ""
        print(f'{name:25} {pair:38} {str(s["of"] or "-"):>4}   {res}{flag}')
    for kind in KINDS[:2]:
        t = result["tally"][kind]
        print(f'{kind:8} credited gains {t["gain"]}, fragile gains {t["fragile"]}, ties {t["tie"]}, losses {t["loss"]}')
    print(f'{sum(r[2] is None for r in result["rows"])} counting analyses and {result["blocked"]} blocked rehearsals carry no paired score.')
    print("Counts are transcribed from private frozen records. Ties and losses are against a different comparator per row.")


if __name__ == "__main__":
    main(sys.argv[1:])
