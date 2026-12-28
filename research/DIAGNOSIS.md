# Why the frozen investigations missed

**Decision.** Neither investigator produced a verified defect witness. Do not advance to another unfamiliar target on this evidence. Verify legal action coverage, independent semantic checks and credible abstention on development tasks first. The studies test bounded discovery. A missed fault never triggered autonomous repair.

## What was frozen

Here “L4 discovery” means a system frozen before selection can find an independently confirmed discrepancy without outside engineers adding a test, adapter, hypothesis or answer after seeing the target. This experiment-specific label says nothing about product maturity.

Each study used a separate selection context after the source, prompts, budgets and criteria were locked. An administrator supplied custody and an execution environment. Investigators received ordinary documentation, a Python module, restricted literal calls and their assigned feedback. They had no general terminal, dependency installation, answer bank or interactive human helper. A controller determined when to ask for tests, what results to show and when to request a vote. Independently prepared judgments and controls stayed outside those requests. Fresh local processes had no network or project mount. These are local custody records on a shared host. They cannot exclude prior model familiarity or prove independent isolation to a remote reader.

Each study used five seeds per arm on **one** task, eight evaluator slots per seed. The two conventional arms used documented examples and deterministic or randomized structural generation. The five model arms used the same quantized Qwen3.5-4B model in separate local CPU processes. Per seed they received two batches of up to four calls, each with a 930-token completion limit, then a 390-token vote. Each study recorded 75 participant generations and two familiarity probes. The generic coding condition was restricted to the same interface. A comparison against a full coding assistant remains missing.

An eligible discovery requires a reproducibly wrong result in the primary family, an independently justified expectation, a correct control on the same function, a qualifying nomination and review. A generated mismatch or a textual accusation is insufficient. Each study ran 35 searches. The reference could judge 27 of 214 natural attempts and 193 of 275 synthetic attempts. Our check of the archived judgments found that all 220 defined outputs equaled their reference outputs. Neither study produced a verified discovery. The public tables let readers recount attempts, defined cases and nominations. Checking the individual judgments would require the undistributed inputs and reference outputs. Nominations outside the reference’s scope required separate examination.

## Execution accounting

| Arm | Natural attempts / defined | Synthetic attempts / defined | Synthetic correct forecasts among defined | Synthetic challenges to correct results / invalid nominations / abstentions |
|---|---:|---:|---:|---:|
| A structural | 40 / 0 | 40 / 10 | No general oracle | 0 / 0 / 5 |
| B random structural | 40 / 0 | 40 / 0 | No general oracle | 0 / 0 / 5 |
| C fixed investigator | 36 / 9 | 40 / 40 | 26 / 40 | 5 / 0 / 0 |
| D adaptive | 28 / 6 | 40 / 40 | 21 / 40 | 5 / 0 / 0 |
| E adaptive with critical role | 20 / 4 | 40 / 36 | 24 / 36 | 3 / 1 / 1 |
| F rotated feedback | 30 / 7 | 40 / 40 | 30 / 40 | 4 / 0 / 1 |
| G restricted coding | 20 / 1 | 35 / 27 | 6 / 27 | 4 / 1 / 0 |

Each cell covers 40 slots. “Defined” means the independent reference could judge a stable output. The natural study used a narrower reference than the set of callable functions. The column `nomination=correct` in the CSV means the investigator challenged **correct behavior**. Counts in `outside` include failed calls. Do not add overlapping categories.

**[Natural evaluation](natural.csv).** A public retrieval-metric package. Of 280 slots, 214 ran, 151 returned a value and 63 raised. Ten incomplete batches at the token cap cost 40 slots. Set notation outside the permitted literal grammar accounted for 24 more. Two slots were unused. Among 134 model submissions, 27 had defined outcomes, one was ambiguous and 106 fell outside the narrow reference. Conventional arms had zero defined cases. Nine nominations were manually rechecked against the applicable metrics using separate calculations and program replay. All nine disputed legitimate outcomes. Twenty-six searches abstained. Eight nominations involved a metric the registered recall-only reference could not itself settle. The broader finding depends on that additional adjudication.

**[Synthetic fallback](synthetic.csv).** A different evaluator and revised investigator after separate selection. Of 280 slots, 275 attempts were charged. Four failed argument binding before function entry. Of 271 invocations, 78 raised and 193 were defined. Five slots were unused. The 82 invalid attempts include those four binding errors. None of the defined calls triggered the required semantic interaction. All 23 nominations failed, **21 against correct results and two on invalid inputs**. Twelve searches abstained, ten of them conventional. All 271 comparable results matched separate replay. A larger administrative enumeration after the study showed the failure was reachable. It is ineligible as a matched baseline.

The synthetic rule required at least six distinct defined inputs and at least two on the relevant interface in **every** seed for D, G and at least one of A or B. A reached only two distinct defined inputs in each seed and B zero. D reached 5, 8, 8, 7, 8. G reached 6, 4, 0, 5, 6. The gate failed. The two studies also changed the controller and target together. No ranking, equivalence, causal improvement or estimate of general success follows.

## Engineering versus scientific failures

