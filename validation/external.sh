#!/bin/bash
set -eo pipefail
git archive --add-file=verify_r9_public.py 062c85ab8c866905ca7ca551d28ed30260bd64de | docker run --rm -i --pull=never --network=none --read-only --user=65534:65534 --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=128 --memory=1g --cpus=2 --tmpfs /tmp:rw,noexec,nosuid,nodev,size=384m,mode=1777 -e HOME=/tmp -w /tmp python:3.13-slim sh -ec 'mkdir work; cd work; tar -xf -; python3 -I -B verify_r9_public.py .'
