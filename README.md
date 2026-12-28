# RSI Eval Integrity

**Can an evaluation distinguish a defective solution from a different correct one?** A one-answer grader can punish a valid tie. A test suite can reward a shortcut. A reported best score can even be impossible to obtain. Each failure can distort a decision about which model to trust or which safety check to deploy.

Our goal is a **general-purpose, autonomous, adaptive, multi-agent evaluation designer, self-auditor and repair system** for unfamiliar environments.

Our hypothesis is that an investigator that infers what the task permits, probes the evaluator and challenges its own proposed fixes can find and safely repair more genuine defects than strong conventional tests with the same information and budget. **That advantage remains unproven.** Two frozen discovery studies found zero verified defects. A recent SQL correction tied a static check. A later transfer study stopped before target selection because both methods rejected legitimate answers.

[Architecture](ARCHITECTURE.md) · [Capability matrix](research/CAPABILITIES.md) · [Results](research/RECORD.md) · [Semantic comparisons](research/SEMANTICS.md) · [SQL study](research/SQL.md) · [Roadmap](ROADMAP.md)

## Run the offline system

Use CPython 3.11 on Linux or macOS. The first two examples use only the standard library. They need no credentials, downloads after cloning or model calls.

```sh
git clone https://github.com/HemantBK/rsi-eval-integrity.git
cd rsi-eval-integrity
python3 -I -S -B semantic_example.py
```

The [example](semantic_example.py) asks a grader to accept any contestant with the highest score. Two contestants tie. The grader accepts only the first name alphabetically.

* The investigator fits a rule from a restricted vocabulary and examples, freezes its forecasts and probes the grader. It identifies a rejected winner. With the tie policy unspecified, it withholds judgment on both leaders.
* The resulting predicate passes checks on two supplied panels. A partial fix fails on negative scores. A fix that accepts everyone fails on a losing candidate. Both rejections trigger replay of the original grader.
* A separate stateful example adds an input to a test suite. A single expected value eliminates a valid signed alternative. A set of allowed values retains both valid implementations and rejects the seeded fault.

These are exposed engineering fixtures. Researchers supplied the domain, the policy language, the faults and the verification controls. The system performs the search and checks. [See the exact division of work](research/SEMANTICS.md#run-the-development-examples).

```sh
python3 -I -S -B demo.py
python3 -I -S -B check.py
python3 -I -S -B research/analysis.py
```

[The original demo](ARCHITECTURE.md#two-audits) inspects a capacity rule, checks all 250 allowed inputs and tests a reversible repair. It also shows why an edit-only monitor looks reliable until legitimate edits enter the controls. The [reproduction guide](docs/reproduce.md) covers the full traces, behavioral learning, historical recounts and optional dependencies.

## What runs today

The public code contains several working paths. The [finite audit](src/integrity/pipeline.py) connects input generation, execution, admission, repair checks and restoration. The [score investigator](src/semantics/system.py) and [shadow comparison](src/investigator/paired.py) address narrower forms of semantic uncertainty. They use different interfaces. The [architecture diagram](ARCHITECTURE.md#execution-boundaries) marks the missing connections.

Our nine objectives are the criteria for judging the project.

| Objective | Current evidence |
|---|---|
| 1. Understand unfamiliar environments, intended capabilities, rules and behavior | Restricted signatures, examples and choice policies work on development cases. Independent inference of intent remains open. |
| 2. Inspect existing evaluations and benchmarks | Admission checks, test inspection and role-visible leakage checks run locally. |
| 3. Automatically design executable evaluations and benchmarks | Input and sequence generators work within supplied domains. Many new inputs lack justified expectations. |
| 4. Discover loopholes, shortcuts, leakage and misleading measurements | Assisted findings reproduce. [Both frozen discovery studies](research/DIAGNOSIS.md) missed. |
| 5. Generate adversarial and counterfactual challenges | Order, boundary and trace controls expose specific errors. |
| 6. Adapt the investigation using execution feedback | Schedules change. Added discovery value over fixed search remains unproven. |
| 7. Repair defective evaluations | Restricted predicate edits and test additions work on examples. Some proposed changes cause regressions. |
| 8. Independently verify repairs | Separate calculations, disjoint panels, counterexamples and restoration checks run. Shared assumptions still limit independence. |
| 9. Improve reliability across environments | The latest transfer gate failed. Generalization remains unmeasured. |

## Representative results

| Question | Result | What limits the inference |
|---|---|---|
| Can a benchmark report an unattainable score? | [SQuAD v2](SQUAD.md) reports **100%**. The best attainable result and replay score are **50%** for both exact match and F1. | Two constructed questions, assisted replication, [prior art](https://github.com/huggingface/evaluate/pull/926). |
| Can a shortcut survive a transformation? | [Triangle](docs/research.md#a-shortcut-that-survives-doubling) admits an incorrect rule on **12/12** prompts and **12/12** doubled versions. | The panels are related and the rule is scripted. |
| Did additional roles help? | [FilterStore](research/RECORD.md#filterstore) found **3/12** seeded faults with multiple roles and **7/12** with a mixed conventional suite. Repair added zero. | One environment, unequal realized budgets. |
| Are fewer accusations enough? | [Widening peer answers](research/SEMANTICS.md#the-cost-of-widening) reduced false alarms from **29 to 5** but admitted **166** new incorrect values. | Retrospective synthetic records. Peers have additional information. |
| Did the SQL investigator beat a conventional method? | [The selected correction and a direct static rule](research/SQL.md) both scored **84/84**. | The researchers supplied a finite grammar and a stronger evaluation contract. |
| Did feedback improve the first accusation? | [Six development APIs](research/SEMANTICS.md#the-transfer-decision) yielded **4** valid first accusations with fixed order and **2** with adaptive order. | Unequal opportunities. The conventional comparison inherits the order. |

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

First preserve every adjudicated alternative while detecting real defects at matched coverage. Then compare the frozen system against conventional tests and simpler investigators on independently selected environments. A tie favors the simpler method. Repeated failures to improve detection or safe repair under those conditions would argue against the added complexity. [Decision criteria and next experiments](ROADMAP.md)

An eventual use would be checking a benchmark change before using it to select a model. No result here establishes a reduction in real-world AI risk. Researchers and coding assistants designed the software, examples and analysis. The [attribution audit](research/CAPABILITIES.md#who-made-each-discovery) distinguishes that assistance from actions taken by the measured system.

## Reuse and review

We welcome [reproductions, stronger baselines and counterexamples](CONTRIBUTING.md). Which legitimate solution would these checks reject? Which independently documented requirement resolves an ambiguous answer? Which cheaper test reaches the same failure?

[Installation and commands](docs/reproduce.md) · [SQuAD evidence](evidence/README.md) · [Earlier work](docs/research.md#earlier-work) · [Sources and rights](THIRD_PARTY.md) · [Citation](CITATION.cff)

This is a public research preview for inspection. Original project material has no general reuse license. Third-party terms remain in effect.
