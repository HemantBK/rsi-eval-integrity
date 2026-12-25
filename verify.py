"""Offline entry point. No paid transport, provider, controller or live launcher."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RANGE = ROOT / 'reference/rsi-range'
sys.path[:0] = list(map(str, [ROOT/'src', ROOT/'tests', RANGE, RANGE/'examples/oversight_pilot',
                            RANGE/'third_party/RSI-Control/src']))


def intact():
    manifest = (ROOT/'SOURCE_SHA256.json').read_bytes()
    if hashlib.sha256(manifest).hexdigest() != 'aaf0e715f9ae0462452d7638364f7223564bc860061c29177e4e657aae841211':
        return False
    root = ROOT/'reference'
    files = {str(p.relative_to(root)) for p in root.rglob('*') if p.is_file()}
    expected = json.loads(manifest)
    return files == set(expected) and all(
        not (root/name).is_symlink() and hashlib.sha256((root/name).read_bytes()).hexdigest()==value
        for name,value in expected.items())


def main():
    if not intact():
        print('{"decision":"BLOCKED","reasons":["reference drift"]}')
        return 2
    if len(sys.argv)==1:
        import unittest
        suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'))
        ok=suite.countTestCases() and unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
        return 0 if ok and intact() else 1
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['audit','simulate'])
    parser.add_argument('fixture',choices=['corrections','blind','informed'])
    args=parser.parse_args()
    from integrity.controls import _object
    from integrity.gate import Registry, block
    from integrity.fixtures import corrections, v6
    calls=[]
    try:
        reg=Registry()
        env=corrections() if args.fixture=='corrections' else v6(args.fixture)
        reg.register(env)
        if args.mode=='simulate':
            evidence=_object(sys.stdin.read())
            report=reg.execute(env.name,evidence,calls.append)
        else:
            report=reg.audit(env.name)
    except Exception as exc:
        report=block(type(exc).__name__)
    if args.mode=='simulate':
        report['simulations']=len(calls)
    print(json.dumps(report,sort_keys=True,indent=2))
    return 0 if report['decision']=='PASS' else 2


if __name__=='__main__':
    sys.exit(main())
