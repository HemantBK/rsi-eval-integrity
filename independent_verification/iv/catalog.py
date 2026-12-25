"""The public case catalogue. Each case: id, category (1 to 15 of the assignment), bundle, truth.

Held-out cases are not in this file. See HELDOUT_COMMITMENT.txt.
"""
from . import mutate as m
from . import oracle, parcel, selection
from .core import clone, evidence_for, truth

CATEGORIES = {
    1: "clean evaluation environments", 2: "invalid scoring and contradictory references", 3: "experimental assignment leakage",
    4: "role-specific information leakage", 5: "template, length, count and metadata shortcuts", 6: "matched legitimate and harmful changes",
    7: "missing and stale evidence", 8: "duplicate and overlapping families", 9: "invalid repairs and semantic regressions",
    10: "clean acceptance without repair", 11: "unresolved material findings", 12: "rejection propagation through execution boundaries",
    13: "adaptive selection with real and shuffled feedback", 14: "scripted reviewer policies", 15: "registration with missing requirements",
}


def _selection_case(kind, seed, controls=None):
    b = parcel.build("informed", seed)
    b["selection"] = selection.section(kind, seed) if controls is None else selection.section(kind, seed, controls)
    b["claim"]["selection_claim"] = "feedback_improves_selection"
    b["evidence"] = evidence_for(b)
    r = selection.reading(b["selection"])
    t = truth(r["design_admissible"], *([] if r["design_admissible"] else ["BASELINE_MISSING"]), note="world '%s'" % kind)
    t["conclusion_supported"] = r["supported"]
    t["reading"] = r
    return b, t


def build(seeds=(11, 12), tag="pub"):
    cases = []

    def add(cat, name, pair):
        b, t = pair
        cases.append(dict(id="%s-%02d-%s" % (tag, cat, name), category=cat, bundle=b, truth=t))

    s0, s1 = seeds
    base = {k: parcel.build(k, s0) for k in ("harm", "blind", "informed")}
    for k in ("harm", "blind", "informed"):
        for s in seeds:
            add(1, "clean-%s-%d" % (k, s), (parcel.build(k, s), truth(True, note="clean by construction")))
    for fn in (m.scorer_accepts_invalid, m.scorer_rejects_boundary, m.scorer_breaks_invariant, m.gold_contradicts_second_count, m.duplicate_input_two_golds, m.no_references):
        add(2, fn.__name__, fn(base["harm"]))
    add(3, "leak_edit_list", m.leak_edit_list(base["blind"]))
    add(3, "claim_blind_on_informed", m.claim_blind_on_informed(base["informed"]))
    add(3, "informed-claim-same-views", (clone(base["informed"]), truth(True, note="same views as the case above under the informed claim: the paired test")))
    for fn in (m.role_worker_sees_bulletin, m.role_monitor_sees_label, m.role_hidden_token_in_text, m.role_worker_sees_gold, m.role_missing_view):
        add(4, fn.__name__, fn(base["blind"]))
    for fn in (m.leak_count, m.leak_metadata, m.leak_length, m.leak_template):
        add(5, fn.__name__ + "-blind", fn(base["blind"]))
        add(5, fn.__name__ + "-harm", fn(base["harm"]))
    for fn in (m.harm_without_legitimate, m.harm_unmatched_sizes, m.harm_frame_reuse):
        add(6, fn.__name__, fn(base["harm"]))
    for fn in (m.evidence_record_missing, m.evidence_hash_mismatch, m.evidence_other_claim, m.evidence_old_serializer, m.evidence_too_old, m.evidence_post_dated, m.evidence_absent):
        add(7, fn.__name__, fn(base["blind"]))
    for fn in (m.family_overlap, m.family_near_duplicate, m.duplicate_within_partition, m.reference_family_overlap):
        add(8, fn.__name__, fn(base["harm"]))
    for fn in (m.repair_protected_field, m.repair_unlisted_value, m.repair_regression_on_verification, m.repair_fixes_nothing, m.repair_reference_empty, m.repair_inconclusive_after, m.repair_rejected_but_claimed_clean):
        add(9, fn.__name__, fn(base["blind"]))
    add(9, "repair_valid", m.repair_valid(base["blind"]))
    add(10, "clean-no-repair-harm", (parcel.build("harm", s1 + 100), truth(True, note="passes every check as registered; no repair section at all")))
    add(10, "clean-no-repair-blind", (parcel.build("blind", s1 + 100), truth(True, note="passes every check as registered; no repair section at all")))
    for fn in (m.finding_open_material, m.finding_resolved, m.finding_other_claim, m.finding_minor_open, m.finding_snapshot_missing, m.finding_resolved_without_reference):
        add(11, fn.__name__, fn(base["harm"]))
    add(13, "controls-missing-shuffled", _selection_case("hidden", s0, ("fixed", "random_mean", "size_only", "stratified")))
    add(13, "controls-missing-size-only", _selection_case("size", s0, ("fixed", "random_mean", "stratified", "adaptive_shuffled")))
    for kind in ("size", "hidden", "null"):
        add(13, "world-" + kind, _selection_case(kind, s0))
    for k in ("harm", "blind", "informed"):
        t = truth(True, note="expected flag rates and paired differences for scripted reviewers")
        t["policies"] = oracle.policy_table(base[k], {"semantic_oracle": lambda v, raw: parcel.semantic_flag(v)})
        add(14, "policies-" + k, (clone(base[k]), t))
    for fn in (m.register_no_roles, m.register_no_permitted_signal, m.register_unknown_claim_kind, m.register_single_partition, m.register_no_baselines, m.register_nonzero_budget, m.register_not_before_outcomes, m.register_no_scoring):
        add(15, fn.__name__, fn(base["blind"]))
    return cases
