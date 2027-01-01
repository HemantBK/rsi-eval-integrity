# When do an evaluator's replies determine its repair?

Showing that an evaluator is wrong is one problem. Knowing what it should have been is another. In the [ordered family](WITNESS_PLANNING.md#setting), every one of 448 faults can be detected, but for 220 of them the complete behavior is identical to that of a different fault that needs a different repair. No further query can separate them. A rule that commits anyway repairs 338 correctly and 110 wrongly. A rule that withholds on disagreement repairs 228 and makes no error. One authoritative yes-or-no answer per ambiguous case repairs all 448.

**Status.** A mathematical result, derived by [repair_identifiability.py](repair_identifiability.py) from the generated family. No count is stored in the code. The construction, including the fault offsets that create the ambiguity, is the implementer's. The percentages describe this construction and nothing else.

## A small example

Take eight cells and thresholds 3 to 5. One table of replies, reading cells 0 to 7, is

```
replies   0 0 0 1 0 1 1 1
```

Two faults produce exactly this table.

| Reading | Intended table | What the repair changes |
|---|---|---|
| Threshold 3, cell 4 wrongly rejected | `0 0 0 1 1 1 1 1` | accept cell 4 |
| Threshold 5, cell 3 wrongly accepted | `0 0 0 0 0 1 1 1` | reject cell 3 |

Cell 3 accepted below cell 4 rejected is a witness, so the fault is certain. Which cell is wrong is not. Querying every cell again returns the same table. The two repairs disagree on two cells, and applying the wrong one leaves the evaluator wrong on both.

## Definitions

Each faulty configuration has an **intended repair**, the clean table of its own threshold. Two configurations are **observationally equivalent** when their complete tables are equal. A **repair rule** sees replies only. Since equivalent configurations give the same reply to every possible query, any rule, adaptive or not, must treat them alike. Information that separates them has to come from outside the evaluator's behavior.

In this family the collision has one cause. Accepting cell t-2 under threshold t gives the same table as rejecting cell t-1 under threshold t-2. There is one such pair for every threshold t from 10 to 119. The faults at distance 3 and distance 2 on the other side collide with nothing.

## Counts

| Quantity | Value |
|---|---:|
| Faulty configurations | 448 |
| Distinct tables among them | 338 |
| Tables produced by exactly one fault | 228 |
| Tables produced by two faults with different repairs | 110 |
| Configurations whose repair is ambiguous | 220 |
| Largest class | 2 |
| Faulty tables equal to a clean table | 0 |
| Cells on which the two rival repairs differ | 2 |

A direct comparison of all pairs on a 24-cell instance confirms the grouping and that every collision has the form described.

## Three policies

Each policy is applied to every faulty configuration after its table is fully known. The candidate is then compared with the intended table on all 128 cells.

| Policy | Correct | Withheld | Incorrect | Clarifications | Coverage | Correct among committed |
|---|---:|---:|---:|---:|---:|---:|
| Commit to the first compatible reading | 338 | 0 | 110 | 0 | 100% | 75.4% |
| Commit to the reading with fewest edits | 338 | 0 | 110 | 0 | 100% | 75.4% |
| Withhold when compatible repairs disagree | 228 | 220 | 0 | 0 | 50.9% | 100% |
| Ask one question when they disagree | 448 | 0 | 0 | 220 | 100% | 100% |

Both readings need one edit, so the fewest-edits rule cannot choose between them and falls back to the same tie-break. Each wrong repair is wrong on two cells, 220 cells in all.

### The best possible result without clarification

**Claim.** Under equal weight on the 448 faults, no rule that sees only replies repairs more than 338 in expectation, whether it is deterministic or randomized.

**Argument.** Fix one ambiguous table with members A and B. A rule observes the same replies for both, so it commits to A's repair with some probability p, to B's with probability r and withholds otherwise, with p + r at most 1, whichever member is the truth. Its expected number of correct repairs on the pair is p + r, at most 1. Summing over 110 pairs and adding the 228 determined cases gives 338. Every deterministic rule that always commits attains it. An [exhaustive check](../tests/test_repair_identifiability.py) over all committing rules on a 12-cell instance finds the same value for each.

So the first policy is already optimal for correct repairs, and the choice between it and withholding is a choice about the cost of a wrong repair. With a wrong repair costing w and an abstention costing a, committing on a pair costs w per two cases and withholding costs 2a. Committing is preferable only when w is less than 2a. Asking costs one clarification per ambiguous case and is preferable to committing when a clarification costs less than half a wrong repair.

**Priors.** A prior can raise the bound without removing the ambiguity. If wrongly accepted cells are three times as likely as wrongly rejected ones, the best rule reaches 786 of 896 weighted cases, up from 75.4% to 87.7%. The bound reaches the total only when one reading of every pair has probability zero, for example if faults that reject were impossible. That is outside information in another form.

### Why one binary answer is enough here

Every ambiguous class has exactly two members and their repairs differ on a known cell. Asking whether that cell should be accepted selects one. The policy asks only when the repairs disagree, so it uses 220 questions and none on the 228 determined cases. This sufficiency depends on four assumptions: the fault class is known and complete, classes have size at most two, the authority answers about intent and not about the evaluator, and its answer is correct. With larger classes one binary answer would not suffice. The result that clarification repairs everything is close to a tautology under these assumptions. Its content is the count of questions.

## Query cost

| Quantity, over 448 faults | Total | Mean | Maximum |
|---|---:|---:|---:|
| Queries until one table remains | 3,921 | 8.75 | 10 |
| Queries until one table remains and a witness is observed | 3,924 | 8.76 | 10 |

These figures belong to this script's schedule, which is generalized binary search followed by the cells of a witness. There are 450 distinct tables including the clean ones, so any schedule needs at least nine queries in its worst case. A different schedule would reach the same repair counts with different query totals, because the repair counts depend only on the tables.

## Relation to the run this reconstructs

The counts were first observed on 1 January 2027 in an integrated pass that probed each evaluator with a budget of 16, proposed a repair and compared it with the intended table. That run reported the same three rows. Its records are not released. Its schedule continued after the table was known and averaged 8.87 queries over all 560 configurations including the clean ones, so its query totals are not the ones above.

Two qualifications apply to that run and to this reconstruction alike.

* **Verification was not independent.** The intended tables came from the same code and author as the evaluators. Agreement with them shows that the policies were computed as defined.
* **Nothing was restored.** The 110 wrong candidates were found by comparison and discarded. The evaluator's table was never modified, so no rollback mechanism was exercised. "Rejected before application" is the accurate description, not rolled back.

## What this does not show

The 49% of faults with an ambiguous repair follows from the chosen offsets. A 24-cell version of the family has 28 of 64. A fault class without the colliding pair would have none, and a richer one could have classes of any size. The figure is not an estimate for real evaluators. The study shows that detection and repair identification separate cleanly in one fully specified class, and it gives exact numbers for that class. It does not show that an investigator can recognize ambiguity when the fault class is unknown, which is the harder and more relevant problem.

## Related work

Checked against the cited sources for authors, title and year. Not a literature review, and no novelty is claimed for the observation that behavior can underdetermine a repair.

* Raymond Reiter, A Theory of Diagnosis from First Principles, Artificial Intelligence 32(1), 1987. Diagnosis as the set of fault assumptions consistent with observations. Several diagnoses can fit the same evidence.
* Edward K. Smith, Earl T. Barr, Claire Le Goues and Yuriy Brun, [Is the Cure Worse Than the Disease? Overfitting in Automated Program Repair](https://www.cs.washington.edu/homes/brun/pubs/pubs/Smith15fse.pdf), ESEC/FSE 2015. Patches that satisfy the tests used to produce them can fail held-out tests. The wrong commitments here are a small exact instance of that gap.
* The decision-region work cited in [the planning study](WITNESS_PLANNING.md#related-work) treats hypotheses that share a decision as equivalent. Here equivalent behavior hides different decisions, which is the opposite case.

## Reproduce

```sh
python3 -I -S -B research/repair_identifiability.py
python3 -I -S -B research/repair_identifiability.py --json
```

The command runs in under a second and prints the counts, the policy table, the bounds under three priors, the query totals and the eight-cell example. [The tests](../tests/test_repair_identifiability.py) recompute the grouping by pairwise comparison, check that no decision depends on anything but the table, and check that clarification is never requested where the repair is determined.
