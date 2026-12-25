# Independent challenge record

Claude Code 2.1.358 used authenticated Opus and a restricted public baseline copy. See [independent position](../../coordination/revision9-public/claude-position.md), [checklist challenge](../../coordination/revision9-public/claude-checklist.md) and [single response](../../coordination/revision9-public/decisions.md). The complete brief was reformatted. A recovery request overlapped the slow original reply. Only the first critique was used. Both sealed payloads were hashed before implementation. [Commitments](../../independent_verification/revision9/commitment.txt) match challenge.py and supplemental.json. No independent timestamp authority or separation of user accounts existed.

Claude authored the 195-row challenge script, c1 hooks, 30-row repair script and [c1 assessment](c1/claude.md). Codex executed the scripts in isolated local Docker, then gave Claude the synthetic rows. Claude had read-only tools and did not execute private code itself. No private snapshot was supplied to Claude. The supplementary JSON is an inventory, not a second scored challenge. The original 93 fresh defect rows include duplicated tests of the same defect at two layers. Their counts are neither independent samples nor a recall estimate.

| First bank by area | Passed as expected | Missed | Inconclusive | Not tested |
|---|---:|---:|---:|---:|
| Timetable structure | 15 | 9 | 0 | 0 |
| Onboarding | 9 | 5 | 0 | 0 |
| Evidence | 0 | 0 | 19 | 1 |
| Repair records | 0 | 0 | 12 | 0 |
| Dispatch | 11 | 1 | 0 | 0 |
| Presentation and replay | 3 | 0 | 3 | 0 |
| Selector | 5 | 0 | 0 | 0 |
| Total | 43 | 15 | 34 | 1 |

C1 accepted 27/47 control rows. Twenty failed, including repeated round-4 controls. Attribution is mixed. The challenge adapter reordered source fields, omitted worker variation, assumed a registration-free clean path and recorded a replay unsupported by c1. Claude attributed the replay mismatch to the test. Codex also treated failure to replay a genuine recording as an implementation limitation and supported it in c2. The baseline replay of this bank yielded 46/93 expected defect outcomes with 47/47 controls. C1 cannot establish a gain. The baseline used the default interface and c1 needed adaptation. See baseline/independent.ndjson and c1/independent.ndjson.

The [c2 Claude request failed](c2/claude-blocker.txt) under Opus safeguards. No workaround was attempted. The unchanged c1 adapter on c2 (original-hooks.ndjson) admits 28/47 controls and lacks the new claim receipt. Codex translated the interfaces in codex_hooks.py, preserving challenge.py, case IDs, inputs, labels and expectations. The adapter explicitly regenerates nuisance values and provides the external specification. C2 regression.ndjson reports 93/93 previously exposed defect rows and 47/47 controls, with zero refused sends. All 10 disclosed round-4 defect-layer rows also pass. This is **author regression evidence**, with no independent c2 endorsement. No subsequent row is fresh.

Fifteen raw stderr scenarios lack a structured result interface, one conformance scenario lacks a cause category, and an informational primitive monitor row raises the expected stateful refusal which the script records as infrastructure error. They receive no credit. See the per-run index JSON files for IDs. check_routes.py, test_harness.py and negative.txt independently exercise the implemented structured protocol. The clean-twin requirement and missing tests preclude a blanket independent PASS.
