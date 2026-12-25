# Verify Comparative Pilot V1 offline

From a clean export of this branch use Bash, tar, shasum and Docker with the python:3.13-slim image already present. No Git history, credentials, private source tree, accounts, GPUs or model calls are needed. The container runs as a non-root user without network access. Candidate files are swapped only in disposable scratch storage.

```sh
set -eo pipefail
A=artifacts/2026-12-25-comparative-v1
shasum -a 256 -c artifacts/revision9-public/SHA256SUMS
shasum -a 256 -c artifacts/real_data_validation/SHA256SUMS
shasum -a 256 -c "$A/SHA256SUMS"
bash "$A/public_checks.sh"
```

Expected output includes 21 inherited public tests, 12 final comparative contract tests and reviewer suites of 6, 5 and 10 tests in reverse candidate order. The script checks all three challenge outputs and results JSON files byte for byte, the 168 paired rows, 12 scheduled prompts, 120 selector rows and native examples that expose the adjacent-only defect. Passing counterexample tests means the reported defect reproduced. The repeated candidates and seeds are dependent.

[The review guide](../../COMPARATIVE_PILOT.md) links to the exact source and evidence. The selector CSV labels each original run by its zero-based seed in the runner's enumeration. The twelve-case JSON is the unmodified schedule field from results3.json. All experimental input pins, results and implementations remain as frozen. The public script and inspect_release.py are release checks outside the measured source tree.

## Verification boundary

The original 23-test candidate 3 log includes 11 tests requiring the private simulated transport. Those tests, integrated Range checks, the external diagnostic and private corpus joins are historical results here. The public command invokes the separate Contract suite explicitly. recheck.py checks archived counts and aggregates. It cannot reconstruct private inputs. No live procedures are part of public reproduction. Do not use pilot/offline.sh, freeze.py or launch.py as standalone commands. They require the original project or private prerequisites.

The publication excludes source documents, per-document joins, confidential mappings, human samples, provider and account records, approval and billing files, private transcripts and raw operating logs, restricted reference code, and the third-party external review and script. external.json reports the existing diagnostic observations only. Reviewer verdicts are scientific reports and contain the disclosed synthetic tests. Operational details and private links have been removed from the public reports. The original frozen specification contains proposed cost ceilings, without account records or authorization evidence.

## Attribution and integrity

The [pinned Exercism Python sources](https://github.com/exercism/python/tree/c4eebb0e0865861062feaf4eab57110db8608c87/exercises/practice/triangle) retain their [MIT license](../../pilot/native/LICENSE). See also [canonical exercise specifications](https://github.com/exercism/problem-specifications/tree/main/exercises/triangle) and [their MIT notice](EXERCISM-SPECIFICATIONS-LICENSE). The inventory covers additions relative to real-data-validation-v1 at c46252f0e08ad59f290ba1622a6397f0da54f351. SHA256SUMS covers the public additions including the inventory, excluding itself. Use the published commit to pin the entire tree.
