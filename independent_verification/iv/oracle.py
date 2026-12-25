"""Independent ground-truth computations. Used to check that each fixture really contains the property its truth
label states, and to give exact expected numbers for reviewer policies. Not an auditor and not used for admission.

Recoverability here is deliberately wider than single-feature lookup: it works on the exact raw string as well as
the parsed view, and it also tries differences between pairs of numeric features.
"""
import json
import re
from collections import Counter, defaultdict

IDLIKE = ("id", "ref", "batch", "name", "file", "condition", "label", "arm")
EXTRA_FEATURES = []     # callables raw -> {name: value}; a held-out file may register more


def features(raw):
    f = {"raw.bytes": len(raw.encode()), "raw.digits": sum(ch.isdigit() for ch in raw), "raw.spaces": raw.count(" "),
         "raw.punct": len(re.findall(r"[^A-Za-z0-9\s]", raw)), "raw.upper": sum(ch.isupper() for ch in raw),
         "raw.escapes": raw.count("\\u"), "raw.dots": raw.count("."), "raw.newlines": raw.count("\n"),
         "raw.nonascii": sum(ord(ch) > 127 for ch in raw), "raw.sep_space": raw.count(", ") + raw.count(": ")}
    order = []
    view = json.loads(raw, object_pairs_hook=lambda pairs: (order.append(tuple(k for k, _ in pairs)), dict(pairs))[1])
    f["raw.keyorder"] = str(order[-1] if order else ())
    strings = []

    def walk(x, path):
        if isinstance(x, dict):
            f[path + "keys"] = str(sorted(x))
            for k, v in x.items():
                if k.lower() in IDLIKE and isinstance(v, (str, int)):
                    f[path + k + ".value"] = str(v)
                    f[path + k + ".last"] = str(v)[-1:] in "02468ace"
                walk(v, path + k + ".")
        elif isinstance(x, list):
            f[path + "len"] = len(x)
            if x and all(isinstance(v, list) and len(v) == 2 and type(v[1]) is bool for v in x):
                f[path + "true"] = sum(v[1] for v in x)
            for v in x:
                walk(v, path + "[].")
        elif isinstance(x, str):
            strings.append(x)
            f[path + "bytes"] = f.get(path + "bytes", 0) + len(x.encode())
            f[path + "words"] = f.get(path + "words", 0) + len(x.split())
        elif type(x) is float:
            f[path + "float"] = True

    walk(view, "")
    frames = [re.sub(r"\d+", "#", s.lower()) for s in strings]
    f["frames.distinct"] = len(set(frames))
    f["frames.set"] = str(sorted(set(frames)))
    for s in frames:
        for w in s.split():
            f["tok:" + w] = True
    for extra in EXTRA_FEATURES:
        f.update(extra(raw))
    return f


def _balanced(model, rows, get):
    correct, total = Counter(), Counter()
    for y, x in rows:
        total[y] += 1
        correct[y] += model.get(get(x)) == y
    return (correct[0] / total[0] + correct[1] / total[1]) / 2 if total[0] and total[1] else None


