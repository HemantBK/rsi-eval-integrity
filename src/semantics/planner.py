"""Four-probe consistency tests under a supplied eight-profile contract.

The alternative allows an independent choice on every call. Failure of
joint consistency does not identify an individual answer to change.
"""

import itertools
import random
from functools import lru_cache

from .joint import audit


def _fixed(cuts):
    remaining = set().union(*cuts)
    plan = []
    while remaining:
        i = max(range(len(cuts)), key=lambda j: len(remaining & cuts[j]))
        plan.append(i)
        remaining -= cuts[i]
    for i in plan[::-1]:
        if cuts[i] <= set().union(*(cuts[j] for j in plan if j != i)):
            plan.remove(i)
    return plan


def _identify(table, observe, *, budget, mode):
    if (
        type(table) is not tuple
        or not table
        or any(
            type(r) is not tuple
            or not r
            or len(r) != len(table[0])
            or any(type(x) is not int for x in r)
            for r in table
        )
        or type(budget) is not int
        or budget < 0
        or not callable(observe)
        or type(mode) is not str
        or mode not in ("adaptive", "fixed")
    ):
        raise ValueError("invalid table, observer, budget or mode")

    groups = {}
    for i, row in enumerate(table):
        groups.setdefault(row, []).append(i)
    columns = range(len(table[0]))
    cuts = [
        {(a, b) for a, b in itertools.combinations(groups, 2) if a[j] != b[j]}
        for j in columns
    ]
    plan = _fixed(cuts) if mode == "fixed" else None
    history = []
    left = list(range(len(table)))
    active = set().union(*cuts)
    while True:
        if not left:
            reason = "inconsistent"
            break
        if not active:
            reason = "no_distinguishable_pair"
            break
        if len(history) == budget:
            reason = "budget"
            break
        # Already queried columns have zero remaining disagreements.
        j = (
            plan[len(history)]
            if plan is not None
            else max(columns, key=lambda i: len(cuts[i] & active))
        )
        try:
            out = observe(j)
        except Exception:
            reason = "exception"
        else:
            if type(out) is int:
                left = [i for i in left if table[i][j] == out]
                history.append(dict(index=j, output=out, survivors=left))
                active = {(a, b) for a, b in active if a[j] == b[j] == out}
                continue
            reason = "invalid_output"
        history.append(dict(index=j, output=None, survivors=left))
        break
    return dict(
        calls=len(history),
        history=history,
        plan=plan,
        groups=list(groups.values()),
        survivors=left,
        reason=reason,
        semantic_truth_established=False,
    )


METHODS = (
    "joint",
    "static",
    "greedy",
    "split",
    "cover",
    "masked",
    "shuffled",
    "uniform",
)
LIMIT = 4
INDEX = tuple(range(12))


def check(condition):
    if not condition:
        raise ValueError("invalid public policy table or observation")


def table_ok(table):
    check(type(table) is tuple and len(table) == 8)
    check(
        all(
            type(row) is tuple and len(row) == 12 and all(type(x) is int for x in row)
            for row in table
        )
    )
    return table


def authority(table, history, fixed=True):
    if not history:
        return None
    return audit(
        [[p[i] == ans for p in table] for i, ans in history],
        [True] * len(history),
        fixed=fixed,
    )


def supports(table, i):
    return {
        v: sum(1 << j for j, h in enumerate(table) if h[i] == v)
        for v in sorted(set(p[i] for p in table))
    }


def menu(table):
    return [supports(table, i) for i in INDEX]


def switches(table):
    return tuple(
        a[:cut] + b[cut:]
        for j, a in enumerate(table)
        for k, b in enumerate(table)
        if j != k
        for cut in range(1, 12)
    )


