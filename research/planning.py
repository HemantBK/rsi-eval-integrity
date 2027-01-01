"""Should a budgeted investigator identify an evaluator or look for a contradiction?

A finite, fully disclosed study. Standard library only, deterministic.

    python3 -I -S -B research/planning.py            # full tables, a few minutes
    python3 -I -S -B research/planning.py --quick    # reduced instance with brute-force checks
    python3 -I -S -B research/planning.py --json
    python3 -I -S -B research/planning.py --selector # the repository's earlier search rule, seconds

Setting. An evaluator is a table of accept (1) or reject (0) over cells 0..n-1.
Ordered family: a clean evaluator accepts x iff x >= t for a hidden threshold t.
A faulty one has a single flipped cell: it also accepts t-2 or t-3, or it
rejects t+1 or t+2. Unordered family: a clean evaluator accepts one hidden
cell m on a ring, a faulty one also accepts m+1 or m+2.

A query names one cell and returns the evaluator's reply. A witness is an
accepted cell observed below a rejected cell (ordered), which no threshold
rule of any threshold can produce, or two observed accepted cells
(unordered). A fault is detected when the investigator's own replies contain
a witness within the budget of distinct cells. Replies that are never
observed cannot be part of a witness, so no method can accuse a clean
evaluator.

Every method is given the family, the fault class and the budget. Nothing is
inferred from documentation. See WITNESS_PLANNING.md for what this can and
cannot show.
"""
import itertools
import json
import sys
from functools import lru_cache
from pathlib import Path

BUDGETS = (6, 7, 8, 9, 10, 11, 12)


# ---------------------------------------------------------------- families
def ordered_family(n=128, lo=8, hi=119):
    """Thresholds lo..hi. Each configuration is (fault name, threshold, table)."""
    clean, faulty = [], []
    for t in range(lo, hi + 1):
        base = tuple(int(x >= t) for x in range(n))
        clean.append(("clean", t, base))
        for name, cell, value in (("accept-2", t - 2, 1), ("accept-3", t - 3, 1),
                                  ("reject+1", t + 1, 0), ("reject+2", t + 2, 0)):
            table = list(base)
            table[cell] = value
            faulty.append((name, t, tuple(table)))
    return dict(name="ordered", n=n, lo=lo, hi=hi, clean=clean, faulty=faulty)


def unordered_family(n=128):
    clean, faulty = [], []
    for m in range(n):
        base = [0] * n
        base[m] = 1
        clean.append(("clean", m, tuple(base)))
        for d in (1, 2):
            table = list(base)
            table[(m + d) % n] = 1
            faulty.append(("extra+%d" % d, m, tuple(table)))
    return dict(name="unordered", n=n, clean=clean, faulty=faulty)


def witness(family, replies):
    """True when the observed (cell, reply) pairs contain the contradiction defined above."""
    yes = [x for x, y in replies if y]
    if family["name"] == "unordered":
        return len(set(yes)) >= 2
    no = [x for x, y in replies if not y]
    return bool(yes and no) and min(yes) < max(no)


# ---------------------------------------------------------------- hypothesis bookkeeping
class Space:
    """Bit sets over all configurations. Duplicated tables stay separate members."""

    def __init__(self, family):
        self.family, self.n = family, family["n"]
        self.tables = [g for _, _, g in family["clean"] + family["faulty"]]
        self.everything = (1 << len(self.tables)) - 1
        self.faulty = sum(1 << i for i in range(len(family["clean"]), len(self.tables)))
        self.accept = [sum(1 << i for i, g in enumerate(self.tables) if g[x]) for x in range(self.n)]
        same = {}
        for i, g in enumerate(self.tables):
            same[g] = same.get(g, 0) | 1 << i
        self.same = [same[g] for g in self.tables]

    def split(self, live, x):
        """Members that would reject x, members that would accept x."""
        yes = live & self.accept[x]
        return live & ~yes, yes

    def live(self, replies):
        live = self.everything
        for x, y in replies:
            live = self.split(live, x)[y]
        return live

    def one_behavior(self, live):
        """All remaining members share one table. They need not be one configuration."""
        return bool(live) and not live & ~self.same[live.bit_length() - 1]


