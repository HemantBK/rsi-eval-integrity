#!/bin/bash
# Run at repository root. Historical source swaps occur only in container scratch space.
set -eo pipefail
A=artifacts/2026-12-25-comparative-v1
COPYFILE_DISABLE=1 tar -cf - src tests verification.json verify.py independent_verification validation pilot artifacts/real_data_validation artifacts/revision9-public/c2/manifest.json "$A" | docker run --rm -i --pull=never --network=none --read-only --user=65534:65534 --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=128 --memory=1g --cpus=2 --tmpfs /tmp:rw,noexec,nosuid,nodev,size=384m,mode=1777 -e HOME=/tmp -w /tmp python:3.13-slim sh -ec 'mkdir work; cd work; tar -xf -;
python3 -I -B verify.py public
A=artifacts/2026-12-25-comparative-v1
python3 -I -B "$A/recheck.py"
cd pilot
A=../$A
export PYTHONPATH=.
python3 -B -m unittest -v test_pilot.Contract
python3 -B "$A/inspect_release.py"
python3 -B "$A/paired_recount.py" > /tmp/pairs
cmp /tmp/pairs "$A/paired.json"
for n in 3 2 1; do
    echo "Comparative candidate $n"
    if test "$n" != 3; then cp "$A/v$n/"*.py .; fi
    python3 -B challenge.py "$A" > /tmp/challenge
    cmp /tmp/challenge "$A/independent$n.json"
    python3 -B "$A/reviewer$n.py" -v
    python3 -B run.py > /tmp/comparison
    cmp /tmp/comparison "$A/results$n.json"
done
echo "All three result files and sealed challenge outputs reproduced byte for byte."'
