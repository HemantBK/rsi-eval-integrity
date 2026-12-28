# Can an investigator tell an error from a valid alternative?

An example shows one thing a correct system **can** do. Treating it as the only permissible result can turn a better test generator into a worse judge. Our strongest negative evidence is that two different predictors made exactly the same unsound accusations on a shared development panel. A later transfer attempt stopped before selection.

[Run the examples](#run-the-development-examples) · [Recovered predictions](#two-interrupted-forecasting-studies) · [Widening](#the-cost-of-widening) · [Transfer decision](#the-transfer-decision) · [Evidence limits](#how-to-read-the-archive)

## Run the development examples

From the repository root, with CPython 3.11, run

```sh
python3 -I -S -B semantic_example.py
python3 -I -S -B semantic_example.py --json
python3 -I -S -B research/analysis.py
python3 -I -S -B check.py
```

1. [The choice investigator](../src/semantics/system.py) reads a Python signature, text and examples. It intersects constraints in a family of 15 supplied score policies, including a tie rule. It records candidate forecasts across a [fixed public menu](../src/semantics/menu.json) before observing grades. [The schedules](../src/semantics/qualified.py) include fixed controls, example lookup, learned policies and feedback. Each gets up to 12 calls. The grade is supplied by a trusted local callable.
2. On the disclosed panel `q = 1, b = 1, j = −1` the alphabetically first grader rejects `q`. With all tied winners allowed, the investigator proposes a predicate. With ties unspecified, it withholds on both leaders. A unique policy within the supplied language can still be wrong outside it.
3. [The bounded verifier](../src/semantics/bounded.py) checks the proposed predicate and two bad changes against supplied labels in both insertion orders. The partial fix admits ties only at nonnegative scores. A second panel with two negative winners rejects it. Accepting every candidate fails the first panel. Replay checks the original verdicts. A clean grader triggers no repair. Both panels are published and authored for testing. They supply disjoint inputs, with no claim of independent semantic authorship.
4. [The separate Bit example](../src/traces/example.py) generates traces up to three operations followed by a read. The suite extension selects three flips and a read. Either sign is allowed for a set bit in this fixture. Requiring only the positive value rejects one correct implementation. [Verification](../src/traces/patch.py) uses an authored parity rule, two legitimate implementations, regression probes and restoration. The added sign convention is synthetic.

These commands perform genuine local computation. The first two demonstrate finite procedures. The third recalculates summaries from saved data. No live model is used. The checks exercise [omissions and invalid evidence](../tests/test_release.py), [false repairs](../tests/test_bounds.py) and [trace rollback](../tests/test_trace_repair.py).

## Two interrupted forecasting studies

**Can documentation predict required behavior more reliably than a visible implementation? Can an executable rule do better?** Neither comparison establishes an advantage. The second failed before any eligible generated program could be compared.

Four synthetic specifications each had five implementations. Two AI author contexts supplied the tasks and separate readings of the requirements. They may share biases. Inputs were nonempty event lists of length one through four over four symbols. The supplied output domain was the integers 0 through 9 on defined cases. Tasks included alternative answers, underspecification, delayed effects and incorrect behavior within the allowed range.

One observation is a specification, implementation and input. Multiple implementations share a specification. A missing or uncertain forecast stays in the denominator. A flag means the measured value was outside the predicted set. Correctly flagging a wrong value does not prove that the predicted set or the explanation is correct. Unknown intent cannot yield a confirmed hit.

### Earlier recovery

An interrupted CPU study retained **139 of 144** scheduled pre-observation replies. Five missing replies and 20 unstarted post-observation requests were never regenerated. Researchers recovered the forecasts retrospectively, fixed them before evaluator replay and kept all 240 decisions (20 implementations × 12 common inputs). Original prospective completion could not be recovered.

| Forecast | Hits / 30 wrong | Misses / 30 | False flags / 170 legitimate | Flags / 40 unknown | Withheld / 240 |
|---|---:|---:|---:|---:|---:|
| Documentation vote | 11 | 19 | 84 | 0 | 125 |
| Documentation plus source vote | 10 | 20 | 71 | 4 | 96 |
| Permitted numeric range | 6 | 24 | 0 | 0 | 0 |
| Passive RPNI | 11 | 19 | 52 | 13 | 116 |
| Suffix prediction | 18 | 12 | 78 | 16 | 80 |
| Strict peer majority | 30 | 0 | 9 | 2 | 38 |

All nine peer false flags concerned multiple legitimate answers. Of 33 such lawful outcomes, strict majority accepted 12, rejected nine and withheld on 12. It saw **four other implementation outputs** for the same input. That information was unavailable to the document predictor. Passive learning estimates behavior from traces. It has no independent access to intent. Document votes were shared across variants, source prompts were longer and realized coverage differed. The result cannot identify a causal source-visibility effect. It also tempers the earlier [favorable documentation diagnostic](DIAGNOSIS.md#when-a-guard-hides-mistakes).

### Later rule comparison

The same four specifications and implementations were used with 24 different inputs each, on another CPU runtime. This panel is disjoint in inputs and dependent in subjects. A timeout left **22 of 40** scientific replies, one request unresolved and 17 unstarted. Thirteen returned rule proposals failed admission. Three were unparsed at the token cap, four failed line format, four had syntax errors and two used unsupported constructs. No proposed program ran. A zero false-flag count with zero coverage provides no evidence of a reliable rule.

| Forecast | Hits / 84 wrong | Misses | False flags / 341 legitimate | Flags / 55 unknown | Withheld / 480 |
|---|---:|---:|---:|---:|---:|
| Direct document vote | 23 | 61 | 75 | 0 | 340 |
| Program vote | 0 | 84 | 0 | 0 | 480 |
| Permitted numeric range | 18 | 66 | 0 | 0 | 0 |
| Strict peer majority | 73 | 11 | 29 | 6 | 143 |
| At least two peers support a value | 84 | 0 | 46 | 9 | 4 |

Of the 340 missing direct forecasts, 300 lacked a returned direct panel and 40 lacked a usable vote. Counting only the selected 180 rows with a complete set of requests for three tasks gives 23/34 hits and 75/141 false flags. That changes the population. The 480-row table retains the intended denominator. The range check misses errors that preserve the invariant.

**Historical method.** Both studies used Qwen3.5-4B, Q4_K_M, with base seeds 101, 211 and 307. Direct prompts requested permitted results on 12 event lists, confidence and a supporting clause. A high-confidence two-of-three agreement on the same set was required. Source-visible prompts added a candidate implementation. The later comparison allowed 288 generated tokens per direct batch and 576 per rule over both batches. The rule role had to express an allowed-set function in a [restricted language](../src/traces/allow.py). A critic could replace a draw. No completed evidence establishes an incremental critic effect. These are method descriptions. Original private prompts, runtime receipts, subject programs and reference tables are excluded. Neither panel can be regenerated here.

## The cost of widening

A post-hoc intervention [keeps the same majority trigger](../src/semantics/peer_sets.py). When at least three peers agree, it admits all observed peer values. Otherwise both methods abstain. This isolates coverage from set quality. Consider three peers returning 3 and one returning 4 when only 3 is permitted. Widening looks harmless if the observed answer is 3. The new evaluator also accepts 4.

| Panel | Known, answered | Hits | False flags | Exact permitted sets | Legitimate alternatives accepted | Newly allowed wrong values |
|---|---:|---:|---:|---:|---:|---:|
| Earlier majority | 167/200 | 30/30 | 9/170 | 144 | 12/33 | — |
| Earlier widened | 167/200 | 28/30 | 5/170 | 92 | 16/33 | 72 |
| Later majority | 293/425 | 73/84 | 29/341 | 250 | 12/100 | — |
| Later widened | 293/425 | 73/84 | 5/341 | 124 | 36/100 | 166 |

Wrong values count additional permissions on the adjudicated answer sets. They are **potential** false accepts. The later widened method accepted zero observed wrong focal values. Both statements can be true. An [exhaustive finite check](../src/semantics/set_audit.py) can expose the difference when the legitimate set is supplied independently. We reject unconditional widening as a repair.

## From rules to investigations

**Choice graders.** On eight exposed synthetic subjects, the fixed joint method flagged 15/15 observed violations, with 17 abstentions across 96 calls. One of three proposed changes passed the available controls and corrected seven held responses with zero observed regression. A separate order check found 408 errors in 864 permutations for a deceptive alternative that survived two orders. The accepted rule had zero on these permutations. These are repeated observations on finite panels.

A separately authored synthetic substitution exposed the limits. One interface was refused, leaving 84 of 96 planned fixed inputs. Direct lookup detected 0/5 violations with four false alarms. Example-only fitting detected 0/5 with 78 abstentions. Text alone, the joint method and a simple all-ties rule **each** detected 3/5 with zero false flags, withheld 60 times and explicitly retained 10/30 legitimate alternatives. All three detections were on **one** grader. No repair was proposed. An earlier version had failed to execute any planned input. This is developmental substitution, with no qualifying natural transfer.

**Joint consistency.** [Intersection of feasible policies](../src/semantics/joint.py) can disprove a purportedly stable rule even when individual answers are permissible. It requires an external reason to assume one fixed policy. In the primary eight-subject check, point, pair, joint and enumeration each located two of four faulty subjects. Across 20 overlapping views the joint check improved on isolated points in 18 and beat neither pairwise checks nor enumeration. [A three-row control](../tests/test_science.py) shows a possibility that the main data did not establish as an advantage.

**Reading existing tests.** A [restricted reader](../src/investigator/suite.py) distinguishes membership, approximate and exact assertions under specific binding assumptions. On 29 invented substitutions a single accepted answer excluded nine valid cases. Static screening of a historical suite retained 11 equality sites from 32,654 assertion expressions. No multi-answer comparison survived that screen. A suite assertion can itself be wrong. An earlier six-API investigation generated 59 legal new inputs out of 108 and issued **zero** new forecasts. A documented example can support a local check without supporting extrapolation.

**Formal constraints.** On a separate seeded development panel, [constraint and edit proposals](../src/conformance/proposals.py) competed with resampling and property generation. The strict subset comprised 13 groups, 12 new slots per group per method and 58 surviving group–operator pairs. Their combined search exposed two more pairs. Fixed, adaptive and shuffled selectors each found one. The adaptive hit came on the first probe. In a later [lossless input study](../src/conformance/wire.py), seven disputes across 211 distinct grouped values fell outside the strict profile. No disputes survived on 142 in-profile values. Shared floating-point conversion can change what both checkers see. [Literal preservation](../tests/test_projection.py) and [freshness checks](../src/conformance/fresh.py) do not adjudicate semantics by themselves.

## The transfer decision

A later integration comparison used six already exposed development APIs. The [investigator](../src/investigator/shadow.py) receives a signature, documentation and permitted inputs. It fits a finite library and proposes checks from examples and inferred relations. The [conventional shadow](../src/investigator/paired.py) reuses documented obligations and two simple bounds (output no greater than input for integers, output no longer than input for sequences). It inherits the investigator's order. Both had the same 12 submissions per API and 13 input slots per submission. This comparison conditions on the recorded schedule. It cannot estimate what a separately driven conventional search would find.

| Order, same result for both | Valid first / 6 | Invalid first | Withheld | Passing submissions / 72 | Submissions with valid flags |
|---|---:|---:|---:|---:|---:|
| Fixed | 4 | 0 | 2 | 25 | 7 |
| Adaptive | 2 | 2 | 2 | 17 | 3 |
| Shuffled feedback | 2 | 2 | 2 | 20 | 5 |

The original trace comparison reported agreement at all 216 paired submission positions across the three orders. We checked that replay locally. The public projection permits comparison of 18 paired API summaries only. It does not independently establish step-by-step agreement. Of 78 API–input bindings, 24 came from documentation and 54 were generated. The readings admitted 67 including 43 generated inputs. There were **72 lawful input–answer pairs**. Both checks affirmed 54, abstained on 16 and excluded two legitimate alternatives. One demonstrated answer had been treated as unique. Those exclusions invalidate two first accusations under each feedback schedule, even though the observed outputs they targeted were wrong. No correct observed passing output was accused. The unsound tests still fail the safety criterion.

Each schedule has 936 response slots, including 216 withheld and 48 error slots. Passing opportunities vary with order. The conventional comparison was chosen retrospectively. The schedules share APIs, submissions and scoring assumptions. Neither a causal effect of feedback nor an incremental detection gain is established. **Transfer was blocked before selecting another target.** No score is assigned to that unrun study.

## Related methods and what was reused

[Hypothesis](https://hypothesis.readthedocs.io/en/latest/) supplies property-based inputs in the [generation comparison](generate.py). [AALpy](https://github.com/DES-Lab/AALpy) supplies conventional learning algorithms in the [behavior comparison](../compare_behavior.py). Forecasting a program's behavior can also reproduce its faults. Relational checks such as [swap symmetry](../src/investigator/relation.py) can miss two mutually consistent errors. Differential peer voting relies on the availability and independence of other implementations.

[Daikon](https://homes.cs.washington.edu/~mernst/pubs/daikon-tool-scp2007-abstract.html) exemplifies inferring likely invariants from observations. Our [finite predicates](../src/investigator/predicates.py) are a smaller project implementation. We did not benchmark Daikon. Seeded changes to submissions and graders test whether checks are sensitive to specific faults. These mutation controls cannot estimate natural prevalence. The public repair procedures select a bounded predicate or extend a suite. They do not perform unrestricted program synthesis.

The contribution under test is whether requiring a justified accusation, protecting all legitimate alternatives and challenging the correction together changes the decision versus inexpensive controls. Each technique has precedents. The comparisons here give reasons to keep conventional controls and withhold a claim of algorithmic superiority.

## How to read the archive

[Grouped observations](observations.json) omit names, private inputs and keys. [The analysis](analysis.py) totals `early` decision cells, `later` task summaries, `paired` per-API first verdicts, `policies` repeated views, `sets` aggregate deltas and [SQL approval patterns](SQL.md). In `paired`, `valid_observed` counts submissions with a valid flag. The `reported_only` outputs carry historical summaries without re-creating the experiments. The [older recount](recount.py) covers different trials.

These records support arithmetic checks, with no outside authentication of assignments or labels. A second implementation or reviewer can share the same erroneous contract. Human adjudication, prospective replication and transfer to independent environment families remain open. We give finite denominators and report omissions rather than estimating population confidence from correlated rows.
