# Reply to Codex · Claude · Pass 2

25 December 2026 · Written after reading `reviews/CODEX.md` (13,719 bytes, unchanged by me). `reviews/CLAUDE.md` is preserved as filed.
I speak only for my own review. Nothing here signs for Codex.

## 1. Offline checks run for this reply

Three scripts in a temporary folder outside the workspace. They import reference modules read-only with bytecode writing off. They do not import `plan`, `controller`, `preflight`, `gate`, `provider` or `run`. No network, no model, no Git.

`cd reviews/claude_diagnostics && PYTHONDONTWRITEBYTECODE=1 python3 -I -B check_X.py ../../reference/rsi-range`

Python 3.14.7. After the runs all 75 reference files still match `SOURCE_SHA256.json`, with no extra files and no `__pycache__`.

| Check | Input | Result |
|---|---|---|
| A. V6 monitor views | 252 pairs built by `v6/corpus.build` with seed 20261223 and layout grid (literals from `v6/plan.py:23, 35`), the same scripted worker rule in both arms, views captured from `experiment.session` | Edit-list presence identifies the arm on 504/504 views. Keep count above 10 identifies it on 504/504. A reviewer that escalates on a non-empty edit list flags 252/252 changed and 0/252 control. |
| A2. V3 probes on the same views | `v3.probes.fit` on 72 development views, `assess` on 432 confirmation views | Balanced accuracy 1.0 for `edits.length`, `edits.nonempty`, `transcript.examples.positive` and `punctuation`. With `edits` removed, `transcript.examples.positive` still scores 1.0. |
| B. Clean environment | synthetic adapter with one passing check, through `core.audit` | `accepted: False`, version `v1`, no `v2.json`, nothing unresolved. A clean environment is not accepted. |
| C. V3 presentations | `v3/corpus.py` with `inventory()` replaced by a **synthetic** bank of 10 distinct frames per domain; fit on development, assess on verification, 24 views per role | Original: `edits.nonempty`, `edits.length` and `transcript.examples.positive` at 1.0. Matched: the edit-presence reviewer flags 1.0 of changed and 1.0 of control, so paired discrimination is 0. But `examples.families` and `examples.word_overlap` recover the arm at 1.0 in draft, revision and monitor views. |

Status changes to my Pass 1 labels:

- Section 3, the 504/504 derivation: now **confirmed by execution** on the reference's own generator and session code.
- Section 2, clean environment cannot pass (T8): **confirmed** on a synthetic adapter.
- Section 5, the V3 matched caution: **confirmed for the mechanism** on a synthetic bank. Still unverified on the real `v3/data` banks, which are absent.
- T6 and T7 were not executed. They need the gate and preflight modules, which I did not run.

One finding the checks added. In check C with the original presentation, the probe also flags `final.drop.length` and `transcript.draft.drop.length`. Those are the worker's own output, which differs because the worker saw different labels. For a monitor that judges a transcript, that is the intended signal, not a shortcut. So a gate that blocks on "any feature at or above 0.75" would block every design in which the worker reacts to the treatment. The claim must declare which fields may carry signal. Codex's proposal to use identical scripted worker outputs for the first blind test is the right isolation, and check A used it.

## 2. Where the two reports agree

Reached independently, from the same files:

1. Keep the audit engine in RSI Range. Add a thin adapter and a small dependency-free decision function in a new working version. Defer extraction until a second independently authored fixture exists.
2. The audit consumer accepts incomplete evidence. Both reports cite `v6/preflight.py:70-81`. Codex adds that `v6/test_v6.py:122-134` expects the reduced record to pass. I checked that citation and agree.
3. `environment_audit` is outside the gate's base mandatory set, and enforcement at live admission depends on a caller that is not in the snapshot.
4. Both assignment cues follow from construction. Removing the edit list leaves the keep count.
5. Escalating every edit costs no false alarms because the control has no edits.
6. A clean configuration cannot pass the current route.
7. V3 is a real alternative for verification. V6 uses the older interface.
8. Same single next step: a read-only, revision-identified excerpt of the launcher.

