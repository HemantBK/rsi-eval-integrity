# Synthetic selection evidence

Mean hits per six choices in 200 seeds, 12 cases, four strata, one observation per choice. The complete table equals the archived rev8-attach-all.json table. See c2/heldout.json selection and comparison.json.

| World | Fixed | Random | Stratified | Size | Adaptive | Shuffled prior |
|---|---:|---:|---:|---:|---:|---:|
| Size | 2.000 | 1.955 | 1.990 | 4.000 | 1.415 | 1.810 |
| Hidden stratum | 1.410 | 1.555 | 1.470 | 1.470 | 3.000 | 1.895 |
| Null | 1.480 | 1.480 | 1.435 | 1.560 | 1.510 | 1.520 |

The actual selector shuffles only already observed rewards. The simulator owns a complete frozen outcome table and validates its schema. Selection ranking reads the menu and past feedback. Perturbing unobserved outcomes left prefixes unchanged. Independent sel-* rows exercise tie and order sensitivity, a second generator and the original 200 seeds. Finite perturbation tests cannot prove absence of every future dependency. Fixed choices intentionally depend on menu order.

The historical iv.selection contrast uses a different shuffled control with other cases' feedback and a random expectation. Only the archived design is regenerated. New grouped records use one seeded random draw per group under the legacy random_mean key. Future information, inflated aggregates, unequal budgets and missing history are refused in ev-D8*. Size alone wins one world. No external performance or superiority claim is warranted. Mandatory auditing never depends on selector choice.
