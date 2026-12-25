"""Offline entry point. No paid transport, provider, controller or live launcher."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RANGE = ROOT / 'reference/rsi-range'
sys.path[:0] = list(map(str, [ROOT/'src', ROOT/'tests', ROOT/'independent_verification']))
if sys.argv[1:] != ['public']:
    sys.path.extend(map(str, [RANGE, RANGE/'examples/oversight_pilot',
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


def suite_result(public):
    import unittest
    plan = json.loads((ROOT/'verification.json').read_text())
    inventory = plan['public' if public else 'integrated']
    discovered = (unittest.defaultTestLoader.loadTestsFromNames(plan['public_modules'])
                  if public else unittest.defaultTestLoader.discover(str(ROOT/'tests')))
    def ids(suite):
        for test in suite:
            if isinstance(test, unittest.TestSuite):
                yield from ids(test)
            else:
                yield test.id()
    actual = sorted(ids(discovered))
    if unittest.defaultTestLoader.errors:
        errors = unittest.defaultTestLoader.errors
        status = 'MISSING DEPENDENCY' if any('ModuleNotFoundError' in e for e in errors) else 'INFRASTRUCTURE ERROR'
        return dict(status=status, reason='test import failed', errors=errors)
    if not actual or actual != inventory or len(actual) != len(set(actual)):
        return dict(status='INFRASTRUCTURE ERROR', reason='test inventory mismatch', actual=actual)
    result = unittest.TextTestRunner(verbosity=2).run(discovered)
    status = 'PASS'
    if result.errors or result.testsRun != len(actual):
        status = 'INFRASTRUCTURE ERROR'
    elif result.skipped or result.expectedFailures or result.unexpectedSuccesses:
        status = 'INCONCLUSIVE'
    elif result.failures:
        status = 'TEST FAILURE'
    return dict(status=status, tests=actual, ran=result.testsRun,
                failures=sorted({getattr(t,'test_case',t).id() for t,_ in result.failures}),
                assertion_cases=[t.id() for t,_ in result.failures],
                errors=[t.id() for t,_ in result.errors],
                skipped=[t.id() for t,_ in result.skipped], complete=True)


def main():
    public = sys.argv[1:] == ['public']
    if not public and (not RANGE.is_dir() or not (ROOT/'SOURCE_SHA256.json').is_file()):
        print(json.dumps(dict(status='MISSING DEPENDENCY', decision='BLOCKED',
                              reasons=['requires pinned SOURCE_SHA256.json and reference/rsi-range'])))
        return 2
    if public or sys.argv[1:] in ([], ['integrated']):
        try:
            if not public and not intact():
                raise ValueError('reference drift')
            result = suite_result(public)
            if not public and not intact():
                raise ValueError('reference drift after tests')
        except Exception as exc:
            result = dict(status='INFRASTRUCTURE ERROR', reason=str(exc))
        print(json.dumps(result))
        return 0 if result['status']=='PASS' else 1

    if not intact():
        print('{"decision":"BLOCKED","reasons":["reference drift"]}')
        return 2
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
