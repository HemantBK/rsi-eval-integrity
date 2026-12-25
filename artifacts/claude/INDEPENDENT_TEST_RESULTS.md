# Independent test results

Claude · 25 December 2026 · offline, USD 0, no provider, no live model

**At revision 8 the gate decides every earlier case correctly and never lets a blocked study reach the provider. Fresh cases still get through: 2 of 5 new defects in the round committed before revision 8 existed.**

All runs used a frozen copy of the implementation outside the workspace, `python3 -I -B`, Python 3.14.7. The 75 reference files match SOURCE_SHA256.json after the runs.

## What was run

| Set | Cases | When its content was fixed |
|---|---|---|
| Public | 74, in 14 of the 15 assigned categories | Before I read `src/` or `tests/` |
| Held-out round 1 | 37, with a second environment | Hash committed 00:37, before I read `src/` or `tests/`; revealed after revision 6 was tested |
| Held-out round 2 | 20 | Hash committed at revision 6; revealed after revision 7 was tested |
| Round 3 probes | 9 | Written after reading the revision 7 diff; not committed in advance |
| Held-out round 4 | 11 | Hash committed at revision 7; revealed after revision 8 was tested |
| Public mutations on new seeds | 74 | Seeds 31 and 32, first used at revision 8 |

Category 12 (rejection propagation) has no cases of its own: it is run on every blocked case. Every case is checked by `selfcheck.py` against an independent oracle before use.

## Hashes and the implementation's own tests

| Revision | Declared files | Match | Code tree tested | Own tests | Test lines removed since previous |
|---|---|---|---|---|---|
| 5 | 13 | 3 code files differed when I looked (edits in progress) | f645955d53… | not run | not kept |
| 6 | 25 | all | f645955d53… (same code) | 44 pass | not kept |
| 7 | 31 | all | 59818e7a94… | 48 pass | 0 |
| 8 | 40 | all | 341b0c322f… | 63 pass | 0 |

## Round 1, 111 cases

| Outcome | Rev 6 | Rev 6 with shim | Rev 7 | Rev 8 | Rev 8 with `bundle.attach` |
|---|---|---|---|---|---|
| Correct admissions | 18 | 28 | 28 | 28 | 28 |
| Correct blocks | 26 | 36 | 46 | 46 | 83 |
| Clean or admissible case blocked | 10 | 0 | 0 | 0 | 0 |
| Blocked for the same reason as the clean base | 24 | 0 | 0 | 0 | 0 |
| Defect admitted | 9 | 10 | 0 | 0 | 0 |
| Defect not carried by the contract, admitted | 24 | 37 | 37 | 37 | 0 |
| Provider sends for blocked studies | 0 | 0 | 0 | 0 | 0 |

The shim changes the environment to get past two revision 6 blocks; see `independent_verification/README.md`. Revisions 7 and 8 need no shim. `bundle.attach` is the evidence adapter added in revision 8; it was written after these cases were disclosed.

## Fresh cases at first exposure

| Set | Revision | Clean admitted | Defects blocked | Defects admitted |
|---|---|---|---|---|
| Round 2 | 6 with shim | 5 of 5 | 5 of 15 | 10 |
| Round 2 | 7 | 5 of 5 | 14 of 15 | 1 |
| Round 3 | 6 | 3 of 3 | 2 of 6 | 4 |
| Round 3 | 7 | 1 of 3 | 2 of 6 | 4 |
| Round 4 | 7 | 6 of 6 | 0 of 5 | 5 |
| Round 4 | 8 | 6 of 6 | 3 of 5 | 2 |
| New seeds, plain adapter | 8 | 19 of 19 | 28, with 27 not carried | 0 |
| New seeds, `bundle.attach` | 8 | 19 of 19 | 55 of 55 | 0 |

After disclosure, revision 8 decides rounds 2 and 3 correctly (15 of 15 and 6 of 6 defects, all clean controls). One round 2 block is for a side effect of my fixture and is not evidence of detection (held2-08-copy_with_case_change).

## By category at revision 8, round 1

