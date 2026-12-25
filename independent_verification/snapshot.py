"""Fail-closed source copy. Supply a separately retained manifest digest."""
import hashlib
import json
from pathlib import Path
import shutil
import sys


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inventory(root):
    paths = [root/'verify.py', root/'verification.json']
    for folder in ('src', 'tests', 'independent_verification'):
        directory = root/folder
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError('missing or linked source directory')
        for path in directory.rglob('*'):
            if path.is_symlink():
                raise ValueError('linked source')
            if path.is_file():
                paths.append(path)
    if any(p.is_symlink() for p in paths):
        raise ValueError('linked input')
    return {str(p.relative_to(root)): sha(p) for p in sorted(paths)}


def verify(root, manifest, pin):
    data = Path(manifest).read_bytes()
    if hashlib.sha256(data).hexdigest() != pin:
        raise ValueError('untrusted manifest')
    expected = json.loads(data)['files']
    if inventory(root) != expected:
        raise ValueError('source inventory mismatch')
    return expected


def main(root, out, manifest, pin):
    root, out = Path(root), Path(out)
    files = verify(root, manifest, pin)
    target = out / ('rev9-' + pin[:12])
    target.mkdir(parents=True, exist_ok=False)
    for name in files:
        (target/name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root/name, target/name)
    verify(root, manifest, pin)
    verify(target, manifest, pin)
    print(json.dumps(dict(status='PASS', snapshot=str(target), pin=pin)))


if __name__ == '__main__':
    try:
        main(*sys.argv[1:])
    except Exception as exc:
        print(json.dumps(dict(status='INFRASTRUCTURE ERROR', reason=str(exc))))
        sys.exit(2)
