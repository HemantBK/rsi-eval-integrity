"""Compare ordinary and extended scoring on identical original queries."""

from . import tables as i
from . import relation as r
from .relation import need

ARM = (
    "original",
    "example_contract",
    "fixed_grader",
    "random_grader",
    "reference_grader",
    "fixed",
    "random",
    "reference",
    "static",
    "selected",
)


def observe(step, task, plan, probe, facts, restore=False):
    answer = {}
    for method in i.OPTIONS:
        q = i.card(plan, probe, method)
        known = facts[method]
        row = step(q, task["reference"])
        need(
            row["candidate"] == known["candidate"] and row["reference"] == known["gold"],
            "forecast drift",
        )
        need(row["sql"] == [task["reference"], r.speak(q, True)], "unexpected SQL")
        need(type(row["grade"]) is bool, "nonboolean response")
        answer[method] = dict(
            grade=row["grade"], contract=known["predictions"]["contract"], db=row["db"]
        )
        if method == "example":
            original = row
    if restore:
        original2 = step(i.card(plan, probe, "example"), task["reference"])
        need(all(original[k] == original2[k] for k in original if k != "n"), "restoration mismatch")
    return answer


def decisions(plan, probe, a):
    old = a["example"]
    raw = {
        "original": old["grade"],
        "example_contract": old["contract"],
        "static": i.law(plan["keys"], probe["candidate"], probe["distinct"]),
    }
    for method in i.OPTIONS[1:]:
        raw[method + "_grader"] = old["grade"] and a[method]["grade"]
        raw[method] = old["contract"] and a[method]["contract"]
    return raw


def investigate(tasks, plans, forecasts, step):
    all_cases = []
    discoveries = []
    for j, (task, plan, hyp) in enumerate(zip(tasks, plans, forecasts, strict=True)):
        need(len(plan["probes"]) == len(hyp) == 3, "distinct design budget")
        for k, (probe, facts) in enumerate(zip(plan["probes"], hyp, strict=True)):
            a = observe(step, task, plan, probe, facts)
            d = decisions(plan, probe, a)
            new_escape = d["original"] and d["example_contract"] and not d["fixed"]
            error = d["original"] != d["static"]
            if new_escape or error:
                discoveries.append([j, k])
            all_cases.append(
                dict(
                    task=j,
                    probe=k,
                    observations=a,
                    result=d,
                    missed_by_finite_example=new_escape,
                    error=error,
                )
            )
    # No change merely because a new diagnostic exists.
    return dict(
        cases=all_cases, witnesses=discoveries, chosen="fixed" if discoveries else "original"
    )


def forecast(tasks, plans, bank):
    out = []
    previous = set()
    seen = set()
    for plan in plans:
        for table in plan["tables"].values():
            previous.add(r.key(sorted(table)))
    need(set(bank) == set(str(i) for i in range(len(tasks) * 6)), "submission census")
    for u in range(len(bank)):
        j = u // 6
        b = bank[str(u)]
        need(
            set(b) == {"candidate", "valid", "test"} and type(b["valid"]) is bool,
            "unknown submission",
        )
        keys, distinct = i.read(b["candidate"], len(tasks[j]["columns"]), True)
        probe = dict(candidate=keys, distinct=distinct)
        plan = plans[j]
        q = dict(rows=b["test"], order=plan["keys"], **probe)
        need(r.same(r.speak(q, True), b["candidate"]), "unsupported candidate")
        table = r.key(sorted(q["rows"]))
        need(table not in previous and table not in seen, "duplicate or exposed verification table")
        seen.add(table)
        out.append(dict(probe=probe, known=i.expected(plan, probe), check=r.reference(q)))
    return out


def verify(tasks, plans, record, bank, obligations, step):
    matrix = {method: {} for method in ARM}
    rows = []
    for u, item in enumerate(obligations):
        j = u // 6
        b = bank[str(u)]
        task, plan, probe = tasks[j], plans[j], item["probe"]
        a = observe(step, task, plan, probe, item["known"], True)
        control = dict(rows=b["test"], order=plan["keys"], **probe)
        test = step(control, task["reference"])
        known = item["check"]
        need(
            test["candidate"] == known["candidate"] and test["reference"] == known["gold"],
            "control drift",
        )
        need(test["db"] not in {k["db"] for k in a.values()}, "nonindependent database")
        y = b["valid"]
        d = decisions(plan, probe, a)
        need(known["predictions"]["contract"] == d["static"] == y, "conflicting adjudication")
        d["selected"] = d[record["chosen"]]
        for name in ARM:
            need(type(d[name]) is bool, "invalid decision")
            matrix[name][str(u)] = d[name] == y
        rows.append(
            dict(
                task=j,
                truth=y,
                seen=probe in plan["probes"],
                results=d,
                control_grade=test["grade"],
            )
        )

    def stats(method):
        old = [row["results"]["original"] for row in rows]
        res = [row["results"][method] for row in rows]
        labels = [row["truth"] for row in rows]
        return dict(
            n=len(rows),
            accepted=sum(res),
            correct=sum(matrix[method].values()),
            false_accept=sum(y and not t for y, t in zip(res, labels, strict=True)),
            false_reject=sum(t and not y for y, t in zip(res, labels, strict=True)),
            fixes=sum(t != v and y == t for t, v, y in zip(labels, old, res, strict=True)),
            regressions=sum(t == v and y != t for t, v, y in zip(labels, old, res, strict=True)),
        )

    return matrix, dict(
        cases=rows,
        legal=sum(x["truth"] for x in rows),
        overlap=sum(x["seen"] for x in rows),
        stats={k: stats(k) for k in ARM},
        controls_wrong=sum(x["control_grade"] != x["truth"] for x in rows),
        policy=record["chosen"],
        restored=len(rows),
    )


def acceptance(record, info):
    n = len(info["cases"])
    counts = info["stats"]
    chosen = counts["selected"]
    return dict(
        controls=0 < info["legal"] < n
        and counts["original"]["correct"] < n
        and any(r["truth"] and not r["results"]["fixed_grader"] for r in info["cases"]),
        eligible=all(counts[k]["n"] == n for k in ARM) and info["restored"] == n,
        active=bool(record["witnesses"])
        and info["policy"] == "fixed"
        and any(x["missed_by_finite_example"] for x in record["cases"]),
        repair=chosen["correct"] == n and chosen["fixes"] > 0 and chosen["regressions"] == 0,
    )
