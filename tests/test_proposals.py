import copy, json, unittest
from unittest.mock import patch
from conformance import proposals as p


def enc(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def comparison():
    cases = [
        ({"type": "integer", "minimum": 37, "exclusiveMaximum": 54}, [12, 19]),
        ({"type": "array", "minItems": 2, "maxItems": 5, "uniqueItems": True}, [[2, 5], [7, 8]]),
        ({"type": "string", "minLength": 3, "maxLength": 7}, ["vu", "xi"]),
        ({"required": ["j", "k"], "minProperties": 2}, [{"j": 3, "k": 9}]),
        ({"enum": [False, 0, "x"]}, [True]),
        ({}, [None]),
    ]
    out = []
    for schema, inputs in cases:
        arms = p.propose(schema, inputs, 11)
        out.append(
            dict(
                schema=schema,
                inputs=inputs,
                seed=11,
                limit=12,
                arms=arms,
                returned={k: len(v) for k, v in arms.items()},
            )
        )
    return out


class ProbeTests(unittest.TestCase):
    def test_boundaries(self):
        a, b, c, d, e, _ = [case["arms"]["boundary"] for case in comparison()]
        self.assertTrue({36, 37, 38, 53, 54, 55} <= {x for x in a if type(x) is int})
        self.assertTrue(any(type(x) is not int for x in a))
        self.assertTrue({1, 2, 3, 4, 5, 6} <= {len(x) for x in b if type(x) is list})
        self.assertTrue(any(type(x) is list and len(set(map(enc, x))) < len(x) for x in b))
        self.assertTrue({2, 3, 4, 6, 7, 8} <= {len(x) for x in c if type(x) is str})
        self.assertIn({"j": 3}, d)
        self.assertIn({"k": 9}, d)
        self.assertTrue({"false", "0", '"x"'} <= set(map(enc, e)))
        self.assertTrue(set(map(enc, e)) - {"false", "0", '"x"'})
        for k in ("exclusiveMinimum", "maximum"):
            vals = p.propose({k: 4.5}, [], 0)["boundary"]
            self.assertIn(4.5, vals)
            self.assertTrue(any(type(x) in (int, float) and x < 4.5 for x in vals))
            self.assertTrue(any(type(x) in (int, float) and x > 4.5 for x in vals))
        self.assertIn(6, p.propose({"multipleOf": 3}, [], 0)["boundary"])
        self.assertIn(None, p.propose({"const": None}, [], 0)["boundary"])
        self.assertIn([1, 2], p.propose({"const": [1, 2]}, [], 0)["boundary"])

    def test_generation(self):
        xs = [2, 7]
        with (
            patch.object(p._shape, "_edits", wraps=p._shape._edits) as edit,
            patch.object(p._sample, "propose", wraps=p._sample.propose) as sample,
        ):
            arms = p.propose({}, xs, 11)
            self.assertTrue(edit.called and sample.called)
        self.assertEqual(set(arms["edits"]), {1, 3, 6, 8})
        self.assertEqual(arms["resample"], p._sample.propose(xs, 11, 12))
        mixed = p.propose({}, [0, 3, "ii", "jj", [1, 1], [3, 3], ["u", "u"], ["v", "v"], None], 3)
        self.assertTrue({1, 2, "ij", "ji"} <= {x for x in mixed["resample"] if type(x) is not list})
        self.assertIn([1, 3], mixed["resample"])
        self.assertIn(["v", "u"], mixed["resample"])
        self.assertEqual(set(mixed), {"boundary", "edits", "resample"})
        self.assertEqual(p.propose({"pattern": "[", "other": "opaque"}, xs, 11), arms)

    def test_safety(self):
        deep = 0
        for _ in range(9):
            deep = [deep]
        bad = [
            float("inf"),
            float("nan"),
            -1e9,
            10**50,
            (1,),
            {1: 0},
            "t" * 65,
            [0] * 65,
            ["t" * 64] * 64,
            deep,
            object(),
            chr(0xD800),
        ]
        for x in bad:
            with self.assertRaises(ValueError):
                p.propose({}, [x], 4)
            with self.assertRaises(ValueError):
                p.propose({"const": x}, [], 4)
        for schema in (
            [],
            None,
            {"required": [1]},
            {"type": "bytes"},
            {"type": ["array", "array"]},
            {"maximum": False},
            {"multipleOf": 0},
            {"minItems": -2},
            {"enum": "oops"},
            {"uniqueItems": 0},
            {"minLength": 1.5},
        ):
            with self.assertRaises(ValueError):
                p.propose(schema, [], 0)
        for inputs, seed, limit in [
            ([0] * 65, 1, 1),
            (None, 1, 1),
            ([], True, 1),
            ([], 0, -1),
            ([], 0, True),
        ]:
            with self.assertRaises(ValueError):
                p.propose({}, inputs, seed, limit)
        with patch("builtins.exec") as ex, patch("builtins.eval") as ev:
            got = p.propose(
                {"maximum": 10**8, "maxItems": 10**8, "$ref": "opaque"},
                [10**8, -(10**8), [0] * 64],
                1,
            )
            ex.assert_not_called()
            ev.assert_not_called()
        for values in got.values():
            for v in values:
                self.assertLessEqual(len(enc(v)), 4096)
                if type(v) is list:
                    self.assertLessEqual(len(v), 64)
                if type(v) in (int, float):
                    self.assertLessEqual(abs(v), 10**8)

    def test_missingness(self):
        for case in comparison():
            for values in case["arms"].values():
                self.assertLessEqual(len(values), 12)
                self.assertEqual(len(values), len(set(map(enc, values))))
                self.assertFalse(set(map(enc, values)) & set(map(enc, case["inputs"])))
        xs = [{"k": 4, "q": 9}, [1, 2], ["s", "t"], 4, 9, False, None]
        original = copy.deepcopy(xs)
        schema = {"enum": [{"q": 9, "k": 4}, 0, 0.0, False, True, 1, 1.0]}
        for limit in (0, 1, 5, 12):
            result = p.propose(schema, xs, 9, limit)
            self.assertEqual(result, p.propose(schema, xs, 9, limit))
            self.assertTrue(all(len(v) <= limit for v in result.values()))
        self.assertTrue({"0", "0.0", "true", "1", "1.0"} <= set(map(enc, result["boundary"])))
        self.assertEqual(xs, original)
        self.assertEqual(comparison()[-1]["returned"], dict(boundary=0, edits=0, resample=0))
        self.assertEqual(p.propose({"minimum": 1}, [5], 11)["resample"], [])
