"""Compare the public check.sh output with the disclosed synthetic results."""
import json
import sys
from pathlib import Path


def measurements(lines):
    manual, trial = map(json.loads, lines)
    elapsed = trial.pop("cpu_seconds")
    if type(elapsed) not in (float, int) or not 0 <= elapsed < float("inf"):
        raise ValueError("invalid CPU measurement")
    return manual, trial


root = Path("artifacts/real_data_validation")
expected = measurements((root / "results.ndjson").read_text().splitlines())
actual = measurements(sys.stdin)
if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
    raise SystemExit("Public results differ from the archived measurements")
print("PASS | manual challenges and synthetic measurements match")
