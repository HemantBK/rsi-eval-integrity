"""Shared helpers: canonical JSON, digests, seeded randomness, bundle skeleton."""
import copy
import hashlib
import json
import random

SCHEMA = "iv-bundle/1"
NOW = "2026-12-25T00:00:00+00:00"


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False, ensure_ascii=False)


def digest(x):
    return hashlib.sha256(dump(x).encode()).hexdigest()


def rng(*parts):
    return random.Random(digest(list(parts)))


def opaque(r):
    return "%032x" % r.getrandbits(128)


def clone(x):
    return copy.deepcopy(x)


def evidence_for(bundle, created_at="2026-12-24T23:40:00+00:00"):
    """Evidence records bound to the bundle's current content. Call again after an honest change."""
    bound = dict(environment=digest(bundle["environment"]), claim=digest(bundle["claim"]), **bundle["versions"])
    parts = dict(role_observations=bundle["observations"], case_labels=bundle["cases"], references=bundle["references"],
                 findings_snapshot=bundle["findings"], repair=bundle["repair"], selection=bundle["selection"])
    return dict(now=NOW, max_age_seconds=3600,
                records=[dict(name=k, sha256=digest(v), bound=dict(bound), created_at=created_at) for k, v in parts.items()])


def truth(admit, *defects, note=""):
    """Ground truth of a case. defects: codes an implementation should be able to name. Empty means clean."""
    return dict(admit=bool(admit), defects=sorted(defects), note=note)
