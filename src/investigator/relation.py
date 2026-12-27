"""Conditional equality diagnostic for trusted deterministic Python functions."""


def check(fn=None, args=None, *, relation=None, basis=None, transform=None, valid=None):
    """Check a caller-documented 'equal' transformation without reference scores.

    args and transform(args) are nonempty tuples of plain int, bool or str.
    valid(tuple) must affirm each call's domain with True. Callbacks are trusted,
    pure and local. Neither predicate nor transform may query fn or use labels.
    fn(*args) must return one common exact scalar type from the same three types.
    Returns status, reason and attempted evaluator calls (at most four).
    A violation concerns the pair. Consistency cannot establish correctness.
    """
    calls = 0

    def result(reason, status='abstain'):
        return dict(status=status, reason=reason, calls=calls)

    def supported(x):
        return (type(x) is tuple and bool(x)
                and all(type(v) in (int, bool, str) for v in x))

    if (type(relation) is not str or relation != 'equal'
            or type(basis) is not str or not basis.strip()
            or not all(map(callable, (fn, transform, valid)))):
        return result('Missing or unsupported contract')
    try:
        if not supported(args) or valid(args) is not True:
            return result('Unsupported original call')
        other = transform(args)
        if not supported(other) or other == args or valid(other) is not True:
            return result('Unsupported or indistinguishable transformed call')
        repeat = transform(args)
        if (not supported(repeat) or repeat != other or tuple(map(type, repeat)) != tuple(map(type, other))
                or valid(other) is not True or valid(args) is not True):
            return result('Unstable transformation or validity predicate')
        values = []
        for inputs in (args, other, other, args):
            calls += 1
            value = fn(*inputs)
            if type(value) not in (int, bool, str) or (values and type(value) is not type(values[0])):
                return result('Ambiguous comparison')
            values.append(value)
    except Exception:
        return result('Callback failed')
    if values != values[::-1]:
        return result('Unstable observations')
    if values[0] != values[1]:
        return result('Observed pair contradicts supplied equality', 'violation')
    return result('No disagreement on this pair', 'consistent')