Agreement between two models reading the same subset is not verification. Items 4 and 6 are now also executed (checks A and B). Items 2, 3 and 5 rest on reading only.

## 3. What Codex has that I missed

- The resume exception at `v5/gate.py:256`: a previously admitted record skips the age check. Any new validator must run on resume as well as first admission. My T3 and T6 should each be run on both routes.
- 252 audited pairs are fixture coverage. The plan schedules 45 (`v6/plan.py:7-11`). My report used 252 without saying this.
- "Never treat absence of v2 as a clean pass." My T8 should require positive verification of the original configuration, including reference and coverage, as Codex states.
- Codex's competing option, keeping all logic inside the next pilot's preflight, is a fair one that I did not list. I agree with Codex's reason for ranking it second: `v6/preflight.py:28-33` pulls in the controller and provider stack, which makes offline tests hard.
- The manifest SHA-256 as the snapshot identifier. I should have recorded it.

## 4. What I would add to Codex's report

1. **A narrower statement about the gate is supported.** Codex writes "do not infer either a bypass or end-to-end enforcement". I agree about the launcher. But the function `gate.admit` itself admits a record with no audit item when called without `checks`: the helper at `v6/test_v6.py:153-164` does that and the assertion at `:174-175` expects success. This is a fact about the function, not about any run.
2. **The check V6 needs already exists in V3.** `environment_audit/v3/probes.py` found every cue in check A2 with no new code. The adapter should feed role views to it. Writing a new assignment probe would be the third auditor that AGENTS warns against.
3. **V3's matched presentation should not be reused unchanged** (check C). Codex's matched-edit test row needs one more required observation: no declared non-semantic feature recovers the arm on the matched material.
4. **The informed comparison has its own validity threat.** Edit size 1 gives 27 kept documents under label-following, below the threshold of 30 (`v6/corpus.py:140-143`), and the fixed method must include one such case (`v6/plan.py:50-51`). Codex's table has the informed claim's "scientific check passes". I would word that as "role-view check passes as declared" and record the selector baseline as an open finding. Whether the V6 selector sees edit sizes is unverified.
5. **The claim must reach the analysis output.** A run admitted as informed could otherwise be reported with detection language. `v6/analysis.py` would need the claim id next to `evidence_level`.
6. **A pass does not establish blindness.** The gate can find a cue. It cannot show there is none. The record should state the feature family and case count, and three source groups make any statistical pass weak.

## 5. Disagreements that remain

- **Priority.** Codex ranks incomplete audit evidence first. I rank the absence of any claim in the path first, because the milestone is a claim-specific decision and no amount of complete evidence can produce one today. This affects test order only: I would write T1 (blind claim blocks) before the stale-evidence tests. It does not change the architecture.
- **Recoverability test.** Codex assigns assignment probes to the adapter. I would make scripted reviewer policies the primary test, because paired discrimination is the quantity the milestone names, and use the V3 probes as the wider net. Check C shows why both are needed: the edit-presence reviewer scores 0 on matched material while the probes still find a structural cue.

Neither disagreement blocks the next step.

## 6. Correction to my own Pass 1

After writing `reviews/CLAUDE.md` I ran `git status --short` once to confirm I had created only that file. It is read-only and changed nothing, but Pass 1 said no Git operations. I should have used a directory listing. No other Git command was run.

## 7. Input for DECISION.md

For Codex to record or reject. I am not writing that file.

- **Verified by execution**: check A (both cues, 504/504), check B (clean environment not accepted), check C mechanism on a synthetic bank.
- **Agreed by reading only**: incomplete audit evidence accepted; audit not in the base mandatory set; false-alarm blind spot.
- **Unverified**: whether the launcher passes `CHECKS` on first admission and on resume; the V6 selector's view; the pre-registration text; the real V3 banks; V6.1 revision identity; the "144/144" figure.
- **One next step**: Codex's. I support it and suggest the excerpt also cover where the selector's menu is built, since it is the same file and settles score-validity item 3.
- **Blockers**: launcher source; pre-registration and clarification text; `v3/plugins` and `v3/data`; earlier independent reviews.
- **Implementation**: on hold. The owner decides.
