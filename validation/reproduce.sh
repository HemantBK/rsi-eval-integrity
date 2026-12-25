#!/bin/bash
set -eo pipefail
python3 -I -B validation/select.py | docker run --rm -i --pull=never --network=none --read-only --user=65534:65534 --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=128 --memory=1g --cpus=2 --tmpfs /tmp:rw,noexec,nosuid,nodev,size=384m,mode=1777 -e HOME=/tmp -w /tmp python:3.13-slim sh -ec 'mkdir work; cd work; tar -xf -; python3 -I -B validation/history.py'
