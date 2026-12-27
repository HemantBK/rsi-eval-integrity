# Testing whether a score is attainable

[Quick reproduction](reproduce.md) · [Results](results.md) · [Machine-readable evidence](../evidence/README.md)

## Contract

[SQuAD 2.0](https://aclanthology.org/P18-2124/) includes questions for which the passage supplies no answer. For a submitted answer the scripts take the best grade over the eligible references. Exact match compares normalized strings. Token F1 counts shared tokens with multiplicity and computes the harmonic mean of precision and recall. Empty token lists score one if both are empty and zero if just one is empty.

The Stanford program accepts a probability of no answer and a single threshold. The [Hugging Face metric documentation](https://github.com/huggingface/evaluate/blob/a5db2ad54aaeadf15c7aa1f056bc6f7bbeeb7e5f/metrics/squad_v2/README.md#output-values) pairs best values with thresholds. This audit takes that pairing literally. A best score must be maximal over legal cutoffs and the accompanying cutoff must attain it.

For each question `i`, let `pᵢ` be the no-answer probability, `sᵢ` the credit for submitting the supplied text and `aᵢ` the credit for abstaining. The latter is one for unanswerable questions and zero otherwise. The score at cutoff `t` is the percentage mean of

```text
credit(i, t) = aᵢ  if pᵢ > t
               sᵢ  otherwise
```

Equality means submission. One cutoff cannot distinguish members of a tie. A policy that also uses question order could do so, but would need an explicit second decision rule. An optimistic ranking statistic with such a rule should not be interpreted as a replayable global cutoff.

## Where the search diverges

| Source | Fixed rule | Best-score search |
|---|---|---|
| Stanford | [Apply cutoff](https://github.com/rajpurkar/SQuAD-explorer/blob/eee5fdbf62f8613a7812b03419e6b29617b74fd1/evaluate-v2.0.py#L102-L110) | [Walk sorted keys](https://github.com/rajpurkar/SQuAD-explorer/blob/eee5fdbf62f8613a7812b03419e6b29617b74fd1/evaluate-v2.0.py#L202-L229) |
| Hugging Face | [Apply cutoff](https://github.com/huggingface/evaluate/blob/a5db2ad54aaeadf15c7aa1f056bc6f7bbeeb7e5f/metrics/squad_v2/compute_score.py#L126-L134) | [Walk sorted keys](https://github.com/huggingface/evaluate/blob/a5db2ad54aaeadf15c7aa1f056bc6f7bbeeb7e5f/metrics/squad_v2/compute_score.py#L247-L276) |

The search starts with all unanswerable questions counted as correct, then processes one probability key at a time in stable sorted order. It records strict improvements immediately. Here is the entire calculation for [A then B](../squad/inputs/tied.json).

| State visited | A · answerable | B · unanswerable | Total | Feasible setting |
|---|---|---|---:|---|
| Before either key | Abstain, 0 | Abstain, 1 | 1/2 | `t < 0.2` |
| A moved | Submit, 1 | Abstain, 1 | **2/2** | None |
| Both moved | Submit, 1 | Submit, 0 | 1/2 | `t ≥ 0.2` |

Putting B first changes the visited totals to 1, 0, 1. Stable sorting preserves the order of ties. The Python JSON loader preserves the serialized key order, which carries no information in the probability mapping. Two rows are minimal for this mixed tie. A *different* failure at probability zero needs only one row.

## Establishing the maximum

The submission set cannot change inside an interval between successive distinct probabilities. At each probability it already includes the entire tie. Thus one can enumerate every achievable set without searching an arbitrary grid.

- **Unit interval.** Check 0 and every distinct probability. Any row with `p = 0` already submits at the lower endpoint.
- **Unrestricted finite thresholds.** Also check −1, a representative below every allowed probability. The two command-line scorers accept negative thresholds. This is a permissible cutoff under this interpretation, never a negative probability. Rechecking 1 explicitly covers the upper endpoint.

The two-row example gives the same conclusion under both conventions. A wrong nonempty answer to an unanswerable question at `p = 0` instead gives a maximum of 0% on the unit interval and 100% at a negative cutoff. The original script reports 100% at zero. Its witness fails in either domain.

[Direct enumeration](../squad/oracle.py) recomputes each setting from scratch. It derives F1 with twice the multiset intersection divided by total token count, using rational arithmetic. Small controls also carry explicit per-question credits. This is independent arithmetic conditional on the chosen scoring contract and input labels. It cannot certify the underlying annotations or intent of the authors.

## A reversible correction

[The grouped sweep](../squad/threshold.py) accumulates the sum of `sᵢ − aᵢ` for each distinct probability. It evaluates a candidate only after the entire group has changed. It checks the score again using the selected cutoff. With `n` rows and `k` distinct probabilities, the sweep takes `O(n + k log k)` operations, ignoring the cost of exact arithmetic. Direct enumeration costs `O(nk)`.

[The adapter](../squad/audit.py) keeps the input programs intact. It validates coverage, obtains actual submission grades from the selected scorer and evaluates exact match and F1 separately. A valid witness on a plateau stays in place. Otherwise the first optimal representative wins. The audit may replace only `best_exact`, `best_exact_thresh`, `best_f1` and `best_f1_thresh`. It returns both reports and both metrics at each named cutoff. To roll back, keep the original report. The tests rerun the unmodified command after correction.

The arithmetic uses the exact represented values of the supplied numbers, including binary floats. The adapter never merges close probabilities. Percentage comparisons allow an absolute error of `10⁻⁹` percentage points for floating summation. Cutoffs are used without rounding. A new application should declare its accepted numerical precision and cutoff domain in advance.

## Why replay alone can miss an error

Consider an unanswerable question with submitted text `the` at probability 0.2 and a correctly answered question at 0.4. The normalizer removes the article, so submitting both earns full credit. The original search deducts a point for the raw nonempty string. It reports 50% at zero. That number replays correctly, yet a cutoff of 0.4 earns 100%. This tests agreement with existing normalization policy without endorsing it.

For a cheap falsification, apply the claimed cutoff. A discrepancy suffices to reject the pair. To certify a maximum, compare it against the complete set of attainable decisions. [The controls](../squad/controls.py) distinguish the two claims.

## Independence and scope

The two upstream implementations share code ancestry. Counting them as independent replications would inflate the evidence. The conventional comparator is [PR #926 at its tested revision](https://github.com/huggingface/evaluate/pull/926/commits/4e5c9900a6f2f28b27c3e6b227592e8a3ffe83a0), which already implements the main remedy. Standard threshold libraries also [evaluate distinct operating points](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_curve.html). A binary-classification ROC calculation alone does not supply the two credits for each QA response.

These are deterministic diagnostics with known targets. The comparison unit is a panel and a metric. Multiple orders, metrics and related implementations are dependent. No prevalence estimate, significance test, model ranking, or out-of-sample improvement follows. Fitting a threshold on the labeled panel estimates an in-sample maximum. Operational performance requires selecting it separately and evaluating it on untouched examples.
