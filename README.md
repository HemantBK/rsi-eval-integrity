# RSI Eval Integrity

**Can we tell when an evaluation rewards the wrong behavior?** A model can pass every test by exploiting a shortcut. A reviewer can catch every harmful change by rejecting every legitimate correction too. A scoring program can report a result no allowed setting achieves. All three can mislead a decision about which system to trust.

**The offline tools can generate tests, detect specific errors and check bounded repairs on supplied contracts.** Two frozen investigations produced **zero verified autonomous discoveries**, one on a natural evaluator and one on a synthetic exercise. A separate FilterStore pilot found **3/12** seeded faults with multiple roles and **7/12** with a mixed conventional suite. The frozen investigations had insufficient conventional coverage for a fair ranking.

Our research goal is an autonomous, adaptive, multi-agent evaluation designer, self-auditor and repair system for unfamiliar environments. The public implementation still relies on people to supply the semantics. It runs without a model. [Original code is available for inspection under the existing terms.](THIRD_PARTY.md#project-material)

[Architecture](ARCHITECTURE.md) · [Evidence by objective](research/CAPABILITIES.md) · [Experiments](research/RECORD.md) · [Failure analysis](research/DIAGNOSIS.md) · [Roadmap](ROADMAP.md)

## Run the offline system

Use CPython 3.11 on Linux or macOS. No installation, credentials, downloads or model calls are needed for this demonstration.

```sh
git clone https://github.com/HemantBK/rsi-eval-integrity.git
cd rsi-eval-integrity
python3 -I -S -B demo.py
```

From the repository root the last line runs two experiments with **developer-supplied semantics**.

* **Audit a capacity rule.** The investigator inspects a Python interface. Search procedures propose and execute new inputs. The audit compares five scorers on all 250 allowed inputs. Two pass, including a differently written rule. A strict inequality rejects 30 valid loads. The repair procedure proposes `x + y <= z`, checks it on separate inputs, repeats admission and restores the original. Two other defects remain blocked. A four-call endpoint check already found all three defects.
* **Audit a monitor.** Across 16 groups, an edit-only monitor flags every harmful edit and every legitimate correction. Its false alarm rate looks like zero if we test only unchanged controls. Matched corrections expose the failure. An arithmetic check separates the edits on this fixture. Injecting a metadata cue blocks dispatch.

[Read the protocol and interpret the output](ARCHITECTURE.md#two-audits). These are deliberately constructed engineering examples. No system learned their intended rules from scratch.

```sh
python3 -I -S -B demo.py --json
python3 -I -S -B check.py
python3 -I -S -B research/recount.py
```

To run the [behavior learner](research/RECORD.md#behavior-learning) on a trusted stateful class, use `python3 -I -S -B behavior_example.py`. It adds a test input and checks an alternate implementation. A separate three-state example shows how the learner can accuse a correct program. Optional comparisons use [AALpy](compare_behavior.py) and [Hypothesis](research/generate.py).

The JSON includes the search traces. The tests exercise both acceptance and rejection paths. The recount computes published aggregates, checks input eligibility and runs the exposed semantic controls. It cannot reproduce the private historical runs or authenticate their provenance.

## What the system is meant to do

1. Understand an unfamiliar environment’s intended capabilities, rules and behavior.
2. Inspect its evaluations and benchmarks.
3. Design new executable evaluations and benchmarks.
4. Discover loopholes, shortcuts, leakage and misleading measurements.
5. Generate adversarial and counterfactual challenges.
6. Adapt investigation using execution feedback.
7. Repair defective evaluations.
8. Independently verify repairs.
9. Improve evaluation reliability across environments.

Our [capability matrix](research/CAPABILITIES.md) separates code that runs here, historical model execution, manually assisted investigations and unanswered questions. The [system diagram](ARCHITECTURE.md#execution-boundaries) marks which pieces are integrated.

## What the evidence adds

| Question | Observation | Limit |
|---|---|---|
| Can a test suite reward a shortcut? | An incorrect triangle rule passes 12/12 original prompts and 12/12 after doubling the sides. [A distinguishing control rejects it.](docs/research.md#a-shortcut-that-survives-doubling) | The panel was constructed for development. |
| Does adding designer roles help? | [FilterStore](research/RECORD.md#filterstore) found 3/12 seeded faults with multiple roles and 7/12 with a mixed conventional suite. Repair abstained. | Different realized budgets, one environment, protected primary cases. |
| Can the frozen investigator find an unfamiliar discrepancy? | [Both trials missed](research/DIAGNOSIS.md). In the synthetic trial it questioned 21 correct outcomes and nominated two invalid inputs. | Weak conventional coverage precludes a ranking. |
| Does a second check prevent false alarms? | Across [32 exposed pairs repeated for three seeds](research/DIAGNOSIS.md#when-a-guard-hides-mistakes), requiring symmetry violations removed both false alarms but cut true escalations from 35/36 to 15/36. | Repeated decisions share forecasts. Equal answers can both be wrong. |

## Run the two real scorers

**SQuAD v2 case study.** Both the original Stanford evaluator and its Hugging Face derivative report **100%** on two constructed questions. Every legal shared cutoff scores **50%**. Replaying the selected cutoff also gives **50%** for exact match and F1.

```sh
uv run reproduce.py
```

The first run may download Python and NumPy. [Python and pip instructions](docs/reproduce.md#using-python-and-pip) are available. The pinned evaluators remain unchanged. The investigation was assisted by researchers and coding agents. [Hugging Face PR #926](https://github.com/huggingface/evaluate/pull/926) already described the tie-handling problem and proposed grouping equal probabilities.

### Why the perfect score disappears

Tied questions must switch together. The search can temporarily credit a decision that splits them. [Replay, enumeration and counterexamples](SQUAD.md) show why replay alone can also miss an error. The case establishes no historical leaderboard impact or reduction in AI risk.

## Reuse and review

We welcome [reproductions and counterexamples](CONTRIBUTING.md). Which legal implementation would our checks reject? What inexpensive test reaches a missed behavior with the same information? Which independent source settles an ambiguous expected answer? A useful submission gives the decision, a minimal input, the contract, the observed result and a legitimate control.

[Reproduction guide](docs/reproduce.md) · [SQuAD evidence](evidence/README.md) · [Earlier work](docs/research.md#earlier-work) · [Sources and rights](THIRD_PARTY.md) · [Citation](CITATION.cff)

This is a public research preview for inspection. Original project material has no general reuse license. Existing third-party terms remain in effect.
