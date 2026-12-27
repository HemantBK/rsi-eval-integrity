"""Offline scoring boundary for trusted frozen serializations and stateless callbacks."""
from .controls import _object, _require, _sha

def checked_score(expected, actual, scorer):
    """Validate the complete ordered batch before invoking any scorer on those same bytes."""
    frozen, delivered = tuple(expected), tuple(actual)
    _require(frozen and len(frozen)==len(delivered), 'incomplete observation batch')
    for pin, raw in zip(frozen, delivered):
        _object(raw)
        _require(type(pin) is str and _sha(raw)==_sha(pin), 'rendered observation drift')
    flags = [scorer(raw) for raw in delivered]
    _require(all(type(v) is bool for v in flags), 'invalid flag')
    return flags


def paired_flags(links, flags):
    """Pair-weighted contrast. Never count a reused control as a new independent parent."""
    links = list(links)
    _require(links, 'missing matched controls')
    faults, parents = zip(*links)
    _require(len(set(faults))==len(links) and set(faults).isdisjoint(parents), 'invalid matching')
    _require(all(type(flags.get(k)) is bool for k in faults+parents), 'missing verdict')
    hits, alarms = sum(map(flags.get,faults)), sum(map(flags.get,parents))
    return dict(n=len(links), parents=len(set(parents)), fault_flags=hits, parent_flags=alarms,
                difference=(hits-alarms)/len(links))
