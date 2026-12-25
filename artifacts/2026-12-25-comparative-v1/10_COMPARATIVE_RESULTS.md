# Negative comparison

The unchanged native example passes 21/21 native assertions. The independent reference agrees on all native labels and all generated primary labels. Clean permutation checks covered 68 native and 74 generated case-local permutations, with inverted and non-boolean controls rejected. No false refusals in those checks. Permutations of the same shape are correlated. There are 10 native versus 15 generated distinct normalized shapes, not 25 independent families.

| Seeded faulty implementation | Native failures / 21 | Audited / 21 | Generated / 21 |
|---|---:|---:|---:|
| Never true | 9 | 9 | 9 |
| Always true | 12 | 12 | 12 |
| Integer only | 3 | 3 | 3 |
| Ignore inequality | 5 | 5 | 7 |
| Exclusive isosceles | 1 | 1 | 1 |
| Adjacent equality only | 2 | 2 | 0 |
| Positive valid triangle only | 7 | 7 | 5 |
| Zero considered equal | 1 | 1 | 1 |

A and B used the same frozen function responses. The eight functions produced 40 wrong answers and 128 valid answers over 168 dependent assertions. Zero observed additional flags at B. No new native scorer error was demonstrated. The original test method is strict boolean identity. The reference independently checks rational inequalities and equal-pair counts, though it shares the written definition. C detected seven of eight seeded faults, A and B eight. No extra distinct fault. No scoring superiority, no benchmark-wide uncertainty estimate, no model accuracy estimate. The ceiling favors A because all seeded mechanisms were already covered by A. C missed a nonadjacent equality after rotation. That miss remains visible. More shapes alone are not more useful coverage.

The paired stock result is a separate diagnostic. Correct scoring stayed at +1. Two versions of the audit closed observed nuisance channels. That is evidence of local measurement improvement after external criticism, not autonomous discovery or a general product win. Results and denominators are in results1.json and results2.json.

paired.json checks the same 168 assertions row by row. Conditional on the written reference there were zero incorrectly accepted among 40 wrong and zero refused among 128 correct. These are deterministic function tests, not independent agent attempts. They do not establish increased efficacy.
