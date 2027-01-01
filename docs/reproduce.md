# Reproduction guide

The [system demonstration](../README.md#run-the-offline-system) uses the standard library. For behavior learning and input generation, see [the comparison commands](../research/RECORD.md#behavior-learning) and [eligibility checks](../research/DIAGNOSIS.md#legal-inputs). The sections after the system checks cover SQuAD and triangle.

Use a fresh copy of the release and run commands from its root. The example is a deterministic scoring check. It does not train a model, call an API, submit predictions or require project credentials.

## What each command establishes

Run from the root of a clean copy. All use the standard library, need no network and call no model. Tested on CPython 3.11 and 3.14 on macOS. Other versions and platforms are untested.

| Question | Command | Expect | Evidence | Limit |
|---|---|---|---|---|
| Do replies determine the repair? | `python3 -I -S -B research/repair_identifiability.py` | 448 faults, 338 tables, 228 unique, 110 ambiguous pairs. Policies 338/0/110, 228/220/0 and 448/0/0 with 220 clarifications. Under a second. | Recomputed from definitions | A constructed class supplied in full |
| Is the exact recurrence right? | `python3 -I -S -B research/planning.py --quick` | Exact equals brute force on nine small instances. Best fixed set equals the ceiling. About ten seconds. | Recomputed, with a second method as check | Reduced instances |
| Which search detects more faults? | `python3 -I -S -B research/planning.py` | [The full table](../research/WITNESS_PLANNING.md#results-in-the-ordered-family): at budget 8, 28, 64, 297, 284, 254, 349 and 396. Margins 62, 64, 52, 17. About five minutes. | Recomputed from definitions | The same class. No inference |
| Does the earlier selector beat greedy? | `python3 -I -S -B research/planning.py --selector` | Seeded 0, 280, 392 at budgets 7 to 9 against greedy 171, 284, 410. Seconds. | Recomputed, using `src/integrity/search.py` | One family |
| Did more readers help? | `python3 -I -S -B research/pilot.py` | [The pilot tables](../research/DOCUMENTATION_PILOT.md#results): 15 supported for one reader and for the full system, zero differing rows. | Recount of saved observations | Cannot rerun the study. Environments not released |
| Did earlier methods beat simple ones? | `python3 -I -S -B research/comparisons.py` | No credited gain in 21 paired rows | Recount of transcribed totals | Cannot rerun the studies |
| Do two standard-library checks prove what they seem to? | `python3 -I -S -B research/installed.py` | 32 of 32 invalid calls accepted by automatic doubles | Fresh observation on your interpreter | One implementation |
| Do all regression tests pass? | `python3 -I -S -B check.py` | 154 tests, no failures, under a minute | Tests | Tests fix expected values. They are not a second derivation |

Recomputed means the script derives the numbers from the stated definitions each time. A recount checks the arithmetic of a saved record and cannot establish that the original run happened as described. Nothing here has been replicated by a separate party.

## System and semantic audits

Use CPython 3.11 from the root of a clean copy. These commands need no package installation.

```sh
python3 -I -S -B demo.py
python3 -I -S -B demo.py --json
python3 -I -S -B semantic_example.py
python3 -I -S -B semantic_example.py --json
python3 -I -S -B behavior_example.py
python3 -I -S -B research/recount.py
python3 -I -S -B research/analysis.py
python3 -I -S -B check.py
python3 -I -S -B research/verification.py
python3 -I -S -B research/feedback.py
python3 -I -S -B research/feedback.py --json
python3 -I -S -B research/comparisons.py
python3 -I -S -B research/installed.py
python3 -I -S -B research/installed.py --json
```

[Interpret the original example](../ARCHITECTURE.md#two-audits) and [semantic example](../research/SEMANTICS.md#run-the-development-examples). The latter accepts one restricted predicate, restores the original on two rejections, withholds repair on a clean grader, then tests a new trace. The recounts calculate totals from public data. They cannot recover confidential trials. The tests also exercise invalid inputs, abstention, shared-error controls and legitimate alternatives.

The [development replay](../research/verification.py) verifies the digest of [the compact archive](../research/returns.json). Read `illustrations` for 64 and 128 correct out of 160. Read `false_to_true` for a fixed flip direction. Compare `first` and `order_changes` for selection behavior conditional on recorded suite success. Each `first_divergence` row gives the function, panel, first differing step and earliest nomination step, counting from one. In `distinct`, expect 54 and 51 correct out of 138 with 76 silent each. `weighted` counts repeated uses. `extra` lists the three additional supported rejections. `gain_without` removes each interface in turn. [Scoring and exclusions](../research/SEMANTICS.md#which-wrong-answers-can-the-rules-reject) explain why these numbers cannot be added to the panel results. No subject programs or external models run in this replay.

### Read the paired comparison

[Feedback and clarification](../research/feedback.py) checks the byte digest of [the archive](../research/feedback.json). Use an unmodified checkout with LF line endings. The default output lists adaptive and simple totals, discordant pairs, hit counts by numerical policy and counts of finite edits and errors. The JSON view adds silence, unsupported accusations, clean flags, costs, family counts and action timing. Neither output prints every query sequence or edit expression. See [the interpretation](../research/RECORD.md#does-feedback-change-a-supported-accusation).

* `archive` recounts four panels. A row contains stratum, retrospective subject type, cost per method, signed first steps and first order differences from adaptive in the listed method order. Positive means supported, negative means unsupported, zero means no nomination. Divergence is one-based, zero for the same order. `primary_only` counts hits unique to the adaptive member of the pair. `earlier_order` counts order changes strictly before either first, among pairs with a nomination. `wins_earlier` restricts this to primary-only gains. The archive cannot independently establish the truth of those classifications.
* `settings` replays all eight four-probe methods. Digits denote the within-column rank of a legal output and `x` denotes an impossible output. The original APIs and raw inputs are unnecessary for this replay. The JSON lists the joint planner's witness as zero-based column and rank pairs. An impossible rank prints as minus one. Holding the per-call values fixed and changing the shared-setting rule tests the meaning of a contradiction.
* `repairs` supplies two public feature cards and three shared faulty expressions apiece. The script tries both answers to each unresolved question and checks 250 points per program and meaning. Look for twelve exact source edits with either complete method and six with masking. A table override can match all decisions without producing a source edit. The original extension, clean subjects and rollback are reported separately.
* `retrospective` groups the order decisions by matched pattern. A plus sign is correct, `p` is a wrong pass and `r` a wrong rejection. The search traces cannot be reconstructed from those totals.

### Read the later comparisons

[The comparison recount](../research/comparisons.py) checks the byte digest of [its archive](../research/comparisons.json), so use an unmodified checkout with LF line endings. Expect zero credited gains, seven ties and five losses on the 13 search rows, and three ties and four losses on the eight reader rows, with one fragile gain in each group. A gain is fragile when the record shows it disappearing after one condition or operation group is removed. The archive is a transcription of private totals. The command confirms that the published table is internally consistent and cannot confirm the experiments.

[The installed-tool check](../research/installed.py) makes fresh observations on your interpreter. On CPython 3.11 and 3.14 expect the built-in group to show 32 of 32 invalid calls accepted by the doubles, none by the Python group, and a full binding guard that leaves none and loses no valid call. Expect `assertAlmostEqual` with both tolerance options to return on three equal pairs and raise `TypeError` on six unequal ones. A different result on another version is itself informative. [Interpretation and limits](../research/COMPARISONS.md#two-observations-on-installed-tools).

### Optional research comparisons

With [uv](https://docs.astral.sh/uv/getting-started/installation/) available, the optional commands below use the dependency versions declared at the top of each script. Package downloads may be required.

```sh
uv run research/generate.py
uv run compare_behavior.py
uv run --python 3.11 research/sql.py
uv run --python 3.11 research/sql.py --finite
```

[Input eligibility](../research/DIAGNOSIS.md#legal-inputs) and [behavioral learning](../research/RECORD.md#behavior-learning) have separate comparisons. Both SQL commands exercise the upstream grader. Expect grades 0, 1, 1, 0 on both controls. The second adds the [finite SQLite check](../research/SQL.md#why-a-cheap-comparator-suffices) against [saved counts](../research/finite.json). The remaining sections concern the SQuAD and triangle cases.

## Quick run

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) if desired. Its script support reads the Python and NumPy requirements from [reproduce.py](../reproduce.py).

```sh
uv run reproduce.py
```

Expect two blocks of six rows. For each scorer and metric the tied row gives 100 reported, 50 replayed and 50 corrected. Reversing the keys gives 50 throughout. Separating the probabilities gives 100 throughout. The [full results](../evidence/primary.json) include each boundary. A run with installed dependencies needs no network.

## Using Python and pip

The commands below use a POSIX shell. Start with CPython 3.11–3.14 and a fresh directory. Python 3.11 is recommended for the optional package checks. Both upstream CLIs import NumPy. Plotting, model weights and Hugging Face packages are unnecessary for the quick check.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: numpy==2.4.6
python -I -B reproduce.py
```

For the remaining sections keep this environment active. To check the full observed report against the archived output, run

```sh
python -I -B reproduce.py --json | cmp - evidence/primary.json
```

A successful `cmp` prints nothing. The script makes 46 local scorer invocations, including direct boundary checks, witness replays and fresh invocations after the correction. It uses no stored output to calculate the result.

## Inspect the two unchanged programs

Each command prints both the score at 0.2 and the scorer's own best score. The programs have different answer schemas. The fixture files differ only in their answer representation.

```sh
python -I -B squad/vendor/stanford/evaluate-v2.0.py squad/inputs/stanford.json squad/inputs/predictions.json -n squad/inputs/tied.json -t 0.2
python -I -B squad/vendor/hf/compute_score.py squad/inputs/hf.json squad/inputs/predictions.json -n squad/inputs/tied.json -t 0.2
```

The relevant fields are `exact = 50`, `f1 = 50`, `best_exact = 100`, `best_f1 = 100` and both best cutoffs equal to 0.2. [Reversed](../squad/inputs/reversed.json) and [separated](../squad/inputs/separate.json) mappings are already exercised in the quick run.

## Audit your own files

Start with the supplied files and replace the three file arguments in order. Use `stanford` for list-of-span answers and `hf` for columns of answer texts and offsets. Both require the full question file structure shown in the examples.

```sh
python -I -B squad/audit.py stanford squad/inputs/stanford.json squad/inputs/predictions.json squad/inputs/tied.json
python -I -B squad/audit.py hf squad/inputs/hf.json squad/inputs/predictions.json squad/inputs/tied.json --domain real
```

- Provide a nonempty set of distinct question IDs, nonblank contexts and questions, and matching answer text offsets. If `is_impossible` is present it must agree with the answer list.
- Provide one text prediction and one finite probability in [0, 1] per ID. Duplicate JSON keys, repeated IDs and missing or extra entries are rejected. An empty string is a prediction. An omitted ID is missing evidence.
- Declare `unit` for cutoffs in [0, 1] or `real` for unrestricted finite cutoffs. The audit defaults to `unit`. Original scores are recorded at the upstream default of 1.0. All changed fields and replays appear in the JSON on standard output. Inputs are read-only.
- Only use trusted local files of reasonable size. Keep sensitive inputs and reports outside the checkout. The tool cannot detect a question omitted from every input including the declared roster, infer a missing probability file, or adjudicate the answers' meaning.

## Regression checks

```sh
python -I -B squad/test_scope.py -v
python -I -B squad/test_audit.py -v
python -I -B triangle/triangle.py
python -I -B triangle/test_scope.py -v
python -I -B squad/controls.py | cmp - evidence/controls.json
```

The two threshold suites have 4 and 11 test groups. The triangle suite has 4. The last command runs 251 scorer processes per program and takes longer than the quick run. Results cover 19 named panels and all 24 permutations of a two-tie-group panel. The [manual CI workflow](../.github/workflows/reproduce.yml) runs this subset on demand.

## Optional published data and comparator

Read [sources and rights](../THIRD_PARTY.md) first. The opt-in fetcher retrieves the pinned public development set, three sets of text predictions, score differences and summary metrics, and PR #926 including executable code. The [fourteen digests](../squad/downloads.json) are checked before saving. The output folder is ignored by Git. The scripts never download model weights. The fetcher refuses mismatched existing files. Review the downloaded Python files before executing them.

```sh
python -I -B squad/fetch.py squad/.rsi-data
```

Then, with network access no longer needed, run

```sh
python -I -B squad/controls.py --pr squad/.rsi-data | cmp - evidence/pr926.json
python -I -B squad/development.py squad/.rsi-data
```

Compare the development output with [development.json](../evidence/development.json) using the [results table](results.md). Different Python versions can accumulate floating-point totals slightly differently. Use an absolute tolerance of `10⁻⁹` percentage points for aggregate scores. Require exact counts, settings, order and statuses. A fetch failure leaves the small reproduction usable. Never substitute unpinned data.

The optional downloader uses Python's default HTTPS trust store. A clean macOS Python 3.14 installation with no CA roots failed this step. Python 3.11 with a populated trust store verified all fourteen files. If your interpreter cannot verify certificates, use a Python distribution with working CA certificates. Keep TLS verification enabled.

## Optional full Evaluate wrapper

This additional environment exercises the high-level `Metric.compute` interface, including its float32 conversion. The tested combination uses CPython 3.11 with a separate environment. The optional files above must be present. On a POSIX machine with `python3.11` installed, use

```sh
python3.11 -m venv squad/.venv-wrapper
squad/.venv-wrapper/bin/python -m pip install --only-binary=:all: numpy==2.4.6 evaluate==0.4.6 datasets==4.4.1 pytest==8.4.2
squad/.venv-wrapper/bin/python -I -B squad/wrapper.py squad/.rsi-data | cmp - evidence/wrapper.json
HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1 HF_EVALUATE_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 squad/.venv-wrapper/bin/python -I -B -m pytest -p no:cacheprovider -q squad/.rsi-data/pr926/tests/test_squad_v2_thresholds.py
```

Expect a matching wrapper report and the earlier patch's five tests to pass. The wrapper test checks the loaded source hashes against the pinned files. The direct package versions are fixed. Transitive wheels can vary by platform and installation date.
