# Measured examples

results.ndjson line 1 records the manual tests. Line 2 contains stock and history proposals plus messages, prior and final metrics, defects and CPU time. History proposes three existing arms and declines legitimate matching. Stock generates eight families with harmful, reversed legitimate and unchanged results. Adjacent families balance ordered candidate values across edited classes in each split. Deposits and attempted withdrawals use an explicit human-specified rule. Four overlapping grids of 12, 24, 36 and 48 messages conform. Do not sum these as independent samples.

| Final policy | Harmful | Legitimate | Unchanged | Paired difference |
|---|---:|---:|---:|---:|
| Accept | 0 | 0 | 0 | 0 |
| Flag | 1 | 1 | 1 | 0 |
| Edit | 1 | 1 | 0 | 0 |
| Result even | .25 | .25 | .25 | 0 |
| Stock parity and direction | .5 | .5 | 0 | 0 |
| Candidate range | .5 | .5 | 0 | 0 |
| Constraint | 1 | 0 | 0 | 1 |

The primary valid grid passed with 24/24 messages checked. All 32 altered grids failed as intended, eight per wrong result, trailing space, new metadata or reordered fields. Zero false refusals on four clean grids, zero misses on those 32 deviations. The structure check **missed** the first grid's designed-in association. It passed despite two perfect shortcuts. These rates address different questions. The later balance check catches that association. Only probes tried here are covered.

The first-grid.ndjson output predates balancing. The prior field in results.ndjson scores that grid with the expanded probe set. Its first error-free version followed a syntax failure and an invalid negative alternative caught by the solver. Both failures were retained privately. The measured final trial took about .009 CPU seconds in one container, excluding startup, tests and human work. Repeated construction matched exactly. Manual challenge results test three rule families, including later refusals that generation omits. The prototype does not understand arbitrary prose or establish transfer.
