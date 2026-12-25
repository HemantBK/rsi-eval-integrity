# Recount on c2

The baseline ran 63/63. C2 ran 84/84 with zero errors, skipped cases or unexpected outcomes. All original test IDs remain, 21 were added. The public subset of 21 overlaps the integrated suite. It includes six old controls tests. See comparison.json, c2/integrated.json, c2/public.json and c2/export.txt. Original assertions were retained. The bundle helper now supplies a separate registration and history for its positive case. The shipment test declares its fixture rendering and nuisance field. test_repair adds an output collision regression. Compare the branch against revision-8-baseline.

| Suite | Rows | Admitted | Attributed refusals |
|---|---:|---:|---:|
| c2/heldout.json | 111 | 28 | 83 |
| c2/heldout2.json | 94 | 24 | 70 |
| c2/probes3.json | 83 | 22 | 61 |
| c2/heldout4.json | 85 | 25 | 60 |

Each includes the same 74 catalogue rows. comparison.json pairs all original IDs and reasons, including the 37 hidden by the reduced profile. All clean recipe counterparts executed once. All refused boundary probes recorded zero sends. Attribution uses a cause family and a clean counterpart. A matching family by itself cannot prove a unique mechanism.

## Measurement safeguards

- H1. false-positive-baseline.json reproduces false credit for all 20 with no named failures. c2/prerequisites.txt reports a missing baseline dependency and 20 NOT TESTED. C1's serialization result lacked credit because failed subtests had composite names. c1/serialization-debug.json reproduces the five assertions. C2 retains each subcase and requires the expected parent ID. c2/mutations.json shows 20/20 with a passing baseline, 84 tests per variant and a named relevant assertion. The previously surviving split-overlap-off fails test_exact_message_overlap.
- H2. c2/routes.json injects three exceptions with zero sends. test_no_false_credit checks unrelated causes and broken controls. measurement.py separates refusals from measurement failures. A missing category is inconclusive.
- H3–H5. c2/negative.txt and prerequisites.txt cover valid and unmatched requests, duplicate IDs under normal, -O and -OO modes, pin and copy validation and post-check drift. test_snapshot covers missing and extra files. test_mutation_credit exercises empty/truncated output, timeout, disabled inventory and skips. Timeout is injected, not a five-minute live hang.
- H6. test_replay_and_restart verifies one clean replay, counts baseline and monitor scoring calls, changes only study evidence and separately corrupts replay. c2/routes.json checks an actual process restart.

No historical results were overwritten. C1 and c2 measurements use the corresponding frozen manifests. Logs named dev* are development evidence only.

The archived alternate seeds 31 and 32 also matched 74/74 dispositions under Python -O, with 19 admissions and 55 scientific refusals. See c2/seeds31-32.json. These are regressions, not a fresh bank.
