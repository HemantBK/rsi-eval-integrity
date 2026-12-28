import copy, unittest
from unittest.mock import patch
from investigator.obligations import extract
from investigator.resample import propose
from investigator.profile import infer

STUB = "def sample(item): ..."


def fit(v, k):
    if k in ("int", "str"):
        return type(v) is (int if k == "int" else str)
    return type(v) is list and all(type(x) is (int if k == "list[int]" else str) for x in v)


def parse(docs, src=STUB, f=fit):
    observed = extract(src, docs)
    return infer(src, observed["examples"], observed["rejected"], f)


def row(x, n, want=None):
    return dict(args=[x], kwargs={}, expected=want, line=n)


def control():
    docs = '>>> sample("hH")\n0\n\n>>> sample("vV")\n0'
    evidence = extract(STUB, docs)
    result = infer(STUB, evidence["examples"], evidence["rejected"], fit)
    inputs = [r["args"][0] for r in evidence["examples"]]
    direct = propose(inputs, 13, 6)
    gated = propose(inputs, 13, 6) if result else []

    def narrow(s):
        return len(s) == 2 and s[0].islower() and s[1] == s[0].upper()

    return dict(
        result=result,
        observed=inputs,
        direct=direct,
        gated=gated,
        observed_valid=sum(map(narrow, inputs)),
        narrow_valid=sum(map(narrow, gated)),
        broad_valid=sum(type(x) is str and len(x) == 2 for x in gated),
    )


class ProfileTests(unittest.TestCase):
    def test_profile(self):
        for kind, x, y in [
            ("int", -7, 1),
            ("str", "r", "t"),
            ("list[int]", [], [4]),
            ("list[str]", ["ab"], ["yz"]),
        ]:
            docs = f"Info\n\n>>> sample({x!r})\nNone\n\nassert sample(item={y!r}) == 1\nassert sample({x!r}) == None"
            self.assertEqual(
                parse(docs), dict(name="sample", param="item", kind=kind, lines=[3, 6, 7])
            )
        records = [row(i, i + 1) for i in range(8)]
        before = copy.deepcopy(records)
        self.assertEqual(
            infer("def sample(item, /): pass", records, [], fit),
            dict(name="sample", param="item", kind="int", lines=list(range(1, 9))),
        )
        self.assertEqual(records, before)
        self.assertIsNone(infer(STUB, records + [row(8, 9)], [], fit))

    def test_ambiguity(self):
        for a, b in [
            (True, 2),
            ([True], [1]),
            ([], []),
            ([], ["a", 4]),
            (1, "3"),
            ([3], ["k"]),
            ([[]], []),
            (None, False),
            (1, 1),
        ]:
            self.assertIsNone(infer(STUB, [row(a, 1), row(b, 2)], [], fit))
        for f in (
            lambda x, k: True,
            lambda x, k: False,
            lambda x, k: 1,
            lambda x, k: isinstance(x, int) and k == "int",
            lambda x, k: 1 / 0,
        ):
            self.assertIsNone(infer(STUB, [row(True, 1), row(2, 2)], [], f))
        for f in (lambda x, k: True, lambda x, k: False, lambda x, k: 1, lambda x, k: 1 / 0):
            self.assertIsNone(infer(STUB, [row(1, 1), row(2, 2)], [], f))

    def test_boundary(self):
        ok = [row(0, 1, True), row(1, 2)]
        bad = [
            "def sample(item=2): pass",
            "def sample(item:int): ...",
            "def sample(item) -> bool: ...",
            "async def sample(item): pass",
            "def sample(*,item): ...",
            "def sample(*item): pass",
            "def sample(item, **opts): ...",
            "def sample(item): trigger()",
            "def _sample(item): ...",
            "def sample[T](item): pass",
            "@trap\n" + STUB,
            STUB + "\ntrigger()",
            STUB + "\n" + STUB,
            "def sample(item): pass; ...",
            "def sample(item):\n    # type: (int) -> int\n    pass",
            "bad syntax",
            None,
        ]
        with patch("builtins.eval") as ev, patch("builtins.exec") as run:
            for src in bad:
                self.assertIsNone(infer(src, ok, [], fit))
            ev.assert_not_called()
            run.assert_not_called()
        for extra in [
            row(0, 3, 1),
            row(2, True),
            row(3, -2),
            row(2, 2),
            row(4, 0),
            dict(row(2, 3), args=[]),
            dict(row(2, 3), kwargs={"item": 2}),
            dict(row(2, 3), args=[], kwargs={"wrong": 1}),
            row(4, 3, float("nan")),
            dict(row(2, 3), notes="extra"),
            {"args": [2], "kwargs": {}, "line": 3},
        ]:
            self.assertIsNone(infer(STUB, ok + [extra], [], fit))
        self.assertIsNone(
            infer(
                "def sample(item,/): ...",
                ok + [dict(row(2, 3), args=[], kwargs={"item": 2})],
                [],
                fit,
            )
        )
        for evidence in ([], ok[:1], None, tuple(ok)):
            self.assertIsNone(infer(STUB, evidence, [], fit))
        for rejected in (["unsupported"], None, ()):
            self.assertIsNone(infer(STUB, ok, rejected, fit))
        docs = "assert sample(3)==4\nassert sample(5)==6\nassert sample(7)==2\nassert sample(item=7)==1"
        self.assertIsNone(parse(docs))

    def test_control(self):
        c = control()
        self.assertEqual(c["result"]["kind"], "str")
        self.assertEqual(c["observed_valid"], 2)
        self.assertEqual(c["direct"], c["gated"])
        self.assertEqual(len(set(c["gated"])), 6)
        self.assertEqual((c["broad_valid"], c["narrow_valid"]), (6, 0))
        self.assertEqual(len(propose([9, 11], 13, 6)), 1)
        self.assertIsNone(infer(STUB, [row(9, 1), row(11, 2)], [], lambda v, k: False))