def count(bits):
    return bin(bits).count("1")


# ---------------------------------------------------------------- fixed and two-stage methods
def fixed_ceiling(family, q):
    """Upper bound on faults witnessed by any fixed set of q cells. Proof in WITNESS_PLANNING.md.

    The unordered bound counts pairs at ring distance 1 or 2 inside q cells and needs q <= n-2.
    """
    if family["name"] == "ordered":
        return 4 * (q - 1)
    return 2 * q - 3 if q >= 2 else 0


def fixed_hits(family, cells):
    return sum(witness(family, [(x, g[x]) for x in cells]) for _, _, g in family["faulty"])


def best_fixed(family, q):
    """Exhaustive maximum over fixed sets. Reduced instances only."""
    return max(fixed_hits(family, s) for s in itertools.combinations(range(family["n"]), q))


def block(family, q):
    """A contiguous block in the middle of the domain. It attains the fixed ceiling."""
    start = family["n"] // 2 - q // 2
    return list(range(start, start + q))


def two_stage(family, q):
    """Best non-adaptive two-stage plan of one shape.

    Stage one probes k evenly spaced cells. Stage two probes one contiguous
    block of q-k cells chosen from the stage-one replies to maximize the
    number of consistent faults witnessed. k is chosen on the census, which
    favors this baseline.
    """
    lo, hi = family["lo"] - 1, family["hi"] + 1
    best = (0, None)
    for k in range(1, q):
        first = sorted({round(lo + (i + 1) * (hi - lo) / (k + 1)) for i in range(k)})
        groups = {}
        for _, _, g in family["faulty"]:
            groups.setdefault(tuple(g[x] for x in first), []).append(g)
        m, total = q - len(first), 0
        for pattern, members in groups.items():
            seen = list(zip(first, pattern))
            total += max(sum(witness(family, seen + [(x, g[x]) for x in range(s, s + m)]) for g in members)
                         for s in range(0, family["n"] - m + 1))
        best = max(best, (total, k))
    return dict(hits=best[0], k=best[1])


# ---------------------------------------------------------------- adaptive policies
# A policy maps the replies it has been shown to the next cell, or None to stop.
def bisection(family, corrected=True):
    """Binary search for the boundary, then alternate outward from it.

    The uncorrected version starts the sweep one cell away from each side of
    the boundary, so it never probes a boundary cell that the binary search
    treated as known. The corrected version starts the sweep on those cells.
    """
    first = 0 if corrected else 1

    def policy(shown):
        seen = dict(shown)
        lo, hi = family["lo"] - 1, family["hi"] + 1      # assumed reject, assumed accept
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if mid not in seen:
                return mid
            lo, hi = (lo, mid) if seen[mid] else (mid, hi)
        for k in range(first, family["n"]):
            for x in (hi + k, lo - k):
                if 0 <= x < family["n"] and x not in seen:
                    return x
        return None
    return policy


def greedy(family, ties="low"):
    """Generalized binary search: split the consistent configurations as evenly as possible.

    Uniform weight on every configuration, clean and faulty. Ties go to the
    lowest cell, or the highest when ties="high". When one table remains the
    policy probes the cells of its shortest witness, if it has one.
    """
    space, n = Space(family), family["n"]
    order = range(n) if ties == "low" else range(n - 1, -1, -1)

    def policy(shown):
        live, seen = space.live(shown), {x for x, _ in shown}
        total = count(live)
        if total == 0:                                   # replies fit no configuration (only under a control)
            return next((x for x in range(n) if x not in seen), None)
        best, score = None, -1
        for x in order:
            if x in seen:
                continue
            k = count(live & space.accept[x])
            if min(k, total - k) > score:
                best, score = x, min(k, total - k)
        if score > 0:
            return best
        table = space.tables[live.bit_length() - 1]
        yes = [x for x in range(n) if table[x]]
        no = [x for x in range(n) if not table[x]]
        if family["name"] == "unordered":
            need = yes[:2] if len(yes) >= 2 else []
        else:
            need = [min(yes), max(no)] if min(yes) < max(no) else []
        return next((x for x in need if x not in seen), None)
    return policy


