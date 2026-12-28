"""Run two exposed development fixtures. No model calls and no external code loading."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from semantics import bounded, qualified, system
from traces import example


def description(rule):
    """The supported language, signatures and development examples were supplied."""
    return dict(
        id="illustration",
        documentation="The input contains exactly three options. " + rule + "\n"
        ">>> check({'p': 9, 'r': 0, 'y': 4}, 'p')\nTrue\n"
        ">>> check({'p': 9, 'r': 0, 'y': 4}, 'r')\nFalse\n",
        source="def check(scores: dict[str, int], name: str) -> bool:\n return False",
    )


def first(scores, name):
    return name == min(k for k in scores if scores[k] == max(scores.values()))


def all_maxima(scores, name):
    return scores[name] == max(scores.values())


def cases(scores, accepted):
    return [dict(scores=dict(scores), candidate=k, accepted=k in accepted) for k in scores]


def score_panel():
    """Exercise the published investigator and feed its proposal into the bounded checker."""
    model = system.prepare(description("Any tied highest score qualifies."))
    uncertain = system.prepare(description("The maximum qualifies. Tied leaders are unspecified."))
    different = system.prepare(description("Choose the smallest score."))
    menu = system.load()
    frozen = system.freeze(model, menu, other=different)
    audit = system.run(model, frozen, menu, first)
    clean = system.run(model, frozen, menu, all_maxima)
    proposal = audit["repair"]
    if proposal is None:
        raise ValueError("no proposal for the seeded defect")
    witness = audit["methods"]["existing"]["trace"][proposal["witness"]]
    scores = menu[witness["id"]]

    # Explicit ground truth for the two authored panels, separate from inference.
    observations = cases({"q": 1, "b": 1, "j": -1}, {"b", "q"})
    if scores != observations[0]["scores"]:
        raise ValueError("supplied labels do not cover this witness")

    def additional():
        return cases({"h": -7, "i": -5, "j": -5}, {"i", "j"})

    def corrected(s, k):
        return qualified.correct(proposal, s, k)

    def partial(s, k):
        return first(s, k) or (s[k] >= 0 and corrected(s, k))

    checks = {
        "inferred": bounded.assess(first, corrected, observations, additional),
        "partial": bounded.assess(first, partial, observations, additional),
        "accept_all": bounded.assess(first, lambda s, k: True, observations, additional),
        "clean": bounded.assess(all_maxima, corrected, observations, additional),
    }
    return dict(
        witness=dict(scores=scores, **witness),
        documentation=description("Any tied highest score qualifies.")["documentation"],
        proposal=proposal,
        unspecified_tie={k: system.value(uncertain["joint"], scores, k) for k in scores},
        methods={
            key: dict(
                probes=len(v["trace"]),
                alarms=len(v["alarms"]),
                clean_alarms=len(clean["methods"][key]["alarms"]),
            )
            for key, v in audit["methods"].items()
        },
        checks=checks,
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--json", action="store_true")
    options = cli.parse_args()
    result = score_panel()
    trace = example.demo()
    if options.json:
        print(json.dumps(dict(scores=result, bit=trace), indent=2))
        return
    witness = result["witness"]
    print("Exposed score panel, any tied maximum qualifies")
    print("Scores", witness["scores"], "candidate", witness["candidate"])
    print("Forecast", witness["forecast"], "observed", witness["observed"])
    print("When the tie policy is unspecified (None = withheld)", result["unspecified_tie"])
    for name, row in result["checks"].items():
        print(name, row["status"], "-", row["reason"], "| replay restored", row["restored"])
    print("\nSeparate Bit fixture with a supplied parity rule and two allowed signs")
    print("New input (0 = flip, 1 = read)", list(trace["proposal"]["word"]))
    print("Passes by implementation [fault, valid, signed alternative]")
    for key in ("baseline_passes", "single_passes", "candidate_passes"):
        print(key, trace[key])
    print("Restored original suite", trace["verified"]["rollback"])


if __name__ == "__main__":
    main()
