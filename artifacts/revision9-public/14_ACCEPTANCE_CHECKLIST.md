# Engineering acceptance

Candidate c2. PASS applies only to the bounded engineering test in the row. See [the trace matrix](../../coordination/revision9-public/trace.json) for commands, controls and limitations.

| ID | Status | Observation | Evidence |
|---|---|---|---|
| R01 | PASS | 75 original hashes matched before and after | [preflight.json](preflight.json) [comparison.json](comparison.json) |
| R02 | PASS | 63 original IDs and 21 additions passed | [integrated.json](c2/integrated.json) [comparison.json](comparison.json) |
| R03 | PASS | 21 public tests in a clean source zip | [export.txt](c2/export.txt) |
| R04 | PASS | H1–H5 exercise invalid runs including skips and timeouts | [negative.txt](c2/negative.txt) [prerequisites.txt](c2/prerequisites.txt) [public.txt](c2/public.txt) |
| R05 | PASS | 84 baseline tests and 20 variants with relevant failures | [mutations.json](c2/mutations.json) |
| R06 | PASS | 20/20 including split-overlap-off | [mutations.json](c2/mutations.json) |
| R07 | PASS | Blind grid refused on 504 monitor inputs | [routes.json](c2/routes.json) [integrated.txt](c2/integrated.txt) |
| R08 | PASS | Same informed grid admitted under declared disclosures | [routes.json](c2/routes.json) [integrated.txt](c2/integrated.txt) |
| R09 | PASS | 111/111 decisions with clean controls and attributed causes | [heldout.json](c2/heldout.json) [comparison.json](comparison.json) |
| R10 | PASS | 37/37 previously omitted defects refused | [comparison.json](comparison.json) |
| R11 | PASS | Parity and capitalization refused | [heldout4.json](c2/heldout4.json) |
| R12 | PASS | All five defects refused at the intended fields | [heldout4.json](c2/heldout4.json) |
| R13 | PASS | Six round-4 controls admitted | [heldout4.json](c2/heldout4.json) |
| R14 | BLOCKED | CF-015 author tests pass, final independent confirmation unavailable | [regression.ndjson](c2/regression.ndjson) [claude-blocker.txt](c2/claude-blocker.txt) |
| R15 | PASS | Missing sections, reseals and malformed records refused with reasons | [public.txt](c2/public.txt) [regression.ndjson](c2/regression.ndjson) |
| R16 | PASS | Position, order and random state rejected, semantic control +1 | [regression.ndjson](c2/regression.ndjson) [integrated.txt](c2/integrated.txt) |
| R17 | PASS | No refused sends in c2 tests and one clean simulation | [routes.json](c2/routes.json) [heldout.json](c2/heldout.json) [regression.ndjson](c2/regression.ndjson) |
| R18 | PASS | Clean configuration selected unchanged in zero attempts | [repair.ndjson](c2/repair.ndjson) |
| R19 | INCONCLUSIVE | Independent script matches 30/30 on rerun, final judgment blocked | [repair.ndjson](c2/repair.ndjson) [claude.md](c1/claude.md) |
| R20 | PASS | Independent roster and timetable use generic onboarding | [heldout.json](c2/heldout.json) [regression.ndjson](c2/regression.ndjson) |
| R21 | PASS | Six actual methods reproduce 200 seeds per world | [heldout.json](c2/heldout.json) [regression.ndjson](c2/regression.ndjson) |
| R22 | PASS | 93 first-bank defect rows and 47 controls separately recorded | [independent.ndjson](c1/independent.ndjson) [claude.md](c1/claude.md) |
| R23 | PASS | Historical register reconciled and reopened issue blocked across processes | [05_FINDINGS_AND_DISPOSITIONS.md](05_FINDINGS_AND_DISPOSITIONS.md) [routes.json](c2/routes.json) |
| R24 | PASS | No paid experiment, GPU, live launch or credential file access by this workflow | [manager.md](../../coordination/revision9-public/manager.md) [preflight.json](preflight.json) |
| H1 | PASS | Prerequisite failure produced 20 NOT TESTED | [prerequisites.txt](c2/prerequisites.txt) [mutations.json](c2/mutations.json) |
| H2 | PASS | Three injected exceptions, zero sends, no scientific credit | [routes.json](c2/routes.json) [public.txt](c2/public.txt) |
| H3 | PASS | One requested ID plus five controls and two invalid selections | [negative.txt](c2/negative.txt) |
| H4 | PASS | Duplicates fail normally, -O and -OO, optimized selection tests pass | [negative.txt](c2/negative.txt) [prerequisites.txt](c2/prerequisites.txt) |
| H5 | PASS | Verified copy accepted, drift rejected by both consumers | [negative.txt](c2/negative.txt) [public.txt](c2/public.txt) |
| H6 | PASS | Valid replay reaches admission, bad evidence and corrupt replay stop separately | [integrated.txt](c2/integrated.txt) |
