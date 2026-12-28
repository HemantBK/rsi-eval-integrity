"""Frozen, finite checks. Only a later independent judgement can support an accusation."""

import json
from .predicates import hold


def permits(row, y):
    if not row["issued"]:
        return None
    if row.get("check", "exact") == "exact":
        return json.dumps(y, sort_keys=True, allow_nan=False) == json.dumps(
            row["y"], sort_keys=True, allow_nan=False
        )
    if row["check"] != "relation" or not row["rules"]:
        raise ValueError("unknown predicate")
    votes = [hold(q, row["x"], y) for q in row["rules"]]
    if any(x is None for x in votes):
        return None
    return all(votes)


def visible(row, arm):
    if not row["issued"]:
        return False
    if row["origin"] == "docs":
        return True
    if arm == "examples" or (arm == "exact" and row["check"] == "relation"):
        return False
    return (arm if arm in ("typed", "observed") else "mixed") in row["pools"]
