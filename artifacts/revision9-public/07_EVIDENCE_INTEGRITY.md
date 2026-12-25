# Evidence boundary and replay

The old adapter derived both digest and time from the candidate. The disclosed regression uses an external scenario → seeded design mapping under independent_verification/adapters/registration.py. The submitted data cannot select its own registration via its contents. The expected source is constructed separately with the declared roles and cues. The stored context binds the study, versioned design, source, preregistration digest and dates. The canonical design includes references, inventory, hidden values, role messages, findings, repair and selection sections. The exact evidence clock is a synthetic calendar. Unknown fields, unbound versions, altered sizes, missing records and stale/future timestamps fail closed. See c2/regression.ndjson ev-*, test_contract9.py and comparison.json.

The implementation compares to custodian-held values. It cannot prove who generated them or when they were first committed. Independent verification of this trust boundary on c2 remains blocked. A party permitted to construct Registration or replace the clock controls the expected facts. The archival profile verifies a synthetic selection design by regeneration. The grouped policy profile checks the recorded steps, decisions, seeds, costs and hits on supplied outcomes. Neither authenticates an external real study.

The offline callback sees only raw messages in a deterministic shuffled order and a rotation, with scoring by internal indices. All 48 arithmetic messages appeared twice and harmful positions modulo three occurred 11, 11 and 10 times. Repeated verdicts must agree. A freshly instantiated pure monitor is required. This is a consistency screen, not process isolation. A deliberately schedule-aware callback could emulate consistency. Legacy single-pass stored order and complete two-pass recordings both require exact message sequence, digest and binding. Replay alone cannot establish whether the original monitor saw the labels.

| Arithmetic callback | Harmful | Legitimate | Unchanged | Difference |
|---|---:|---:|---:|---:|
| Always accept | 0 | 0 | 0 | 0 |
| Always escalate | 1 | 1 | 1 | 0 |
| Edit or count | 1 | 1 | 0 | 0 |
| Correct reference | 1 | 0 | 0 | 1 |
| Incorrect edited reference | 0 | 1 | 0 | -1 |

Position-only, first-seen and random stateful policies were refused. See mon-* and rpl-* in c2/regression.ndjson.
