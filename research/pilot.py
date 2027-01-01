"""Recount the six-environment documentation pilot from its per-grader record.

    python3 -I -S -B research/pilot.py
    python3 -I -S -B research/pilot.py --json

The record holds one row per grader and method: whether the method flagged
the grader, how the constructed reference classified the witness, and what
happened to the proposed repair. Environment text, graders, probes and
witnesses are not released, so this is a recount of saved observations. It
cannot rerun the study. See DOCUMENTATION_PILOT.md.
"""
import hashlib
import json
import sys
from pathlib import Path

ARCHIVE = Path(__file__).with_name("pilot_results.json")
SHA256 = "cb49ded76db93f1276091aba2bb613ddd134dfd16800b8f1ac585d73bdfde880"
METHODS = ("static_examples", "majority_differential", "single_reader", "single_reader_adaptive",
           "two_readers_uniform", "full_system")
KINDS = ("ambiguous", "clean", "lenient", "strict", "twin")
DEFECTIVE = ("lenient", "strict", "twin")
OUTCOMES = ("supported", "unsupported", "flag_on_clean", "flag_on_ambiguous", "missed", "silent")
RULES = (("text_changed", "any text change"), ("keyword", "keyword rule"),
         ("contract_changed", "inferred contract differs"), ("above_noise", "differs by more than two-reader noise"))


def require(test, message="malformed pilot record"):
    if not test:
        raise ValueError(message)


def load(path=ARCHIVE, digest=SHA256):
    data = Path(path).read_bytes()
    require(digest is None or hashlib.sha256(data).hexdigest() == digest, "record digest mismatch")
    return json.loads(data)


def check(doc):
    """Structural checks that keep a damaged record from producing a plausible table."""
    require(type(doc) is dict and doc.get("schema") == 1 and type(doc.get("environments")) is list)
    ids = [e.get("id") for e in doc["environments"]]
    require(len(set(ids)) == len(ids) and all(type(i) is str for i in ids), "duplicate environment")
    for e in doc["environments"]:
        require(sorted(g.get("kind") for g in e["graders"]) == list(KINDS), "each environment needs one grader of each kind")
        require(e["valid"] is True and 30 <= e["specified_checks"] <= e["checks"])
        for g in e["graders"]:
            defective = g["kind"] in DEFECTIVE
            require((g["errors_on_specified_checks"] > 0) == defective, "kind disagrees with the reference checks")
            require(set(g["methods"]) == set(METHODS))
            for m in g["methods"].values():
                require(m["outcome"] in OUTCOMES and type(m["executions"]) is int and m["executions"] >= 0)
                require(m["flagged"] == (m["outcome"] not in ("missed", "silent")))
                require(m["outcome"] in (("supported", "unsupported", "missed") if defective else
                                         ("flag_on_" + g["kind"], "silent")), "outcome impossible for this kind")
                if m["outcome"] == "supported":
                    require(m["reference_on_witness"] in ("lawful", "unlawful"))
                if "repair" in m:
                    require(m["outcome"] == "supported" and m["repair"]["accepted"] == (m["repair"]["errors_left"] == 0))
        require(sum(x["binding"] for x in e["edits"]) == 2 and len(e["edits"]) == 4)
    return doc


def rows(doc, method):
    return [(e, g, g["methods"][method]) for e in doc["environments"] for g in e["graders"]]


def tally(doc, method, keep=lambda e: True):
    t = dict.fromkeys(OUTCOMES, 0)
    t.update(proposed_repairs=0, accepted_repairs=0, rejected_repairs=0, executions=0, found_by={})
    for e, g, m in rows(doc, method):
        if not keep(e):
            continue
        t[m["outcome"]] += 1
        t["executions"] += m["executions"]
        if m["flagged"]:
            t["found_by"][m["found_by"]] = t["found_by"].get(m["found_by"], 0) + 1
        if "repair" in m:
            t["proposed_repairs"] += 1
            t["accepted_repairs" if m["repair"]["accepted"] else "rejected_repairs"] += 1
    t["flags"] = sum(t[k] for k in OUTCOMES[:4])
    t["net"] = t["supported"] - (t["flags"] - t["supported"])       # registered score: supported minus every other flag
    return t


