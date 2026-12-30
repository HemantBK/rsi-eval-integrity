# Experimental record

These experiments answer different questions. Adding their counts together would give a misleading measure of progress. A fault is a distinct defective implementation or registered discrepancy unless the row defines a different unit. A detected change can be correct. Some historical studies have no adjudicated clean denominator.

**What a reader can reproduce.** [Run the source](../README.md#run-the-offline-system) for the current demonstrations. Run `python3 -I -S -B research/recount.py` to recalculate the public summaries. The CSV and JSON files are derived records. Aggregate checks can detect omissions and arithmetic conflicts within the released tables. They cannot authenticate subjects, verify private implementations or recover a blind experiment. We retain unsuccessful and out-of-domain attempts.

## Semantic inference, test generation and repair

Start with [the recorded-response investigation](SEMANTICS.md#does-feedback-change-the-first-accusation) for first accusations, [the full census](SEMANTICS.md#which-wrong-answers-can-the-rules-reject) for missed errors and lawful alternatives, and [the illustrative example contrast](SEMANTICS.md#when-an-example-contradicts-the-rule) for the cost of intersecting conflicting evidence. The first two share the same returns. [Additional comparisons](SEMANTICS.md#other-development-controls) are historical aggregates. [Unscored studies](SEMANTICS.md#when-scoring-or-verification-stopped) remain outside the denominators.

[The semantic comparisons](SEMANTICS.md) cover the two interrupted studies, rule coverage, legitimate alternatives, consistency, automatic test inspection, formal constraints, feedback and the decision to withhold transfer. [The SQL study](SQL.md) separates improvements from changing the input, changing the grading rule and using a conventional static comparator. [The grouped data](observations.json) and [recount](analysis.py) support arithmetic checks. Protected primary cases remain unavailable.

## Reproducible cases

| Question and inputs | Comparison and result | What the result means |
|---|---|---|
| [SQuAD v2](../SQUAD.md). Can one no-answer threshold attain the reported best score? | Two real related scorers, two questions. Enumerate all decision boundaries and replay. Tied probabilities yield 100 reported, 50 attainable and 50 replayed on both exact match and F1. Reverse tie order and the report falls to 50. Distinct probabilities allow 100. | Researchers and coding agents read the evaluator, wrote the example and checked a previously described defect. [Prior work and controls](../docs/method.md). Neither independent discovery by the frozen system nor evidence of historical ranking changes. |
| [Triangle](../docs/research.md#a-shortcut-that-survives-doubling). Does scaling expose the wrong equality rule? | Twelve constructed prompts, twelve doubled, eight follow-up controls. Correct and shortcut score 12/12 on both original panels. They separate at 8/8 and 7/8 on follow-up. | Development input design and scripted classifiers. No contemporary model invocation, hidden evaluation or population false alarm rate. |
| [Parcel and worksheet](../ARCHITECTURE.md#two-audits). Can we reject bad scoring and misleading controls? | Five scorers, 250 points each. Four endpoint calls detect all three faults. Two valid implementations pass. One correction verifies and rolls back. On 16 edit groups, edit-only and arithmetic policies both flag all harmful changes but flag 16 and 0 legitimate corrections. | Trusted semantics and selected examples. The adaptive controller changes where it probes. It adds no unique defect here. |
| [Behavior learning](#behavior-learning). Can observed traces supply an oracle? | Compare observed transitions, memoryless prediction, direct evaluation, passive RPNI and active L*. | One correct implementation is falsely challenged. Separate semantics prevent promotion. |
| [Decision diagnosis](DIAGNOSIS.md#when-a-guard-hides-mistakes). Can we prevent a bad forecast from becoming an accusation? | Re-execute all 32 pairs and recalculate the findings from counts of forecast disagreements. | Local model inference was genuine in the original diagnostic. The public command replays counts and executes the development functions. |

## Historical development studies

| Study and question | Available information, budget and comparison | Results and limitations |
|---|---|---|
| Revision 9. Did stronger checks change admission? | 111 archived decisions across 74 public and 37 held entries. Compare recorded judgments before and after. | 83 rejected and 28 passed. Reasons changed on 45, decisions on zero. The 20 recorded mutation failures lacked attributable failing tests or summaries. There is no independent clean denominator. Offline, aggregate only. |
| Revision 10. Does adaptive probing beat simpler selectors? | Nine finite scorers from three related families, six faulty and three clean. Supplied legal points and reference. Four endpoint calls or 24 per longer arm, with separate exhaustive verification on 250 points. | Endpoints 0/6, random 1, paired 2, stratified 2, corners 3, static spread 2, adaptive 1, shuffled 3. No clean alarms. The gate blocked six, passed three. Repair abstained on eight, blocked one. Related variants and a single seed. [Public code](../src/integrity/search.py) runs on a different panel. |
| Comparative pilot. Do generated assertions reveal more than the existing ones? | Eight faulty policies, 21 assertions each. Native and audit share 168 outcomes. Generated templates use a separate 21-assertion panel. | Native and audit each detect 8/8, generated 7/8. On shared decisions the recorded oracle had 40 incorrect and 128 correct outputs, zero erroneous acceptances or refusals. A constructed reference and only per-policy totals for the separate panel. Offline only. |
| Bowling. Do added games catch surviving faults? | Supplied game grammar and scorer. Ten faulty, two clean. Native 16 games, then 12 added by conventional or random generation. Different roll costs. | Native 5/10, conventional augmentation 9/10, randomized augmentation 10/10. Zero clean alarms. Added games alone each detect 9/10. Post-hoc 100-seed sensitivity on the same panel produced 8, 9, 10 hits in 1, 28, 71 runs. Model arms unmeasured. A separate exception-message probe exposed a scope disagreement, without establishing an upstream defect. |
| Trajectory evaluation. Who chose the diagnostic? | Ten historical model calls. The controller exposed a limited rule menu and selected 12 linked probes per search. The static role saw no outcomes. Adaptive and multi-role arms saw earlier group results. The repair role was offered an ordering solution. | Conventional 12, static 8, adaptive 10, multi-role 10 disagreements on different selections. Adaptive and multi-role selected identical sequences. The order rule and a simpler absence check both went from 200 to 250 flags on 300 constructed faults, with zero flags on 100 archived clean cases. On 18 scoped controls the order rule missed 7/9 faults and rejected 2/9 legitimate alternatives. Repeated parents, cues, manual menu and rule suggestion preclude attribution to autonomous reasoning. |
| Circular Buffer. Can generated traces reveal gaps in the native suite? | Supplied FIFO actions, semantics and execution harness. Eleven historical model calls. Frozen loader admitted only four of ten programs. The compatibility replay added six after the records were opened. | **Primary inconclusive** with three faults, one clean and six unresolved. Supplement only, native 4/7 (58 actions), uniform seed 19 7/7 (192), Hypothesis 5/7 (166), static 7/7 (166), adaptive 7/7 (174), multi-role 7/7 (157). No clean rejections on three controls. The repair stage abstained. No incremental advantage. |
| [τ²-bench retail](https://github.com/sierra-research/tau2-bench/tree/a969a0c0a29bc47ba8580107932f5298ee636045). Can the audit recover documented expected-action errors? | Offline original-only policy and tool checks on 114 tasks and 553 expected actions. Eight eligible corrections across six tasks. Four functions from an external static audit, without its full pipeline. | Original tool errors located five (2 exact, 3 partial). Replay plus policy and the deterministic system each located eight (5 exact, 3 partial). Static subset 0/8. Reordering the same pool is not additional coverage. The other 108 tasks are unresolved, not clean controls. |
| Retail follow-up. Does a guard add anything beyond cents arithmetic? | Eight constructed changes, two invalid references and six controls. Direct arithmetic, original tool replay and bounded overlay. | Each held 2/2 with zero false holds. No improvement over simple checks. An empty-action comparison reproduced 7/114 passing grades. Predicting that outcome from the existing state and communication requirements matched 114/114. A passing empty trace alone does not prove an incorrect decision. |

Historical matrices were recounted locally. Some rows rely on retained summaries, especially the earlier scope checks and sensitivity findings. The prior source trees, account records, raw requests, adjudicator files and restricted subjects are outside this release. Historical clean results refer only to the available controls. A policy that checks everything or abstains everywhere needs its own denominators.

## FilterStore

**Question.** Could a designer with feedback, a challenger, an auditor and a repair step find seeded faults in a filtered queue beyond strong conventional tests? Engineers provided an operation language, reference behavior, prompts and verifier. Eleven model requests were reconciled to distinct local receipts. The multi-role tests were genuine model outputs inside the supplied interface. The runnable public demo does not send requests.

| Suite | Action count | Hits among 12 resolved faults |
|---|---:|---:|
| Four native tests | Different interface | 2 |
| Targeted | 18 | 4 |
| Uniform / transition / Hypothesis | 36 each | 4 / 3 / 6 |
| Mixed conventional | 36 selected from those pools | 7 |
| Conventional union | 108 original slots before reuse | 8 |
| Single static / feedback | 36 / 32 | 3 / 4 |
| Multiple roles / after audit / after repair | Same 33 | 3 / 3 / 3 |

The registered union includes the mixed suite, which reused the three source pools. Two integrated detections overlap the union. That leaves one extra and six missed. The union plus the integrated result covers nine. The extra cancellation case was reproduced later with a simple fixed queue boundary. That follow-up was selected after seeing the outcome. The subject was deliberately modified. This is no allegation about the library.

Every arm passed the two shared clean implementations. One further implementation remained unresolved. The repair proposer **abstained, with zero edits attempted**. We measured no incremental detection, and learned nothing here about the quality of an applied repair. Review objections about scope, dependence, limited controls and attribution remain. See the [aggregate projection](filterstore.json). Its overlap counts are supplied from the private joins. Marginal totals cannot establish them alone.

## Behavior learning

```sh
python3 -I -S -B behavior_example.py
uv run compare_behavior.py
```

The first command uses only local, trusted classes. Methods provide an interface. The developer supplies the alphabet, trace scope, alternatives and the rule used to adjudicate. On a bit-state task the learned predictor gets 16/16 four-action words right against 8/16 for a memoryless baseline. A new test separates a seeded variant, preserves an alternate implementation and is removed to restore the original suite. On a three-state control, the short history learner is wrong on one of eight longer words. Calling this a defect would falsely accuse correct behavior.

The second command optionally installs the pinned [AALpy](https://github.com/DES-Lab/AALpy) comparison. Triples are exact, abstained and total. On this exposed finite example, an active L* run changes its hypothesis from one state to three and reaches 64/64 six-action words. Passive RPNI also reaches 64/64 with 64 training actions against 74 active. A simpler predictor abstains on 62/64 in that active comparison. The active path takes another 64 selection actions, for 138 against 128 direct actions before validation. Already-covered behavior makes the proposed addition redundant. The verifier abstains. These experiments differ in information and training cost. They do not demonstrate superior discovery or transfer.

## Frozen investigations

One natural evaluator and a separate independently authored synthetic fallback were selected after separate freezes. Both yielded zero verified autonomous discoveries. [Study design, accounting, false alarms and coverage failures](DIAGNOSIS.md) explain why these outcomes do not show equivalence or a general limit on models.