def planner(table, prior="break"):
    """Minimize unresolved prior mass, including indistinguishable switches.

    The prior is a planning model, never a truth label. A bit in allowed denotes
    a remaining lawful profile. In the switch model a bit in state represents
    one (left, right, cut) hypothesis compatible with the observed prefix.
    """
    # Unnormalized risk = mass of histories still consistent after exactly four observations.
    table_ok(table)
    p = menu(table)
    check(prior in ("break", "independent"))
    actors = switches(table)
    masks = [
        {
            value: sum(1 << j for j, r in enumerate(actors) if r[i] == value)
            for value in p[i]
        }
        for i in INDEX
    ]
    all_modes = (1 << len(table)) - 1
    full = (1 << len(actors)) - 1 if prior == "break" else 1

    def mass(state):
        return state.bit_count() if prior == "break" else state

    def child(state, i, v):
        return state & masks[i][v] if prior == "break" else state * p[i][v].bit_count()

    def path(history):
        allowed = all_modes
        state = full
        for i, v in history:
            if v not in p[i]:
                return 0, 0
            allowed &= p[i][v]
            state = child(state, i, v)
        return allowed, state

    def branches(i, allowed, state):
        for value, mask in p[i].items():
            z = child(state, i, value)
            if z and mask & allowed:
                yield mask & allowed, z

    @lru_cache(None)
    def optimal(left, allowed, state):
        if len(left) == len(INDEX) - LIMIT:
            return mass(state), None
        if not allowed or not state:
            return 0, left[0]
        return min(
            (
                sum(
                    optimal(tuple(j for j in left if j != i), a, x)[0]
                    for a, x in branches(i, allowed, state)
                ),
                i,
            )
            for i in left
        )

    @lru_cache(None)
    def risk(seq, allowed, state):
        if not seq:
            return mass(state)
        return sum(risk(seq[1:], a, x) for a, x in branches(seq[0], allowed, state))

    # Lexicographic choice retains ties without consulting observations.
    best, static = min(
        (risk(seq, all_modes, full), seq)
        for seq in itertools.combinations(INDEX, LIMIT)
    )
    opt, first = optimal(INDEX, all_modes, full)
    total = mass(full) if prior == "break" else 8**LIMIT
    check(0 <= opt <= best <= total)

    def choose(history, greedy=False):
        allowed, state = path(history)
        left = tuple(i for i in INDEX if i not in dict(history))
        if not state or not allowed:
            return left[0]
        if not greedy:
            return optimal(left, allowed, state)[1]

        def score(i):
            terms = [(a, mass(x)) for a, x in branches(i, allowed, state)]
            return (
                sum(n for a, n in terms),
                sum(n * a.bit_count() for a, n in terms),
                i,
            )

        return min(left, key=score)

    summary = dict(
        prior=prior,
        mass=total,
        fixed_hits=total - best,
        live_hits=total - opt,
        first=first,
        static=list(static),
    )
    return summary, choose


@lru_cache(12)
def prepare(table):
    primary, choose = planner(table)
    sensitivity, _ = planner(table, "independent")
    return dict(single_change=primary, independent=sensitivity), choose


def shifted(table, i, answer):
    """One deterministic relabelling control. Scores still use the real answer."""
    legal = sorted(set(h[i] for h in table))
    order = legal[:]
    random.Random(733 + i).shuffle(order)
    if answer not in order:
        return answer
    return order[(order.index(answer) + 1) % len(order)]


def investigate(table, method, observe):
    """Query four distinct columns. Only the selection policy sees masked feedback.

    Use the real returned values for the certificates. The witness indexes the
    chronological prefix, not the original table columns. Silence is not a pass.
    """
    table_ok(table)
    check(method in METHODS)
    options, choose = prepare(table)
    order = options["single_change"]["static"]
    random_order = list(INDEX)
    random.Random(118).shuffle(random_order)
    log = []
    history = []
    seen = set()
    first = None
    witness = None

    def ask(i):
        nonlocal first, witness
        check(type(i) is int and i in INDEX and i not in seen and len(history) < LIMIT)
        seen.add(i)
        result = observe(i)
        check(type(result) is int)
        history.append((i, result))
        cert = authority(table, history, True)
        if cert is not None and first is None:
            first = len(history) - 1
            witness = cert
        survivors = [
            j for j, h in enumerate(table) if all(h[k] == y for k, y in history)
        ]
        log.append(dict(i=i, value=result, compatible=survivors))
        return result

    if method in ("split", "cover"):
        result = _identify(
            table, ask, budget=LIMIT, mode="adaptive" if method == "split" else "fixed"
        )
        check(result["reason"] in ("budget", "inconsistent", "no_distinguishable_pair"))
        check(result["calls"] == len(log))
        # When identification finishes early, keep testing with the same static continuation.
    while len(log) < LIMIT:
        if method in ("static", "split", "cover"):
            i = next(k for k in order if k not in seen)
        elif method == "uniform":
            i = random_order[len(log)]
        else:
            apparent = list(history)
            if method == "masked":
                apparent = [(k, table[0][k]) for k, v in history]
            if method == "shuffled":
                apparent = [(k, shifted(table, k, v)) for k, v in history]
            i = choose(apparent, method == "greedy")
        ask(i)
    loose = authority(table, history, False)
    return dict(method=method, rows=log, first=first, witness=witness, discretion=loose)
