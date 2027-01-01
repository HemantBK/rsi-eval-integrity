"""Two measurement gaps in installed standard-library test tools.

Both checks execute the local interpreter only. They report observed
behavior on a small fixed grid. Neither is a claim of an upstream defect.
"""
import inspect
import json
import math
import operator
import sys
import unittest
from unittest import mock


def numeric_a(x, y, /): return x
def numeric_b(x, y, /): return y
def numeric_c(x, y, /): return (x, y)
def numeric_d(x, y, /): return None
def sequence_a(a, b, /): return a
def sequence_b(a, b, /): return b
def sequence_c(a, b, /): return (a, b)
def sequence_d(a, b, /): return None


BUILTIN = (math.copysign, math.fmod, math.pow, math.remainder,
           operator.contains, operator.countOf, operator.getitem, operator.indexOf)
PYTHON = (numeric_a, numeric_b, numeric_c, numeric_d,
          sequence_a, sequence_b, sequence_c, sequence_d)
# One valid form and four that cannot bind to two positional-only parameters.
FORMS = (((1, 2), {}), ((), {}), ((1,), {}), ((1, 2, 3), {}), ((), {"x": 1, "y": 2}))


def binds(function, args, kwargs):
    try:
        inspect.signature(function).bind(*args, **kwargs)
    except TypeError:
        return False
    return True


def accepts(double, args, kwargs):
    try:
        double(*args, **kwargs)
    except TypeError:
        return False
    return True


def native_rejects(function, args, kwargs):
    try:
        function(*args, **kwargs)
    except TypeError:
        return True
    return False


def guards(function):
    """Three ways to decide a call before trusting the double."""
    return dict(
        full=lambda a, k: binds(function, a, k),
        count=lambda a, k: len(a) + len(k) == len(inspect.signature(function).parameters),
        reject=lambda a, k: False,
    )


def doubles():
    groups = {}
    for label, panel in (("builtin", BUILTIN), ("python", PYTHON)):
        g = dict(functions=len(panel), invalid=0, valid=0, false_pass=0, false_reject=0,
                 variadic_display=0, affected=0, native_invalid_rejected=0,
                 left=dict(full=0, count=0, reject=0), lost=dict(full=0, count=0, reject=0))
        for function in panel:
            double = mock.create_autospec(function)
            shown = inspect.signature(double).parameters.values()
            g["variadic_display"] += any(p.kind is p.VAR_POSITIONAL for p in shown)
            wrong = 0
            for args, kwargs in FORMS:
                legal, passed = binds(function, args, kwargs), accepts(double, args, kwargs)
                g["valid" if legal else "invalid"] += 1
                if not legal:
                    g["native_invalid_rejected"] += native_rejects(function, args, kwargs)
                wrong += passed and not legal
                g["false_reject"] += legal and not passed
                for name, allow in guards(function).items():
                    admitted = passed and allow(args, kwargs)
                    g["left"][name] += admitted and not legal
                    g["lost"][name] += legal and not admitted
            g["false_pass"] += wrong
            g["affected"] += bool(wrong)
        groups[label] = g
    return groups


def conflict():
    """Give both tolerance options, which the assertions document as an error."""
    case = unittest.TestCase()
    equal = ((0.0, 0.0), (1.0, 1.0), (2.5, 2.5))
    unequal = ((0.0, 0.04), (1.0, 1.04), (2.5, 2.54), (0.0, 3.0), (1.0, 4.0), (2.5, 5.5))
    out = {}
    for name in ("assertAlmostEqual", "assertNotAlmostEqual"):
        row = dict(equal_return=0, equal_type_error=0, unequal_return=0, unequal_type_error=0)
        for label, pairs in (("equal", equal), ("unequal", unequal)):
            for first, second in pairs:
                try:
                    getattr(case, name)(first, second, places=1, delta=0.1)
                except TypeError:
                    row[label + "_type_error"] += 1
                except AssertionError:
                    raise ValueError("an assertion verdict was reached with conflicting options")
                else:
                    row[label + "_return"] += 1
        out[name] = row
    return out


def report():
    return dict(python=".".join(map(str, sys.version_info[:3])), doubles=doubles(), conflict=conflict())


def main(argv):
    result = report()
    if "--json" in argv:
        print(json.dumps(result, indent=2, sort_keys=True))
        return
    print("CPython", result["python"])
    print("Automatic test doubles, five call forms per function, four of them invalid")
    print("Group     functions  affected  invalid accepted  valid rejected  variadic display")
    for label, g in result["doubles"].items():
        print(f'{label:9} {g["functions"]:9}  {g["affected"]:8}  {g["false_pass"]:7} of {g["invalid"]:<5}'
              f'  {g["false_reject"]:5} of {g["valid"]:<5}  {g["variadic_display"]:16}')
    b = result["doubles"]["builtin"]
    print("Guard on the built-in group   invalid still accepted / valid calls lost")
    for name in ("full", "count", "reject"):
        print(f'{name:8} {b["left"][name]:3} / {b["lost"][name]}')
    print("Both places and delta supplied   equal operands return or TypeError / unequal")
    for name, r in result["conflict"].items():
        print(f'{name:21} {r["equal_return"]} or {r["equal_type_error"]} / {r["unequal_return"]} or {r["unequal_type_error"]}')
    print("A passing double or a passing assertion is evidence only about what it checked.")


if __name__ == "__main__":
    main(sys.argv[1:])
