# Results and failed explanations

The scientific claim is existential. A best score from the pinned scripts can exceed the score at **every** global threshold. The two-row example proves possibility. The larger checks test other explanations and the limits of the result.

## Controls on unchanged programs

[Control code and input definitions](../squad/controls.py) · [Complete original results](../evidence/controls.json) · [Earlier patch](../evidence/pr926.json)

Each entry below gives **reported best / replay at the reported cutoff / attainable best** in percent. Both original programs agreed. The last column allows any finite threshold, including negative values.

| Input | Exact match | Token F1 | What the check separates |
|---|---:|---:|---|
| Two tied questions, A first | 100 / 50 / 50 | 100 / 50 / 50 | Infeasible intermediate decision |
| Same mapping, B first | 50 / 50 / 50 | 50 / 50 / 50 | Serialization order |
| Distinct probabilities, A first | 100 / 100 / 100 | 100 / 100 / 100 | A genuine perfect result |
| Two answerable, same probability | 100 / 100 / 100 | 100 / 100 / 100 | No conflict within the tie |
| Two unanswerable, same probability | 100 / 100 / 100 | 100 / 100 / 100 | Universal abstention is legal |
| Empty text on the unanswerable row | 100 / 100 / 100 | 100 / 100 / 100 | A true empty string |
| Article-only text on that row | 50 / 50 / 100 | 50 / 50 / 100 | Raw text and normalized credit differ |
| One unanswerable, wrong answer, probability zero | 100 / 0 / 100 | 100 / 0 / 100 | The returned cutoff is wrong. With cutoffs in [0, 1] the maximum is 0. |
| Four questions including partial credit | 75 / 50 / 50 | 75 / 50 / 62.5 | Different attainable maxima |

The named `separate_optima` case needs different settings. Exact match peaks at 50% with cutoff 0.1. F1 peaks at 58⅓% with cutoff 0.4. Combining those two numbers as performance at one operating point is unjustified.

## What the conventional baseline resolved

Each program received **19 named panels and 24 permutations** of the probability keys in one four-question case with two tied groups. In that orbit, reported exact match took values 50 and 75. Reported F1 took values 50, 62.5 and 75. The independently attainable best was 50% for each metric in every ordering.

