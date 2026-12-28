import ast, unittest
from unittest.mock import patch
from investigator.clauses import extract


def node(text):
    (tree,) = ast.parse(text).body
    return tree.value


def parse(text):
    return extract(node(text))


REFUSALS = [
    "self.assertTrue(f(1))",
    "self.assertIs(f(1), None)",
    "obj.assertEqual(f(),1)",
    "self.assertEqual(3,f())",
    "self.assertEqual(f,2)",
    "self.assertEqual(f(),g())",
    "self.assertEqual(pkg.sub.f(),2)",
    "self.assertEqual(factory().f(),2)",
    "self.assertEqual(self.f(),2)",
    "self.assertEqual(obj[i](),2)",
    "self.assertEqual(_private(),2)",
    "self.assertEqual(f(*[1]),2)",
    'self.assertEqual(f(**{"a":1}),2)',
    "self.assertEqual(f(a=1,a=2),2)",
    "self.assertEqual(f(x),2)",
    "self.assertEqual(f(unsafe()),2)",
    'self.assertEqual(f(),2,msg="hi")',
    'self.assertEqual(f(),2,"hi")',
    'self.assertIn(f(), {"k":3})',
    'self.assertIn(f(),"abc")',
    "self.assertIn(f(),[[1]])",
    "self.assertIn(f(),(x,))",
    "self.assertCountEqual(f(),(1,2))",
    "self.assertEqual(f(1e999),0)",
    'self.assertEqual(f(),{"a":0,"a":4})',
    "self.assertEqual(f(), 2**5)",
    "self.assertEqual(f(), 9007199254740992)",
    "self.assertEqual(f()," + "[" * 12 + "0" + "]" * 12 + ")",
    "self.assertEqual(f(), ...)",
    "self.assertEqual(f(), [" + "0," * 600 + "])",
    "self.assertAlmostEqual(f(),2,2)",
    "self.assertAlmostEqual(f(),2,places=1,delta=2)",
    "self.assertAlmostEqual(f(),2,places=True)",
    "self.assertAlmostEqual(f(),2,places=1.5)",
    "self.assertAlmostEqual(f(),2,delta=-1)",
    "self.assertAlmostEqual(f(),2,delta=True)",
    "self.assertAlmostEqual(f(),2,delta=1e999)",
    "self.assertAlmostEqual(f(),2,delta=x)",
    "self.assertAlmostEqual(f(),2,**opts)",
    'self.assertAlmostEqual(f(),"two",delta=2)',
    "self.assertLess(f(),3,delta=1)",
    'self.assertEqual(f(),f"{x}")',
    "self.assertEqual(f(),(lambda:3)())",
    "self.assertEqual(f(),1) or True",
]


def accepted(check, *args, **opts):
    try:
        check(*args, **opts)
    except AssertionError:
        return False
    return True


def controls():
    tc = unittest.TestCase()
    # Direct native controls retain their own operands, including the original tuple.
    cases = [
        ("assertEqual", "2", lambda v: tc.assertEqual(v, 2), 2, [2, 3]),
        ("assertIn", "(2,4)", lambda v: tc.assertIn(v, (2, 4)), 2, [2, 4, 3]),
        (
            "assertAlmostEqual",
            "1.0",
            lambda v: tc.assertAlmostEqual(v, 1.0),
            1.0,
            [1.0, 1.00000001, 1.1],
        ),
        (
            "assertAlmostEqual",
            "1.0, places=2",
            lambda v: tc.assertAlmostEqual(v, 1.0, places=2),
            1.0,
            [1.0, 1.004, 1.01],
        ),
        (
            "assertAlmostEqual",
            "1.0, delta=0.25",
            lambda v: tc.assertAlmostEqual(v, 1.0, delta=0.25),
            1.0,
            [1.0, 1.25, 1.26],
        ),
        ("assertLess", "5", lambda v: tc.assertLess(v, 5), 3, [3, 4, 5]),
        ("assertLessEqual", "5", lambda v: tc.assertLessEqual(v, 5), 3, [3, 5, 6]),
        ("assertGreater", "5", lambda v: tc.assertGreater(v, 5), 7, [7, 6, 5]),
        ("assertGreaterEqual", "5", lambda v: tc.assertGreaterEqual(v, 5), 7, [7, 5, 4]),
        (
            "assertCountEqual",
            "[1,2,2]",
            lambda v: tc.assertCountEqual(v, [1, 2, 2]),
            [1, 2, 2],
            [[1, 2, 2], [2, 1, 2], [1, 2]],
        ),
    ]
    out = []
    for method, operand, native, recorded, candidates in cases:
        data = parse(f"self.{method}(m.f(0), {operand})")
        assert data["method"] == method
        for v in candidates:
            out.append(
                dict(
                    clause=data,
                    observation=v,
                    native=accepted(native, v),
                    extracted=accepted(getattr(tc, method), v, data["expected"], **data["options"]),
                    exact=type(recorded) is type(v) and recorded == v,
                )
            )
    return out


def weak():
    case = unittest.TestCase()

    class Different(unittest.TestCase):
        def assertIn(self, value, choices):
            self.assertEqual(value, choices[0])

    data = parse("self.assertIn(m.f(0), [2,4])")
    return dict(
        native=accepted(case.assertIn, 4, data["expected"]),
        shadow=accepted(Different().assertIn, 4, data["expected"]),
        alias=accepted(case.assertEqual, True, 1),
        weak_bound=accepted(case.assertLess, -9, 5),
    )


class Recognition(unittest.TestCase):
    def test_direct(self):
        data = parse('self.assertEqual(m.f(-3, {"q":[True,None]}, k="x"), [4,5])')
        self.assertEqual(
            data,
            dict(
                method="assertEqual",
                name="m.f",
                args=[-3, {"q": [True, None]}],
                kwargs={"k": "x"},
                expected=[4, 5],
                options={},
            ),
        )
        self.assertEqual(
            parse('self.assertIn(f(),("a",None,False))'),
            dict(
                method="assertIn",
                name="f",
                args=[],
                kwargs={},
                expected=["a", None, False],
                options={},
            ),
        )
        for key, v in [("places", 0), ("delta", 0.25)]:
            self.assertEqual(parse(f"self.assertAlmostEqual(f(),1,{key}={v})")["options"], {key: v})
        self.assertEqual(parse("self.assertEqual(f(),None)")["expected"], None)

    def test_refuse(self):
        nodes = [node(s) for s in REFUSALS]
        with patch("builtins.exec") as run, patch("builtins.eval") as evaluate:
            for expr in nodes + [None, ast.Pass()]:
                self.assertIsNone(extract(expr))
            run.assert_not_called()
            evaluate.assert_not_called()

    def test_native(self):
        rows = controls()
        self.assertEqual(len(rows), 29)
        self.assertEqual([r["native"] for r in rows], [r["extracted"] for r in rows])
        self.assertEqual(sum(r["native"] for r in rows), 19)
        self.assertEqual(sum(r["exact"] for r in rows), 10)
        self.assertTrue(
            any(
                r["native"]
                and not r["exact"]
                and r["clause"]["method"] == "assertIn"
                and r["observation"] == 4
                for r in rows
            )
        )

    def test_limits(self):
        self.assertEqual(weak(), dict(native=True, shadow=False, alias=True, weak_bound=True))
        self.assertFalse(type(True) is int)
        self.assertFalse(0 <= -9 < 5)