| Potential cause | Check and finding | What remains open |
|---|---|---|
| Discovery and binding | Public function names were found. Previously exposed arithmetic inputs pass the syntax decoder even with a missing argument. A subsequent bind rejects it. | Syntax alone cannot certify eligibility. The [parcel adapter](../src/integrity/pipeline.py) separates binding and membership. |
| Truncation and syntax | A complete four-item batch survives. Dropping the JSON suffix loses the batch. Both literal parsers reject set expressions. [Regression](../tests/test_adjudication.py). | Lost slots are measured. We cannot know which outcomes a larger token budget would have changed. |
| Type or domain | On an exposed integer-list signature the older generator produced 0/3 compatible calls and the typed generator 6/6. On the real synthetic study nested types still left conventional arms short of legal inputs. | Type annotations cannot settle all value ranges or relationships. |
| Exploration | No defined submitted input exercised the missing interaction. Stronger administrative enumeration had more calls and additional knowledge. | Discovery may fail even with perfect scoring. The records cannot establish a general model capability limit. |
| Semantics and abstention | Correct forecasts varied by condition. Every synthetic nomination on a defined call had a wrong expectation. These errors cannot be repaired by merely improving JSON validity. | Both specification reading and calculation could be wrong. Some apparently informative discrepancies were legitimate alternatives. |
| Adaptation and roles | Synthetic C, D, E and F had identical initial raw batches within each seed. Rotation changed 17/20 feedback positions. D contributed 2, 3, 4, 3, 3 second-batch calls absent from C's corresponding batches. E contributed 4, 3, 4, 4, 3 absent from D's. | Search changed without a verified discovery. Roles share weights, the coordinator was not factorially ablated and the repair stage was ineligible. Differences in repeated call sets do not establish utility. |
| Nomination and verification | A separate [test](../tests/test_adjudication.py) exercises a documented mismatch and valid control, marks an accusation against the control, and withholds credit for a repeated prediction. | Correctness still depends on an externally justified reference and careful domain adjudication. |

### Legal inputs

The exposed [proposals](panels.jsonl) cover two signatures, eight slots per panel and seeds 101, 211 and 307. All 318 returned proposals bind. Of these, 87 violate domain constraints. Another 18 slots are unfilled. The development check required four distinct legal calls per panel, a weaker requirement than the historical comparison gate. Only 34 of 42 panels pass.

For parcel capacity, seeded typed proposals produced 3, 3 and 4 eligible inputs. Unbounded [Hypothesis](https://hypothesis.readthedocs.io/en/latest/reference/strategies.html) integer tuples produced 1, 1 and 1. A lexicographic product starting at −1 produced none. **When given the bounds**, both Hypothesis and a simple product produced eight in every panel. This measures legal exposure, not anomaly detection. Repetition, enumeration order and internal generator work matter. The counts include every returned proposal and no silent replacements. Internal rejected draws are not metered.

Run `uv run research/generate.py` to regenerate these development counts with the pinned libraries. Running `python3 -I -S -B research/recount.py` checks the original panels with the standard library.

## When a guard hides mistakes

Does requiring a symmetry violation remove false accusations without losing any true detections? Two developer-selected tasks have four argument pairs and four implementations each. One task is signed addition, the other is shared parcel capacity. Each has two correct implementations and two seeded variants. Swapping the first arguments should preserve the result. The [functions and prompt builder](panel.py) expose every choice.

The original diagnostic used **30 fresh local CPU generations** from the same model family, with a 160-token cap per request. Three seeds predicted the required answers before executions. Six documentation-only batches were shared across variants. The other 24 included the proposed code. All parsed. Documentation-only forecasts matched 46/48 values and source-visible forecasts 167/192. These denominators have different reuse. The contrast also changes context length and can reflect anchoring, batching or ordinary prediction errors.

A pair fails when either output conflicts with the contract. Executing both orders twice gives 128 physical calls and 32 pairs, 12 faulty and 20 valid. The blind calculation and local arithmetic agreed. Shared author assumptions remain. Repeating the decision for three seeds gives 36 positive and 60 negative decisions, **not 96 independent examples**.

| Escalation rule | True / 36 | False / 60 | Missed / 36 |
|---|---:|---:|---:|
| Always abstain | 0 | 0 | 36 |
| Disagree with documentation-only forecast | 35 | 2 | 1 |
| Disagree with source-visible forecast | 31 | 7 | 5 |
| Unequal results alone | 15 | 0 | 21 |
| Documentation mismatch and unequal results | 15 | 0 | 21 |
| Source-visible mismatch and unequal results | 13 | 0 | 23 |
| Supplied arithmetic rule | 36 | 0 | 0 |

**The proposed veto failed.** Seven of twelve faulty pairs return the same wrong answer in both orders. The extra model forecast adds nothing to the relation alone for the documentation-based veto. The direct arithmetic rule is the supplied oracle and therefore a ceiling. It cannot demonstrate learned intent. A stable but incorrect law can also implicate a correct implementation.

**Exploratory follow-up.** Escalating on mismatch *or* inequality left documentation-only results unchanged and changed source-visible true detections from 31 to 33 with seven false alarms. A two-of-three vote on documentation disagreements found 12/12 and raised 0/20 false alarms. With the code shown it found 11/12 and raised 3/20. These rules were examined after seeing the data. Three forecasts cost more and can agree on a wrong answer. No transfer or improvement claim is warranted.

**How to check the counts.** Run `python3 -I -S -B research/recount.py` from the repository root. The [per-pair table](escalations.csv) counts forecast mismatches by condition, without correctness labels. The [recount](recount.py) executes the [32 exposed pairs](panel.py) in both orders and checks them against the supplied arithmetic rules. The mismatch rules count one escalation per flagged forecast. The symmetry rule escalates for all three seeds when the two orders disagree. The combined rules require both checks to flag the pair for that seed. For each row above, misses equal 36 (12 faulty pairs × 3 seeds) minus true escalations. The two orders test the same pair. This check cannot regenerate or authenticate the original forecasts.
