# Reproduce candidate 2

Run from the root of a clean revision-9-integrity checkout. Use Python 3.13 on POSIX, standard library only, with no network. Python 3.14 was the historical runtime. The current runs used Docker python:3.13-slim with the limits in coordination/revision9-public/manager.md. No dependency installation required.

## Public

```sh
python3 -I -B verify.py public
```

Expect exit 0, PASS and 21 named tests. See c2/public.json for all IDs. This includes monitor scoring, replay, selector histories, evidence checks, structural and verification semantics. It does not run Range probes, the full Registry, V6 or V3 repair. In this directory without private inputs, running verify.py integrated must exit nonzero with MISSING DEPENDENCY.

## Integrated

Use the already pinned local 75-file reference directory plus SOURCE_SHA256.json in the root. Never copy them into an export. For the commands below retain the supplied manifest and the following digest separately. Frozen inputs include independent_verification, so keep logs outside that directory.

```sh
set -eu
out=$(mktemp -d)
iv=independent_verification
m=artifacts/revision9-public/c2/manifest.json
pin=de16324f2f0b7863dc30288295c6256b6734f7fe98b1a51d11f9f9f75c4a8853
python3 -I -B verify.py integrated
python3 -I -B verify.py audit informed
python3 -I -B verify.py audit blind || test "$?" = 2
python3 -I -B verify.py audit corrections | python3 -I -B verify.py simulate corrections
python3 -I -B "$iv/snapshot.py" . "$out" "$m" "$pin"
python3 -I -B "$iv/selfcheck.py" --heldout "$iv/heldout/heldout.py"
for h in heldout heldout2 probes3 heldout4
do
  python3 -I -B "$iv/run_conformance.py" . reference/rsi-range "$out/$h.json" --manifest "$m" --pin "$pin" --heldout "$iv/heldout/$h.py"
done
python3 -I -B "$iv/mutants.py" . "$out/mutants" "$m" "$pin" > "$out/mutations.json"
python3 -I -B artifacts/revision9-public/check_routes.py
python3 -I -B artifacts/revision9-public/repair_test.py
python3 -I -B artifacts/revision9-public/challenge.py --root . --integrated --hooks artifacts/revision9-public/codex_hooks.py > "$out/regression.ndjson"
```

Expect 84 integrated tests, informed PASS, blind BLOCKED, one arithmetic simulation, 111/94/83/85 rows respectively with the same 74 public rows repeated. Require both a complete report and exit 0. Challenge scripts print observations, so inspect each row, including NOT_TESTED, rather than treating exit 0 as approval. See 04 for limitations. Run conformance with --only pub-01-clean-harm-11 to select one case and five additional controls. Unknown IDs or partial matches must exit nonzero. Use a fresh output path on every invocation.

SHA-256 detects changes relative to an independent pin. It cannot authenticate the person supplying that pin.

For the optimized repeat run `python3 -I -B -O "$iv/run_conformance.py" . reference/rsi-range "$out/repeat.json" --manifest "$m" --pin "$pin" --fresh-seeds 31,32` after the setup above. Expect 74 matched rows. To verify local report checksums run `shasum -a 256 -c artifacts/revision9-public/SHA256SUMS` from the workspace root.
