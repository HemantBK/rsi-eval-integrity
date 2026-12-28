"""Bounded callback adapter for the unchanged offline RSI controls."""

from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

_PATH = Path(__file__).resolve().parents[1] / "integrity/controls.py"
if (
    sha256(_PATH.read_bytes()).hexdigest()
    != "55ce2b914777fd7677ffe2e9d84dab926e4a4edda58995e1c8048dbf6a1ae90c"
):
    raise ImportError("controls pin mismatch")
_spec = spec_from_file_location("rsi_controls", _PATH)
controls = module_from_spec(_spec)
_spec.loader.exec_module(controls)


def select(menu, evaluate, method, *, budget, seed):
    if (
        type(menu) not in (tuple, list)
        or not callable(evaluate)
        or type(method) is not str
        or type(budget) is not int
        or not 0 < budget <= len(menu)
        or any(type(row) not in (tuple, list) or len(row) != 3 for row in menu)
    ):
        raise ValueError("invalid callback, menu or budget")
    rows = tuple(tuple(row) for row in menu)
    past, history = {}, []

    def finish(status, reason, failed_case=None):
        return dict(
            method=method,
            seed=seed,
            budget=budget,
            cases=list(past),
            hits=sum(past.values()),
            history=history,
            calls=len(history) + int(failed_case is not None),
            status=status,
            reason=reason,
            failed_case=failed_case,
        )

    def action(fill):
        table = {k: past.get(k, fill) for k, _, _ in rows}
        result = controls.select(rows, table, method, budget=len(past) + 1, seed=seed)
        last = result["history"][-1]
        key = last["case"]
        if (
            result["history"][:-1] != history
            or result["cases"] != [*past, key]
            or key not in table
            or key in past
        ):
            return None
        return key, last["feedback"]

    for _ in range(budget):
        step = action(False)
        if step is None or step != action(True):
            return finish("halted", "noncausal replay")
        key, feedback = step
        try:
            bit = evaluate(key)
        except Exception:
            return finish("halted", "exception", key)
        if type(bit) is not bool:
            return finish("halted", "invalid verdict", key)
        past[key] = bit
        history.append(dict(case=key, feedback=feedback, observed=bit))
    return finish("complete", "budget reached")
