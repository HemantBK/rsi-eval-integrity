# RSI Eval Integrity

**Can an autonomous investigator determine when an evaluation is wrong, what should replace it, and when the available evidence is insufficient to justify a repair?** A test can reject a tied winner, reward a shortcut or report a score that no model can attain. Each can change which model we select or which oversight measure we trust.

The long-term research hypothesis is that a **general-purpose, autonomous, adaptive, multi-agent evaluation designer, self-auditor and repair system** is achievable. In an unfamiliar environment such a system would understand intended behavior, inspect and design evaluations, uncover misleading measurements, generate counterexamples, adapt to feedback, repair defects, independently verify repairs and improve reliability across environments. **No such system exists here.** This repository holds the offline components, comparisons and negative results that test the hypothesis one step at a time.

## Current findings

* **Detecting a fault does not identify its repair.** In a constructed family of 448 faulty evaluators every fault can be detected, yet 220 have behavior identical to a different fault needing a different repair. Committing anyway repairs 338 and gets 110 wrong, which is the best any rule can do from replies alone. Withholding repairs 228 with no error. One outside answer per ambiguous case repairs all 448. That behavior can underdetermine a repair is well known. The counts are exact for this construction and follow from the faults chosen. [Mathematical result on a disclosed class](research/REPAIR_IDENTIFIABILITY.md).
* **Searching for a contradiction beats searching for the answer, briefly.** On the same family a planner that looks ahead for a contradiction detects more faults than bisection, information-gain search and any fixed schedule at budgets 6 to 9. An exact dynamic program does better still, every adaptive method ties from budget 10, and a second family has no room for improvement at all. The planner optimizes the scored quantity on a class it is given. [Mathematical result on a disclosed class](research/WITNESS_PLANNING.md).
* **One reader of the documentation did as well as the full multi-reader system.** On six constructed environments a contract inferred from documentation supported 15 of 18 defect detections with 2 false flags, against 13 supported, 7 false flags and 4 unsupported flags for majority voting among graders. Most of that difference rests on labels that are disputed. A second reader, feedback-driven search and witness reduction changed no outcome. [Exploratory, not independently blinded](research/DOCUMENTATION_PILOT.md).

## What has failed

* **The multi-agent claim.** No comparison here shows a benefit from additional readers or roles.
* **The incremental claim**, that combining these steps finds and safely corrects more genuine defects than strong conventional methods with the same information and budget. Across [21 earlier paired development comparisons](research/COMPARISONS.md), semantic inference and feedback earned no credited gain over a simple rule or fixed schedule: ten ties, nine losses and two gains that vanish when one condition is removed.
* **Autonomous discovery.** [Two frozen discovery studies](research/DIAGNOSIS.md) found no verified defects. No previously unknown defect in a third-party evaluation has been independently confirmed by this project.
* **Telling a binding change from a rewording.** The registered rule flagged 11 of 12 wording-only edits. By the letter it passes its comparison by one edit, which we do not credit.

## What remains unproven

Everything that would make this a system. Nothing has been tested on independently chosen environments with reference material held by someone else. The planning and repair results assume the class of possible faults is handed to the investigator. Transfer has not been measured. [Nine questions a reviewer would ask](research/REVIEW.md) states where each stands.

## Reproduce the strongest results

Tested on CPython 3.11 and 3.14. Standard library only, no network.

```sh
git clone https://github.com/HemantBK/rsi-eval-integrity.git
cd rsi-eval-integrity
python3 -I -S -B research/repair_identifiability.py
python3 -I -S -B research/planning.py --quick
python3 -I -S -B research/planning.py
python3 -I -S -B research/pilot.py
```

