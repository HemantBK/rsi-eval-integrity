# Development comparisons, 31 December 2026

After the [feedback replay](RECORD.md#does-feedback-change-a-supported-accusation) we ran a further series of offline development studies. Each asked one narrow question about semantic reading, feedback-driven search or bounded repair, and compared the answer with a named conventional method. This page summarises the 25 studies that produced a result and the nine rehearsals that stopped. It reports **no credited gain** for the investigated methods.

These are development observations on exposed, mostly constructed subjects. They are not held-out tests. Researchers chose the questions, interfaces, grammars and fault mechanisms. Staff roles that prepared references and checks were model-assisted and share lineage. The measured comparisons ran offline on local code, and we recorded no request to an external provider.

## What was run and what is reported

The series comprised 36 registrations. Nine stopped before measurement and 27 delivered a record. Two of those 27 were not studies, one a change to how review replies are stored and one a recount of results already published here. The remaining 25 are reported below, 21 as paired comparisons and four as analyses of saved observations.

The evidence comes in four grades, and they should not be confused.

* **Executable reproduction.** [The installed-tool check](installed.py) makes the two standard-library observations afresh on your interpreter.
* **Aggregate recount.** [The comparison recount](comparisons.py) verifies the arithmetic of transcribed totals. It cannot rerun a study.
* **Research summary.** The counting analyses and the smaller arguments are stated in prose from private calculations.
* **Independent replication.** None. No study in this series has been repeated by a separate party.

## What can be reproduced

```sh
python3 -I -S -B research/comparisons.py
python3 -I -S -B research/installed.py
```

[The first command](comparisons.py) checks the digest and arithmetic of [the aggregate archive](comparisons.json) and prints each paired row. The archive holds totals transcribed from private frozen records. The subjects, traces, forecasts and adjudication files are not in this release, so the command verifies consistency, not the experiments. [The second command](installed.py) executes two of the findings directly against the local interpreter. That one is a fresh observation a reader can repeat.

## Paired results

A **search** row compares feedback-driven probing with the strongest fixed or directly computed schedule recorded for that study. The unit is a supported first finding on a faulty subject, as defined in the [record](RECORD.md#does-feedback-change-a-supported-accusation). A **reader** row compares an inferred or learned reading with a simple rule, counting correct decisions. Each row has its own comparator and cost model. Rows must not be summed into a rate.

| Kind | Credited gains | Fragile gains | Ties | Losses |
|---|---:|---:|---:|---:|
| Search, 13 studies | 0 | 1 | 7 | 5 |
| Reader, 8 studies | 0 | 1 | 3 | 4 |

The two fragile gains do not survive a single removal. Substitution search found 17 of 20 planted faults against 16 for a static schedule, with four adaptive-only and three static-only detections. The margin disappears when either of two operation groups is removed. Clause composition recovered one more exchange mask than a sign heuristic, and that mask vanished without the equality condition. Because no gain is credited, leaving out any one study leaves the count of credited gains at zero.

| Study | Investigated / comparator | Of | Observation |
|---|---|---:|---|
| Documented boundaries | adaptive 8 / direct rule 12 | 12 | The direct rule decided 200 of 200 judgments. Adaptive matched shuffled feedback. |
| Equivalent inputs | adaptive 18 / plan compiled from forecasts 18 | 18 | Identical first accusations without online feedback. |
| Equivalent spellings | adaptive 14 / precomputed probes 16 | 24 | Direct 14, masked 12, shuffled 11. Nineteen faults were identifiable on the grid. |
| Representative answers | adaptive 7 / static 9 | 12 | The learned selector made no verified correction on either law. |
| Permuted inputs | adaptive 45 / greedy splitter 45 | 45 | Greedy reproduced every adaptive action. Verified corrections 37 each, best static 35, masked 24. |
| Conflicting assertion options | adaptive 1 / fixed design 1 | 2 | One local guard removed three differences under one reading and added three under the other. |
| Test-double calls | adaptive 8 / direct binding 8 | 8 | Counting arguments alone accused four of eight clean functions. |
| Return obligations | adaptive 33 / fixed clause 33 | 33 | Feedback changed only the action after nomination. Eleven literal proposals named the wrong guard. |
| Behavior after mutation | adaptive 12 / static 15 | 24 | A neighbour rule supported 16 and an informed wording rule 20. |
| History-dependent grades | adaptive 11 / direct pairs 11 | 11 | Isolation unverified. Four extra hits from a learned grouping were one repeated event. |
| Exact order | adaptive 0 / dense rank 18 | 18 | Isolation unverified. Adaptive and shuffled chose identical actions on every history. |
| Substitution effects | adaptive 17 / static 16 | 20 | Fragile. Two useful edits still excluded 133 lawful substitutes under one reading. |
| Field locations | inferred 16 / triage 16 | 16 | Retrospective, isolation unverified. Three alerts on honest programs against none. |
| Documented exceptions | scoped 10 / nearest clause 10 | 12 | Three readers agreed on every input and abstained on 177 of 192 bindings. |
| Exchange masks | composition 10 / sign heuristic 9 | | Fragile. Both registered criteria failed. |
| Rule attachment | examples alone 0 / word rule 12 | 12 | Trusted examples flagged 25 of 122 wrong bindings. Reversing the corrupted source vetoes 25 correct ones. |
| Dated keywords | induced 10 / fixed wording 12 | 12 | Both induced mistakes were on built-ins. |
| Default choices | induced 67 / explicit parser with fallback 70 | 100 | The induced rule missed all 13 listed choices that were not first. |
| Display membership | scoped 274 / observed membership 274 | 280 | An exact class test rejected six lawful subclasses. A presence check given the intent scored 280. |
| Signature carrier | carrier 216 / two-sided binding 216 | 216 | The carrier changed the visible type of all six affected functions. |
| Agreement forecasts | nearest text 221 / lexical cue 225 | 256 | Nearest text certified 25 of 29 firsts against 20 while alarming on all three clean bindings. Calibrating on the other input left every total unchanged. |

Clean-control counts, costs and the weaker arms are in [the archive](comparisons.json). Where a repair stage ran, every attempt was applied to a disposable copy and restored. No edit was installed anywhere.

## Why feedback earned no credit

Four analyses of saved observations explain the pattern better than another tally would.

* **Headroom.** On six exposed interfaces at most four contained any eligible recorded error across 2,808 schedule positions. The fixed comparator already had four supported firsts, and five were needed to exceed it. An ideal checker could only tie.
* **Common schedules.** In the spelling study eight fixed five-probe sets reach all 19 detectable faults in hindsight. This does not make a fixed set a prospective policy. A constructed three-grader example needs eleven fixed positions where a response-driven search needs seven, and arbitrary relabeling of ranks requires at least thirteen. Feedback can matter in principle. These subjects did not require it.
* **Lineage of corrections.** Across 750 saved histories five corrections were verified. Four came through non-adaptive gates. The fifth shared its first witness with the masked and shuffled policies before their actions diverged.
* **Identifiability.** Of 584 adaptive choices, 308 admit a different next action at the same count of positive replies. Only 20 still do once earlier actions and earlier silence are held fixed. On those trajectories adaptive had 7 wins and 12 losses against masking. Conditioning on earlier actions can hide a real influence, so this bounds the evidence and is not a proof of no effect.

Three smaller arguments recur. A shuffled-feedback control is vacuous when the policy maps every reachable history to the same action, as in the exact-order study. Two complementary hidden truths that produce identical observations force any label-free selector to be wrong on one of them. An exchange mask computed over a population closed under swapping is itself closed under reversal, so it cannot detect a swapped strict order.

## Two observations on installed tools

These came from studies of whether a passing check establishes what its author assumes. Both repeat on CPython 3.11.15 and 3.14.7 with [the script](installed.py).

**A passing test double need not bind.** `unittest.mock.create_autospec` on eight built-in functions with two positional-only parameters produced doubles that accepted every invalid call form we tried, 32 of 32 on the public grid and 120 of 120 on the original one. `inspect.signature` reports the correct declaration for each original. The double displays a variadic signature, which is the visible warning. Doubles of eight Python functions with the same shape rejected all 32. Binding the call against the original signature before trusting the double removes every false pass and loses no valid call. A count of arguments still admits the keyword form. In the original study direct binding found all eight at the second attempt and adaptive search added nothing. No affected function had a second valid call form, so preservation of alternatives is untested.

**A malformed tolerance can pass.** `assertAlmostEqual` given both `places` and `delta` raises `TypeError` for unequal operands and returns normally when the operands compare equal. `assertNotAlmostEqual` raises in both cases. No single precedence between the equality shortcut and option validation fits both methods. A test that supplies both options therefore passes exactly when its operands are equal.

We state these as observed behavior of one implementation on a small grid. We have not established upstream intent, searched for earlier reports or measured how often either pattern occurs in real test suites.

## Rehearsals that stopped

Nine registrations stopped before any measured comparison. Each failure is kept and none was converted into a result.

| Stopped at | Cause |
|---|---|
| Representation laws | Two tests compared a list with a tuple. |
| Option precedence | A repeated-view check raised a missing-key error before validating the event role. |
| Option binding | Frozen creation times differed and a negative test expected the wrong exception. |
| Field locations, original scoring | The scorer rejected an assignment the protocol allowed. The saved submissions were analysed later as a replay. |
| Instance guard | A read-only array became writable on reconstruction. |
| History grades, rehearsal | A launch marker was read with an extra suffix. |
| Buffer effects | A checksum sweep read files outside the permitted roles. No study ran. |
| Argument effects | A delivery test supplied one split where three were required. |
| Law neighbours | Two reviewer keys were decoded against 32 required cases. |

A later registration on decimal tolerance and text composition was frozen but interrupted before any evidence existed. It is not reported.

## An isolation failure and its consequences

The buffer study stopped because a staging routine computed checksums over every pinned file, including eight files belonging to roles the implementer had been told not to open. The second pass printed their names and sizes. We found no sign that contents were displayed or used, and that cannot prove they were not.

The same routine had staged three completed studies, marked **isolation unverified** above, and one stopped rehearsal. For those rows we withdraw any claim that the implementer was isolated from reference material. The recorded counts remain as descriptive, exploratory observations. All three are ties or losses for the investigated method. Exposure of reference material would be expected to help that method, so the negative reading is not obviously threatened, but none of the three may be cited as a blinded comparison. A process convention is not access control. A successor needs an enumerated source list, a reference bank committed separately and opened only after forecasts are fixed.

## Review status

Each study has a private decision record with the original objections. Independent model review, where it ran, was reasoning on a sanitized description without execution. Most design reviews objected and several frozen-result reviews passed a narrow arithmetic reading only. Four late studies have no independent review. No study here has scientific acceptance, human adjudication or an independent replication. Matching checksums and passing tests show that records are intact, not that conclusions are right.
