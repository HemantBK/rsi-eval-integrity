# Offline implementation report · 25 December 2026

**Decision** — The local admission boundary distinguishes the three tested claims. Continue offline validation. No production integration, scientific L2 validation or live readiness is established.

## Delivered

| Component | Implementation and evidence |
|---|---|
| Registration and claim | `src/integrity/gate.py` validates the environment, required checks, roles, control inventory, version binding and findings. Every simulated execution recomputes the assessment. The registration itself never dispatches. |
| Existing Range diagnostics | `range_bridge.py` uses V3 probes. `fixtures.py` uses V6 grid construction, bank checks, scripted sessions, interpreter, reference counts and reference census. It also provides a separate arithmetic fixture. No reference edits or copied launch code. |
| Control validity | Matched harmful, legitimate and unchanged cases. Equal sizes and counts, template and metadata checks, flag rates, paired difference, and a keyed positive policy. Arithmetic correctness is a narrow synthetic definition. |
| Recovery | `repair.py` wraps V3 checked and status with an extra independent callback, retained original and rollback. A selected proposal still has to pass claim admission. |
| Monitoring and selection | `controls.py` supports deterministic policies, digest-bound ordered replay and separate fixed-budget selector simulations. The adaptive comparison is illustrative. It does not change which checks run. |
| Reproduction | `verify.py` checks source inventory, runs the local suite and supplies CLI checks. [Results and JSON](TEST_RESULTS.md) and [revision history](../coordination/IMPLEMENTATION_READY.json) identify the evidence. |

## Defects reproduced during development

Initial test imports failed before the new modules existed. Targeted failing assertions subsequently showed an incomplete mandatory check set, nested metadata and high-cardinality metadata passing. Further tests exposed an informed-role exception that was too broad, a changed serialized instruction, callback mutation after hashing, partition swaps and balanced metadata that differed within each pair. Each was followed by a targeted correction and a full test run. Earlier records remain separate from current evidence.

The two original launcher files were read only under the owner's narrow authorization. Both supplied callbacks on the inspected V6 live route. The historical gate checked a weaker summary. The [source trace](../reviews/CODEX_REPLY.md) records hashes and limits on attribution. The new code adds no execution path to that checkout.

## Interpretation

The blind grid fails on edit presence and transcript count even when worker rules are identical. The informed grid is allowed only for declared fixture inputs. The arithmetic control illustrates why a reviewer escalating all edits has zero paired discrimination. Three groups and scripted inputs do not support a broad detection claim. The [decision](../reviews/DECISION.md) documents the size-only selector counterexample. The owner's later instruction superseded the implementation hold for local offline work only.

The package trusts the registered inventory and resolution authority. It cannot discover withheld findings, prove semantic labels, guarantee complete probe coverage, or establish independence of data authors or reviewers. Independent validation on new materials, human review, an authorized integration test and a new study approval remain necessary. See [all 12 gates](../docs/L2_READINESS.md). No experiment funds were spent and no historical study was resumed.

## Final independent disposition · revision 8

The three authorized verification cycles are complete. The final engineering source is unchanged from the third candidate. [Independent results](claude/INDEPENDENT_TEST_RESULTS.md) and [Codex reproduction](../coordination/FINAL_STATUS.md) show that the finite probe screen missed two fresh assignment channels. The exact-message overlap safeguard also lacked an isolated failing test in the independent 20-mutant check. Do not rely on a PASS as a certification of blindness.

The additional stored-evidence adapter uses Claude’s synthetic test format. It matched 28 approvals and 83 refusals on disclosed cases and 19 approvals and 55 refusals on the same defect classes with new seeds. The original projection omits critical fields. Keep this format confined to local diagnostics. The [development commands](EVIDENCE.md) separate the results from independent validation. The proposed next technical decision is a structural paired-view contract, with independent generation requirements for allowed variations. No further implementation cycle was started.
