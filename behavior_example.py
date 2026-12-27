"""Offline development controls. No external dependencies."""
import json
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
    from behavior import toy, challenge

    print(json.dumps(dict(toy=toy.compare(), challenge=challenge.run()), indent=2))
