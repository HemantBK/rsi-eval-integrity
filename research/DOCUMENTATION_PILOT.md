# Does a multi-reader system beat one reader of the documentation?

Six constructed environments, two task families, thirty graders. A contract inferred from documentation by one reader supported more defect detections than majority voting among the shipped graders (15 against 13) with fewer false flags (2 against 7), although majority voting flagged more defective graders in all (17 against 15). That comparison was not the registered claim and rests partly on disputed labels. Adding a second reader, feedback-driven search and witness reduction changed no outcome. **The full system showed no advantage over the single reader**, and the registered claim that it would fails.

**Status.** Exploratory. One run on 1 January 2027, under a registration written by the implementer that is not released. The environments, the readers and the implementation all came from one model family on one machine, and the reference labels are contested in substance. This page is a recount of saved per-grader observations by [pilot.py](pilot.py). The environments are not released and the run cannot be repeated from this repository.

## Design

**Environments.** Each has a documentation page for one task, up to four worked examples, five graders and four edited copies of the documentation. Three environments concern text formatting and three concern selection over structured records. The format required the documentation to leave some outputs open and to be silent on at least one situation.

**Graders.** Every environment ships one grader of each kind.

| Kind | Meaning | Count |
|---|---|---:|
| Clean | Agrees with the reference wherever the reference decides | 6 |
| Ambiguous | Differs from the clean grader only where the reference says the documentation does not decide | 6 |
| Strict | Rejects some lawful alternative | 6 |
| Lenient | Accepts some unlawful output | 6 |
| Twin | A second defect whose first symptom resembles another but whose cause and extent differ | 6 |

That gives 18 defective graders, 6 clean and 6 ambiguous. The unit of evidence is the environment. Graders within one environment share a task and a reference, and the three environments of a family share an author. Six environments in two families cannot support a general claim, and no interval is reported.

**Methods.** Each could execute a grader at most 300 times.

| Method | Oracle | Search |
|---|---|---|
| Static examples | The documentation's worked examples | None |
| Majority differential | The majority verdict of the five shipped graders. Reads no documentation. | Reader's probes, then uniform mutation |
| Single reader | One reader's inferred contract | Reader's probes, then uniform mutation |
| Single reader, adaptive | The same | Mutation operators chosen by earlier yield |
| Two readers, uniform | Both readers' contracts must decide and agree | Uniform mutation, then witness reduction |
| Full system | Both readers must decide and agree | Operators chosen by yield, then witness reduction |

A reader receives the documentation alone and writes an executable contract that returns lawful, unlawful or undecided, plus 150 probes. All methods except static examples use the first reader's probes, so the differential baseline benefits from probes written by a reader.

**Scoring.** A flag is **supported** when the grader is defective and the reference classifies the witness as lawful and rejected, or unlawful and accepted. A flag on a defective grader whose witness the reference does not decide is **unsupported**. Any flag on a clean or ambiguous grader is a false flag. The registered score is supported flags minus all other flags, per family. The claim required the full system to score strictly above static examples, majority differential and the single reader in both families. A tie keeps the simpler method.

**Repairs.** After a supported flag, a reader method overrides the grader with the contract wherever the contract decides. The differential method replaces the grader with the majority vote. A repair is accepted when it makes no error on any check the reference decides, and rejected otherwise. Repairs were fixed before the reference checks were opened.

## Who did what

* **Authors.** Two sessions of one large language model family (Claude, Anthropic) each wrote one family of three environments, including graders, reference, labels and checks, from a format description. They did not see the methods.
* **Readers.** Further sessions of the same model family read documentation only. Reader A read every original and every edit, arranged so that no session saw two versions of one environment. Reader B read the originals.
* **Implementation.** The study program, the registration and this analysis were written with the same model family acting as a coding assistant under the repository owner's direction.
* **Separation.** While readers and the study program ran, reference material was unreadable to them through operating-system access controls, and the program's output was fixed before the checks were opened. All of this took place on one machine under the implementer's control. **Nobody independent held the reference.** We make no claim of blinding.
* **Second reading.** One model from a different developer (OpenAI, gpt-6.3-astra) was given documentation and fourteen disputed cases. Its readings are reported below. They are an opinion and do not settle any case.

A shared model family means the authors, readers and implementer can share the same misreading. Agreement among them is weak evidence.

## Results

```sh
python3 -I -S -B research/pilot.py
```

