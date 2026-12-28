from itertools import product
import unittest
from conformance.fresh import eligible

ORIGINAL = ["20", "21", "22", "23"]
LABELS = [True, True, False, False]


def panel(data=("0", "1", "2", "3")):
    return [dict(data=x, valid=b) for x, b in zip(data, LABELS, strict=True)]


def comparison():
    # F = absent, O = supplied original, P = generated, bit i flips observed i.
    rows = []
    for locations in product("FOP", repeat=4):
        original = [f"{i}.0" if loc == "O" else ORIGINAL[i] for i, loc in enumerate(locations)]
        proposed = ["31"] + [f"{i}e0" for i, loc in enumerate(locations) if loc == "P"]
        clean = "O" not in locations
        fresh = "F" in locations[:2] and "F" in locations[2:]
        for mask in range(16):
            observed = [label ^ bool(mask & (1 << i)) for i, label in enumerate(LABELS)]
            agreed = observed == LABELS
            rows.append(
                dict(
                    locations="".join(locations),
                    mismatch=mask,
                    roster=clean,
                    agreement=agreed,
                    exclusion_only=mask == 0 and fresh,
                    expected=mask == 0 and fresh and clean,
                    actual=eligible(original, proposed, panel(), observed),
                )
            )
    counts = {
        k: sum(row[k] for row in rows)
        for k in ("roster", "agreement", "exclusion_only", "expected", "actual")
    }
    counts.update(
        total=len(rows),
        errors=sum(row["actual"] != row["expected"] for row in rows),
        agreement_only_on_clean=sum(r["agreement"] and r["roster"] for r in rows),
    )
    return dict(counts=counts, rows=rows)


class Fresh(unittest.TestCase):
    def test_available(self):
        self.assertIs(eligible(ORIGINAL, ["31"], panel(), LABELS), True)
        self.assertIs(eligible(ORIGINAL, ["0", "2", "0.0", "21"], panel(), LABELS), True)
        self.assertIs(eligible(ORIGINAL, ["1"] * 36, panel()[::-1], LABELS[::-1]), True)
        self.assertIs(
            eligible(
                ["[]", "[1]", "[2]", "[3]"], ["[7]"], panel(["[6]", "[7]", "[8]", "[9]"]), LABELS
            ),
            True,
        )

    def test_missing(self):
        for seen in (["31", "0", "1"], ["31", "2", "3"], ["0", "1", "2", "3"]):
            self.assertIs(eligible(ORIGINAL, seen, panel(), LABELS), False)
        self.assertEqual(
            comparison()["counts"],
            dict(
                total=1296,
                roster=256,
                agreement=81,
                exclusion_only=25,
                expected=9,
                actual=9,
                errors=0,
                agreement_only_on_clean=16,
            ),
        )

    def test_aliases(self):
        self.assertIs(eligible(ORIGINAL, ["-0", "1.00e+0"], panel(), LABELS), False)
        self.assertIs(eligible(ORIGINAL, ["30"], panel(["1", "10e-1", "5", "6"]), LABELS), False)
        self.assertIs(eligible(["20", "2e1", "22", "23"], ["30"], panel(), LABELS), False)
        self.assertIs(eligible(ORIGINAL, ["31"], panel(["2e1", "1", "2", "3"]), LABELS), False)
        a, b = "1.000000000000000000001", "1.000000000000000000002"
        self.assertEqual(float(a), float(b))
        self.assertIs(eligible(ORIGINAL, [a], panel([a, b, "2", "3"]), LABELS), True)
        arrays = ["[9]", "[8]", "[7]", "[6]"]
        held = panel(["[0,1]", "[1,0]", "[]", "[2]"])
        self.assertIs(eligible(arrays, ["[ -0, 1 ]"], held, LABELS), True)
        self.assertIs(eligible(arrays, ["[ -0, 1 ]", "[1, 0]"], held, LABELS), False)
        self.assertIs(eligible(arrays, ["[3]"], panel(["[0]", "[-0]", "[]", "[2]"]), LABELS), False)

    def test_contradictions(self):
        for wrong in (
            [],
            LABELS[:3],
            [1, True, False, False],
            [False, True, False, False],
            tuple(LABELS),
        ):
            self.assertIs(eligible(ORIGINAL, ["0"], panel(), wrong), False)
        for bad in (
            [],
            None,
            ["5"] * 37,
            ["NaN"],
            ["1e"],
            ["null"],
            ["true"],
            ["[]"],
            ["{}"],
            [1],
            ['"2"'],
        ):
            self.assertIs(eligible(ORIGINAL, bad, panel(), LABELS), False)
        for bad in ([], ORIGINAL[:3], ORIGINAL + ["32"], tuple(ORIGINAL), [False] + ORIGINAL[1:]):
            self.assertIs(eligible(bad, ["9"], panel(), LABELS), False)
        for bad in (
            [],
            panel()[:3],
            tuple(panel()),
            [None] + panel()[1:],
            *(
                [r] + panel()[1:]
                for r in (
                    {},
                    dict(data="0", valid=1),
                    dict(data="0", valid=True, role=1),
                    dict(data="0", valid=False),
                )
            ),
        ):
            self.assertIs(eligible(ORIGINAL, ["5"], bad, LABELS), False)
        for token in ("[true]", "[1.0]", "[1.5]", "[[]]", "[null]", "[" + "1," * 64 + "1]"):
            self.assertIs(
                eligible(
                    ["[]", "[1]", "[2]", "[3]"],
                    [token],
                    panel(["[6]", "[7]", "[8]", "[9]"]),
                    LABELS,
                ),
                False,
            )