The first two take seconds. The third recomputes the full planning table in about five minutes. The fourth recounts saved observations and cannot rerun the pilot. [Every command, with its evidence class](docs/reproduce.md#what-each-command-establishes).

[Architecture](ARCHITECTURE.md) · [Nine objectives and evidence](research/CAPABILITIES.md) · [Results](research/RECORD.md) · [Earlier comparisons](research/COMPARISONS.md) · [Reproduction](docs/reproduce.md) · [Roadmap](ROADMAP.md)

## Run the offline system

Use CPython 3.11 on macOS or Linux. These earlier examples use only the standard library.

```sh
python3 -I -S -B semantic_example.py
python3 -I -S -B research/verification.py
python3 -I -S -B research/feedback.py
python3 -I -S -B research/installed.py
python3 -I -S -B research/comparisons.py
```

[The first example](semantic_example.py) probes a grader that accepts only one of two tied winners. The investigator finds the excluded winner, withholds judgment when the tie policy is unspecified, and tests a restricted correction. A partial fix fails on negative scores. An accept-all fix fails on a loser. Both trigger restoration checks. Researchers supplied the policy language, defects and controls.

[The second example](research/verification.py) regenerates probes, selects which recorded responses to inspect and checks the first accusation against a separate specification. It also changes one nonbinding illustration while holding the written rule fixed. It assumes the recorded suite passes. No new model calls are involved.

[The third example](research/feedback.py) asks whether four individually valid replies can coexist under one policy. It also compiles a bounded repair under each of two possible meanings of a partial rule. The [paired evidence](research/RECORD.md#does-feedback-change-a-supported-accusation) explains why an apparent gain against masking disappeared against a simple comparator.

[The fourth example](research/installed.py) runs two checks against the local standard library. An automatic test double of a built-in function accepts calls the function itself rejects, and an approximate-equality assertion given two conflicting tolerances passes when its operands are equal. A direct check finds both. [The fifth command](research/comparisons.py) recounts the [latest paired comparisons](research/COMPARISONS.md) from transcribed totals.

## What runs today

* The [finite audit](src/integrity/pipeline.py) connects a supplied contract to input generation, local execution, admission checks, bounded edits and restoration. [Run it](demo.py) with `python3 -I -S -B demo.py`.
* The [semantic reader](src/semantics/system.py) fits a small set of choice policies. The [shadow investigator](src/investigator/shadow.py) generates checks and updates an investigation order. Their [execution paths](ARCHITECTURE.md#execution-boundaries) have different inputs and limits. They cannot yet infer a dependable contract and verify a repair end to end on an unfamiliar evaluator.
* The [evidence matrix](research/CAPABILITIES.md) separates actions by the investigator from human design, coding assistance and independent scoring. Run `python3 -I -S -B check.py` for regressions.

## Representative results

| Question | Observation | Limit |
|---|---|---|
| Do replies determine the repair? | [In a disclosed family](research/REPAIR_IDENTIFIABILITY.md) of 448 faults, **220** share their complete behavior with a fault needing a different repair. Best from replies alone is **338** correct. | Constructed class, supplied to the investigator. The share is a property of the chosen faults. |
| Should search aim at a contradiction? | [At budget 8](research/WITNESS_PLANNING.md) witness lookahead detects **349** of 448, bisection **297**, greedy **284**, the exact optimum **396**. All adaptive methods reach 448 at budget 10. | Same class. No gain in a second family. The lookahead is beaten by the exact optimum at every budget below 10. |
| Do more readers help? | [On six environments](research/DOCUMENTATION_PILOT.md) one reader and the full system each supported **15/18** detections with **2** false flags. Majority voting supported **13/18** with **7** false and **4** unsupported flags. | Exploratory. One model family wrote and read the environments. Reference labels are contested. |
| Can feedback identify an inconsistent policy? | [On encoded numerical responses](research/RECORD.md#one-setting-or-a-new-choice-on-every-call), adaptive, fixed and greedy search each found **24/30** faults. Masking found **23/30**. | The two interfaces came with a supplied menu of legal settings. A joint violation need not identify a single incorrect reply. |
| What made a repair possible? | [After one authoritative clarification](research/RECORD.md#when-can-clarification-justify-a-repair), the compiler and the simplest monotone completion each repaired **12/12** eligible cases. Withholding the answer left **5/12** complete. | Six shared faulty sources, two constructed contrasts. Full outcomes include historical extension checks. |
| Do inferred checks beat simple bounds? | [Across six synthetic interfaces](research/SEMANTICS.md#which-wrong-answers-can-the-rules-reject), the original checks detected **18/64** wrong returns and the simple checks **15/64**. Both abstained on **76/138** decisions. | All three extra detections disappear without string compression. Neither method answered on any of seven returns with multiple permitted answers. |
| Does evidence from examples help? | [With nonbinding illustrations](research/SEMANTICS.md#when-an-example-contradicts-the-rule), intersecting rules scored **64/160** against **128/160** for prose alone. | Four paired synthetic blocks. The loss is measured from compatible to conflicting advice. |
| Did feedback improve the first finding? | [Adaptive, static and masked](research/SEMANTICS.md#does-feedback-change-the-first-accusation) each supported **3/12** first accusations on faulty panels. | Every change relative to masked feedback came too late. |
| Did later studies change the picture? | [Across 21 paired development comparisons](research/COMPARISONS.md), the investigated method had **0** credited gains, **10** ties and **9** losses against its simple comparator. Two nominal gains vanished when one condition was removed. | Exposed, mostly constructed subjects. A different comparator per row. Three rows lack verified isolation. |
| Does a passing check prove what it seems to? | [On CPython 3.11 and 3.14](research/COMPARISONS.md#two-observations-on-installed-tools), automatic doubles of eight built-in functions accepted **32/32** invalid calls. Binding against the original signature removed all of them. | One implementation and a small grid. No upstream defect claim. Adaptive search added nothing to the direct check. |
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

Headroom for feedback now exists in one constructed family, and the best method there is an exact calculation. The [next proposed experiment](ROADMAP.md) asks whether an investigator can recognize an ambiguous repair without being handed the class of faults, on environments chosen and held by someone independent. Freeze the reader before selection. Require it to preserve legitimate alternatives as well as expose faults. A cheaper direct check wins a tie. Repeated failures against strong baselines on independently selected environments would count against the broader hypothesis. No study here establishes a reduction in real-world risk.

## Reuse and review

We welcome [reproductions, stronger baselines and counterexamples](CONTRIBUTING.md). Which legitimate solution would these checks reject? Which independently documented requirement resolves an ambiguous answer? Which cheaper test reaches the same failure?

[Installation and commands](docs/reproduce.md) · [SQuAD evidence](evidence/README.md) · [Earlier work](docs/research.md#earlier-work) · [Sources and rights](THIRD_PARTY.md) · [Citation](CITATION.cff)

The research code and analyses were written with AI coding assistance under the owner's direction, and the [pilot](research/DOCUMENTATION_PILOT.md#who-did-what) names where models took part in an experiment. This is a public research preview for inspection. Original project material has no general reuse license. Third-party terms remain in effect.
