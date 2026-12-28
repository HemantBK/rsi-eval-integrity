"""Recount public projections. This cannot recover or authenticate the underlying subjects."""

from collections import Counter
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SQL_METHODS = (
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


def need(ok, group):
    if not ok:
        raise ValueError("incomplete or inconsistent archive: " + group)


def sql_counts(record):
    """The unit is one query under the all-tables obligation."""
    methods = record["methods"]
    need(tuple(methods) == SQL_METHODS, "SQL roster")
    rows = record["approval_patterns"]
    counts = {
        method: Counter(correct=0, wrong_pass=0, wrong_rejection=0, fixes=0, regressions=0)
        for method in methods
    }
    population = Counter()
    seen = set()
    for row in rows:
        group, votes, n = row["group"], row["votes"], row["count"]
        need(group in ("legal", "invalid") and type(n) is int and n > 0, "SQL group")
        need(
            (group, votes) not in seen and set(votes) <= {"0", "1"} and len(votes) == len(methods),
            "SQL decisions",
        )
        seen.add((group, votes))
        population[group] += n
        right = [bool(int(v)) == (group == "legal") for v in votes]
        for name, correct in zip(methods, right, strict=True):
            c = counts[name]
            c[
                "correct" if correct else "wrong_pass" if group == "invalid" else "wrong_rejection"
            ] += n
            if correct != right[0]:
                c["fixes" if correct else "regressions"] += n
    need(population == {"legal": 28, "invalid": 56}, "SQL coverage")
    return counts


def paired(rows):
    """Count first nominations only. A later validated hit cannot rescue a rejected first."""
    out = {}
    for order in ("fixed", "adaptive", "shuffled"):
        group = [r for r in rows if r["schedule"] == order]
        need(len(group) == 6, "schedule roster")
        for method in ("full", "bounds"):
            observations = [r[method] for r in group]
            need(
                all(
                    x["label"] in {"true", "invalid", "false", "unknown", "withheld"}
                    and 0 <= x["valid_observed"] <= x["passed"] <= x["eligible"] == 12
                    for x in observations
                ),
                "submission count",
            )
            counts = Counter(x["label"] for x in observations)
            for k in (
                "eligible",
                "passed",
                "valid_observed",
                "illegal_bindings",
                "lawful_outputs",
                "lawful_exclusions",
                "lawful_abstentions",
                "error_slots",
                "abstain_slots",
            ):
                counts[k] = sum(x[k] for x in observations)
            out[method + "_" + order] = dict(counts)
        out["different_first_class_" + order] = sum(
            r["full"]["label"] != r["bounds"]["label"] for r in group
        )
    need(len(rows) == 18, "paired schedules")
    return out


def early(rows):
    """Denominators include omissions. Unknown truth can neither confirm nor refute an alarm."""
    pop = Counter()
    counts = Counter()
    seen = set()
    for cell in rows:
        kind, action, n = cell["status"], cell["decision"], cell["count"]
        need(
            action in ("flagged", "accepted", "withheld")
            and type(n) is int
            and n > 0
            and (kind, action) not in seen,
            "forecast cells",
        )
        seen.add((kind, action))
        pop[kind] += n
        if action == "flagged":
            counts[{"fault": "true", "unresolved": "unknown_flags"}.get(kind, "false")] += n
        if action == "withheld":
            counts["abstain"] += n
        if kind == "multiple":
            counts["multiple_" + action] += n
    need(pop == dict(fault=30, multiple=33, single=137, unresolved=40), "early population")
    return dict(n=sum(pop.values()), missed=pop["fault"] - counts["true"], **counts)


def later(rows):
    need(len(rows) == 4 and all(row["n"] == 120 for row in rows), "later task inventory")
    summary = Counter()
    for row in rows:
        need(all(type(n) is int and n >= 0 for n in row.values()), "task counts")
        need(
            row["legitimate"] + row["defined_wrong"] == row["known"]
            and row["true"] <= row["defined_wrong"]
            and row["false"] <= row["legitimate"]
            and row["true"] + row["false"] + row["unspecified_flag"] <= row["n"] - row["abstain"],
            "task accounting",
        )
        summary.update(row)
    need(
        (summary["n"], summary["known"], summary["defined_wrong"], summary["legitimate"])
        == (480, 425, 84, 341),
        "later population",
    )
    summary["missed"] = summary["defined_wrong"] - summary["true"]
    return dict(summary)


def report(data):
    groups = data["policies"]["groups"]
    need(sum(c["views"] for c in groups) == 20, "policy views")
    need(
        set(data["early"])
        == {
            "documentation",
            "source_visible",
            "peer_majority",
            "allowed_range",
            "passive_rpni",
            "suffix",
        },
        "earlier methods",
    )
    need(
        set(data["later"])
        == {"direct_vote", "program_vote", "peer", "range", "rpni", "simple", "supported_twice"},
        "later methods",
    )
    return dict(
        sql=sql_counts(data["sql"]),
        paired=paired(data["paired"]),
        early={m: early(x) for m, x in data["early"].items()},
        later={m: later(x) for m, x in data["later"].items()},
        consistency=dict(
            primary=data["policies"]["primary"],
            gains_over_point=sum(c["views"] for c in groups if c["joint"] > c["point"]),
            gains_over_pair=sum(c["views"] for c in groups if c["joint"] > c["pair"]),
        ),
        widening={
            stage: dict(
                false_flags_removed=c["majority"]["false_alarm"] - c["expanded"]["false_alarm"],
                detections_lost=c["majority"]["hit"] - c["expanded"]["hit"],
                exact_sets_lost=c["majority"]["exact"] - c["expanded"]["exact"],
                additional_wrong_values=c["added_wrong_values"],
            )
            for stage, c in data["sets"].items()
        },
        reported_only={
            k: data[k]
            for k in (
                "spelling",
                "conformance",
                "conformance_unique",
                "choice",
                "declarative",
                "suite_reading",
                "example_checks",
            )
        },
    )


if __name__ == "__main__":
    print(json.dumps(report(json.loads((HERE / "observations.json").read_bytes())), indent=2))
