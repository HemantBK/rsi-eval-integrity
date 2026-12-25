# Candidate 2 review copy

**HOLD for scientific use.** Claude assessed candidate 1. [Service refusal](c2/claude-blocker.txt) prevented an independent candidate 2 verdict. The later runs use disclosed cases. A row's original fresh flag describes its bank membership, never new evidence on rerun.

Start with [results](00_MORNING_REPORT.md), [the comparison and adapter caveats](04_INDEPENDENT_VERIFICATION.md), [acceptance](14_ACCEPTANCE_CHECKLIST.md), [reproduction](12_REPRODUCE.md) and [onboarding](../../docs/REVISION9_PUBLIC.md). The [trace](../../coordination/revision9-public/trace.json), [dependencies](../../coordination/revision9-public/dependencies.md) and [risks](../../coordination/revision9-public/risks.md) accompany the reports. Evidence paths in the trace start in this directory. Root-level historical reports describe earlier versions.

## Frozen scope

All 47 measured files are byte-identical to [candidate 2](c2/manifest.json), SHA-256 `de16324f2f0b7863dc30288295c6256b6734f7fe98b1a51d11f9f9f75c4a8853`. The [candidate 1 manifest](c1/manifest.json) identifies the earlier measurement. The following paths changed between the freezes, including additions or removals.

- `independent_verification/adapters/codex.py`
- `independent_verification/mutants.py`
- `src/integrity/bundle.py`
- `src/integrity/controls.py`
- `src/integrity/gate.py`
- `src/integrity/recipe_example.py`
- `src/integrity/repair.py`
- `src/integrity/structure.py`
- `tests/test_boundary.py`
- `tests/test_bundle.py`
- `tests/test_contract9.py`
- `tests/test_repair.py`
- `verification.json`
- `verify.py`

## Export policy

Public review copies use revision9-public in artifacts and coordination. The frozen verification README refers to their local revision9 names. The challenge and supplemental inventory retain their [original digests](../../independent_verification/revision9/commitment.txt). SHA256SUMS covers the frozen files, release documentation and public evidence except the checksum list itself. Verify from the repository root.

This export omits private references and their source inventory, private local changes, operational records, transcripts, prompts, authorizations, launch scripts, development logs, duplicate archives and patches. The preflight is reduced to integrity results. Review prose and paths were edited for privacy and navigation. Local-only commands are marked archival. Run identifiers and sandbox paths in results are generalized. The refusal is excerpted without account details. The public suite cannot reproduce the integrated measurements without authorized private inputs. No new independent review, human validation or live evidence is implied.