| Check | Result per original scorer, unrestricted thresholds |
|---|---|
| Compare reported score to a fresh replay | 36 mismatches across 86 metric and panel pairs |
| Enumerate feasible decisions and check the witness | 38 invalid pairs. Two replayable underestimates escaped the cheaper check. |
| Apply the RSI postprocessor | 38 invalid pairs corrected. All 48 valid pairs kept their original values and cutoffs. |
| Run [PR #926](https://github.com/huggingface/evaluate/pull/926) unchanged | 86/86 pairs were optimal and replayable. No observed accuracy gain from RSI. |

The comparison used the same 251 CLI calls per program, including rollback and verification, and identical predictions and probabilities. The two answer encodings express the same references. These counts are heavily weighted by the 24 permutations and shared failure modes. They are **regression coverage**, far from a representative sample of QA workloads. The methods differ in information requirements. One replay uses only an operating point. Exhaustive checking needs all distinct boundaries or the underlying grades.

The earlier patch returns −1 for the zero-probability singleton. That is valid in its unrestricted domain. An application that forbids negative cutoffs must recompute the constrained maximum. The RSI adapter exposes that choice.

**Prior reporting.** The [earlier pull request](https://github.com/huggingface/evaluate/pull/926) opened on 15 December 2026. It was open and unmerged at this review on 27 December 2026. We checked file histories and searched public issues, pull requests and research records for SQuAD v2, threshold selection and ties. This is a bounded search. It establishes prior reporting of the core result without establishing who first observed it or which deployments are affected.

## Precision changes what is attainable

The [full Hugging Face wrapper](../squad/vendor/hf/squad_v2.py) encodes probabilities as float32. For the original tied example it returns about 0.20000000298 as the cutoff. It still reports 100% and replays at 50%.

Now separate the probabilities by one binary64 step above 0.2. The two CLI inputs are distinguishable, and 100% is feasible. After the wrapper conversion they coincide. Only 50% remains feasible. [Both wrapper versions and 19 named panels](../evidence/wrapper.json) were run with the actual `Metric.compute` interface. Always check the effective numerical inputs. Even a JSON reader can round two decimal spellings to one representable value.

## Scaling the example to a public roster

This **synthetic stress test** uses all 11,873 questions of the [public SQuAD v2 development set](https://rajpurkar.github.io/SQuAD-explorer/). An answerable question receives its first usable listed span. An unanswerable question receives a deliberately wrong nonempty answer. Every probability is 0.5. These responses depend on the labels. They measure evaluator behavior only.

There are 5,928 answerable and 5,945 unanswerable questions. Submitting all scores 49.928409%. Abstaining on all scores 50.071591%. No single threshold can do better.

| Probability-key order | Stanford reported best | Replay | Maximum |
|---|---:|---:|---:|
| Original dataset order | 51.570791% | 49.928409% | 50.071591% |
| Reversed | 51.183357% | 49.928409% | 50.071591% |
| Answerable first | 100% | 49.928409% | 50.071591% |
| Unanswerable first | 50.071591% | 50.071591% | 50.071591% |

Exact match and F1 agree here. This is one fixed population in four orders. Predictions and the key-to-probability mapping stayed identical. [Code](../squad/development.py) · [Output](../evidence/development.json)

## One report, two explanations

We selected three public runs because their saved text predictions and evaluation summaries were accessible. All 11,873 question IDs matched the development set in order. The saved files do not authenticate the exact no-answer probabilities passed to the scorer. An [example in Transformers 4.20.1](https://github.com/huggingface/transformers/blob/d0acc9537829e7d067edbb791473bbceb2ecf056/examples/pytorch/question-answering/run_qa.py#L582-L599) supplies zero for every no-answer probability. We tested that convention without assuming any run followed it.

The [three model cards](../THIRD_PARTY.md#optional-downloads) identify Transformers 4.20.1. Its example [chooses answer text using a score difference](https://github.com/huggingface/transformers/blob/d0acc9537829e7d067edbb791473bbceb2ecf056/examples/pytorch/question-answering/utils_qa.py#L208-L217), then [passes a zero probability for each processed answer](https://github.com/huggingface/transformers/blob/d0acc9537829e7d067edbb791473bbceb2ecf056/examples/pytorch/question-answering/run_qa.py#L582-L599). It uses the Datasets metric loader. Neither a package version nor agreement with this example establishes the exact historical scorer revision.

The saved `eval_null_odds.json` files provide a check on the first stage. Positive differences correspond exactly to empty predicted strings in all three runs. Of 11,873 entries per run, 11,510, 11,503 and 11,545 respectively lie outside [0, 1]. These differences cannot be fed directly to this audit as probabilities. A conversion would introduce another assumption.

| Saved text | Exact maximum with all zeros | Reported best exact | F1 maximum with all zeros | Reported best F1 |
|---|---:|---:|---:|---:|
| MatBERT | 73.856650 | 73.856650 | 77.117577 | 77.117577 |
| MaterialsBERT | 70.504506 | 70.504506 | 74.253726 | 74.253726 |
| MatSciBERT | 74.429378 | 74.437800 | 77.623535 | 77.631958 |

Both programs matched all 13 comparable summary fields for each run within the stated numerical tolerance. These fields comprise overall and answerability-stratified exact match, F1 and counts, plus two best scores and two cutoffs. Training metadata and feature counts are outside this comparison. No model was rerun.

**Explanation A.** For MatSciBERT under all-zero probabilities, the exact-match search peaks at 8,838 before ending at 8,837. Both metrics exceed their attainable maxima by one question's worth of credit, approximately 0.00842247 percentage points. Threshold zero submits everything.

**Explanation B.** Change the probability of one incorrectly answered unanswerable question from 0 to 1. For this post-hoc construction, take the last of the 1,259 eligible items, at position 11,871 in one-based order. Cutoff 1 still submits every prediction. Cutoff 0 now abstains on that one question and gains a point. In both programs **all 13 output fields remain identical** between the two reconstructions. Replaying the reported optimum succeeds only in the second.

**Four more witnesses.** Independently, we searched the ordered predictions for a split where submitting the prefix and abstaining on the suffix would attain both published maxima. Setting the last 3, 4, 5 or 6 probabilities to 1, with the rest 0, works. Each vector preserves the entire sorted order. Both executables reproduced every original output field in all four cases, and both returned cutoffs now attained their scores.

These label-informed constructions show that the thirteen fields admit at least six distinct probability vectors with different answers to the replay question. None is authenticated. The exercise establishes no error in the original model run, deployed evaluation, leaderboard position or scientific conclusions. Resolving the history requires the actual probability vector, serialized order, evaluator revision, numerical precision and options.

[Download pins](../squad/downloads.json) · [Reproduction](reproduce.md#optional-published-data-and-comparator) · [Other experiments and limitations](research.md)
