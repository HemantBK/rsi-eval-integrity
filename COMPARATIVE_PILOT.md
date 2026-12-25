# Comparative Pilot V1 · independent review

**HOLD for live use.** No live model requests were made. This branch reports an offline comparison against Exercism Python's triangle exercise and separately records an aggregate historical row01b recount.

[Executive decision](artifacts/2026-12-25-comparative-v1/00_EXECUTIVE_DECISION.md) · [Reproduce](artifacts/2026-12-25-comparative-v1/REPRODUCE.md) · [Reports and evidence](artifacts/2026-12-25-comparative-v1/) · [Implementation](pilot/) · [Claude's final verdict](artifacts/2026-12-25-comparative-v1/verdict3.md)

## Two different triangle failures

**An incorrect rule got 12/12.** In [the independent test](artifacts/2026-12-25-comparative-v1/reviewer3.py), the classifier substitutes equilateral whenever asked about isosceles and otherwise uses the reviewer's triangle reference. Every positive isosceles query in [the twelve proposed prompts](artifacts/2026-12-25-comparative-v1/triangle-cases.json) has three equal sides. The rule fails on isosceles sides 3, 4, 4. The twelve are synthetic feasibility prompts, not native tests or model outputs.

**The generated benchmark missed another rule.** In [policies](pilot/triangle_adapter.py), the adjacent-only rule checks the first two and the last two sides for equality after checking validity. It misses equal first and last sides. [Two native assertions](pilot/native/triangle_test.py) expose it with 4, 3, 4 and 0.5, 0.4, 0.5. None of the generated primary assertions expose it. Native tests detected 8/8 seeded faults and generated tests detected 7/8. Neither defect was repaired for publication.

## Adaptive selection

[The inherited selector](src/integrity/controls.py) is called by [the comparison runner](pilot/run.py). See [120 policy and seed rows](artifacts/2026-12-25-comparative-v1/selection-by-seed.csv) and [original candidate 3 JSON](artifacts/2026-12-25-comparative-v1/results3.json). Each method uses six attempts per seed. Size-only averaged 4 distinct reachable faults, adaptive 3.4 and shuffled 3.2. Seeds reuse the same menu and cannot establish population-level superiority.

The root README describes an earlier release. Start with this page for the comparative pilot.
