"""Direct finite enumeration, independent of upstream and the grouped optimizer.

For a threshold t each row contributes its submitted or abstained credit.
No score changes between consecutive distinct probabilities. On small panels
score every decision set from scratch. Cost is O(n*k) for k+1 cutoffs.
"""
from collections import Counter
from fractions import Fraction
import re
import string


def tokens(text):
    plain = text.lower().translate(str.maketrans("", "", string.punctuation))
    return tuple(re.sub(r"\b(a|an|the)\b", " ", plain).split())


def credits(prediction, answers):
    """Alternative derivation of token F1 using the multiset intersection."""
    submission = tokens(prediction)
    refs = [tokens(s) for s in answers if tokens(s)] or [()]

    def similarity(reference):
        denom = len(submission) + len(reference)
        hits = sum((Counter(submission) & Counter(reference)).values())
        return Fraction(2 * hits, denom) if denom else Fraction(1)

    return {"exact": int(submission in refs), "f1": max(map(similarity, refs)),
            "abstain": int(not answers)}


def direct(grades, probabilities, t):
    """Use the inclusive submit predicate, without sorting or accumulating."""
    if not grades or grades.keys() != probabilities.keys():
        raise ValueError("a complete roster is required")
    return {m: sum((row[m] if probabilities[key] <= t else row["abstain"]
                    for key, row in grades.items()), Fraction(0)) / len(grades)
            for m in ("exact", "f1")}


def boundaries(grades, probabilities, domain):
    if domain not in ("unit", "real"):
        raise ValueError("unsupported domain")
    points = {0, 1, *probabilities.values()}
    if domain == "real":
        points.add(-1)
    return {t: direct(grades, probabilities, t) for t in sorted(points)}