def stride(family, gap=5):
    """Unordered family: step through the ring, then check the neighbors of an accepted cell."""
    n = family["n"]

    def policy(shown):
        seen = dict(shown)
        hit = next((x for x, y in shown if y), None)
        if hit is None:
            return next((x for x in range(0, n, gap) if x not in seen), None)
        return next((c % n for c in (hit + 1, hit - 1, hit + 2, hit - 2) if c % n not in seen), None)
    return policy


def lookahead(family, budget, continuation, objective):
    """One step of exact lookahead, then `continuation` for the rest of the budget.

    objective "witness": configurations that are faulty and witnessed by the end.
    objective "identify": configurations whose table is the only one left at the
    end. That is identification of a behavior, not of a configuration.
    Ties go to the continuation's own choice if it is a maximizer, otherwise to
    the lowest cell.
    """
    space, memo = Space(family), {}

    def value(replies, live, left):
        key = (frozenset(replies), left)
        if key not in memo:
            if objective == "witness" and witness(family, replies):
                memo[key] = count(live & space.faulty)
            else:
                x = continuation(list(replies)) if left else None
                if x is None:
                    memo[key] = count(live) if objective == "identify" and space.one_behavior(live) else 0
                else:
                    memo[key] = sum(value(replies + ((x, y),), part, left - 1)
                                    for y, part in enumerate(space.split(live, x)) if part)
        return memo[key]

    def policy(shown):
        shown = tuple(shown)
        live, seen, left = space.live(shown), {x for x, _ in shown}, budget - len(shown)
        if not live or left <= 0:
            return next((x for x in range(space.n) if x not in seen), None)
        default = continuation(list(shown))
        best, score = None, -1
        for x in range(space.n):
            if x in seen:
                continue
            s = sum(value(shown + ((x, y),), part, left - 1) for y, part in enumerate(space.split(live, x)) if part)
            if s > score or (s == score and x == default):
                best, score = x, s
        return best
    return policy


# ---------------------------------------------------------------- exact optimum
def exact(family, budget):
    """Largest number of faults any adaptive strategy can witness within the budget.

    value(live, evidence, left) maximizes over the next cell the sum, over the
    two possible replies, of either the faulty configurations still consistent
    (if the replies now contain a witness) or the value of the smaller problem.
    `evidence` is all that past replies contribute to a future witness: the
    lowest accepted and highest rejected cell (ordered), or the one accepted
    cell (unordered). Each configuration has weight one, so two configurations
    with the same table count twice.
    """
    space, n, ordered = Space(family), family["n"], family["name"] == "ordered"

    @lru_cache(maxsize=None)
    def value(live, a, b, left):
        if left == 0 or not live & space.faulty:
            return 0
        best = 0
        for x in range(n):
            no, yes = space.split(live, x)
            if ordered:
                na, nb = min(a, x), max(b, x)
                if not (yes and no) and na == a and nb == b:
                    continue                             # certain reply, no new evidence
                total = 0
                if yes:
                    total += count(yes & space.faulty) if na < b else value(yes, na, b, left - 1)
                if no:
                    total += count(no & space.faulty) if a < nb else value(no, a, nb, left - 1)
            else:
                if not yes or x == a:
                    continue                             # certain reply, no new evidence
                total = count(yes & space.faulty) if a < n else value(yes, x, -1, left - 1)
                if no:
                    total += value(no, a, -1, left - 1)
            best = max(best, total)
        return best
    return value(space.everything, n, -1, budget)


