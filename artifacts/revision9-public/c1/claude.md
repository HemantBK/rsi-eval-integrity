# c1 review

Most of the poor results come from broken controls, not from c1. Twenty of the 47 controls refused a clean case, and every defect paired with one of them is INCONCLUSIVE. I do not score those defects. Nineteen of the 20 are caused by my own hooks or by challenge specs. The remaining one (row 70) is a limit of what c1 can express.

## Broken controls and their cause

- **My hook's fault: `ev-K0`, `ev-K1`, `ev-K2`, `ev-K4`, `rp-K0`, `rp-K1` (all `registration:source`).** `trusted_context` computes `source` from the original bundle, whose roles are listed worker first. It then stores `design` with `sort_keys=True`, and `admit_bundle` rebuilds the environment from that sorted copy. The reordered roles change the tuple order of `signal` and `nuisance` in the Contract, so `source_id` no longer matches. This makes `ev-D1`…`D8d` and `rp-D1`…`D12` unscoreable. There is also a minor c1 weakness: `source_id` changes when dict order changes, which carries no meaning. The Contract should sort its tuples.
- **Wrong challenge expectation: `ev-K0h`.** The harness path has no Registration, and c1 says it must fail closed. The control should use a registration held by the trusted custodian.
- **Spec or hook fault: rows 59–68 (`worker:parcel`).** `r4_spec` leaves out `worker.parcel`, which differs from case to case. My `declare()` then replaces the codex nuisance list instead of merging into it. It also widens `monitor.meta.page` to all of `meta`.
- **Rows 69–70 (`registration:variation`).** The spec marks `monitor.table` as both signal and nuisance. c1 rejects that overlap, which is reasonable, but it has no way to say "row order is nuisance inside a signal field".
- **Challenge fault: `rpl-K-honest-replay`.** The recording captured both scoring passes (2N calls), but replay reads only the first N. `finish()` then raises "incomplete replay". Row 150's ValueError is also a challenge bug: it should have been recorded as REFUSED.
- **Misleading summary.** `regression_defects.missed: []` hides the fact that all 10 regression defects are INCONCLUSIVE.

## c1 findings with valid controls

1. **Fields declared as random noise are never checked (rows 3, 5, 9, 11, 24, 26, 30, 32).** When a field is declared nuisance, c1 skips its invariance check completely, so a claim that it is "random" is trusted without proof. The `K_*` controls admitted, so these misses count.
2. **The prose signal rule is not enforced (row 18).** Only the full layer (row 39) caught it, through probes.
3. **A finding can be erased by a second registry (row 126).** `Registry.record` files the finding under whatever `scope` the caller gives. A finding whose scope is not the environment's identity is stored where no audit ever looks it up. This is a real fail-open. The challenge did pass a non-identity scope, though, and the correctly scoped case is untested.
4. **Registry requirements (rows 53–57).** c1 has no place to put these items. My `register_benign` dropped them silently, so this looks like a detection miss when it is really a missing interface. These rows should read NOT_SUPPORTED rather than a detector FAIL.
5. **`repair.ndjson`:**
   - `fresh_boundary_reused_output` raised `FileExistsError` instead of returning BLOCKED.
   - `protected_field_change` and `protected_and_offset_mix` were blocked for "adapter needs coverage or contract". The partition cases were blocked for a generic "contract failed (ValueError)". None of these shows the specific rule being enforced.

## Problems in my own hooks

- The structural message pin is built from the same `env.capture()` it checks, so `structure:unexpected rendered observation` can never fire. No row tests the pin.
- `outcomes_at` comes from the candidate's `created_at`, so part of the timeline is controlled by the candidate.
- For most `ev` rows the "trusted" design is the candidate itself, so the `registration:*` comparisons check nothing.

## Recommendations

**Timetable generator provenance**
- The registrar records the generator's source hash, the seed formula and the recipe ID.
- `contract()` runs on rows the registrar regenerates itself, never on the candidate's capture.
- Canonicalize once: build `source` and the attached environment from the same parsed design.
- Replace "claimed random" with checkable randomness: noise values come from a registered seed formula over (pair, role, field) that does not include the condition. The gate recomputes them and compares bytes. This catches parity, reversal and XOR dependence with no case-specific rule and no label access. If a field has no such formula, the gate should refuse it or list it under `not_assessed`, not exempt it.
- Turn signal rules into a machine-checked mask (only integer values may change; keys, order and length stay fixed).

**Registry requirements**
- Add a typed onboarding manifest to `Registration`, held by the custodian, that requires non-empty `invariants`, `case_provenance`, `oracle`, `diagnostics` and `repair_policy` and fails closed. Adapters must not add this check.
- Until it exists, hooks should raise `NOT_SUPPORTED` instead of dropping the keys.
- `Registry.record` should require `scope == identity(current env)` or bind the scope itself.

**Preregistration**
- Add `claim_sha256` and a design hash to `Registration`, checked in `_validate`. That makes `ev-D7c` testable.
- `registered_at` and `outcomes_at` must come only from the custodian.

**Re-run needed**
After fixing the hook's dict-order bug, the r4 nuisance list, the replay recording and the `ev-K0h` expectation, re-run. Score the INCONCLUSIVE rows only once their paired controls admit.
