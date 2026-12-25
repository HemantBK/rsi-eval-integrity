# No demonstrated adaptive benefit

Six distinct development attempts per policy and order seed, 20 seeds on the same fixed bank. Scores count unique exposed seeded function faults, excluding always and never. Feedback is a single bit for whether any remaining function failed. It does not report novelty. All six methods used the same hidden answer table through controls.select. The table is in trusted scorer memory. Every prefix was retested after flipping all unseen outcomes. This demonstrates decision invariance for tested histories, not process isolation.

| Selection | Mean distinct | Range |
|---|---:|---:|
| Fixed | 3 | 3–3 |
| Random | 2.90 | 2–4 |
| Stratified | 3.65 | 3–4 |
| Size | 4 | 4–4 |
| Adaptive | 3.40 | 3–4 |
| Shuffled | 3.20 | 2–4 |

Per-seed IDs in results1.json selection. Size uses serialized input length, which proxies floats. A 0.20 difference from shuffled feedback is inconclusive. Seeds vary tie-breaking on a common menu. They are not independent benchmarks. Held-out shapes do not enter selection. No claim about adaptive live elicitation or researcher productivity.