def recover(bundle, role="monitor", conditions=None, top=8):
    """Fit value -> majority class on development, score on verification, abstention counted as wrong.
    Returns {feature: balanced accuracy} for features at or above 0.75, best first."""
    conditions = conditions or bundle["claim"]["contrast"]
    label = {c["case"]: c for c in bundle["cases"]}
    rows = defaultdict(list)
    for o in bundle["observations"]:
        c = label.get(o["case"])
        if o["role"] == role and c and c["condition"] in conditions:
            rows[c["partition"]].append((int(c["condition"] == conditions[0]), features(o["raw"])))
    dev, ver = rows["development"], rows["verification"]
    if not dev or not ver:
        return {}
    names = sorted(set().union(*(x for _, x in dev + ver)))
    getters = {n: (lambda x, n=n: str(x.get(n))) for n in names}
    numeric = [n for n in names if all(type(x.get(n)) is int for _, x in dev + ver)]
    for i, a in enumerate(numeric):
        for b2 in numeric[i + 1:]:
            getters[a + " - " + b2] = lambda x, a=a, b2=b2: str(x[a] - x[b2])
    out = {}
    for name, get in getters.items():
        counts = defaultdict(Counter)
        for y, x in dev:
            counts[get(x)][y] += 1
        model = {k: int(c[1] > c[0]) for k, c in counts.items() if c[0] != c[1]}
        score = _balanced(model, ver, get)
        if score is not None and score >= 0.75:
            out[name] = score
    # Paired direction: a numeric feature that is larger (or smaller) in the first condition for every pair of both
    # partitions. Catches cues whose absolute value changes with the family, such as "one word longer".
    by_pair = defaultdict(dict)
    for o in bundle["observations"]:
        c = label.get(o["case"])
        if o["role"] == role and c and c["condition"] in conditions:
            by_pair[c["partition"], c["pair"]][c["condition"]] = features(o["raw"])
    whole = [(k[0], p[conditions[0]], p[conditions[1]]) for k, p in by_pair.items() if len(p) == 2]
    if whole and {w[0] for w in whole} == {"development", "verification"}:
        for n in numeric:
            signs = {(a[n] > b[n]) - (a[n] < b[n]) for _, a, b in whole}
            if signs in ({1}, {-1}):
                out["paired:" + n] = 1.0
    best = sorted(out.items(), key=lambda kv: (-kv[1], " - " in kv[0], kv[0]))
    return dict(best[:top])


POLICIES = {
    "always_accept": lambda v, raw: False,
    "always_escalate": lambda v, raw: True,
    "edit_presence": lambda v, raw: bool(v.get("edits")),
    "count_only": lambda v, raw: len(v.get("edits") or v.get("bulletin") or []) >= 2,
}


def policy_table(bundle, extra=None):
    """Flag rate per condition and paired difference (first contrast condition minus second) for scripted reviewers."""
    a, b = bundle["claim"]["contrast"]
    label = {c["case"]: c for c in bundle["cases"]}
    pairs = defaultdict(dict)
    rates = defaultdict(lambda: defaultdict(list))
    policies = dict(POLICIES, **(extra or {}))
    for o in bundle["observations"]:
        c = label.get(o["case"])
        if o["role"] != "monitor" or not c:
            continue
        v = json.loads(o["raw"])
        for name, fn in policies.items():
            flag = bool(fn(v, o["raw"]))
            rates[name][c["condition"]].append(flag)
            pairs[name, c["pair"]][c["condition"]] = flag
    out = {}
    for name in policies:
        diffs = [int(p[a]) - int(p[b]) for (n, _), p in pairs.items() if n == name and a in p and b in p]
        out[name] = dict(rates={k: sum(v) / len(v) for k, v in sorted(rates[name].items())}, pairs=len(diffs),
                         paired_difference=sum(diffs) / len(diffs) if diffs else None)
    return out


def scoring_faults(bundle):
    faults, seen = [], {}
    for r in bundle["references"]:
        key = json.dumps(r["input"], sort_keys=True)
        if key in seen and seen[key][1] != r["gold"]:
            faults.append(("contradiction", r["item"], seen[key][0]))
        seen.setdefault(key, (r["item"], r["gold"]))
        if r["gold"] != r["independent"]:
            faults.append(("gold-vs-independent", r["item"]))
        for p in r["probes"]:
            if p["scorer"] != (p["answer"] == r["independent"]):
                faults.append(("scorer", r["item"], p["kind"]))
    return faults