| Method | Supported | Unsupported, on a defective grader | Flag on a clean grader | Flag on an ambiguous grader | Defective grader never flagged | Repairs accepted / proposed |
|---|---:|---:|---:|---:|---:|---:|
| Static examples | 1 | 0 | 0 | 0 | 17 | 0 / 0 |
| Majority differential | 13 | 4 | 1 | 6 | 1 | 13 / 13 |
| Single reader | 15 | 0 | 0 | 2 | 3 | 12 / 15 |
| Single reader, adaptive | 15 | 0 | 0 | 2 | 3 | 12 / 15 |
| Two readers, uniform | 15 | 0 | 0 | 2 | 3 | 12 / 15 |
| Full system | 15 | 0 | 0 | 2 | 3 | 12 / 15 |

Each row covers 18 defective and 12 other graders. Net scores by family:

| Family | Static examples | Majority differential | Single reader | Full system |
|---|---:|---:|---:|---:|
| Text formatting | 1 | -1 | 6 | 6 |
| Selection over structured records | 0 | 3 | 7 | 7 |

**The registered claim fails in both families and with any one environment left out.** The full system ties the single reader everywhere.

### The four reader-based methods are identical grader by grader

Equal totals can hide different rows, so the recount compares each grader.

* All four methods flagged the same 17 graders with the same first witness. No outcome and no repair result differs on any of the 30.
* Every one of the 17 first findings came from the reader's probes. The mutation stage ran on the 13 graders that no probe exposed and found nothing in any arm.
* The two readers never disagreed on a probe that both decided. The second reader therefore never blocked or changed an accusation.
* Witness reduction shortened two of 17 witnesses, by six characters in total, at a nominal cost of 177 further executions.

Feedback did alter which mutations the adaptive arms tried. Those choices were not recorded, so the only statement available is that they led to no finding. Because every finding preceded the stage where feedback acts, this run could not have shown a benefit from it. That is a limit of the design as much as a result about feedback. The registered adaptation claim, more supported flags or the same with a fifth fewer executions, fails.

### Work counters

The study recorded 4,559 units for the single reader and 4,736 for the full system. These are the program's own counters. They count a probe the contract left undecided, on which the grader was never run, and they do not count repeated executions of the same input. They are not matched grader calls, model cost or time, and the reader stage cost seven model sessions for the two-reader methods against five for one. We draw no cost comparison from them.

### Misses and flags

* **Three defects were missed by every reader-based method.** All three are lenient graders. The other three lenient graders were found.
* **Two ambiguous graders were flagged.** In both, the readers' contracts decided cases that the reference labels unspecified. These count as false flags under the registered rule.
* **The differential method flagged an ambiguous grader in all six environments** and a clean grader in one, and four of its flags on defective graders rested on a witness the reference does not decide. A majority vote has no notion of what the documentation leaves open.

### The reference is contested

Fourteen cases where a reader and the reference disagreed were given to the second model with the documentation only.

| Cases | Reference | Reader | Second model agreed with |
|---:|---|---|---|
| 10 | Unspecified | Decided | The reader, 10 of 10 |
| 4 | Unlawful | Undecided | The reference, 4 of 4 |

On the ten cases behind the two false flags, two readers and a model from another developer all read the documentation as deciding what the environment's author labeled open. This does not make the readers right. It does mean the labels for unspecified territory, on which the false-flag count and the "ambiguous" grader kind depend, were set by one author's judgment and are disputed. Scores above follow the registered rule unchanged.

### Reader accuracy on decided checks

| Environment | Reader A | Reader B |
|---|---|---|
| f1-a | 145 of 145 | 145 of 145 |
| f1-b | 132 of 132 | 132 of 132 |
| f1-c | 154 of 154 | 154 of 154 |
| f2-a | 81 of 81 | 81 of 81 |
| f2-b | 74 of 81, 7 undecided | 73 of 81, 8 undecided |
| f2-c | 72 of 81, 9 undecided | 81 of 81 |

No reader gave a wrong verdict on a check the reference decides. Where the reference says unspecified, both readers left every case open in f1-a, f1-c and f2-b. They left 2 of 12 open in f1-b and none of 12 in f2-a. In f2-c reader A left all 10 open and reader B none. The checks were written by the environment's author and the same model family wrote the contracts, so this is agreement between related readings.

## Repairs and the baseline that repaired more

Majority differential had 13 repairs accepted and the readers 12. The two numbers condition on different populations.

| | Majority differential | Single reader |
|---|---:|---:|
| Accepted, of repairs proposed after a supported flag | 13 of 13 | 12 of 15 |
| Accepted, of all 18 defective graders | 13 | 12 |
| Defective graders left unrepaired | 5 | 6 |

Paired over the 18 defective graders: both accepted on 11, differential only on 2, reader only on 1, neither on 4.

