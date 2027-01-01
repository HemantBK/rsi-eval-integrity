# What would change the research decision?

The question is whether investigation improves evaluation reliability over the cheapest adequate alternative. These are proposed decision rules for future research. The completed studies retain their original protocols.

## Precondition · show that feedback can matter at all

[Twenty-one later paired comparisons](research/COMPARISONS.md) credited no gain to feedback or inferred semantics. In several, a schedule compiled in advance reproduced every adaptive first, a shuffled control chose the same actions as the real one, or the comparator had already found every reachable fault. Those designs could not have shown a benefit.

We therefore required a setting where every fixed schedule has a computed upper bound below what a response-driven search attains. A first registration of this kind was frozen and then interrupted before producing evidence. It stays interrupted. **A new registration has since met the precondition in one constructed family.** [With a budget of nine queries](research/WITNESS_PLANNING.md) no fixed set detects more than 32 of 448 faults and the best adaptive strategy detects all of them. Masked and displaced-reply controls change the queries made.

The same study limits what follows from this. The best method is an exact calculation over a class the investigator is given. The search rule this project had been using loses to ordinary greedy search and bisection. A second family has headroom over fixed schedules and none over simple search. Headroom exists, and nothing here shows that an investigator can find it without being told the class.

## Next experiment · recognize an underdetermined repair without the fault class

**Can the investigator tell when a repair is not determined by what it has observed?** [In a disclosed class](research/REPAIR_IDENTIFIABILITY.md) the answer is a table lookup: 220 of 448 faults share their behavior with a fault needing a different repair. Real evaluators come with documentation and behavior, and no list of possible faults.

[A first exploratory pilot](research/DOCUMENTATION_PILOT.md) gave readers documentation only. One reader's inferred contract scored above majority voting and worked examples on six constructed environments under labels that are disputed, and a second reader added nothing. Nobody independent held the reference, so it settles little.

The experiment that would settle more has these parts.

* Freeze the reader, the interface discovery procedure, budgets, thresholds and simple comparators before an independent author selects the environments. That author, or another party who is not the implementer, keeps the reference and labels until methods and outputs are fixed.
* Give investigators public documentation, signatures and the same legal call interface. Include uniquely required answers, lawful alternatives, same-shape faults, and cases the documentation leaves open, with the open cases adjudicated by people and their disagreement reported.
* Score three decisions separately: is the evaluator defective, what should replace it, and is the evidence sufficient to say. Count a withheld repair as correct where the intended behavior is not determined and as a miss where it is.
* Keep adjudication, grading labels and independent controls separate from the investigators. Preserve a group with nonbinding examples that disagree with a plausible rule.
* Require evidence that feedback changes an action before the first accusation. Use disjoint behavior checks, deliberately wrong fixes and restoration tests for any repair.
* Compare with majority voting among implementations, the documentation's own examples, a keyword rule and a single reader, at matched cost. Retain the simpler method on a tie.
* Pair each binding change to the documentation with a wording-only edit. Test the [noise-adjusted rule](research/DOCUMENTATION_PILOT.md#binding-edits-and-wording-only-edits) with several readers per version and a threshold fixed in advance.

If the simpler method already catches every reachable defect, there is no headroom to establish superiority. A failure to separate binding clauses from rewording is a reason to reconsider the representation before optimizing search. Development evidence alone cannot admit unfamiliar targets.

### Open questions, in order of what they would contribute

1. **Can an investigator recognize insufficient evidence for a repair when the fault class is not supplied?** This is the step from a calculation to a capability. A positive result on independently held environments, with abstentions scored against human adjudication, would change the assessment of objectives 7 and 8. A negative one would confine the repair result to disclosed classes.
2. **Does a contract inferred from documentation transfer?** One reader beat the baselines on environments written by its own model family. The same frozen reader beating majority voting and a keyword rule on environments chosen and held by others would be the first evidence for objectives 1, 4 and 9. Losing to them would remove the only positive empirical signal here.
3. **Is there any setting where additional readers or roles change an outcome?** Every comparison so far says no. Evidence that would change this is a pre-registered case where readers disagree and the disagreement predicts an error that one reader makes alone, at matched cost. Without it the multi-agent part of the hypothesis should be dropped.

## Subsequent decisions

| Question and dependency | Comparison and evidence required | Advance or stop |
|---|---|---|
| Can every method exercise the evaluator? Requires documented legal inputs and independently checked controls. | For each method and seed compare planned, executed, distinct eligible and reference-defined actions. Include syntax, runtime and truncation failures. Set common floors before any holdout. | Advance only if all floors are met and both defect and clean controls are reachable. Otherwise fix the interface on exposed data and withhold rankings. |
| Does feedback help? Requires stable semantics and counted opportunities. | Compare separately driven fixed, random, property-based, adaptive and shuffled-feedback schedules at matched call and effort caps. Preserve traces and first valid witnesses. | Require more independently verified detections than the strongest comparator without added false accusations, lost coverage or a worse defect class. Keep fixed search on a tie. |
| Are more roles useful? Requires a viable single investigator. | Compare one designer, one adaptive designer, and the same budget split across designer, critic and coordinator. Record disagreement, unique discoveries, omitted calls and effective tokens. | Keep a role only when its effect survives an equal-budget ablation. Otherwise remove it from the proposed method. |
| Can a frozen investigator make a genuine discovery? Requires eligibility and independent custody. | Freeze tools, sources, prompts, scoring and limits before a separate selector chooses an unfamiliar evaluator. Compare with conventional testing and a general coding agent where feasible. Count technical failures. | Require an independently reproduced, minimal discrepancy under documented semantics and a valid control. A baseline tie can support bounded autonomy only. If the system needs a new adapter after selection, retain an integration failure. |
| Is a correction safe? Requires a confirmed defect. | Compare the original, a simple patch, the proposed edit, credible bad patches and restoration. A separate verifier checks withheld valid alternatives, counterexamples, regressions and that the task itself is unchanged. | Require the witness fixed, independently supplied bad solutions rejected, all protected behaviors preserved and original results restored. Reject a failing edit. Withhold repair if discovery or truth is unresolved. |
| Does it transfer? Requires multiple independent selections. | Apply the same frozen system to different evaluator families, including numerical, stateful and benchmark-grading tasks. Report per-family results, engineering interventions and resource costs. Use environments as the replication unit. | Require repeatable incremental benefit under prespecified uncertainty and cost criteria. Restrict claims to supported families after a failure. Never count another seed or a repaired exposed case as a fresh target. |

## Useful outside contributions

1. A lawful alternative our current checks reject, with an independent contract.
2. A cheaper selector or a type-compatible call outside the intended domain.
3. A case where several plausible implementations agree for the wrong reason.
4. A reproduction on another machine, including failed commands.

[How to contribute safely](CONTRIBUTING.md) · [Evidence by capability](research/CAPABILITIES.md) · [Current experimental record](research/RECORD.md)