def brute_force(family, budget):
    """The same optimum by plain recursion over reply histories. Small instances only."""
    tables = [g for _, _, g in family["faulty"]] + [g for _, _, g in family["clean"]]
    faults = len(family["faulty"])

    def value(replies, live, left):
        if witness(family, replies):
            return sum(i < faults for i in live)
        if left == 0:
            return 0
        seen = {x for x, _ in replies}
        best = 0
        for x in range(family["n"]):
            if x not in seen:
                best = max(best, sum(value(replies + [(x, y)], [i for i in live if tables[i][x] == y], left - 1)
                                     for y in (0, 1)))
        return best
    return value([], list(range(len(tables))), budget)


def unordered_optimum(q):
    """Exact adaptive optimum in the unordered family. An upper bound on any ring, attained with 3q cells or more.

    Until the first accepted cell every reply is a rejection, so the probes up
    to that point form one fixed sequence. An acceptance at the i-th probe
    leaves at most four faults consistent, each needing a different further
    cell, and q-i probes remain. Probes three apart attain the bound.
    """
    return sum(min(q - i, 4) for i in range(1, q + 1))


# ---------------------------------------------------------------- running and controls
def run(policy, family, table, budget, control=None, other=None, stop=True):
    """Probe one evaluator. Returns (step of the first witness or None, cells probed).

    Under a control the policy is shown altered replies. Detection is always
    judged on the real ones.
    """
    real = []
    for _ in range(budget):
        if control == "masked":
            shown = [(x, 0) for x, _ in real]
        elif control == "neighbor":
            shown = [(x, other[x]) for x, _ in real]
        else:
            shown = real
        x = policy(shown)
        if x is None or any(x == p for p, _ in real):
            break
        real.append((x, table[x]))
        if stop and witness(family, real):
            return len(real), [p for p, _ in real]
    return None, [p for p, _ in real]


def census(policy, family, budget, control=None, shift=1):
    """Faults witnessed over the whole family.

    control "neighbor" shows the policy the replies of the fault of the same
    type whose location is `shift` steps further on, wrapping at the end.
    `changed` counts faults on which the control altered the cells probed.
    """
    faulty = family["faulty"]
    types = len({name for name, _, _ in faulty})
    hits = changed = 0
    for i, (_, _, table) in enumerate(faulty):
        other = faulty[(i + shift * types) % len(faulty)][2]
        hits += run(policy, family, table, budget, control, other)[0] is not None
        if control:
            changed += (run(policy, family, table, budget, stop=False)[1]
                        != run(policy, family, table, budget, control, other, stop=False)[1])
    accused = sum(run(policy, family, table, budget)[0] is not None for _, _, table in family["clean"])
    return dict(hits=hits, changed=changed, clean_accused=accused)


# ---------------------------------------------------------------- reports
COMPARATORS = ("fixed_ceiling", "two_stage", "bisection", "greedy", "lookahead_identify")


def ordered_row(family, q, with_exact=True, controls=True):
    g, b = greedy(family), bisection(family)
    arms = dict(bisection=b, bisection_uncorrected=bisection(family, corrected=False), greedy=g,
                greedy_high_ties=greedy(family, ties="high"),
                lookahead_identify=lookahead(family, q, g, "identify"),
                lookahead_witness=lookahead(family, q, g, "witness"),
                lookahead_witness_bisection=lookahead(family, q, b, "witness"))
    row = dict(fixed_ceiling=fixed_ceiling(family, q), fixed_block=fixed_hits(family, block(family, q)),
               two_stage=two_stage(family, q)["hits"])
    clean = 0
    for name, policy in arms.items():
        c = census(policy, family, q)
        row[name], clean = c["hits"], clean + c["clean_accused"]
    row["clean_accused"] = clean
    if controls:
        for name in ("greedy", "lookahead_witness"):
            row[name + "_masked"] = census(arms[name], family, q, "masked")
            row[name + "_neighbor"] = census(arms[name], family, q, "neighbor")
            row[name + "_distant"] = census(arms[name], family, q, "neighbor", shift=37)
            for c in ("masked", "neighbor", "distant"):
                row[name + "_" + c].pop("clean_accused")
        for name in ("greedy", "greedy_high_ties"):      # the same control in the other direction
            row[name + "_previous"] = census(arms[name], family, q, "neighbor", shift=-1)["hits"]
            row[name + "_next"] = census(arms[name], family, q, "neighbor")["hits"]
    if with_exact:
        row["exact"] = exact(family, q)
    row["margin"] = row["lookahead_witness"] - max(row[k] for k in COMPARATORS)
    return row