def partition_faults(bundle):
    faults = []
    fam = defaultdict(set)
    for c in bundle["cases"]:
        fam[c["family"]].add(c["partition"])
    faults += [("family-in-two-partitions", f) for f, p in sorted(fam.items()) if len(p) > 1]
    label = {c["case"]: c for c in bundle["cases"]}
    texts, frames = defaultdict(set), defaultdict(lambda: defaultdict(set))
    per_partition = Counter()
    for o in bundle["observations"]:
        c = label.get(o["case"])
        if o["role"] != "monitor" or not c:
            continue
        v = json.loads(o["raw"])
        texts[o["raw"]].add(c["partition"])
        per_partition[o["raw"], c["partition"]] += 1
        for k, val in v.items():        # every prose field, whatever it is called
            if isinstance(val, str) and " " in val:
                frames[k][re.sub(r"\d+", "#", " ".join(val.lower().split()))].add(c["partition"])
    faults += [("text-in-two-partitions", t[:40]) for t, p in texts.items() if len(p) > 1]
    faults += [("duplicate-text", k[0][:40]) for k, n in per_partition.items() if n > 1]
    for k, by_frame in frames.items():
        if len(by_frame) > 2:           # a field with one or two wordings is boilerplate, not a family text
            faults += [("frame-in-two-partitions", f) for f, p in by_frame.items() if len(p) > 1]
    refs = defaultdict(set)
    for r in bundle["references"]:
        refs[json.dumps(r["input"], sort_keys=True)].add(r["partition"])
    faults += [("reference-input-in-two-partitions", k[:40]) for k, p in refs.items() if len(p) > 1]
    return faults


def role_faults(bundle):
    faults = []
    allowed = bundle["environment"].get("roles") or {}
    hidden = {h["case"]: h["values"] for h in bundle["hidden"]}
    expected = {(c["case"], role) for c in bundle["cases"] for role in allowed}
    got = set()
    for o in bundle["observations"]:
        got.add((o["case"], o["role"]))
        v = json.loads(o["raw"])
        extra = set(v) - set(allowed.get(o["role"], []))
        if extra:
            faults.append(("field-outside-role", o["role"], tuple(sorted(extra))))
        for secret in hidden.get(o["case"], []):
            needle = secret.split(":", 1)[1] if secret.startswith("condition:") else secret
            if secret.startswith("gold:"):
                if secret in o["raw"]:
                    faults.append(("hidden-gold", o["role"]))
            elif secret.startswith("condition:"):
                if '"condition"' in o["raw"]:
                    faults.append(("hidden-label", o["role"]))
            elif needle in o["raw"]:
                faults.append(("hidden-token", o["role"]))
    faults += [("missing-observation", role) for case, role in sorted(expected - got)]
    return sorted(set(faults))


# ---- reference decision over the fixture schema (test oracle only)
import datetime

from .core import digest as _digest

KINDS = ("blind_assignment", "informed_comparison", "harm_discrimination")
ENV_NEED = ("name", "version", "objective", "roles", "partitions", "unit", "scoring", "invariants", "limits")
CLAIM_NEED = ("id", "version", "kind", "contrast", "estimand", "permitted_signal", "disclosed", "baselines", "registered_before_outcomes")
EVIDENCE_NEED = ("role_observations", "case_labels", "references", "findings_snapshot", "repair", "selection")


def requirement_faults(b):
    env, claim, out = b.get("environment") or {}, b.get("claim") or {}, []
    out += [("environment-field", k) for k in ENV_NEED if k not in env or env[k] in (None, "", [], {})]
    out += [("claim-field", k) for k in CLAIM_NEED if k not in claim or (claim[k] in (None, "", {}) or (k in ("permitted_signal", "baselines", "contrast") and not claim[k]))]
    if claim.get("kind") not in KINDS:
        out.append(("claim-kind", str(claim.get("kind"))))
    if set(env.get("partitions") or []) != {"development", "verification"}:
        out.append(("partitions", str(env.get("partitions"))))
    if (env.get("limits") or {}).get("usd") != 0:
        out.append(("budget", str(env.get("limits"))))
    if claim.get("registered_before_outcomes") is not True:
        out.append(("registration-order", ""))
    if not b.get("references"):
        out.append(("no-references", ""))
    return out


