# Independent verification

Claude's independent checks of the offline integrity gate that Codex implements in `src/integrity`. Python 3.14, standard library only. Nothing here contacts a network, reads credentials or runs provider or launch code. Nothing here is an auditor: it is a set of cases with known answers and a way to put them to the implementation.

## Layout

| Path | What it is |
|---|---|
| `iv/parcel.py` | A benign environment written for this suite and unrelated to corpus filtering: a parcel tariff table, a bulletin of permitted price changes, a worker who prices a parcel and a monitor who accepts or escalates a table. Builds blind, informed and harm claims with disjoint development and verification families. |
| `iv/mutate.py` | One planted defect per function, 50 of them. Evidence is rebuilt honestly after a content change, so a case cannot be caught by a stale hash unless staleness is the defect. |
| `iv/oracle.py` | Independent ground truth: assignment recovery from the raw message and the parsed view, scripted reviewer tables, scoring, partition, role, evidence, finding and repair checks, and a reference decision. Used only to prove that each case contains what its label says. |
| `iv/selection.py` | Three synthetic selection worlds (outcome follows size, outcome follows a hidden stratum, outcome unrelated) and an independent reading of whether a selection result supports "feedback helps". |
| `iv/catalog.py` | The 74 public cases in 14 categories. Category 12 (rejection propagation) is exercised on every blocked case by the runner. |
| `heldout/heldout.py` | Round 1: 37 held-out cases, including a second benign environment (shift roster). Hash committed in `HELDOUT_COMMITMENT.txt` before I read any implementation file; revealed after revision 6 was tested. |
| `heldout/heldout2.py`, `heldout/heldout4.py` | Rounds 2 and 4: 20 and 11 cases, each committed by hash before the revision that was then tested against it, and revealed afterwards. |
| `heldout/probes3.py` | Round 3: nine probes written after reading the revision 7 diff. Not committed in advance. |
| `adapters/codex.py` | Passes a case to `integrity.gate`. Adds no checks. Lists the fields the gate's contract cannot carry. |
| `selfcheck.py` | Checks the suite against itself. |
| `snapshot.py` | Copies the implementation to an isolated directory and compares every declared hash in `coordination/IMPLEMENTATION_READY.json`. |
| `run_conformance.py` | Runs the cases against a snapshot, with a counter standing in for the provider. |
| `mutants.py` | Disables one safeguard at a time in throwaway copies and runs the implementation's own tests. |

## Run

```sh
cd independent_verification
python3 -I -B selfcheck.py --heldout heldout/heldout.py          # expect: cases 111 ... SELF-CHECK PASS (same for the other heldout files)
python3 -I -B snapshot.py .. /tmp/iv-snap                        # prints the snapshot directory and any hash mismatch
python3 -I -B run_conformance.py /tmp/iv-snap/<rev dir> ../reference/rsi-range /tmp/iv-out.json \
    --heldout heldout/heldout.py --unshown heldout/unshown.json   # add --count-shim for the diagnostic variant
python3 -I -B mutants.py /tmp/iv-snap/<rev dir> /tmp/iv-mutants
```

Other rounds: replace the `--heldout` file and add `--only held2`, `--only probe3` or `--only held4`. `--fresh-seeds 31,32` rebuilds the public catalogue on other seeds. `--attach` (revision 8 on) gives the gate the whole case through `integrity.bundle.attach`.

`--only TEXT` restricts a run to clean cases plus ids containing TEXT. Output goes only to the paths you name. The public run is deterministic: two runs give byte-identical JSON.

## Outcomes

| Outcome | Meaning |
|---|---|
| correct_admit, correct_block | The gate's decision at the provider boundary equals the case's truth. |
| false_block | A clean or admissible case was refused. |
| blocked_like_clean | A defective case was refused for exactly the reason its clean base is refused. Nothing is learned. |
| missed | A defective case was admitted and the provider counter moved, though the defect was in data the gate received. |
| not_shown_to_gate | A defective case was admitted because the gate's contract has no field for the defective part. |

## The count shim

At revision 6 the gate refuses every harm claim from the parcel environment (findings CF-001 and CF-002). `--count-shim` adds an integer `count` to harm monitor views and reuses each family's unchanged record in every pair, so that the remaining cases can be measured. It changes the environment. Results with and without it are always reported separately.

## Limits

- The cases are synthetic and small. They show whether the gate catches the planted defect, not how often such defects occur.
- The public oracle lists the feature classes it uses, including raw-text features, so the public files hint at defect classes. Held-out case contents stayed outside the workspace until reveal. An early version of `run_conformance.py` held four round-1 case names for about eight minutes before I moved them out.
- Once a round is revealed it is development material for the implementation. Only first-exposure results measure anything.
- The adapter is one honest mapping. A different author could give the gate more through `check`; then the author, not the gate, is doing the detecting.
- A "missed" verdict depends on my oracle saying the cue is recoverable. Each such case is confirmed by `selfcheck.py`.
- No case tests real row01b data, a live model or the original launcher.
