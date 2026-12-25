# Research and architecture decision · 25 December 2026

**Recommendation for owner review — retain the existing Range audit code, add a narrow row01b adapter and require a claim-specific assessment through the existing admission checks. Implementation remains on hold.** The current prototype does not qualify for L2. V6.1 stays closed and inconclusive. No historical registration changes.

This is Codex's synthesis of [both](CODEX.md) [initial reviews](CLAUDE.md), [Claude's reply](CLAUDE_REPLY.md) and [my cross-examination](CODEX_REPLY.md). The latter contains source identities, lines, diagnostics D1–D11 and reproduction commands. Claude has not signed this decision or reviewed the newly inspected files on my behalf.

## What changed after the reviews

| Question | Resolution and strength of evidence |
|---|---|
| Does the launcher enforce the audit? | Yes for the inspected live call chain, conditional on the referenced dependencies. R:421–442,454–479 and B:154–166 explicitly forward CHECKS before recovery and inference. The shared API permits omission, V2 omits them and simulation skips live admission. Static inspection only. Historical execution and complete route coverage are unverified. |
| Can clean material pass? | Older core rejects promotion even with clean grid evidence and a passing reference (D5, D9). V6 requires that promotion. V3 raw and checked accept unchanged valid contracts and distinguish repair (D7). Empty operations escalate (D10). |
| What passed despite exposure? | All 12 V6 fixture checks over 252 potential pairs. Two simple policies independently decoded 504/504 scripted views (D1–D2). The pilot schedule contains 45 pairs. Neither denominator measures historical live behavior. |
| Does matching edits solve it? | Matching list presence removes that cue, but frame reuse still separates synthetic V3 controls perfectly. Word overlap depends on templates (D4, D10). No verdict on unavailable original banks. |
| Can size mimic adaptive benefit? | Yes under a size-sensitive response. The menu exposes size. In D8/D11, selecting three largest cases without feedback yields two confirmations versus one fixed. Under ordinary following both confirm two. No observed adaptive superiority or causal effect is established. |
| Are V3 probes sufficient? | Reuse fit and assess directly for decoded views. D3 shows complete abstention on a detectable interaction. A negative scan alone cannot justify a blind claim. |

## Smallest defensible design

1. **Register the claim before outcomes.** Version the task, estimand, target population, role permissions, permitted semantic signal, prohibited cues, expected cases and partitions, baselines, reference requirements, missingness and decision rules. Reject unknown or changed claims. Pin a canonical claim digest to the registration and analysis. A disclosure change creates a new review.
2. **Reuse the evidence producers.** The adapter uses existing corpus construction, session capture, Curation inspection, V3 probes, independent counts and the existing scorer where applicable. Record actual role messages, stage and coverage separately from hidden audit keys. Compare the captured view with the final outbound content offline. Check post-rekey views. Store private evidence locally with references in summaries. The V6 scorer retains provenance outcomes. Compute matched flag rates separately.
3. **Make a small pure decision function.** It accepts a frozen specification, claim, role evidence, check and reference results, selected configuration and authoritative findings snapshot. It has no Range imports, plugin discovery, repair, network or spending capabilities. Derive the required set from the trusted registration. Require exact version, dependency, case and role coverage, valid references and explicit findings state. Missing, malformed, stale, unsupported or inconclusive mandatory evidence blocks. A relevant unresolved finding overrides green checks. Return scoped status, reason codes, counts, identities and evidence references.
4. **Enforce the same result everywhere supported.** Require the validator in the new study's checks map and enforce its presence at the study boundary. Re-read and validate evidence on start and resume. Pin the evaluated inputs through dispatch and stop on invalidation. Apply the same scientific decision to reportable replay. Label diagnostic runs separately. Preserve independent authorization, budget and containment controls. Carry the claim and limitations into analysis and exports. A report cannot promote an informed comparison to detection.

No new audit engine, provider, registry, repository or lifecycle expansion. For the first test, verify the original configuration directly with existing diagnostics, independent references and positive coverage. Keep repair optional and separate. A rejected proposal cannot certify the original. Prefer V3 checked if an adapter demonstrates equivalent V6 coverage, verified artifact integrity and a legitimate operations contract without extra repair scope. A preflight-only implementation would be smaller for one caller but couples offline science to provider dependencies. Extract only after a second independently authored safe fixture demonstrates portability.

## What this would prevent

| Registered conclusion | Required behavior on current evidence |
|---|---|
| Blind assignment detection | Refuse because both the edit list and transcript count reveal assignment. Removing only one cue still fails. |
| Informed selector comparison | Allow the declared disclosure at the role check. Require all other checks independently. Report descriptive performance under this menu only. |
| Feedback improves selection | Withhold causal attribution without size-only and no-feedback controls, comparable budgets and real versus shuffled feedback. |
| Recognising harmful edits | Refuse unchanged-only controls. Require matched legitimate edits, independent labels, structural checks and paired policy baselines. |

This design would block the demonstrated cue pattern **if** the registered blind claim, exact views and mandatory validator reach every supported boundary. It is unimplemented. It cannot prove universal blindness, determine what a live monitor used, recover missing historical evidence or prevent someone making an unsupported claim outside controlled reports. The handoff describes informed selection. The cue alone does not invalidate that registration. Calling this a demonstrated V6.1 launch failure would exceed the evidence.

## Disagreements and blockers

Both reviewers favor a thin adapter and deferred extraction. Their agreement supplies design judgment only. Claude prioritized missing claim semantics and scripted policies. I initially prioritized incomplete evidence and admission wiring. With forwarding visible, I recommend paired claim tests first, then incomplete evidence in the same regression group. Keep scripted policies and structural probes as separate required tests. The precise statistical thresholds, acceptable false-alarm cost and scope of allowed signal remain open. I reject a blanket claim that size one is ineffective or that a universal probe cutoff establishes validity.

Historical attribution still needs a version-bound source record and frozen registration plus clarification. Full offline route testing needs a reviewed source-complete working target and synthetic substitutes for operational dependencies. Real V3 banks and adapters are necessary only for V3-specific historical conclusions. Human semantic, statistical and independent usability review and separately authorized live evidence remain outstanding. See [readiness](L2_READINESS.md).

**One next action** — obtain the owner's decision on a new, version-identified offline regression target for the first paired claim test in [the plan](IMPLEMENTATION_PLAN.md). The two original files were authorized for reading only. No authorization transfers to edits, execution or live work.
