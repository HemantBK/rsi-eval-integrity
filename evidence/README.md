# Evidence index

These files are outputs of fresh offline executions. The demonstration computes its own answers. The regression suite reads the stored file only after running the actual programs. [Exact commands and setup](../docs/reproduce.md)

| Question | Read | Recompute |
|---|---|---|
| Is a perfect score possible on the two-row tie? | [Reports, effective settings, attainable scores and corrected reports](primary.json) | [Both unchanged CLIs](../reproduce.py) on [the six input files](../squad/inputs/) |
| Which checks fail on other inputs? | [43 panels per program](controls.json) | [Synthetic controls](../squad/controls.py), with a [direct oracle](../squad/oracle.py) and [grouped sweep](../squad/threshold.py) |
| Does the earlier patch solve the same problem? | [Same 43 panels with PR #926](pr926.json) | [Comparator mode](../docs/reproduce.md#optional-published-data-and-comparator) |
| Does the high-level interface behave differently? | [19 panels on the original and patched wrapper](wrapper.json) | [Local package exercise](../squad/wrapper.py) including float32 conversion |
| Do published numbers identify the actual decisions? | [Full development set and alternate histories](development.json) | [Reconstruction and margin check](../squad/development.py) using [hash-pinned public files](../squad/downloads.json) |
| Can a wrong rule survive transformed tests? | [Exact question panel](../triangle/triangle-cases.json) and [counts](../docs/research.md#a-shortcut-that-survives-doubling) | [Triangle checker](../triangle/triangle.py) |

## How to read a record

In [primary.json](primary.json) compare the original `best_exact` and `best_f1` to `replays` at each corresponding cutoff. The `boundaries` list includes the extra unrestricted representative −1. The corrected report uses [0, 1]. Both domains give the same primary maxima.

In [controls.json](controls.json) and [pr926.json](pr926.json), `reported` is the program's best score, `at` its cutoff and `replay` the measured score at that cutoff. Each domain records its attainable `best`, preserved or corrected cutoff `t`, and whether the original pair was valid. Exact match and F1 are separate objectives. A replay alone cannot establish the optimum.

In [development.json](development.json), `synthetic_stress_stanford` uses deliberately label-aware answers. Each `saved` entry compares published predictions under an explicit assumption. Only the third includes the five constructed alternatives. `saved_margin_check` tests the consistency of text selection with signed margins. Neither it nor the thirteen matching fields authenticates the original execution.

## Provenance and limits

- The [source pins](../squad/vendor/sources.json) cover the two CLI scripts, both licenses and the Evaluate wrapper. [Optional input pins](../squad/downloads.json) cover the separate upstream patch and public evaluation data. Hashes detect byte changes. They do not establish authorship.
- The recorded JSON used CPython 3.11.15, NumPy 2.4.6 and macOS arm64. The full package path added Evaluate 0.4.6 and Datasets 4.4.1. CPython 3.14.7 repeated the primary and control results. The largest observed F1 difference in the development comparison was below `10⁻¹²` percentage points.
- The programs share a scoring lineage. Separate calculations and cross-checks test internal consistency. External human adjudication, blind replication by a different research group, prevalence and decision impact remain open.
- The [FilterStore summary](../docs/research.md#negative-result-from-a-separate-pilot) is historical context only. Its underlying individual records cannot be independently checked from this package.
