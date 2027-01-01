# Nine questions a reviewer would ask

These are the objections we would raise against this repository. Each has a status and the evidence behind it. Resolved means resolved for what is claimed here, which is little. None of the answers rests on independent replication, because there has been none.

| Question | Status | Short answer |
|---|---|---|
| 1. Novelty | Unresolved | No new algorithm is claimed. The combination has not been compared with the closest published methods. |
| 2. Multi-agent contribution | Resolved, negatively | No measured benefit from extra readers or roles in any study here. |
| 3. Adaptation | Partly addressed | Feedback helps against fixed schedules in one constructed family. The implemented adaptive policies do not beat an exact calculation or, elsewhere, simple baselines. |
| 4. Generalization | Unresolved | Zero environments tested under conditions that establish transfer. |
| 5. Experimental validity | Partly addressed | Supplied assumptions are listed per study. They are strong. |
| 6. Baselines | Partly addressed | The baseline that repaired more is explained by how the environments were built. |
| 7. Independence | Unresolved | Ground truth is mathematical in two studies and one author's labels in the third. No independent custody. |
| 8. Real-world relevance | Unresolved | No previously unknown upstream defect has been independently confirmed. |
| 9. Reproducibility | Resolved for the mathematical studies, partial for the pilot | Two studies recompute from definitions. The pilot is a recount. |

## 1. Novelty

The work touches specification inference, differential testing, active testing and learning, decision-region determination, model-based diagnosis and automated repair. Its parts are standard. The planning study uses generalized binary search, one-step rollout and dynamic programming over consistent hypotheses. That identification can waste queries when only a decision is needed is the premise of equivalence-class and decision-region active learning. That several diagnoses or patches can fit the same observations is established in model-based diagnosis and in work on patch overfitting. Majority voting among implementations is differential testing. [The planning](WITNESS_PLANNING.md#related-work) and [repair](REPAIR_IDENTIFIABILITY.md#related-work) pages cite the sources we checked.

What could be new is the combined requirement: a justified accusation, protection of legitimate alternatives, and abstention from repair when behavior underdetermines intent. We have not shown that this combination outperforms existing methods, we have not run EC2, HEC or DIRECT on the planning family, and we have not completed a literature review. Whether any of it is new remains open.

## 2. Multi-agent contribution

[The pilot](DOCUMENTATION_PILOT.md#the-four-reader-based-methods-are-identical-grader-by-grader) is the only direct test. One reader and the full system produced the same flag, the same witness and the same repair result on all 30 graders. The two readers never disagreed on a decided probe. [An earlier study](RECORD.md#filterstore) found fewer seeded faults with multiple roles than with a mixed conventional suite. There is no remaining multi-agent contribution supported by evidence. One untested possibility is that a second reader matters where readers disagree, which did not occur in six environments written and read by one model family.

## 3. Adaptation

* **Potential.** In the [ordered family](WITNESS_PLANNING.md#results-in-the-ordered-family) the best adaptive strategy detects 448 of 448 faults at budget 9 where no fixed set exceeds 32. Feedback can matter.
* **Effect of the subject's own replies.** [Controls](WITNESS_PLANNING.md#three-controls-on-what-the-replies-contribute) show detection collapses when replies are masked or taken from a distant subject. Replies from one threshold along still allow 360 to 409 of 448 detections at generous budgets. An apparent advantage of displaced replies at budget 8 reverses with direction and tie-breaking and is an artifact.
* **Implemented policies.** The witness lookahead beats bisection and greedy at budgets 6 to 9 and is beaten by the exact optimum at each. The repository's earlier selector never beats greedy.
* **Against strong conventional methods elsewhere.** [Thirteen earlier search comparisons](COMPARISONS.md#paired-results) gave seven ties, five losses and one fragile gain.
* **Where feedback was irrelevant.** In the unordered family simple search is already optimal. In the pilot every finding preceded the stage where feedback acts, so that run could not have shown a benefit.

## 4. Generalization

None established. The planning and repair studies use one constructed family and a second as a contrast. The pilot's six environments were written after the methods were frozen, by authors from the same model family as the readers, on a machine the implementer controlled. That is a development result. The earlier [transfer check](SEMANTICS.md#the-transfer-decision) blocked selection, and [both frozen investigations](DIAGNOSIS.md) missed.

## 5. Experimental validity

| Study | Supplied in advance | Can test | Cannot test |
|---|---|---|---|
| Planning | Clean class, fault class, base rates, budget, query interface | Which search objective detects more faults in a known class | Inferring a class, reading documentation, unfamiliar evaluators |
| Repair identifiability | The same, and the complete table of each evaluator | Whether behavior determines repair in that class | Recognizing ambiguity when the fault class is unknown |
| Documentation pilot | Task format, grader interface, mutation operators, the shape of a contract, five graders per task | Whether an inferred contract flags constructed defects | Discovery in the wild, blinded transfer, the value of feedback |

## 6. Baselines

Majority differential had 13 repairs accepted and the reader methods 12. Conditioned on a supported detection that is 13 of 13 against 12 of 15. Over all 18 defective graders it is 13 against 12, with 11 in common. [The pilot page](DOCUMENTATION_PILOT.md#repairs-and-the-baseline-that-repaired-more) explains the cause: each environment ships two graders that are correct on every decided check and three with different defects, so the majority is correct by construction. The baseline was also given reader-written probes. It is a strong baseline in a setting built to favor it, and it still made 11 unsupported or false flags against the reader's 2. In the pilot every environment also contains an ambiguous grader, which hands a voting method a chance to flag falsely, and 10 of its 11 non-supported flags depend on the disputed labels. In the planning study the comparators are the proved fixed ceiling, a two-stage batch of one restricted shape, bisection, greedy and an identification lookahead. The exact optimum is an upper bound, which the lookahead does not reach.

## 7. Independence

| Source of truth | Where it is used | Independent of the method? |
|---|---|---|
| Mathematical ground truth | Planning and repair studies | Detection is a matter of definition. The intended repair of each fault is the implementer's own labeling of a family the implementer constructed |
| Reference implementation and labels by the environment's author | Pilot scoring and repair checks | A separate session of the same model family. No independent custody |
| Executable validation | Brute-force and exhaustive checks of the recurrence and bounds | A second implementation by the same author |
| Model-based reading | Second model on 14 disputed pilot cases | An opinion. It establishes no fact |
| Disputed judgments | The pilot's unspecified territory | Unresolved |

Critiques by separate model sessions, before the runs and before this release, shaped the limits stated on the study pages. They are not human peer review and not replication.

## 8. Real-world relevance

No previously unknown defect in a third-party evaluation has been independently confirmed by this project. The [SQuAD case](../SQUAD.md) reproduces a problem others had described. The [installed-tool observations](COMPARISONS.md#two-observations-on-installed-tools) make no upstream defect claim. Both frozen discovery studies missed. The mathematical results say what is possible inside a class someone has already written down. Real evaluators come without that class, and writing it down is most of the problem.

## 9. Reproducibility

An independent researcher can recompute every number in the planning and repair studies with the standard library, and can recount but not rerun the pilot. [The reproduction guide](../docs/reproduce.md#what-each-command-establishes) lists each command, what it prints and which kind of evidence it is. The registrations, predictions and session counts mentioned on the study pages are the implementer's records and are not released, so statements about what was fixed in advance cannot be checked from this repository.
