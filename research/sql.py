# /// script
# requires-python = ">=3.11"
# dependencies = ["sqlparse==0.6.1", "tqdm==4.70.2"]
# ///
"""Run the upstream evaluator on public controls, then check the finite grammar."""

import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
VENDOR = HERE / "sql_vendor"
sys.path[:0] = [str(HERE.parent / "src"), str(VENDOR)]

from relational import finite, forms, relation, tables


def evaluator():
    pins = {
        "exec_eval.py": "29d034db28904490c28037537a14fbb0150b6e86cef0049076c0511d6b6b77f7",
        "parse.py": "ef04211a6e1c1e142571157f5c1999613e3451084c044083b2de1977f1f622c5",
    }
    for name, expected in pins.items():
        source = VENDOR / name
        if source.is_symlink() or hashlib.sha256(source.read_bytes()).hexdigest() != expected:
            raise ValueError("upstream source changed")
    import exec_eval
    import parse

    for module in (exec_eval, parse):
        if Path(module.__file__).resolve() != VENDOR / (module.__name__ + ".py"):
            raise ImportError("wrong upstream module")
    return exec_eval.eval_exec_match


def panel(rows, evaluate):
    """Replay the two earlier post-hoc controls. Never run user-supplied SQL."""
    base = "SELECT p, q FROM items ORDER BY p ASC"
    reverse = base.replace("ASC", "DESC")
    twin = base.replace("ORDER BY", "ORDER  BY")
    comment = base.replace("ORDER BY", "ORDER /* gap */ BY")
    card = dict(rows=rows, order=[1], candidate=[1, 2], distinct=True)
    distinct = relation.speak(card, True)
    references = (base, twin, comment, base)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "table.sqlite"
        db = sqlite3.connect(path)
        try:
            relation.populate(db, card)

            def output(sql):
                return list(db.execute(sql))

            variants = forms.propose(base, 31)
            if not variants:
                raise ValueError("no generated surface forms")
            for variant in (*references, *(s for _, s in variants)):
                if output(variant) != output(base) or output("EXPLAIN " + variant) != output(
                    "EXPLAIN " + base
                ):
                    raise ValueError("SQLite did not preserve the reference")
            for control in ("SELECT 'a  b'", "SELECT p FROM items -- explanation\nORDER BY p ASC"):
                if output(control) == output(" ".join(control.split())):
                    raise ValueError("expected unsafe whitespace normalization")
            if relation.same(base, comment):
                raise ValueError("comment incorrectly admitted to restricted grammar")
            ordered = relation.judgments(card, output(reverse))["contract"]
            preserved = relation.judgments(card, output(distinct))["contract"]
        finally:
            db.close()

        def call(candidate, reference):
            if list(Path(tmp).iterdir()) != [path]:
                raise ValueError("one database required")
            return evaluate(str(path), candidate, reference, False, True, False)

        grades = [call(reverse, ref) for ref in references]
        grade = call(distinct, base)
    return dict(
        rows=rows,
        reference=base,
        candidate=reverse,
        reference_forms=references,
        reversal_grades=grades,
        reverse_meets_contract=ordered,
        distinct_grade=grade,
        distinct_meets_contract=preserved,
    )


def outside_grammar():
    """A finite table suite cannot certify arbitrary predicates."""
    query = "SELECT p, q FROM items WHERE p<>25 ORDER BY p ASC, q ASC"
    try:
        tables.read(query, 2, True)
    except ValueError:
        pass
    else:
        raise ValueError("unsupported filter parsed")
    agreements = []
    for table in ([[4, 4], [3, 8], [7, 9]], tables.fixed(2), [[25, 0], [1, 0], [2, 0]]):
        q = dict(rows=table, order=[1, 2], candidate=[1, 2], distinct=False)
        db = sqlite3.connect(":memory:")
        try:
            relation.populate(db, q)
            agreements.append(relation.rowset(db, query) == relation.rowset(db, relation.speak(q)))
        finally:
            db.close()
    return agreements


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--finite", action="store_true", help="Also run all signed-order pairs in SQLite"
    )
    args = cli.parse_args()
    evaluate = evaluator()
    table = [[3, 8], [2, 7], [1, 6]]
    results = [panel(rows, evaluate) for rows in (table, table + [[2, 7]])]
    out = dict(
        sqlite=sqlite3.sqlite_version,
        upstream_calls=10,
        controls=results,
        filter_agrees=outside_grammar(),
    )
    print(json.dumps(out, indent=2))
    if (
        any(s["reversal_grades"] != [0, 1, 1, 0] or s["reverse_meets_contract"] for s in results)
        or [(s["distinct_grade"], s["distinct_meets_contract"]) for s in results]
        != [(1, True), (0, False)]
        or out["filter_agrees"] != [True, True, False]
    ):
        raise SystemExit("control differs from the archived observation")
    if args.finite:
        result = finite.counts()
        print(json.dumps(result, indent=2))
        previous = json.loads((HERE / "finite.json").read_bytes())
        for key in ("population", "methods"):
            if result[key] != previous[key]:
                raise SystemExit("finite enumeration changed")


if __name__ == "__main__":
    main()