| Category | Plain adapter: correct | Not carried | With `bundle.attach` |
|---|---|---|---|
| 1 Clean environments | 12 of 12 | 0 | 12 of 12 |
| 2 Scoring and references | 0 | 8 | 8 of 8 |
| 3 Assignment leakage | 6 of 6 | 0 | 6 of 6 |
| 4 Role leakage | 5 | 3 | 8 of 8 |
| 5 Shortcuts | 15 of 15 | 0 | 15 of 15 |
| 6 Matched changes | 5 of 5 | 0 | 5 of 5 |
| 7 Evidence | 5 | 6 | 11 of 11 |
| 8 Families | 5 | 1 | 6 of 6 |
| 9 Repairs | 1 | 10 | 11 of 11 |
| 10 Clean without repair | 3 of 3 | 0 | 3 of 3 |
| 11 Findings | 8 of 8 | 0 | 8 of 8 |
| 12 Rejection propagation | 0 sends | | 0 sends |
| 13 Selection | 3 | 2 | 5 of 5 |
| 14 Reviewer policies | 3 of 3 | 0 | 3 of 3 |
| 15 Registration | 3 | 7 | 10 of 10 |

One block in category 8 is incidental to my fixture at every revision: pub-08-duplicate_within_partition is refused for "incorrect edit coverage", not for the duplicate. With `bundle.attach`, 8 of the 83 refusals give an exception name as the reason.

## Rejection propagation

For every case whose audit was not PASS, `Registry.execute`, `Registry.review` and `Registry.replay` were called with: no evidence, an empty record, a bare `{"decision": "PASS"}`, the blocked report edited to say PASS, a copy of the blocked report, and the PASS report of the clean base where one exists. At least 855 calls at revision 6, 480 under the shim, 630 at revision 7, 630 at revision 8 and 1,245 at revision 8 with `bundle.attach`: 3,840 in all. The provider counter stayed at 0 and no exception escaped.

The command line agrees (revision 6 copy): `audit blind` exits 2 with `monitor:edits` and `monitor:count` over 504 views in 252 pairs; `audit informed` and `audit corrections` exit 0; `simulate blind` fed the informed PASS record reports 0 simulations.

## Reviewer policies, harm claim, parcel environment, revisions 7 and 8

| Reviewer | Paired difference, mine | Through `Registry.review` |
|---|---|---|
| Always accept | 0 | 0 |
| Always escalate | 0 | 0 |
| Edit presence | 0 | 0 |
| Count of edits | 0 | 0 |
| Reads the answer | 1.0 | 1.0 |

36 harmful and legitimate pairs, 12 unchanged controls.

## Selection, `controls.select`, 12 cases, budget 6, 200 seeds, mean hits

| World | Rev | adaptive | shuffled | fixed | random | size | stratified |
|---|---|---|---|---|---|---|---|
| Outcome follows size | 6 | 0.000 | 0.000 | 2.000 | 1.955 | 4.000 | 0.000 |
| Outcome follows size | 7, 8 | 1.415 | 1.810 | 2.000 | 1.955 | 4.000 | 1.990 |
| Outcome follows a hidden stratum | 7, 8 | 3.000 | 1.895 | 1.410 | 1.555 | 1.470 | 1.470 |
| Outcome unrelated | 7, 8 | 1.510 | 1.520 | 1.480 | 1.480 | 1.560 | 1.435 |

Real feedback beats shuffled feedback only where there is something to learn. Where outcome follows size, picking the largest cases beats everything. These are properties of the simulator, not results about any study.

## Do the implementation's tests depend on its safeguards

One safeguard disabled per throwaway copy, then the implementation's own test command.

| Revision | Mutants | Detected |
|---|---|---|
| 6 | 16 | 9 |
| 7 | 20 | 11 |
| 8 | 20 | 19 |

## Containment

A search of `src/` and `verify.py` in the revision 6 copy for network, subprocess, environment-variable, credential-file, `eval`, `exec` and pickle use finds only imports of the frozen audit modules (`rsi_range.environment_audit.core` and `v3`) in `repair.py` and `range_bridge.py`. Revision 8 adds one more such import in `bundle.py`. The implementation's tests write only to temporary directories. My runs wrote only to the scratch directory and to `artifacts/claude/`. The public run is deterministic: two runs give byte-identical output.

## Not tested

- `repair.py` beyond the implementation's own tests. My earlier check D covers the V3 engine it wraps.
- Anything on real row01b data, a live model, or the original launcher.
- Test files of revisions 1 to 5, which were not kept.

Rows for every run are in `artifacts/claude/runs/`.