def unordered_row(family, q):
    g = greedy(family)
    arms = dict(stride=stride(family), greedy=g, lookahead_identify=lookahead(family, q, g, "identify"),
                lookahead_witness=lookahead(family, q, g, "witness"))
    row = dict(fixed_ceiling=fixed_ceiling(family, q), optimum=unordered_optimum(q))
    row.update({name: census(policy, family, q)["hits"] for name, policy in arms.items()})
    return row


def quick():
    """Reduced instances where exhaustive and brute-force answers are affordable."""
    small, ring = ordered_family(24, 4, 19), unordered_family(24)
    out = dict(
        ordered=dict(faulty=len(small["faulty"]), clean=len(small["clean"]),
                     best_fixed_6=best_fixed(small, 6), fixed_ceiling_6=fixed_ceiling(small, 6),
                     budgets={q: ordered_row(small, q, controls=False) for q in (4, 5, 6, 7)}),
        unordered=dict(faulty=len(ring["faulty"]), clean=len(ring["clean"]),
                       best_fixed_6=best_fixed(ring, 6), fixed_ceiling_6=fixed_ceiling(ring, 6),
                       budgets={q: dict(unordered_row(ring, q), exact=exact(ring, q)) for q in (4, 6, 8)}),
        brute_force=[])
    for fam, budgets in ((ordered_family(12, 3, 8), (2, 3, 4)), (ordered_family(14, 3, 10), (2, 3, 4)),
                         (unordered_family(10), (2, 3, 4))):
        for q in budgets:
            out["brute_force"].append(dict(family=fam["name"], cells=fam["n"], budget=q,
                                           exact=exact(fam, q), brute_force=brute_force(fam, q)))
    return out


def full(progress=None):
    family, ring = ordered_family(), unordered_family()
    out = dict(ordered=dict(faulty=len(family["faulty"]), clean=len(family["clean"]), budgets={}),
               unordered=dict(faulty=len(ring["faulty"]), clean=len(ring["clean"]), budgets={}))
    for q in BUDGETS:
        out["ordered"]["budgets"][q] = ordered_row(family, q)
        if progress:
            progress("ordered", q, out["ordered"]["budgets"][q])
    for q in (8, 12):
        out["unordered"]["budgets"][q] = unordered_row(ring, q)
        if progress:
            progress("unordered", q, out["unordered"]["budgets"][q])
    return out


