# RSI Eval Integrity

**Can an evaluator tell a defective solution from a different correct one?** A test can reject a tied winner, reward a shortcut or report a score that no model can attain. Each can change which model we select or which oversight measure we trust.

RSI aims to build a **general-purpose, autonomous, adaptive, multi-agent evaluation designer, self-auditor and repair system**. In an unfamiliar environment it should understand intended behavior, inspect and design evaluations, uncover misleading measurements, generate counterexamples, adapt to feedback, repair defects, independently verify repairs and improve reliability across environments.

Our hypothesis is that combining those steps will find and safely correct more genuine defects than strong conventional methods with the same information and budget. **Two frozen discovery studies found no verified defects.** In controlled development runs, adaptive search sometimes beat masked feedback but tied or lost to strong conventional methods. The integrated hypothesis remains open.

[Architecture](ARCHITECTURE.md) · [Nine objectives and evidence](research/CAPABILITIES.md) · [Results](research/RECORD.md) · [Reproduction](docs/reproduce.md) · [Roadmap](ROADMAP.md)

## Run the offline system

Use CPython 3.11 on macOS or Linux. These examples use only the standard library.

```sh
git clone https://github.com/HemantBK/rsi-eval-integrity.git
cd rsi-eval-integrity
python3 -I -S -B semantic_example.py
python3 -I -S -B research/verification.py
python3 -I -S -B research/feedback.py
```

[The first example](semantic_example.py) probes a grader that accepts only one of two tied winners. The investigator finds the excluded winner, withholds judgment when the tie policy is unspecified, and tests a restricted correction. A partial fix fails on negative scores. An accept-all fix fails on a loser. Both trigger restoration checks. Researchers supplied the policy language, defects and controls.

[The second example](research/verification.py) regenerates probes, selects which recorded responses to inspect and checks the first accusation against a separate specification. It also changes one nonbinding illustration while holding the written rule fixed. It assumes the recorded suite passes. No new model calls are involved.

[The third example](research/feedback.py) asks whether four individually valid replies can coexist under one policy. It also compiles a bounded repair under each of two possible meanings of a partial rule. The [paired evidence](research/RECORD.md#does-feedback-change-a-supported-accusation) explains why an apparent gain against masking disappeared against a simple comparator.

## What runs today

* The [finite audit](src/integrity/pipeline.py) connects a supplied contract to input generation, local execution, admission checks, bounded edits and restoration. [Run it](demo.py) with `python3 -I -S -B demo.py`.
* The [semantic reader](src/semantics/system.py) fits a small set of choice policies. The [shadow investigator](src/investigator/shadow.py) generates checks and updates an investigation order. Their [execution paths](ARCHITECTURE.md#execution-boundaries) have different inputs and limits. They cannot yet infer a dependable contract and verify a repair end to end on an unfamiliar evaluator.
* The [evidence matrix](research/CAPABILITIES.md) separates actions by the investigator from human design, coding assistance and independent scoring. Run `python3 -I -S -B check.py` for regressions.

## Representative results

| Question | Observation | Limit |
|---|---|---|
| Can feedback identify an inconsistent policy? | [On encoded numerical responses](research/RECORD.md#one-setting-or-a-new-choice-on-every-call), adaptive, fixed and greedy search each found **24/30** faults. Masking found **23/30**. | The two interfaces came with a supplied menu of legal settings. A joint violation need not identify a single incorrect reply. |
| What made a repair possible? | [After one authoritative clarification](research/RECORD.md#when-can-clarification-justify-a-repair), the compiler and the simplest monotone completion each repaired **12/12** eligible cases. Withholding the answer left **5/12** complete. | Six shared faulty sources, two constructed contrasts. Full outcomes include historical extension checks. |
| Do inferred checks beat simple bounds? | [Across six synthetic interfaces](research/SEMANTICS.md#which-wrong-answers-can-the-rules-reject), the original checks detected **18/64** wrong returns and the simple checks **15/64**. Both abstained on **76/138** decisions. | All three extra detections disappear without string compression. Neither method answered on any of seven returns with multiple permitted answers. |
| Does evidence from examples help? | [With nonbinding illustrations](research/SEMANTICS.md#when-an-example-contradicts-the-rule), intersecting rules scored **64/160** against **128/160** for prose alone. | Four paired synthetic blocks. The loss is measured from compatible to conflicting advice. |
| Did feedback improve the first finding? | [Adaptive, static and masked](research/SEMANTICS.md#does-feedback-change-the-first-accusation) each supported **3/12** first accusations on faulty panels. | Every change relative to masked feedback came too late. |
| Did additional roles help? | [FilterStore](research/RECORD.md#filterstore) found **3/12** seeded faults with multiple roles and **7/12** with a mixed conventional suite. | One environment and unequal realized budgets. |
| Did the SQL correction beat a static rule? | [Both scored 84/84](research/SQL.md) on the finite comparison. | Researchers supplied the grammar and a stronger grading contract. |
| Can a shortcut survive a transformation? | [Triangle](docs/research.md#a-shortcut-that-survives-doubling) accepted a scripted shortcut on **12/12** prompts and **12/12** doubled versions. | Related panels. |
| Can a benchmark report an unattainable score? | [SQuAD v2](SQUAD.md) reported **100%** when the best attainable exact match and F1 were each **50%**. | Two constructed questions, assisted replication and prior art. |

## Run the two real scorers

The original Stanford and Hugging Face SQuAD v2 scoring programs are pinned and unchanged. With [uv](https://docs.astral.sh/uv/getting-started/installation/), run

```sh
uv run reproduce.py
```

### Why the perfect score disappears

A single threshold must switch tied questions together. The search credits an intermediate decision that splits them. [Enumeration, replay and the correction](SQUAD.md) show the discrepancy. [Hugging Face PR #926](https://github.com/huggingface/evaluate/pull/926) described the problem and proposed grouping tied probabilities. We have no evidence of historical leaderboard impact.

A separate command exercises a [pinned SQL evaluator](research/sql.py) and a finite SQLite comparison. These optional commands may download Python and packages.

```sh
uv run --python 3.11 research/sql.py --finite
```

## What would change our conclusion?

The [next proposed experiment](ROADMAP.md) asks whether the investigator can infer which documented clauses bind, without a supplied feature map. Freeze the reader before independent task selection. Require it to preserve legitimate alternatives as well as expose faults. A cheaper direct check wins a tie. Repeated failures against strong baselines on independently selected environments would count against the broader hypothesis. No study here establishes a reduction in real-world risk.

## Reuse and review

We welcome [reproductions, stronger baselines and counterexamples](CONTRIBUTING.md). Which legitimate solution would these checks reject? Which independently documented requirement resolves an ambiguous answer? Which cheaper test reaches the same failure?

[Installation and commands](docs/reproduce.md) · [SQuAD evidence](evidence/README.md) · [Earlier work](docs/research.md#earlier-work) · [Sources and rights](THIRD_PARTY.md) · [Citation](CITATION.cff)

This is a public research preview for inspection. Original project material has no general reuse license. Third-party terms remain in effect.
