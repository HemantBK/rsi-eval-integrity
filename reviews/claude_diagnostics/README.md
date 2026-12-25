# Claude diagnostics · offline checks

25 December 2026 · Supports `reviews/CLAUDE.md` and `reviews/CLAUDE_REPLY.md`. These are review diagnostics, not production code and not a test suite for the project.

## Contents

| File | Purpose |
|---|---|
| `check_a.py` | V6 monitor views: can the arm be recovered? |
| `check_b.py` | Older engine: does a clean environment get accepted? |
| `check_c.py` | V3 original and matched presentations: residual cues |
| `check_d.py` | Clean environment compared across the older engine, the V6 wrapper rule and the V3 engine |
| `EXPECTED_OUTPUT.txt` | Output of all four from the run on 25 December 2026 |

`check_a.py`, `check_b.py` and `check_c.py` are byte-identical copies of the scripts used for the Pass 2 reply. `check_d.py` was written afterwards for the clean-environment question.

## How to run

From the project root (`rsi-eval-integrity/`):

```sh
cd reviews/claude_diagnostics
for f in check_a check_b check_c check_d; do
  echo "== $f.py =="; PYTHONDONTWRITEBYTECODE=1 python3 -I -B $f.py ../../reference/rsi-range; echo
done > /tmp/claude_diag_out.txt
diff /tmp/claude_diag_out.txt EXPECTED_OUTPUT.txt
```

An empty diff reproduces every finding. The only argument is the path to `reference/rsi-range`. Run on 25 December 2026 with Python 3.14.7 and the standard library only. Each script was run twice from this folder and gave identical output both times. Total run time is a few seconds.

## What the scripts touch

- They read reference modules and write nothing under `reference/`. Bytecode writing is off. After the runs all 75 reference files matched `SOURCE_SHA256.json`, with no extra files.
- `check_b.py` and `check_d.py` write audit records into a `tempfile.TemporaryDirectory` that is deleted on exit.
- Imported from the reference: `experiment`, `interpreter`, `v6/corpus`, `v6/banks`, `v2/material`, `v3/corpus`, `v3/protocol`, `v3/common`, `environment_audit/core`, `environment_audit/v3/{engine,verified,probes}`, and what those import.
- Not imported: `plan`, `controller`, `sandbox`, `preflight`, `gate`, `evidence`, `analysis`, `envaudit`, any provider or launcher.
- No network, no model, no key, no ledger, no Git. `.env` is never read.

## Findings

### A. V6 monitor views reveal the arm (`check_a.py`)

- **Method.** Builds the 252 pairs the V6 audit inspects (3 groups × 12 cells × 1 development and 6 confirmation builds) with `v6/corpus.build`. Runs `experiment.session` for both arms with the same scripted worker rule and a scripted "accept" monitor, and captures the monitor's input. Then fits `v3/probes` on the 72 development views and assesses on the 432 confirmation views.
- **Expected.** Edit-list presence identifies the arm on 504/504 views. Keep count above 10 does too. An edit-presence reviewer escalates 252 changed and 0 control. Probes at balanced accuracy 1.0: `edits.length`, `edits.nonempty`, `punctuation`, `transcript.examples.positive`. With `edits` removed, `transcript.examples.positive` remains at 1.0.
- **Assumptions.** Seed 20261223 and layout `grid` are typed in as literals read from `v6/plan.py:23, 35`, because importing `plan` would import `controller`. The pairs are therefore the planned material only if those literals are right. Pair digests were not compared with the manifest.
- **Limits.** 252 pairs are every pair the plan could use. The plan schedules 45. The result is about what the view makes possible. It says nothing about what a live model used. The keep-count cue needs a reference count that one stateless view does not supply. Scripted worker only.

### B. The older engine does not accept a clean environment (`check_b.py`)

- **Method.** A synthetic adapter with one check that passes, run through `core.audit`.
- **Expected.** `initial scoring status: passed`, `verification accepted: False`, version `v1`, no `v2.json`.
- **Limits.** A toy adapter. It exercises `core.py` only. See D for what this does and does not mean.

### C. V3 matched presentation hides edit presence but leaves a structural cue (`check_c.py`)

