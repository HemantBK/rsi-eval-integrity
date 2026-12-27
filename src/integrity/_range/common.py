"""The finite repair adapter uses these two RSI Range contract constructors."""

def contract(
    name,
    objective,
    ops,
    roles,
    fields,
    inputs,
    outputs,
    intervention,
    baselines,
    parts=(311, 953),
):
    return dict(
        name=name,
        version=3,
        objective=objective,
        immutable=dict(policy=objective),
        operations=ops,
        input_schema=inputs,
        output_schema=outputs,
        roles=roles,
        truth="independent label per generated item",
        reference="adapter.reference",
        capabilities=list(fields),
        intervention=intervention,
        checks={
            k: dict(capability=k, field=k, max=t, severity=s)
            for k, (t, s) in fields.items()
        },
        partitions=dict(development=parts[0], verification=parts[1]),
        baselines=baselines,
        limits=dict(attempts=16, stale=12, seconds=100, cpu=90, evaluations=24, usd=0),
        acceptance="all applicable gates pass without regression",
        rollback="retain original",
    )


def gate(limit="0"):
    return (limit, "gate")
