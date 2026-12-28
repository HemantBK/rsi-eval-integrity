"""Deletion-only replay selection for a trusted, deterministic four-status probe."""

from itertools import combinations


def _shorter(word, floor, limit):
    return dict.fromkeys(part for n in range(floor, limit) for part in combinations(word, n))


def shrink(word, probe, budget, *, mode="shortest", min_length=1):
    """Count the original. Certify length only within this word's deletion domain."""
    if not (
        type(word) is tuple
        and all(type(x) is int for x in word)
        and callable(probe)
        and type(budget) is int
        and budget >= 0
        and type(min_length) is int
        and 0 <= min_length <= len(word) <= 12
        and type(mode) is str
        and mode in ("shortest", "greedy")
    ):
        raise ValueError("invalid trace, length, budget, mode or probe")
    seen, attempts = {}, []
    stopped = None

    def ask(w):
        nonlocal stopped
        if w in seen:
            return seen[w]
        if len(attempts) >= budget:
            stopped = "budget"
            return None
        entry = {"word": w}
        attempts.append(entry)
        try:
            value = probe(w)
            if type(value) is not str or value not in ("flag", "pass", "invalid", "unknown"):
                entry["error"] = "malformed response"
        except Exception as exc:
            entry["error"] = type(exc).__name__
        if "error" in entry:
            stopped = "probe failure"
            value = "unknown"
        seen[w] = entry["status"] = value
        return value

    start = ask(word)
    best = None
    if start == "flag":
        best = word
        if mode == "shortest":
            for w in _shorter(word, min_length, len(word)):
                if ask(w) == "flag":
                    best = w
                    break
                if stopped:
                    break
        else:
            while len(best) > min_length and not stopped:
                for i in range(len(best)):
                    w = best[:i] + best[i + 1 :]
                    if ask(w) == "flag":
                        best = w
                        break
                    if stopped:
                        break
                else:
                    break
    shorter = _shorter(word, min_length, len(best)) if best is not None else {}
    missing = sum(w not in seen for w in shorter)
    unclear = sum(seen.get(w) == "unknown" for w in shorter)
    certified = (
        best is not None
        and not stopped
        and all(seen.get(w) in ("pass", "invalid") for w in shorter)
    )
    status = {"pass": "NOT_REPRODUCED", "invalid": "INELIGIBLE"}.get(start, "INCONCLUSIVE")
    if certified:
        status = "MINIMUM_LENGTH"
    return dict(
        status=status,
        best=best,
        certified=certified,
        calls=len(attempts),
        attempts=attempts,
        stopped=stopped,
        shorter=len(shorter),
        missing_shorter=missing,
        unknown_shorter=unclear,
    )
