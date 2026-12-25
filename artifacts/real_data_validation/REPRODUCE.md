# Public reproduction

Use the repository root of a clean real-data-validation-v1 export. The commands need Bash, BSD tar with --no-xattrs, shasum, host Python 3.13 or 3.14 and Docker with python:3.13-slim already available. No Git history, private documents, private manifest, network, credentials or third-party Python modules are required. The container runs offline without host mounts. The test script streams only validation and integrity Python sources.

```sh
set -eo pipefail
shasum -a 256 -c artifacts/revision9-public/SHA256SUMS
shasum -a 256 -c artifacts/real_data_validation/SHA256SUMS
bash validation/check.sh | python3 -I -B validation/compare_public.py
```

Expect ten passing tests on stderr, then a successful comparison of the two output rows with results.ndjson. A failing command, absent prerequisite, truncated output or unexpected result must stop verification. Wall time and cpu_seconds are not evidence of equality. The checker ignores only the generated CPU measurement.

## What the public suite establishes

The tests exercise the existing manual challenge, synthetic generation, stock calculations, seeded defects, before-and-after shortcuts and small in-memory recount examples. The first-grid.ndjson archive contains the original measurements. The final run also scores the original case recipe under the expanded monitor set. See reports 08–10. These are disclosed regression cases.

The public suite cannot repeat the private delivery joins, validate the identities of historical agents, reproduce human judgments or rerun the separately supplied external diagnostic. The historical aggregates allow arithmetic inspection. They are not a substitute for independent evidence custody. Read [the implementation guide](../../validation/README.md) before inspecting the private-mode commands.

## Published scope

All thirteen original validation files were retained. One whitespace-only line was cleaned in history.py. compare_public.py is a release-only output comparator. The fourteen reports are edited for confidentiality and public navigation. The release substitutes aggregate counts for the private inventory and recount, blank forms for actual samples, and attributed summaries for raw reviewer conversations. Original documents, private code and manifests, external diagnostic source, operational records, local paths tied to individuals and private evidence hashes are excluded. No claim of live or independent scientific approval is made.

manifest.json lists the release files and parent commit. SHA256SUMS covers every new file except itself. The unchanged parent release has its own checksums. Use the Git commit as the external identity of this review copy.
