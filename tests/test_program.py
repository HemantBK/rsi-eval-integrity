import ast, inspect, textwrap, unittest
from traces.allow import validate, normalize
from investigator.baseline import interface, literal


def examples():
    # These functions are ordinary trusted handwritten controls. Never load source strings.
    def allowed(events):
        state = 0
        for e in events:
            if e == 1:
                state = 1 - state
        return [state]

    general = allowed

    def allowed(events):
        last = 0
        for e in events:
            last = e
        return [last]

    forgetful = allowed

    def allowed(events):
        if len(events) == 1:
            if sum(events) == 0:
                return [0]
            return [1]
        return None

    partial = allowed

    def allowed(events):
        return None

    missing = allowed

    def allowed(events):
        if sum(events) % 2 == 1:
            return (1, -1)
        return [0]

    signed = allowed

    return dict(
        general=general, forgetful=forgetful, partial=partial, missing=missing, signed=signed
    )


def comparison():
    words = [[0], [1], [1, 0], [1, 1], [0, 1]]
    points = {(0,): [0], (1,): [1]}
    predictions = {"points": [points.get(tuple(w)) for w in words]}
    for name, fn in examples().items():
        validate(textwrap.dedent(inspect.getsource(fn)))
        predictions[name] = [normalize(fn(w)) for w in words]
    truth = [[w.count(1) % 2] for w in words]
    counts = {}
    for name, answers in predictions.items():
        if name == "missing":
            counts[name] = {"unspecified": len(words), "abstained": answers.count(None)}
            continue
        labels = [[-1, 1] if x == [1] else x for x in truth] if name == "signed" else truth
        hits = sum(x == y for x, y in zip(answers, labels))
        counts[name] = {
            "exact": hits,
            "wrong": len(words) - hits - answers.count(None),
            "abstained": answers.count(None),
        }
    return dict(words=words, truth=truth, predictions=predictions, counts=counts)


class Tests(unittest.TestCase):
    def test_ordinary(self):
        for src in [
            "def allowed(events): return [sum(events)]",
            "def allowed(events): return [min(events), max(events)]",
            "def allowed(events): return [abs(-2), len(events)]",
            "def allowed(events): return [int(len(events) > 0)]",
            """def allowed(events):
    total = 0
    live = False
    for i, x in enumerate(events):
        if x > 0 and not live:
            total += 2 * i
            live = True
        else:
            total = max(0, total - 1)
    if live:
        return [total // 2]
    return None""",
            """def allowed(events):
    if len(events):
        y = sum(events)
    else:
        y = 0
    return [y]""",
        ]:
            rendered = validate(src)
            self.assertEqual(rendered, ast.unparse(ast.parse(src)))
            self.assertEqual(validate(rendered), rendered)
            self.assertEqual(interface(ast.parse(rendered).body[0]).bind([1]).args, ([1],))
        self.assertEqual(literal(ast.parse("[-1,1]", mode="eval").body), [-1, 1])
        with self.assertRaises(ValueError):
            ast.literal_eval("sum(events)")

    def test_boundary(self):
        bad = [
            "",
            "def allowed(x): return [1]",
            "def allowed(events=[]): return [0]",
            "def allowed(events, /): return [1]",
            "def allowed(events: list): return [0]",
            "@d\ndef allowed(events): return [0]",
            "import math\ndef allowed(events): return [0]",
            "def allowed(events): return [0]\nx=2",
            "x" * 2001,
            "def allowed(events):\n" + "    x = 1\n" * 70 + "    return [x]",
        ]
        bodies = [
            "while True: pass",
            "return [events[0]]",
            "events.append(1)",
            "return [events]",
            "return [allowed(events)]",
            'return ["s"]',
            "return [True]",
            "return [1.0]",
            "return [unknown]",
            "return [0,1,2]",
            "return 1",
            "return",
            "return []",
            "return [1//0]",
            "return [2**10]",
            "return [sum(events)*sum(events)]",
            "return [sum([1,2])]",
            "return [max(events, 1)]",
            "return [len(2)]",
            "return [abs(events)]",
            "return [sum(events, start=1)]",
            "return [1001]",
            "return [" + "- " * 25 + "1]",
            "return [i for i in events]",
            "global x\nreturn [0]",
            "events=1\nreturn [1]",
            "sum=1\nreturn [1]",
            "def inner(): return [1]\nreturn [0]",
            "x=0",
            "if len(events):\n    x=1\nreturn [x]",
            "for x in events:\n    for y in events:\n        x=2\nreturn [0]",
            "for x in events:\n    y=x\nreturn [y]",
            "for x in range(2):\n    y=x\nreturn [0]",
            "for x in events:\n    return [x]",
            "return [1]\nreturn [2]",
        ]
        for src in bad + [
            "def allowed(events):\n" + textwrap.indent(body, "    ") for body in bodies
        ]:
            with self.subTest(src=src), self.assertRaises(ValueError):
                validate(src)

    def test_values(self):
        self.assertIsNone(normalize(None))
        self.assertEqual(normalize([10**50]), [10**50])
        x = [4, -10]
        self.assertEqual(normalize(x), [-10, 4])
        self.assertEqual(x, [4, -10])
        self.assertEqual(normalize((-1, 0)), [-1, 0])
        for value in (1, False, [False], [0, True], [1.0], [], [1, 1], [1, 2, 3], [[0]], "1", {1}):
            with self.assertRaises(ValueError):
                normalize(value)

    def test_semantics(self):
        rows = comparison()
        counts = rows["counts"]
        self.assertEqual(counts["general"]["exact"], 5)
        self.assertEqual(counts["forgetful"]["wrong"], 2)
        self.assertEqual(counts["partial"], counts["points"])
        self.assertEqual(counts["points"]["abstained"], 3)
        self.assertEqual(counts["signed"]["exact"], 5)
        self.assertEqual(counts["missing"]["abstained"], 5)
        for y in rows["predictions"]["forgetful"]:
            self.assertIn(y, ([0], [1]))
        self.assertEqual(rows["predictions"]["forgetful"][:2], rows["truth"][:2])
