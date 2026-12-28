"""Bounded observations only. No inference about which decisions are legitimate."""

import random
from . import online as choice

_SEED = 0


def investigate(panels, grade, budget, mode="adaptive"):
    """Return every attempted pair in order. Only strict acceptance earns feedback."""
    if (
        type(panels) is not list
        or not callable(grade)
        or type(budget) is not int
        or budget < 0
        or type(mode) is not str
        or mode not in ("adaptive", "static", "shuffled")
    ):
        raise ValueError("invalid arguments")
    ids, pairs, menu = set(), [], []
    for i, panel in enumerate(panels):
        if (
            type(panel) is not dict
            or any(type(k) is not str for k in panel)
            or panel.keys() != {"id", "candidates"}
        ):
            raise ValueError("expected only id and candidates")
        p, options = panel["id"], panel["candidates"]
        if (
            type(p) is not str
            or not p.strip()
            or p in ids
            or type(options) is not list
            or not options
            or any(type(c) is not str or not c.strip() for c in options)
            or len(set(options)) != len(options)
        ):
            raise ValueError("invalid panel or duplicate identifiers")
        ids.add(p)
        for c in options:
            menu.append((str(len(pairs)), str(i), 1))
            pairs.append((p, c))
    n = min(budget, len(pairs))
    if not n:
        return []
    if mode == "static":
        random.Random(_SEED).shuffle(menu)
        mode = "fixed"
    history = []

    def observe(key):
        p, c = pairs[int(key)]
        try:
            value = grade(p, c)
        except Exception:
            value = None
        accepted = value if type(value) is bool else None
        history.append(dict(id=p, candidate=c, accepted=accepted))
        return accepted is True

    result = choice.select(menu, observe, mode, budget=n, seed=_SEED)
    if result["status"] != "complete" or len(history) != n:
        raise RuntimeError("selector replay failed")
    return history