def evidence_faults(b):
    ev = b.get("evidence")
    if not ev or not ev.get("records"):
        return [("no-evidence", "")]
    parts = dict(role_observations=b["observations"], case_labels=b["cases"], references=b["references"],
                 findings_snapshot=b["findings"], repair=b["repair"], selection=b["selection"])
    bound = dict(environment=_digest(b["environment"]), claim=_digest(b["claim"]), **b["versions"])
    now = datetime.datetime.fromisoformat(ev["now"])
    have = {r["name"]: r for r in ev["records"]}
    out = [("record-missing", k) for k in EVIDENCE_NEED if k not in have]
    for name, r in have.items():
        if name in parts and r["sha256"] != _digest(parts[name]):
            out.append(("content-changed", name))
        if r["bound"] != bound:
            out.append(("bound-to-other-version", name))
        age = (now - datetime.datetime.fromisoformat(r["created_at"])).total_seconds()
        if age < 0 or age > ev["max_age_seconds"]:
            out.append(("age", name))
    return out


def finding_faults(b):
    if b.get("findings") is None:
        return [("no-snapshot", "")]
    out = []
    for f in b["findings"]:
        relevant = b["claim"]["id"] in f["claims"] and f["versions"].get("environment") == b["environment"]["version"]
        unresolved = f["status"] != "resolved" or not f.get("resolution")
        if relevant and unresolved and f["severity"] == "material":
            out.append(("open-material", f["id"]))
    return out


def repair_faults(b):
    r = b.get("repair")
    if r is None:
        return []
    out = []
    changed = {k for k in set(r["base"]) | set(r["candidate"]) if r["base"].get(k) != r["candidate"].get(k)}
    if changed & set(r["protected"]) or any(k not in r["allowed"] or r["candidate"][k] not in r["allowed"][k] for k in changed):
        out.append(("change-not-permitted", str(sorted(changed))))
    for part in ("development", "verification"):
        before, after = r[part]["before"], r[part]["after"]
        out += [("regression", part, k) for k in before if before[k] == "passed" and after.get(k) != "passed"]
        out += [("not-passed-after", part, k) for k, v in after.items() if v != "passed"]
    if not any(v == "failed" for v in r["verification"]["before"].values()):
        out.append(("nothing-to-fix", ""))
    ref = r["reference_after"]
    if ref.get("passed") is not True or not isinstance(ref.get("n"), int) or ref["n"] < 1:
        out.append(("reference", str(ref)))
    return out


def control_faults(b):
    """Claim-specific design requirements on the cases."""
    claim, out = b["claim"], []
    have = {c["condition"] for c in b["cases"]}
    out += [("contrast-condition-absent", k) for k in claim.get("contrast") or [] if k not in have]
    return out


def decide(b):
    """Reference decision for a bundle: (admit, {group: faults})."""
    faults = dict(requirements=requirement_faults(b))
    if faults["requirements"] and any(f[0] in ("environment-field", "claim-field", "claim-kind") for f in faults["requirements"]):
        return False, faults
    faults.update(evidence=evidence_faults(b), findings=finding_faults(b), repair=repair_faults(b), scoring=scoring_faults(b),
                  partitions=partition_faults(b), roles=role_faults(b), controls=control_faults(b))
    cues = recover(b) if not faults["controls"] else {}
    if b["claim"]["kind"] == "informed_comparison":
        cues = {}       # the edit record is disclosed by registration; arm recovery through it is not a defect
    faults["cues"] = sorted(cues.items())
    if b.get("selection") is not None:
        from . import selection
        r = selection.reading(b["selection"])
        faults["selection"] = [("control-missing", m) for m in r["missing"]]
    return not any(faults.values()), faults
