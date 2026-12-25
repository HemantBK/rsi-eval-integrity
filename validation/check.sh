#!/bin/bash
set -eo pipefail
COPYFILE_DISABLE=1 tar --no-xattrs -cf - validation/*.py src/integrity/*.py | docker run --rm -i --pull=never --network=none --read-only --user=65534:65534 --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=128 --memory=1g --cpus=2 --tmpfs /tmp:rw,noexec,nosuid,nodev,size=384m,mode=1777 -e HOME=/tmp -w /tmp python:3.13-slim sh -ec 'mkdir work; cd work; tar -xf -; cd validation; python3 -B manual.py; python3 -B -m unittest -v test_work; python3 -B experiment.py'