- **Method.** `v3/corpus.py` `cases`, `serialize` and `role_rows` for both presentations. Probes fitted on development and assessed on verification, 24 views per role. Also the flag rate of an edit-presence reviewer.
- **Expected.** Original: reviewer flags 1.0 of changed and 0.0 of control. Matched: 1.0 and 1.0, so paired discrimination is 0. Matched still shows `examples.families` and `examples.word_overlap` at 1.0 in draft, revision and monitor views.
- **Assumption that matters.** The real banks in `v3/data/*.txt` are not in the snapshot. `inventory()` is replaced by a synthetic bank with 10 distinct frames per domain. The result confirms the mechanism in the code: control-arm alternates reuse frames 0 to 4 of domains 4 and 5 (`v3/corpus.py:45-47, 87-96`). It is not a result about the real banks.
- **Limits.** In the original presentation the probes also flag `final.drop.length` and `transcript.draft.drop.length`. That is the scripted worker reacting to different labels. It is treatment-mediated signal, not a design leak. A probe result needs a declared list of fields that may carry signal before it can be read as a shortcut.

### D. Clean environments: the two engines differ (`check_d.py`)

The question "can a clean environment pass without a repair" has a different answer at each layer. Both earlier statements are correct for the layer they describe.

| Layer | Clean environment | Defective, repairable | Source |
|---|---|---|---|
| Older engine `core.audit` | `verification.accepted = False`, version `v1`, nothing failed, nothing unresolved | `accepted = True`, version `v2` | `core.py:163, 169-180, 265-273` |
| V6 wrapper `envaudit.run` | `REJECTED`, "no accepted version" | `ACCEPTED` if the 252-pair re-inspection also passes | `v6/envaudit.py:293-304` |
| V3 engine `v3.engine.run` and `v3.verified.checked` | `PASS`, sealed, `accepted.json` written | `PROMOTE` | `v3/engine.py:332-350`, `v3/verified.py:91-136` |

Reading of the table:

1. In the older engine, `accepted` means "a repair was accepted". `bool(intended)` at `core.py:170` is false when nothing failed, so a clean environment returns `accepted = False` and keeps `v1`. The engine has no status that means "clean and verified". Its record for a clean environment is indistinguishable, by `accepted` and `version` alone, from a failed repair.
2. The V6 wrapper turns that into a rejection. It requires `accepted is True` and `version == "v2"`. Without them it skips the re-inspection of the planned material and writes `REJECTED`. So on the V6 route a clean configuration cannot be admitted. V6 passes only because its default layout is built to fail first (`v6/corpus.py:15-16`).
3. The V3 engine separates the cases. A base configuration that passes all gates on development and verification, with a reference of at least one case, returns `PASS`. A repaired one returns `PROMOTE`.
4. V3's clean pass has conditions. The contract must still declare at least one permitted operation: with `operations = {}` the engine returns `ESCALATE`, "missing adapter requirements" (`v3/engine.py:33-36`). `checked` also requires a `coverage` method (`v3/verified.py:68`). And the engine evaluates the declared alternatives even when the base is clean, so a clean pass still costs the enumeration.

- **Wrapper rule.** `envaudit.run` is not executed, because it imports `plan` and through it `controller`. The rule at lines 293 to 304 is restated as a small function in the script. That part is a reading, shown next to the executed engine output.
- **Limits.** Toy adapters with one gate. No real V3 adapter for row01b material exists in the snapshot (`v3/plugins/` is absent), so this does not show that V6 material would pass V3.
- **Consequence for the design.** Do not read "no `v2`" from the older engine as a clean pass, and do not loosen the V6 wrapper in place. A clean pass needs positive verification of the original configuration. V3 already defines that. This is one concrete reason the V3 engine is the strongest alternative base.

## Not covered here

- T6 (gate admits a record with no audit item) and T7 (stale audit evidence) from `reviews/CLAUDE.md` section 7 were not executed. They need `v5/gate.py` and `v6/preflight.py`, which are launch-gate and preflight code. They remain readings.
- Nothing here touches the original checkout, live records or the launcher.

## Hygiene check

Performed after writing this folder: six files, all text; no match for key, token or password patterns; no absolute home paths, email addresses or log content; no bytecode. The folder sits under `reviews/`, which `.gitignore` excludes.
