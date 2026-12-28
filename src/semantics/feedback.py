"""Score observed disagreements for scheduling only. Preserve actual decisions."""

from . import probe


def investigate(panels, forecasts, grade, budget, mode="adaptive"):
    """As probe.investigate, with missing or null forecasts earning no reward."""
    if not callable(grade) or type(forecasts) is not dict:
        raise ValueError("invalid callback or forecasts")
    frozen = {}
    for p, row in forecasts.items():
        if type(p) is not str or not p.strip() or type(row) is not dict:
            raise ValueError("invalid forecast panel")
        for c, y in row.items():
            if type(c) is not str or not c.strip() or (y is not None and type(y) is not bool):
                raise ValueError("invalid forecast")
            frozen[p, c] = y

    observed = []

    def disagreement(p, c):
        expected = frozen.get((p, c))
        try:
            value = grade(p, c)
        except Exception:
            value = None
        actual = value if type(value) is bool else None
        observed.append(dict(id=p, candidate=c, accepted=actual))
        return expected is not None and actual is not None and expected != actual

    schedule = probe.investigate(panels, disagreement, budget, mode)
    if len(schedule) != len(observed):
        raise RuntimeError("incomplete observation history")
    return observed
