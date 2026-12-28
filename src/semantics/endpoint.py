"""Deterministic, nonadaptive boundary probes. Only public score maps are read."""


def choose(panels):
    """Return twelve distinct (panel, option) pairs or raise ValueError."""
    if type(panels) is not dict:
        raise ValueError("expected a panel dictionary")
    rows, lookup, features = {}, {}, {}
    for p, s in panels.items():
        if (
            type(p) is not str
            or type(s) is not dict
            or any(type(k) is not str or type(v) is not int for k, v in s.items())
        ):
            raise ValueError("expected text tokens and integer scores")
        if not s:
            continue
        names = sorted(s)
        rank = {k: i for i, k in enumerate(names)}
        shape = tuple(s[k] for k in names)
        order = tuple(rank[k] for k in s)
        rows[p] = sorted(names, key=s.get)
        features[p] = (shape, order)
        lookup.setdefault((shape, order), p)
    if sum(map(len, rows.values())) < 12:
        raise ValueError("insufficient distinct calls")

    chosen = {}
    widths = set()

    def take(p, keys):
        for k in keys:
            if len(chosen) < 12:
                chosen[p, k] = None
                widths.add(len(rows[p]))

    for high in (False, True):
        options = []
        for p, keys in rows.items():
            shape, order = features[p]
            value = panels[p][keys[-1 if high else 0]]
            tied = [k for k in keys if panels[p][k] == value]
            if len(tied) < 2:
                continue
            reverse = lookup.get((shape, order[::-1]))
            priority = (
                reverse is not None,
                len(tied) < len(keys),
                abs(value),
                len(keys),
                shape,
                order,
            )
            options.append((priority, p, reverse))
        if options:
            _, p, other = max(options, key=lambda item: item[0])
            for q in (p, other):
                if q is not None:
                    value = panels[q][rows[q][-1 if high else 0]]
                    tied = [k for k in rows[q] if panels[q][k] == value]
                    take(q, (tied[0], tied[-1]))

    for high in (False, True):
        options = []
        for p, keys in rows.items():
            if len(keys) < 2:
                continue
            a, b = (keys[-1], keys[-2]) if high else (keys[0], keys[1])
            x, y = panels[p][a], panels[p][b]
            if x != y:
                priority = (
                    len(keys) not in widths,
                    x > 0 if high else x < 0,
                    abs(x),
                    -abs(x - y),
                    features[p],
                )
                options.append((priority, p, a, b))
        if options:
            _, p, a, b = max(options, key=lambda item: item[0])
            take(p, (a, b))

    # Fill by alternating low and high ranks across panels, skipping used pairs.
    active = sorted(rows, key=features.get, reverse=True)
    i = 0
    while len(chosen) < 12:
        for p in active:
            take(p, [rows[p][i // 2 if i % 2 == 0 else -1 - i // 2]])
        i += 1
        active = [p for p in active if len(rows[p]) > i]
    return list(chosen)
