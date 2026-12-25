"""Freeze the implementation under test into an isolated directory and compare it with IMPLEMENTATION_READY.json.

Run: python3 -I -B snapshot.py WORKSPACE OUT_PARENT   ->  prints a JSON summary; the copy is OUT_PARENT/rev-N-<short hash>
Copies src/, tests/, verify.py. Links reference/ and SOURCE_SHA256.json (read only) so the implementation's own
test command can run inside the copy. Nothing in the workspace is written.
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main(root, out):
    root, out = Path(root), Path(out)
    ready = json.loads((root / "coordination/IMPLEMENTATION_READY.json").read_text())
    files = sorted(p for d in ("src", "tests") for p in (root / d).rglob("*.py")) + [root / "verify.py"]
    actual = {str(p.relative_to(root)): sha(p) for p in files}
    tree = hashlib.sha256(json.dumps(actual, sort_keys=True).encode()).hexdigest()
    target = out / ("rev-%s-%s" % (ready["revision"], tree[:10]))
    if not target.exists():
        for rel in actual:
            (target / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / rel, target / rel)
        (target / "reference").symlink_to(root / "reference")
        (target / "SOURCE_SHA256.json").symlink_to(root / "SOURCE_SHA256.json")
        (target / "READY.json").write_text(json.dumps(ready, indent=1))
    copied = {rel: sha(target / rel) for rel in actual}
    source_now = dict(actual)
    declared = ready["hashes"]
    actual_all = dict(actual)
    for rel in declared:        # every declared file is checked, wherever it lives; only code is copied
        if rel not in actual_all and (root / rel).is_file():
            actual_all[rel] = sha(root / rel)
    actual, code = actual_all, actual
    print(json.dumps(dict(revision=ready["revision"], utc=ready["utc"], snapshot=str(target), tree=tree,
                          copy_matches_source=copied == source_now,
                          mismatch=sorted(k for k in set(actual) | set(declared) if actual.get(k) != declared.get(k)),
                          undeclared=sorted(set(code) - set(declared)), files=len(code), declared=len(declared)), indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
