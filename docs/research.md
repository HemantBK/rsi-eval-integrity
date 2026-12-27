# Earlier case studies in the research program

The long-term aim is a general-purpose, adaptive multi-agent system that designs, audits and repairs evaluations in unfamiliar environments. A practical user would be a benchmark maintainer deciding whether a reported improvement justifies accepting a change. The first task is to make that claim checkable.

The [RC1 replication](../SQUAD.md) covers a narrower question about score attainability. The [system preview](../README.md) adds executable audit, search and repair components. An AI-assisted investigation selected the target after reading the evaluator. The team supplied the semantics, wrote a counterexample and implemented the adapter. The running programs validate files, compute witness scores, enumerate alternatives and check corrections automatically. The upstream scorer and a conventional patch already supply much of what is needed.

## Evidence by capability

This table describes the original RC1 case studies. See the [current capability matrix](../research/CAPABILITIES.md) for the full project.

| Research objective | Evidence in the original RC1 distribution | Open question |
|---|---|---|
| 1. Understand unfamiliar environments | Two answer formats handled by explicit adapters | Can a system infer the intended rule from public evidence and recognize ambiguity? |
| 2. Inspect existing evaluations | Two pinned programs and the full Evaluate interface exercised | Can the inspection transfer to unrelated graders? |
| 3. Design executable tests | Small supplied cases expanded into runnable files and controls | Can the system choose meaningful cases without a supplied rule? |
| 4. Discover misleading measurements | Search, replay and attainable maxima compared on actual scoring code | How often do such failures change real decisions? |
| 5. Generate challenges | Key permutations, boundaries, an alternative history and scaled triangles | What would be found on independently selected cases? |
| 6. Adapt to feedback | No demonstration of autonomous adaptive investigation here | Does feedback change outcomes under a matched budget? |
| 7. Repair an evaluation | Conditional replacement of score and cutoff pairs, with the original retained | Can repairs generalize beyond known search semantics? |
| 8. Verify repairs | Separate direct arithmetic, upstream replays, legal alternative checks and rollback | Independent third-party execution and semantic adjudication remain open. |
| 9. Improve across environments | Related scorer variants and a separate triangle diagnostic | No demonstrated cross-environment improvement. |

## A shortcut that survives doubling

[Run the triangle diagnostic](reproduce.md#regression-checks) against the exact [12 archived prompts](../triangle/triangle-cases.json). The prompt accepts isosceles triangles with at least two equal sides, including three. A flawed classifier instead requires all three equal when asked about isosceles triangles.

| Rule | Original | Double every side | New distinguishing controls |
|---|---:|---:|---:|
| Follow the written rule | 12/12 | 12/12 | 8/8 |
| Require all three equal for isosceles | 12/12 | 12/12 | 7/8 |
| Reject equality at the triangle inequality boundary | 12/12 | 12/12 | 7/8 |
| Check equality without validity | 10/12 | 10/12 | 5/8 |
| Reject inputs containing odd numbers | 8/12 | 12/12 | 5/8 |

The first wrong rule passes because every positive isosceles query in the original panel happens to be equilateral. Multiplying lengths preserves equality. The new positive query **is (4, 4, 5) isosceles?** separates the rules without relying on the prompt's unusual treatment of degenerate triangles. Doubling actually helps the even-only shortcut. Two questions overlap across the panels. These transformations give no independent sample of new shapes.

The original prompts were generated as feasibility examples. The doubling and eight controls are follow-up diagnostics. [The code](../triangle/triangle.py) rechecks every label and compares separate classifiers. These scores measure scripted rules on the proposed prompts. They say nothing about model behavior or performance on the native Exercism suite.

## Negative result from a separate pilot

**Aggregate research note.** An earlier FilterStore pilot tested a multi-role designer against 12 resolved seeded faults. The integrated design detected **3/12** with 33 actions. A mixed conventional method detected **7/12** with 36 actions. The union of three conventional source pools and a mixed selection from them detected **8/12** using 108 original action slots. The union measures combined coverage at a larger budget.

One integrated detection lay outside the union. A conventional boundary check reproduced that mechanism after the fact. Auditing and repair added no detections in this run. Single-agent static and feedback variants found 3 and 4 respectively. The comparison is small, interventions and budgets differ and scientific objections remain. Nothing here establishes a multi-agent benefit.

This aggregate comes from prior internal execution. [Recalculate the public projection](../research/RECORD.md#filterstore). The protected per-case records are excluded, so outside readers cannot independently reproduce those counts from this release. They carry no weight in the public SQuAD demonstration. A future external study needs a separately releasable panel.

## Earlier work

Earlier revisions tested whether an oversight study could support a particular claim. A blind-detection check missed assignment cues. Later work added registration and independent controls, but still depended on an externally supplied specification. Historical score recounts could reproduce recorded decisions without settling the underlying answer labels.

The triangle case above comes from that work. This preview includes the full panel and its checker. The SQuAD v2 demonstration and triangle tests run without the development checkout. Unreleased records provide no independent support for the public claims.

## What would change the decision to invest?

First ask an independent maintainer to supply another scorer, its intended decision rule, a valid alternative and a withheld counterexample. Freeze the interpretation before looking at outputs. Compare direct replay, complete feasible-set enumeration when tractable and the strongest available upstream implementation. Count missed defects, erroneous rejections, execution cost and human setup time.

Only then compare static, feedback-driven and multi-role proposals under matched access and cost. Test an auditor and a repair step separately. If deterministic methods cover the same verified failures at lower cost, keep them. Adding agents needs evidence that they find additional consequential defects or reduce human specification work without sacrificing valid alternatives. This program has not established any reduction in catastrophic AI risk.