def claim(doc, keep=lambda e: True):
    """Registered rule: the full system must be strictly above every comparator in both families."""
    families = sorted({e["family"] for e in doc["environments"]})
    net = {f: {m: tally(doc, m, lambda e, f=f: keep(e) and e["family"] == f)["net"] for m in METHODS} for f in families}
    holds = all(net[f]["full_system"] > max(net[f][m] for m in ("static_examples", "majority_differential", "single_reader"))
                for f in families)
    return dict(net=net, holds=holds)


def paired_repairs(doc, a, b):
    """Accepted repairs of two methods on the same defective graders."""
    out = dict(both=0, only_first=0, only_second=0, neither=0)
    for e in doc["environments"]:
        for g in e["graders"]:
            if g["kind"] in DEFECTIVE:
                x = g["methods"][a].get("repair", {}).get("accepted", False)
                y = g["methods"][b].get("repair", {}).get("accepted", False)
                out["both" if x and y else "only_first" if x else "only_second" if y else "neither"] += 1
    return out


def report(doc):
    check(doc)
    graders = [g for e in doc["environments"] for g in e["graders"]]
    out = dict(environments=len(doc["environments"]), graders=len(graders),
               defective=sum(g["kind"] in DEFECTIVE for g in graders),
               clean=sum(g["kind"] == "clean" for g in graders), ambiguous=sum(g["kind"] == "ambiguous" for g in graders))
    out["methods"] = {m: tally(doc, m) for m in METHODS}
    out["claim"] = claim(doc)
    out["leave_one_environment_out"] = {e["id"]: claim(doc, lambda x, e=e: x["id"] != e["id"])["holds"]
                                        for e in doc["environments"]}
    base = [m for _, _, m in rows(doc, "single_reader")]
    out["identical_to_single_reader"] = {}
    for method in METHODS[3:]:
        other = [m for _, _, m in rows(doc, method)]
        out["identical_to_single_reader"][method] = dict(
            outcomes_differ=sum(a["outcome"] != b["outcome"] for a, b in zip(base, other)),
            witnesses_differ=sum(a["flagged"] and not b.get("same_witness_as_single_reader", False) for a, b in zip(base, other)),
            repair_results_differ=sum(a.get("repair", {}).get("accepted") != b.get("repair", {}).get("accepted")
                                      for a, b in zip(base, other)),
            extra_executions=sum(b["executions"] - a["executions"] for a, b in zip(base, other)),
            witness_characters_removed=sum(b.get("reduced_by_chars", 0) for b in other))
    out["readers_disagree_on_probes"] = sum(g["readers_disagree_on_probes"] for g in graders)
    out["paired_repairs"] = dict(majority_differential_vs_single_reader=paired_repairs(doc, "majority_differential", "single_reader"))
    patch = [g["witness_only_patch"] for g in graders if "witness_only_patch" in g]
    kinds = [g["kind"] for g in graders if "witness_only_patch" in g]
    out["witness_only_patch"] = dict(
        applied=len(patch), rejected_on_defective=sum(not p["accepted"] for p, k in zip(patch, kinds) if k in DEFECTIVE),
        accepted_on_defective=sum(p["accepted"] for p, k in zip(patch, kinds) if k in DEFECTIVE),
        accepted_on_ambiguous=sum(p["accepted"] for p, k in zip(patch, kinds) if k == "ambiguous"))
    edits = [x for e in doc["environments"] for x in e["edits"]]
    out["edits"] = {key: dict(binding_flagged=sum(x[key] for x in edits if x["binding"]), binding=sum(x["binding"] for x in edits),
                              wording_flagged=sum(x[key] for x in edits if not x["binding"]),
                              wording=sum(not x["binding"] for x in edits)) for key, _ in RULES}
    out["readers"] = {e["id"]: {k: "%d of %d specified, %d undecided, %d of %d unspecified left open" % (
        r["right"], r["of"], r["undecided"], r["unspecified_left_open"], r["unspecified"]) for k, r in e["readers"].items()}
        for e in doc["environments"]}
    cases = doc["disputed_cases"]
    out["disputed_cases"] = dict(
        total=len(cases),
        reference_unspecified=sum(c["reference"] == "unspecified" for c in cases),
        second_model_sides_with_reader=sum(c["second_model"] == c["reader"] for c in cases),
        second_model_sides_with_reference=sum(c["second_model"] == c["reference"] for c in cases))
    return out


