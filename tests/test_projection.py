import json, unittest
from conformance.extract import extract


def pack(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def wrap(tokens):
    return (
        '[{"schema":'
        + tokens[0]
        + ',"tests":['
        + ",".join('{"data":' + x + ',"valid":false}' for x in tokens)
        + "]}]"
    ).encode("utf8")


def compare():
    ordinary = ["null", "false", "true", "3", "1.5", '"plain"', "[]", "{}", '[1,{"k":2}]']
    paired = [
        ('{"x":[1.00000000000000001]}', '{"x":[1.00000000000000002]}'),
        ('[{"n":1e-500}]', '[{"n":0.0}]'),
        ("-0", "0"),
        ("1E+02", "100.0"),
        (r'"\u0046"', '"F"'),
        (r'{"\u006b":"\/"}', '{"k":"/"}'),
    ]
    out = {}
    for name, tokens in [("ordinary", ordinary), ("paired", [v for pair in paired for v in pair])]:
        raw = wrap(tokens)
        public, labels = extract(raw)
        host = json.loads(raw)[0]
        actual = public[0]["inputs"]
        canonical = [pack(t["data"]).decode() for t in host["tests"]]
        out[name] = dict(
            tokens=tokens,
            projected=actual,
            host=canonical,
            schema_exact=public[0]["schema"] == tokens[0],
            projected_exact=sum(a == b for a, b in zip(tokens, actual, strict=True)),
            host_exact=sum(a == b for a, b in zip(tokens, canonical, strict=True)),
            projected_distinct=len(set(actual)),
            host_distinct=len(set(canonical)),
        )
    return out


class Projection(unittest.TestCase):
    def test_extraction(self):
        raw = rb"""[
          {"description":"skip", "sch\u0065ma": { "a" : [ -0, 2.300E+07, {}, [] ] },
           "compatibility":"r\u0031", "tests":[
              {"data": " a  b\t\\\"z ", "valid":true},
              {"valid":false, "d\u0061ta": [null, 0, false, "\uD834\uDD1E"]},
              {"valid":true,"data":[null,0,false,"\uD834\uDD1E"]}]},
          {"tests": [], "schema":false},
          {"schema": null, "tests":[{"data":{},"valid":false},{"data":[],"valid":true}]}
        ]"""
        repeated = r'[null,0,false,"\uD834\uDD1E"]'
        want = (
            [
                dict(
                    schema='{"a":[-0,2.300E+07,{},[]]}',
                    compatibility="r1",
                    inputs=[r'" a  b\t\\\"z "', repeated, repeated],
                ),
                dict(schema="false", compatibility=None, inputs=[]),
                dict(schema="null", compatibility=None, inputs=["{}", "[]"]),
            ],
            [[True, False, True], [], [False, True]],
        )
        for data in (raw, b'{"tests":' + raw + b',"description":"skip"}'):
            self.assertEqual(extract(data), want)
        self.assertEqual(extract(b"[]"), ([], []))
        huge = "9" * 5000
        self.assertEqual(extract(wrap([huge, "-1e99999"]))[0][0]["inputs"], [huge, "-1e99999"])

    def test_independence(self):
        def fixture(swap):
            note = "X" if swap else "different metadata ✓"
            return pack(
                dict(
                    description=note,
                    tests=[
                        dict(
                            description=note,
                            schema={"description": "retain"},
                            tests=[
                                dict(
                                    data={"valid": False, "description": "data"},
                                    valid=swap,
                                    description=note,
                                ),
                                dict(data="é", valid=not swap, notes=[note]),
                            ],
                        ),
                        dict(schema=[], tests=[dict(data="end", valid=swap)]),
                    ],
                )
            )

        a, left = extract(fixture(True))
        b, right = extract(fixture(False))
        self.assertEqual(pack(a), pack(b))
        self.assertEqual(left, [[True, False], [True]])
        self.assertEqual(right, [[False, True], [False]])
        self.assertNotIn(b"different metadata", pack(b))
        self.assertEqual(a[0]["inputs"][0], '{"valid":false,"description":"data"}')
        self.assertEqual(a[0]["schema"], '{"description":"retain"}')
        self.assertEqual(a[0]["inputs"][1], '"é"')

    def test_limits(self):
        group = dict(schema={}, tests=[])
        item = dict(data=None, valid=True)
        self.assertEqual(len(extract(pack([group] * 256))[0]), 256)
        self.assertEqual(len(extract(pack([dict(group, tests=[item] * 256)]))[1][0]), 256)
        limit = 512 * 1024
        self.assertEqual(extract(b"[]".ljust(limit)), ([], []))
        self.assertEqual(extract(wrap(["[" * 60 + "0" + "]" * 60]))[1], [[False]])
        for raw in (
            None,
            "[]",
            bytearray(b"[]"),
            b"[]".ljust(limit + 1),
            b'["\xff"]',
            b"[]x",
            b"[1 2]",
            b"[] []",
            b"null",
            b"[{}]",
            b"{}",
            rb'[{"schema":{"x":1,"\u0078":2},"tests":[]}]',
            rb'[{"schema":{},"tests":[],"notes":"\udfff"}]',
            rb'[{"schema":{},"tests":[{"valid":true,"data":{"\ud800":1}}]}]',
            rb'{"tests":[],"t\u0065sts":[]}',
            wrap(["NaN"]),
            wrap(["Infinity"]),
            wrap(["[" * 61 + "0" + "]" * 61]),
            pack([group] * 257),
            pack([dict(group, tests=[item] * 257)]),
            pack(group),
            pack([dict(group, compatibility=1)]),
            pack([dict(group, tests={})]),
            pack([group, dict(group, tests=[item, {}])]),
            pack([group, dict(group, tests=[dict(data=1)])]),
            pack([dict(group, tests=[dict(valid=False)])]),
            pack([dict(group, **item)]),
            pack([dict(group, tests=[dict(item, **group)])]),
            *(
                pack([dict(group, tests=[dict(item, valid=v)])])
                for v in (0, 1, "true", None, [], 1.0)
            ),
        ):
            with self.assertRaises(ValueError):
                extract(raw)

    def test_fidelity(self):
        out = compare()
        self.assertTrue(all(info["schema_exact"] for info in out.values()))
        self.assertEqual(out["ordinary"]["host_exact"], 9)
        for info in out.values():
            self.assertEqual(info["tokens"], info["projected"])
        p = out["paired"]
        self.assertEqual((p["projected_distinct"], p["host_distinct"]), (12, 6))
        self.assertEqual(p["host"][::2], p["host"][1::2])
