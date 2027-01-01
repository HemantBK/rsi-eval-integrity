"""Run the offline system tests without site packages."""
import sys
import unittest
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root / "src"))
    required = {
        "adjudication", "behavior", "bounds", "choice", "clauses", "comparisons",
        "decisions", "designer", "feedback", "fresh", "joint", "peer_sets", "pilot", "pipeline",
        "planning", "profile", "program", "projection", "proposals", "recount",
        "relation", "release", "repair_identifiability", "science", "selection", "shadow",
        "trace_repair", "worksheet",
    }
    missing = [name for name in sorted(required) if not (root / "tests" / ("test_" + name + ".py")).is_file()]
    if missing:
        raise SystemExit("Missing required test modules  " + ", ".join(missing))
    tests = unittest.defaultTestLoader.discover(str(root / "tests"))
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    raise SystemExit(0 if result.testsRun and result.wasSuccessful() and not result.skipped else 1)
