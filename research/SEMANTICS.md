# Can an investigator tell an error from a valid alternative?

An example shows one thing a correct system **can** do. Treating it as the only permissible result can turn a better test generator into a worse judge. Our strongest negative evidence is that two different predictors made exactly the same unsound accusations on a shared development panel. A later transfer attempt stopped before selection.

[New replay](#does-feedback-change-the-first-accusation) · [Illustrations](#when-an-example-contradicts-the-rule) · [Other controls](#other-development-controls) · [Run the examples](#run-the-development-examples) · [Recovered predictions](#two-interrupted-forecasting-studies) · [Widening](#the-cost-of-widening) · [Transfer decision](#the-transfer-decision) · [Evidence limits](#how-to-read-the-archive)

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

## When an example contradicts the rule

Should changing a **nonbinding** example change a decision that the prose settles? [Run the comparison](verification.py) with `python3 -I -S -B research/verification.py`. The reader uses the [project's finite policy language](../src/semantics/system.py). No language model interprets these documents.

Researchers constructed four paired blocks using highest or lowest score and two illustration patterns. Each pair differs only in the last Boolean shown in an illustrative example. Three examples constrain a finite set of candidate tie policies. The text explicitly leaves ties open. A separate scoring rule requires rejection below the winning rank and acceptance of a unique winner. No Boolean decision earns credit on an unresolved leader. Abstentions stay in the denominator, including appropriate silence.

Each of eight documents is applied to the same four panels with five options each. Of 160 decisions per method, 128 have a determinate answer. The other 32 concern unresolved ties.

| Reader | Correct / 160 | Abstained | Unsupported tie decisions | Determinate losses from compatible to conflicting illustration / 64 |
|---|---:|---:|---:|---:|
| Intersect prose and example fits | 64 | 80 | 16 | 64 |
| Prose alone | 128 | 32 | 0 | 0 |

In each pair the prose permits four hypotheses and the illustrations fit two. The overlap goes from one policy to none. An empty intersection silences the joint reader even on all eight unique winners in the changed documents. The failure concerns the authority assigned to illustrative evidence. The task, wording and panels are related, so 160 choices cannot establish a population effect. The table orients each pair from a compatible illustration to a conflicting one. If we instead change every final Boolean from false to true, two pairs go each way, giving **32 gains and 32 losses**. This is sensitivity to inconsistency. The result leaves open how to use examples that are explicitly binding.

## Does feedback change the first accusation?

This separate offline investigation reused six exposed synthetic functions and four documented examples per function. Researchers supplied the signatures, text, suite, constructed subjects, domain restrictions and a separate behavioral specification. For each function there are three related panels of 24 submission slots, including clean controls, deliberately altered behavior and a rotated condition. The original records report suite success for all 432 slots. The replay requires this aggregate for each interface and assumes a pass at every slot. The original suites and submissions are unavailable here. The 18 panels have 17 distinct ordered signatures and reuse 120 distinct response vectors counted within interfaces.

[The investigator](../src/investigator/shadow.py) proposed 98 probes across its pools. Of 54 in the mixed pool, seven fell outside the allowed domains. The other 47 and the 24 documented inputs give 71 eligible function–input pairs. Each method inspected 12 slots per panel. This gives 216 slot selections and 3,564 nominal calls per method, from 36 selections per function times the sum of 71 eligible inputs and 28 original suite checks across functions. This matches allowable calls. Actual errors encountered, processor time and research effort can differ.

A **witness** identifies the specific slot and input of a wrong return. A supported rejection must also explicitly allow every correct answer on that input. A panel can receive a clean decision only if every selected eligible generated check passes. Silent checks block that conclusion. The primary outcome credits only the first nomination. A later correct accusation cannot undo a false first one.

| Policy | Supported first / 12 faulty panels | False accusations | Abstentions / 18 | Correct decisions / 18 |
|---|---:|---:|---:|---:|
| Adaptive | 3 | 0 | 12 | 5 |
| Same checks, static order | 3 | 0 | 12 | 5 |
| Same checks, masked feedback | 3 | 0 | 12 | 5 |
| Simple checks, static order | 2 | 0 | 12 | 4 |

The adaptive reward is positive only after a nomination. Until that event its history is identical to the all-false mask with the same seed. In three panels the orders first diverged at step two, after a step-one nomination. They agreed throughout the other 15. **The feedback mechanism cannot improve this first decision against the mask.** The static method also detected the extra compression fault. The comparison gives no adaptive or multi-agent credit for that difference.

## Which wrong answers can the rules reject?

A separate retrospective audit scores the entire archive, including unselected slots. It reuses the same study. At each of 5,112 positions per rule, a separate implementation determines permitted answers from the contract. We collapse repeats by interface, typed input and typed return. This leaves **138 distinct behaviors**. Different returns on the same input and repeated uses of the same program remain dependent. This census measures the checks, independent of the search order.

Both methods use documented examples. On generated inputs the simple method keeps compatible checks for integer bounds, output length and membership. The original method [mines more relations](../src/investigator/predicates.py), including subsequence order. The scorer compares each decision with the [researcher-supplied specifications](verification.py). A correct decision explicitly passes a lawful return or rejects a wrong one. All recorded rejections here satisfy the stronger support check. These specifications are available for inspection here. The investigator receives the eligible response flags during search.

| Check | Correct / 138 | Supported rejections / 64 wrong | Wrong passes | Wrong silent | Explicit lawful passes / 74 | False accusations | Total silent |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 54 | 18 | 8 | 38 | 36 | 0 | 76 |
| Simple | 51 | 15 | 11 | 38 | 36 | 0 | 76 |

Both answered **62/138** and withheld judgment on 38 lawful and 38 wrong returns. They missed 46 and 49 wrong returns respectively. Neither decided any of the seven observed cases with multiple licensed answers. Zero false accusations alone is weak evidence of handling alternatives.

| Interface | Distinct behaviors | Wrong | Supported, original / simple | Silent, either |
|---|---:|---:|---:|---:|
| Lower median | 27 | 15 | 15 / 15 | 0 |
| Delivery trace | 19 | 8 | 0 / 0 | 15 |
| Numeric code | 20 | 8 | 0 / 0 | 16 |
| Run compression | 23 | 11 | 3 / 0 | 0 |
| Balanced cut | 28 | 12 | 0 / 0 | 28 |
| Path resolution | 21 | 10 | 0 / 0 | 17 |

Compression keeps the first character of each adjacent case-insensitive run. For `abB` the correct return is `ab`. A length bound permits `ba`, while a subsequence check rejects it. The other additional rejections were `BAa → AB` and `aAaBB → Ba`. Both checks also allowed all eight distinct omissions, including `abB → b`. The stronger check has no requirement to retain every run. Adding the conventional subsequence predicate explains the entire gain on these slots. There is no evidence of an advantage over a simple checker already using that predicate.

**Removing compression eliminates the entire advantage.** With repetition the three gains occupy 26 positions. The original and simple rules correctly classified 2,523 and 2,497 of 5,112 positions, including 141 and 115 supported rejections among 593 wrong returns. These frequencies describe the supplied slots. They add no independent replication.

## Other development controls

These are **historical aggregates** from separate comparisons. We checked the saved records locally. The public archive below does not contain those subjects, so readers cannot independently reconstruct these rows from this checkout. The experiments use researcher-supplied synthetic contracts, variants and adjudication. The same families and submissions recur. Each line answers a different question.

| Test and exposure | Supported comparison | What failed or remains uncertain |
|---|---|---|
| Withdraw exact-example rejections on the earlier 72 lawful answers | Exclusions fell from 2 to 0 but explicit passes stayed at 54. Withheld answers rose from 16 to 18. Submissions detected fell from 7 to 2. | Abstention alone cannot demonstrate understanding. A separate four-interface text filter affirmed 34/47 versus 30/47 but lost a justified detection. |
| Input-specific uniqueness on three interfaces | Of 715 archived returns, 72 had invalid inputs. A post hoc length check allowing the defined fallback separated all 199 wrong from all 444 lawful responses. | Supplied constraints gave no additional supported detection on generated validation probes of suite passers. The data cannot establish semantic advantage. |
| Shape versus meaning on six contracts | Among 48 wrong returns with correct length, shape caught 0, inferred checks and multiset checks each caught 12, and an order check caught 16. All four accepted 36 lawful returns and caught 24 length errors. | The multiset and inferred decisions matched on all 108. In a separate rotation test, order caught 48 noncyclic errors but missed 64 forbidden rotations. A supplied signed-shift comparator caught 112/112. Both preserved 32 lawful returns. |
| Exceptions and illustrations on 16 documents | Joint scored 110/192 with 82 silences. Prose scored 134/192 with 58. All 24 lost decisions involved conflicting advice. Joint recognized six required changes when switching between all winners and a named tie-break. | Unsupported exception clauses caused silence even on clear cases. A direction-only rule scored 160/192 but made unsupported commitments. |
| Counterfactual pairs on six contracts, 12 calls to each of 30 subjects per selector | Paired found 13/18 faulty subjects, fixed found 15/18. Paired gained three and lost five against fixed. Both preserved all 12 controls. | One fault was unique against the union of three comparators. Pooling three budgets gives the union more access. |
| Earlier suite-pass feedback on three exposed interfaces with six shifted orders each | The signal changed choices before nomination in 13/18 replays. Supported firsts were 6 versus 7 masked and 18 fixed. False firsts were 12, 11 and 0. | Removing the early bit restored the masked choice. Fixed saturated this panel. The shifts reuse the same candidates. |
| Peer corroboration on six mixed and six clean panels | Fixed corroboration supported 2/6 mixed firsts versus 4/6 without it. Across all 12, false firsts fell from 5 to 4 and abstentions rose from 1 to 4. | On 42 suite-passing cells, the peer and subject shared an error. One first accusation lacked explicit support for the lawful answer. One mixed panel had no surviving wrong return. |
| Choose a session to inspect in 32 tournament blocks | Of 80 faulty cases, disagreement found 35 exact witnesses versus 40 fixed. It gained nine and lost fourteen. Independent-peer and shared-rule strata gave 25/40 and 10/40 respectively. All 48 lawful controls survived. | A self-first policy found 72/80 and simple win counting found 80/80. Peer access adds information. |
| Deterministic critic on one validator family with 12 probes per case | Joint and agreement-gated policies each detected 22/44, with 16 shared. The critic reduced false alarms on 20 lawful cases from 4 to 0 and increased abstentions from 16 to 24 of 64. | A direct prose grid found 40/44 and scored 60/64 overall versus 36/64 for the critic. The critic retains a joint vote only when a separate simple text rule agrees. This is a deterministic ablation. No independent model team ran. |
| Schedule sensitivity across three development families | Adaptive changed probe sets on 11/12 signatures. Neither schedule supported a first rejection on any of five faulty signatures. Both abstained four times. | The one additional correct decision came from avoiding a false accusation. Removing strings eliminated it. |

## When scoring or verification stopped

* A scoring adapter expected an eligibility field absent from the serialized record. A strict retrospective join accounted for 875 eligible replies. The original study remains unscored. A simulated preflight correction has no discovery credit.
* A comparison of unaided investigation, documentation and criticism timed out. On a separate single-host pipe fixture, an exclusive reader classified 17/17 scheduled controls correctly versus 13/17 with the original. A queued second message and an unfinished request reproduced distinct failure modes. The historical timeout remains unexplained. No intervention effect can be estimated.
* A separate early-signal proposal stopped before execution. A later repair comparison checked a wrapped record against its inner candidate and stopped before the common behavioral audit. No valid repair, regression or rollback result follows from that attempt. The integrated study did not establish eligibility for a new repair or independent transfer.

## Related methods and what was reused

[Hypothesis](https://hypothesis.readthedocs.io/en/latest/) supplies property-based inputs in the [generation comparison](generate.py). [AALpy](https://github.com/DES-Lab/AALpy) supplies conventional learning algorithms in the [behavior comparison](../compare_behavior.py). Forecasting a program's behavior can also reproduce its faults. Relational checks such as [swap symmetry](../src/investigator/relation.py) can miss two mutually consistent errors. Differential peer voting relies on the availability and independence of other implementations.

[Daikon](https://homes.cs.washington.edu/~mernst/pubs/daikon-tool-scp2007-abstract.html) exemplifies inferring likely invariants from observations. Our [finite predicates](../src/investigator/predicates.py) are a smaller project implementation. We did not benchmark Daikon. Seeded changes to submissions and graders test whether checks are sensitive to specific faults. These mutation controls cannot estimate natural prevalence. The public repair procedures select a bounded predicate or extend a suite. They do not perform unrestricted program synthesis.

The contribution under test is whether requiring a justified accusation, protecting all legitimate alternatives and challenging the correction together changes the decision versus inexpensive controls. Each technique has precedents. The comparisons here give reasons to keep conventional controls and withhold a claim of algorithmic superiority.

## How to read the archive

[Recorded returns](returns.json) holds six public development cards, the eligible input order, per-slot indices into compact reply vectors and suite sizes. It also records the total number of passing slots per interface. The illustration section stores each shared text prefix once. The [replay](verification.py) supplies the two possible final Booleans, regenerates hypotheses, selects probes and scores responses using separate specifications. Its traces and decisions were compared locally with the original saved runs. A contributor familiar with the original studies separately implemented the six reference calculations, effective checks and selection arithmetic. The resulting counts and all 72 policy traces agreed. This verifies replay conditional on the archive. Original submissions and suites were not rerun. Independent human adjudication and external scientific review remain open.

[Grouped observations](observations.json) omit names, private inputs and keys. [The analysis](analysis.py) totals `early` decision cells, `later` task summaries, `paired` per-API first verdicts, `policies` repeated views, `sets` aggregate deltas and [SQL approval patterns](SQL.md). In `paired`, `valid_observed` counts submissions with a valid flag. The `reported_only` outputs carry historical summaries without re-creating the experiments. The [older recount](recount.py) covers different trials.

These records support arithmetic checks, with no outside authentication of assignments or labels. A second implementation or reviewer can share the same erroneous contract. Human adjudication, prospective replication and transfer to independent environment families remain open. We give finite denominators and report omissions rather than estimating population confidence from correlated rows.