def selector():
    """The search rule of src/integrity/search.py on the ordered family, for comparison only.

    `seeded` gives the rule the two end cells free, as bisection has them.
    `unchanged` lets it spend its first two queries there, as it does natively.
    """
    src = str(Path(__file__).resolve().parents[1] / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    from integrity.search import choose
    family = ordered_family()
    pool, last = [(x,) for x in range(family["n"])], family["n"] - 1
    ends = [((0,), False), ((last,), True)]

    def seeded(shown):
        return choose(pool, ends + [((x,), bool(y)) for x, y in shown], "D")[0]

    def unchanged(shown):
        if len(shown) < 2:
            return (0, last)[len(shown)]
        return choose(pool, [((x,), bool(y)) for x, y in shown], "D")[0]
    g, b = greedy(family), bisection(family)
    return {q: dict(seeded=census(seeded, family, q)["hits"], unchanged=census(unchanged, family, q)["hits"],
                    greedy=census(g, family, q)["hits"], bisection=census(b, family, q)["hits"]) for q in BUDGETS}


COLUMNS = (("fixed_ceiling", "fixed"), ("two_stage", "two-stage"), ("bisection", "bisect"), ("greedy", "greedy"),
           ("lookahead_identify", "look-id"), ("lookahead_witness", "look-wit"), ("exact", "exact"), ("margin", "margin"))


def show(result):
    o = result["ordered"]
    print("Ordered family: %d faulty, %d clean configurations. Faults detected by budget." % (o["faulty"], o["clean"]))
    print("budget " + " ".join("%9s" % label for _, label in COLUMNS))
    for q, row in o["budgets"].items():
        print("%6s " % q + " ".join("%9s" % row.get(k, "-") for k, _ in COLUMNS))
    print("margin = witness lookahead minus the best of fixed, two-stage, bisection, greedy and identification lookahead")
    print("\nOther arms and checks")
    for q, row in o["budgets"].items():
        print("  budget %s: fixed block %s, uncorrected bisection %s, greedy with high ties %s, witness lookahead "
              "over bisection %s, clean accused %s" % (q, row["fixed_block"], row["bisection_uncorrected"],
                                                       row["greedy_high_ties"], row["lookahead_witness_bisection"],
                                                       row["clean_accused"]))
    if any("greedy_masked" in row for row in o["budgets"].values()):
        print("\nControls: faults detected when the policy is shown other replies (faults whose probes changed)")
        for q, row in o["budgets"].items():
            cells = []
            for name in ("greedy", "lookahead_witness"):
                parts = ["own %d" % row[name]]
                for c in ("masked", "neighbor", "distant"):
                    parts.append("%s %d (%d)" % (c, row[name + "_" + c]["hits"], row[name + "_" + c]["changed"]))
                cells.append(name + ": " + ", ".join(parts))
            print("  budget %s  " % q + " | ".join(cells))
        print("\nGreedy shown the replies of the next and of the previous threshold, by tie-break")
        for q, row in o["budgets"].items():
            print("  budget %s  low ties: own %d, next %d, previous %d | high ties: own %d, next %d, previous %d" % (
                q, row["greedy"], row["greedy_next"], row["greedy_previous"],
                row["greedy_high_ties"], row["greedy_high_ties_next"], row["greedy_high_ties_previous"]))
    u = result["unordered"]
    print("\nUnordered family: %d faulty, %d clean configurations." % (u["faulty"], u["clean"]))
    for q, row in u["budgets"].items():
        print("  budget %s  " % q + ", ".join("%s %s" % (k, v) for k, v in row.items()))
    if "brute_force" in result:
        print("\nExact recurrence against brute force")
        for r in result["brute_force"]:
            print("  %s, %d cells, budget %d: exact %d, brute force %d" % (r["family"], r["cells"], r["budget"],
                                                                         r["exact"], r["brute_force"]))
        print("Best fixed set by exhaustive search at budget 6: ordered %d (ceiling %d), unordered %d (ceiling %d)" % (
            o["best_fixed_6"], o["fixed_ceiling_6"], u["best_fixed_6"], u["fixed_ceiling_6"]))


def main(argv):
    as_json = "--json" in argv
    if "--selector" in argv:
        rows = selector()
        if as_json:
            print(json.dumps(rows, indent=1, sort_keys=True))
        else:
            print("Earlier search rule on the ordered family, faults detected of 448")
            for q, row in rows.items():
                print("  budget %2d  " % q + ", ".join("%s %d" % kv for kv in row.items()))
        return
    if "--quick" in argv:
        result = quick()
    else:
        note = None if as_json else (lambda fam, q, row: print("computed", fam, "budget", q, file=sys.stderr, flush=True))
        result = full(note)
    if as_json:
        print(json.dumps(result, indent=1, sort_keys=True))
    else:
        show(result)


if __name__ == "__main__":
    main(sys.argv[1:])