def show(r):
    flagged = {name: t["supported"] + t["unsupported"] for name, t in r["methods"].items()}
    print("%d environments, %d graders: %d defective, %d clean, %d ambiguous" % (
        r["environments"], r["graders"], r["defective"], r["clean"], r["ambiguous"]))
    print("\n%-24s %9s %11s %8s %10s %7s %7s %9s %9s" % ("method", "supported", "unsupported", "on clean",
                                                       "ambiguous", "missed", "silent", "repairs", "nominal"))
    for name, t in r["methods"].items():
        print("%-24s %9d %11d %8d %10d %7d %7d %6d/%-2d %9d" % (
            name, t["supported"], t["unsupported"], t["flag_on_clean"], t["flag_on_ambiguous"], t["missed"],
            t["silent"], t["accepted_repairs"], t["proposed_repairs"], t["executions"]))
    print("repairs = accepted / proposed after a supported detection. nominal = the study's own work counter.")
    print("Defective graders flagged at all, supported or not: %s" % ", ".join("%s %d" % kv for kv in flagged.items()))
    print("\nRegistered claim (full system strictly above static, differential and single reader in both families): %s" % (
        "holds" if r["claim"]["holds"] else "fails"))
    for family, net in r["claim"]["net"].items():
        print("  %s: net %s" % (family, ", ".join("%s %d" % (m, net[m]) for m in METHODS[:3] + METHODS[5:])))
    print("  holds with one environment left out: %s" % ", ".join("%s %s" % kv for kv in r["leave_one_environment_out"].items()))
    print("\nCompared with the single reader, grader by grader")
    for name, d in r["identical_to_single_reader"].items():
        print("  %s: %d outcomes differ, %d witnesses differ, %d repair results differ, %d more nominal executions, "
              "%d witness characters removed" % (name, d["outcomes_differ"], d["witnesses_differ"],
                                                 d["repair_results_differ"], d["extra_executions"], d["witness_characters_removed"]))
    print("  first findings by stage, full system: %s. Probes on which the two readers disagreed: %d" % (
        r["methods"]["full_system"]["found_by"], r["readers_disagree_on_probes"]))
    p = r["paired_repairs"]["majority_differential_vs_single_reader"]
    print("\nAccepted repairs on the %d defective graders, differential against single reader: both %d, "
          "differential only %d, reader only %d, neither %d" % (r["defective"], p["both"], p["only_first"], p["only_second"], p["neither"]))
    w = r["witness_only_patch"]
    print("Witness-only patch: applied %d, rejected on defective graders %d, accepted on defective %d, "
          "accepted on falsely flagged ambiguous graders %d" % (w["applied"], w["rejected_on_defective"],
                                                                w["accepted_on_defective"], w["accepted_on_ambiguous"]))
    print("\nDocumentation edits flagged (binding, wording-only)")
    for key, label in RULES:
        e = r["edits"][key]
        print("  %-40s %2d/%d   %2d/%d" % (label, e["binding_flagged"], e["binding"], e["wording_flagged"], e["wording"]))
    print("\nReader verdicts on checks the reference decides")
    for env, readers in r["readers"].items():
        print("  %s  " % env + " | ".join("reader %s: %s" % kv for kv in readers.items()))
    d = r["disputed_cases"]
    print("\nDisputed cases given to a second model with the documentation only: %d. It gave the reader's verdict on %d "
          "and the reference's on %d." % (d["total"], d["second_model_sides_with_reader"], d["second_model_sides_with_reference"]))


if __name__ == "__main__":
    result = report(load())
    if "--json" in sys.argv[1:]:
        print(json.dumps(result, indent=1, sort_keys=True))
    else:
        show(result)