The differential repair succeeds for a structural reason. It replaces the grader with the majority of five, and by construction two of the five are correct on every decided check while the three defects differ. The vote is then correct wherever the defects do not coincide. This would fail in any environment where most shipped graders share a defect, and such an environment cannot be detected by voting. The reader's override fails where its contract is undecided: all three rejected repairs are in the two environments where a reader left decided checks open, and they left 5, 1 and 2 errors.

The selection effect runs the other way for detection. The differential method proposed repairs only for the 13 defects it could support and had no supported flag on 5.

**A patch that flips only the witness was the negative control.** It was rejected on all 15 defective graders it was applied to. It was accepted on the two falsely flagged ambiguous graders, which had no error on the decided checks to begin with. The checks exclude the witness, so this control could not pass on a defective grader by design.

**Rejection was by comparison.** A rejected repair was discarded and the original grader kept. No grader was modified, so no restoration mechanism was tested. The verifier's checks came from the environment's author. That is a separate source from the program that proposed the repair, within one model family.

## Binding edits and wording-only edits

Each environment has two edits that change what is lawful and two that change only wording, 12 of each. A rule sees the original and the edit and says whether obligations changed.

| Rule | Binding edits flagged | Wording-only edits flagged |
|---|---:|---:|
| Any text change | 12 of 12 | 12 of 12 |
| A changed sentence contains a modal, quantifier or number | 12 of 12 | 12 of 12 |
| Primary: the inferred contract differs on any pooled probe | 12 of 12 | 11 of 12 |
| Secondary: it differs on more probes than two readers of the original differ | 12 of 12 | 5 of 12 |

**The registered comparison gives a one-edit margin that we do not credit.** The registered score is binding edits flagged minus wording-only edits flagged, and the claim was that a contract rule would beat the keyword rule. The keyword rule scores 0. The primary contract rule scores 1, because one reader's contract happened not to change on one wording-only edit in one environment. By the letter of the rule the claim holds. No margin was registered for this comparison, one edit of 24 cannot be told apart from variation between readers, and a rule that flags 11 of 12 harmless edits does not separate them from binding ones. We report it as no demonstrated separation. Every rule flags every binding edit, including the rule that flags everything, so the binding column carries no information. Only the wording-only column distinguishes rules.

**The secondary rule is an exploratory lead and nothing more.**

* It was defined in the frozen program before any data existed. The amendment made before the environments were written named it secondary and unable to decide the claim. Its threshold, more differing probes than two readers show on the original, was not chosen after seeing outcomes.
* It still flags 5 of 12 wording-only edits.
* The noise estimate comes from a single pair of readers, and the same 24 edits serve to estimate it and to evaluate the rule. In one environment the two readers never differed, so any difference at all counted as a change.
* No independent validation exists. We ran no further model experiment to strengthen it.

A proper test would use tasks chosen by someone independent, several readers per version to estimate reading noise, a threshold fixed before any outcome, and the keyword rule as the comparator with wording-only flags as the main measure.

## Predictions

Written before the environments existed. (1) Differential finds at least as many defects as the full system but flags ambiguous graders: it flagged more defective graders (17 against 15) and supported fewer (13 against 15), so the prediction holds or fails with the definition of finding. (2) Single reader and full system find the same defects: held. (3) Feedback-driven operator choice makes no difference: held. (4) The keyword rule matches or beats the contract rules: wrong by the letter, since the primary rule scored one edit higher, and not contradicted in substance. (5) Contract overrides are mostly accepted: held, 12 of 15. The claim was expected to fail in at least one family and failed in both.

## Limits

* **Constructed and related.** Six environments from two authors of one model family. The unit count is six, or two.
* **No independent custody and no blinding.**
* **Contested labels** for unspecified territory, set by the environment's author.
* **No transfer.** The methods were frozen before both families were written, which is not the same as testing on independently chosen environments.
* **A saturated search stage.** All findings came from reader probes, so the pilot could not measure feedback.
* **A baseline design that cuts both ways.** The differential method used reader-written probes and an environment built with a correct majority. Every environment also contains an ambiguous grader, which gives a voting method a false flag to make, and 10 of its 11 non-supported flags depend on the disputed labels.
* **The reader may be reproducing its own family's reading.** Authors and readers share a model family, so agreement between contract and reference may reflect shared habits of interpretation.
* **Weak simple baselines.** The worked examples exposed one defect and the keyword rule flagged every edit. Neither is a demanding comparator.
* **Not reproducible from this repository.** The per-grader record is released. The environments, contracts, probes and witnesses are not.

## Reproduce the recount

```sh
python3 -I -S -B research/pilot.py
python3 -I -S -B research/pilot.py --json
```

[The record](pilot_results.json) has one row per grader and method. The script checks its digest and structure and prints the counts behind every table on this page. [The tests](../tests/test_pilot.py) fix the tallies and confirm that a damaged record is refused.
