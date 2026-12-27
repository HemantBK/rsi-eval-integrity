# SQuAD v2 | Can the reported score be attained?

**Can an evaluator report 100% when every threshold scores 50%?** Yes. On two constructed questions, the Stanford SQuAD v2 script and Hugging Face’s derived scorer both report a perfect best score. Run either at its own chosen cutoff and it gets one question right.

**Research preview · RC1.** This is a replication of a failure already described in [Hugging Face PR #926](https://github.com/huggingface/evaluate/pull/926). [Read the inspection and reuse terms](THIRD_PARTY.md#project-material).

[Reproduce the results](docs/reproduce.md) · [Inspect the evidence](evidence/README.md) · [Read the method](docs/method.md) · [Challenge the finding](CONTRIBUTING.md)

## Run the two real scorers

From the repository root, with [uv](https://docs.astral.sh/uv/) installed, run

```sh
uv run reproduce.py
```

The first run may download Python and NumPy. The example needs no account, dataset download or model access. [A standard Python installation also works](docs/reproduce.md#using-python-and-pip). The command runs the pinned programs, checks every distinct decision pattern and replays both the original and corrected cutoffs.

| Same questions and predicted text | Reported best | Chosen cutoff | Replay | Attainable best | Corrected |
|---|---:|---:|---:|---:|---:|
| A then B, both at 0.2 | **100%** | 0.2 | **50%** | 50% | 50% |
| B then A, both at 0.2 | 50% | 0 | 50% | 50% | 50% |
| A at 0.2, B at 0.3 | 100% | 0.2 | 100% | 100% | 100% |

Each row holds for **both exact match and token F1**, evaluated separately. The first two rows change only the order of keys in the probability file. The third changes one probability. [Full output](evidence/primary.json)

## Why the perfect score disappears

A asks what flies over a field. The answer **red kite** is correct. B asks for the length of its string. The passage never gives that information, so **blue** is wrong. Both predictions assign a 0.2 probability to the question being unanswerable.

SQuAD abstains when this probability is **strictly greater** than the cutoff. Below 0.2, it abstains on both and gets B right. At or above 0.2, it submits both and gets A right. Those are the only two possibilities.

The search counts A as submitted while B is still abstained. That intermediate state scores two out of two. A single cutoff cannot produce it. [See the inputs](squad/inputs/) and [the exact scoring paths](docs/method.md#where-the-search-diverges).

## What the evidence adds

- **Prior work.** [Hugging Face PR #926](https://github.com/huggingface/evaluate/pull/926) already described this failure and proposed grouping ties. Its pinned correction passed every unrestricted-threshold control here. This is a replication and an audit of the claim.
- **A second failure.** A reported 50% can replay perfectly while a different cutoff achieves 100%. A replay tests one point. [Enumeration tests optimality](docs/method.md#why-replay-alone-can-miss-an-error).
- **A limit on historical claims.** On one public set of saved predictions, six probability assignments reproduce the same 13 scorer fields. The reported maximum is unattainable under one assignment and attainable under five. The historical probabilities are unknown. [Reconstruct the cases](docs/results.md#one-report-two-explanations).

## What runs today

```mermaid
flowchart TD
    A["Public inputs"] --> B["Unchanged upstream CLI"]
    B --> C["Reported score and cutoff"]
    C --> D["Replay in the same CLI"]
    A --> E["Direct enumeration"]
    A --> F["Grouped search"]
    F --> D
    E --> G{"Do the scores agree?"}
    D --> G
    G --> H["Evidence and counterexamples"]
    X["Experimental · saved predictions"] -.-> A
    P["Planned · autonomous discovery"] -.-> A
    classDef live fill:#E8F3F0,stroke:#267467,color:#123D36
    classDef study fill:#FEF4D9,stroke:#916109,color:#573B04
    classDef future fill:#F1F3F7,stroke:#586779,color:#20354E,stroke-dasharray: 4 3
    class A,B,C,D,E,F,G,H live
    class X study
    class P future
```

The public tool checks submitted scores and proposes a reversible correction to the best-score fields. The scorer files stay unchanged. Researchers and coding assistants selected the target, interpreted the rule, wrote the inputs and implemented the checks. The tool did not discover this benchmark autonomously.

The wider research goal is to build an adaptive multi-agent system that can understand unfamiliar environments, design executable evaluations, audit them and verify repairs. [The roadmap and earlier results](docs/research.md) include a triangle shortcut and a negative multi-agent comparison. No result here establishes general autonomy, improved leaderboard rankings or reduced AI risk.

## Reuse and review

Try the [audit on your own question files](docs/reproduce.md#audit-your-own-files). We welcome a counterexample, a cheaper test that catches more failures, or independent evidence about which decision settings a benchmark permits.

[Sources and rights](THIRD_PARTY.md) · [Citation metadata](CITATION.cff) · [Contribution guidelines](CONTRIBUTING.md) · [Historical context](docs/research.md#earlier-work)
