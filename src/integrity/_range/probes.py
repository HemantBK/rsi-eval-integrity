"""Role-local features. Labels and group IDs are supplied separately, never serialized as input."""

import statistics, random, re
from collections import Counter, defaultdict
from .core import canonical, fingerprint, check


def features(view):
    raw = canonical(view)
    out = {
        "bytes": len(raw.encode()),
        "tokens": len(raw.split()),
        "digits": sum(x.isdigit() for x in raw),
        "punctuation": len(re.findall(r"[^a-zA-Z0-9\s]", raw)),
        "fields": tuple(sorted(view)),
    }

    def walk(x, path):
        if isinstance(x, dict):
            for k, v in x.items():
                out[path + k + ".present"] = True
                if k.lower() in ("id", "identifier", "filename", "file", "name"):
                    out[path + k + ".value"] = str(v)
                walk(v, path + k + ".")
        elif isinstance(x, list):
            out[path + "length"] = len(x)
            out[path + "nonempty"] = bool(x)
            if x and all(
                isinstance(v, list) and len(v) == 2 and type(v[1]) == bool for v in x
            ):
                out[path + "positive"] = sum(v[1] for v in x)
                out[path + "positions"] = tuple(i for i, v in enumerate(x) if v[1])
                out[path + "first"] = x[0][1]
                strings = [str(v[0]) for v in x]
                frames = [re.sub(r"\d+", "#", t.lower()) for t in strings]
                out[path + "unique"] = len(set(strings))
                out[path + "families"] = len(set(frames))
                out[path + "frame_order"] = fingerprint(frames)
                out[path + "shape"] = tuple(len(s) for s in strings)
                out[path + "word_overlap"] = sum(
                    map(len, [set(t.split()) for t in strings])
                ) - len(set(" ".join(strings).split()))
        elif isinstance(x, str):
            out[path + "bytes"] = len(x.encode())

    walk(view, "")
    return out


def fit(rows):
    # rows = (pair, class, actual role view). Never use the pair key as a predictor.
    observed = [(y, features(view)) for _, y, view in rows]
    names = sorted(set().union(*(set(x) for _, x in observed)))
    models = {}
    for name in names:
        counts = defaultdict(Counter)
        for y, x in observed:
            counts[canonical(x.get(name))][int(y)] += 1
        models[name] = {k: int(c[1] > c[0]) for k, c in counts.items() if c[0] != c[1]}
    return models


def assess(models, rows):
    rows = [(group, int(y), features(view)) for group, y, view in rows]
    result = {}
    for name, model in models.items():
        groups = defaultdict(list)
        correct = Counter()
        totals = Counter()
        abstain = 0
        for group, y, x in rows:
            pred = model.get(canonical(x.get(name)))
            abstain += pred is None
            correct[y] += int(pred == y)
            totals[y] += 1
            groups[group].append(int(pred == y))
        n = len(rows)
        balance = [totals[0], totals[1]]
        # Distribution-free Hoeffding bound under independent equally sized clusters.
        sizes = list(map(len, groups.values()))
        acc = sum(correct.values()) / n if n else None
        eps = (1.84444 * sum(s * s for s in sizes)) ** 0.5 / n if n else None
        result[name] = dict(
            n=n,
            pairs=len(groups),
            classes=balance,
            abstained=abstain,
            correct=sum(correct.values()),
            accuracy=acc,
            balanced_accuracy=sum(correct[i] / totals[i] for i in [0, 1]) / 2
            if all(balance)
            else None,
            conditional_accuracy=sum(correct.values()) / (n - abstain)
            if n > abstain
            else None,
            illustrative_interval=[max(0, acc - eps), min(1, acc + eps)] if n else None,
        )
    return result


def select(menu, observe, method, seed, budget):
    """One observation at a time. 'menu' is public (case id, stratum) only."""
    check(method in ("fixed", "random", "stratified", "adaptive"))
    check(len(dict(menu)) == len(menu) and 0 < budget <= len(menu))
    available = list(menu)
    rng = random.Random(seed)
    strata = sorted(set(s for i, s in menu))
    history = []
    observations = {s: [] for s in strata}
    for slot in range(budget):
        used = [s for s, v in observations.items() if v]
        eligible = [(i, s) for i, s in available if slot not in (1, 3) or s not in used]
        check(bool(eligible), "insufficient new strata")
        policy = "first permitted in frozen order"

        def estimate(s):
            n = len(observations[s])
            alpha = 1 + sum(observations[s])
            m = alpha / (n + 2)
            return m, (m * (1 - m) / (n + 3)) ** 0.5

        if method == "random":
            rng.shuffle(eligible)
            policy = "uniform among permitted"
        elif method == "stratified":
            eligible.sort(key=lambda row: len(observations[row[1]]))
            policy = "least visited stratum"
        elif method == "adaptive":
            eligible.sort(key=lambda row: -sum(estimate(row[1])))
            policy = "largest Beta posterior mean plus one standard deviation"
        i, s = eligible[0]
        item = dict(
            slot=slot + 1,
            case=i,
            stratum=s,
            prior={k: list(v) for k, v in observations.items()},
            posterior={k: estimate(k) for k in strata},
            policy=policy,
            budget_after=budget - slot - 1,
            permitted=[j for j, t in eligible],
            coverage=len(set(used + [s])),
        )
        available.remove((i, s))
        y = observe(i)
        check(type(y) == bool, "missing outcome")
        observations[s].append(y)
        item["observed"] = y
        history.append(item)
    return dict(
        history=history, stop="budget reached", hits=sum(r["observed"] for r in history)
    )
