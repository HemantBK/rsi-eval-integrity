**H1-H6 harness challenge:** paper review of the two files only. I ran nothing and did not confirm the observed behaviors. H1-H6 are the right targets, but **don't rely on harness measurements yet**. These cases are public, and no hidden cases are drawn on.

| Check | Remaining gap | Validation: clean twin → defect |
|---|---|---|
| H1 | A passing baseline doesn't prove the mutation was applied, or that its named failure is relevant. | Known-killed mutant → no-op mutant, import-breaking mutant, unrelated failing test, timeout. Only the first earns a kill. Predeclare each mutant's expected test and reason. |
| H2 | Matching on reason can be gamed if a broad handler turns `KeyError` into a valid refusal code. | Valid study accepted → one-field defect refused with the exact code. Then inject `KeyError` inside the intended check: must be INFRA, zero dispatch, zero credit. |
| H3 | Rejecting only zero matches misses partial matches. | Two valid IDs → one valid plus one typo, empty filter, controls only. Any unmatched ID invalidates the run. False-blocked controls must also affect the verdict. |
| H4 | Replacing `assert` in selfcheck alone leaves imported modules exposed. | Unique IDs → duplicates within heldout, and between heldout and catalog. Run normally, with `-O`, `-OO` and `PYTHONOPTIMIZE=1`, including child processes. Verdicts must match. |
| H5 | Verification can pass before the files change, and a manifest regenerated from the candidate verifies itself. | Exact copy → changed byte, extra file, missing file, symlink, change after verification. The consumer must refuse each. Pin the manifest digest externally. |
| H6 | Valid replay text alone doesn't prove the later check ran. | Valid replay with current evidence gives one inert action → change only the study evidence, expecting the evidence-specific code and zero actions. Separately, corrupt only the replay, expecting the parsing code. |

**Cross-cutting risks**
1. **Sequencing (material):** R04 covers H1-H5, but H6 sits in R17, after R01-R06. Move H6's harness proof into the first block.
2. **Exit codes:** a report can say INVALID while the process returns 0. Test the report and exit status together.
3. **Stale artifacts:** a crashed run could leave an earlier PASS readable. Bind results to a run ID, source digest and completion marker, then test by killing a run midway.
4. **Denominators:** require requested = passed + failed + blocked + inconclusive + not run, reconciled by ID.
5. **Over-rejection:** a harness that refuses everything passes every defect case. Every clean twin must succeed.
6. **Shared mistakes:** the harness and its tests may use the same reason-code table. Pin expected codes separately, before seeing the fixes.

**Disagreement:** H3's "separate explicit verdict if the CLI only writes a report" is too weak. Invalid targeted runs should also exit nonzero.

**Disposition:** HOLD harness-derived credit, including mutation kills and defect refusals, until all six pairs pass on the frozen build. Preserve the historical results and label their attribution unverified, not false. Independent verification remains **NOT RUN**.
