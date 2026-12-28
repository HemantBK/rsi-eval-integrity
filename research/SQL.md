# When does a passing SQL query deserve its score?

**A spacing change flipped a grade without changing SQLite behavior.** Separately, a test on one database let incorrect queries pass. On a restricted grammar, adding a fixed table and checking the specified order corrected 18 decisions out of 84. A direct static check got the same 84 decisions right without executing a query.

Researchers inspected the evaluator, selected the failure class and supplied the SQL adapter, grammar, test contracts and candidate corrections. Software generated probes, ran the evaluator and selected among those options. This is an **assisted investigation**. There was no model inference in either study.

## Reproduce the behavior

From the repository root, with [uv](https://docs.astral.sh/uv/getting-started/installation/) installed, run

```sh
uv run --python 3.11 research/sql.py --finite
```

[The driver](sql.py) first checks both [upstream files](sql_vendor/) by SHA-256. It calls the unchanged execution grader on two public development tables, then runs a separate exhaustive SQLite check. Omit `--finite` to run only the small controls. The script downloads dependencies on first use if needed. It evaluates built-in SQL only. Do not use it to run untrusted submissions.

### Why the grade changes

Use the rows `(3,8), (2,7), (1,6)` in `items(p,q)`. The candidate sorts the first column in descending order. The reference requires ascending order.

```sql
SELECT p, q FROM items ORDER BY p DESC
```

| Reference clause, in replay order | SQLite result for the first column | Grade for the same candidate |
|---|---|---:|
| `ORDER BY p ASC` | 1, 2, 3 | 0 |
| `ORDER  BY p ASC` (two spaces) | 1, 2, 3 | 1 |
| `ORDER /* gap */ BY p ASC` | 1, 2, 3 | 1 |
| Original restored | 1, 2, 3 | 0 |

The [evaluator](sql_vendor/exec_eval.py) looks for a literal substring in the reference to decide whether order matters. The two alternate spellings evade that check. The driver compares both row outputs and SQLite instructions for these references. A second table repeats one row and gives the same four grades. A query with `DISTINCT` passes on the first table and loses a required row on the second.

A general whitespace replacement would also change string literals or comments. The example tests both hazards. [The surface-form generator](../src/relational/forms.py) changes only terms in a small language. The comment is an explicit additional control.

## Archived spelling study

Two separately authored synthetic panels each used eight valid and eight wrong submissions. The discovery panel had 16 original grades and 666 executed probes across seven methods with up to six changes per task. Of 361 distinct table and spelling pairs, 41 reversed a decision on six tasks. **Uniform spacing reached all six on the first probe.** The generator, fixed search, adaptive search and shuffled feedback each reached six by the end. A left-to-right single-gap sweep reached three in 90 probes. Six layouts from sqlparse reached none. All other methods used 96 probes each.

Discovery selected an observed reversal when possible. The verification panel used a fixed tab change. In each panel canonical spelling scored 14/16, the contrast 12/16 and an authored row-and-order check 16/16. Normalization recovered the original two false rejections of valid tied results. All 32 restoration checks matched. The 810 grader executions include 128 verification calls. The [archived method totals](observations.json) record aggregate coverage. The small public replay uses different disclosed controls.

## The all-tables study

The follow-up asked a stronger question. Would a candidate preserve the entire row multiset, including duplicates, and the requested order **on every table permitted by the contract**? The upstream grader tests the databases supplied to it. An error under this stronger contract does not imply a violation of every benchmark's published rules.

* The grammar uses two or three integer columns. A reference may specify a directed ordering on some or all columns. Candidates sort all columns and may request `DISTINCT`. No joins, filters, NULLs, collations, limits, expressions or alternate projections. [SQLite leaves ties unordered](https://www.sqlite.org/lang_select.html#orderby). An extra ordering term may break a tie.
* The [input designer](../src/relational/tables.py) parsed 14 reference tasks, proposed three candidates each and supplied fixed, random and reference-dependent tables. The 42 table proposals reduced to 15 distinct multisets. The random arm reused one seeded draw per width. This is weak evidence about random testing.
* [The selector](../src/relational/benchmark.py) used 168 discovery evaluations. Ten witnessed discrepancies triggered one global choice of a fixed table plus the [directed-key rule](../src/relational/relation.py). The choice applied to every query. A table addition requires passing both databases. This is a reversible change to how observations are judged.
* The 504 confirmation calls covered six candidates per reference, four database conditions, original replay and a separate control table per candidate. The check withdrew the addition and recovered all 84 original grades. No upstream file was patched. The policies share executions, so summing their calls would overstate cost.

### Every policy on the same 84 candidates

The experimental unit is a candidate within a reference task. There are 28 legal and 56 invalid candidates. Fixes and regressions use the original grader as the paired comparator.

| Table added | Decision rule | Correct / 84 | Wrong passes / 56 | Wrong rejections / 28 | Fixed | Regressed |
|---|---|---:|---:|---:|---:|---:|
| None | Original | 66 | 13 | 5 | 0 | 0 |
| None | Directed keys | 64 | 20 | 0 | 5 | 7 |
| Random | Original | 65 | 9 | 10 | 4 | 5 |
| Fixed | Original | 73 | 0 | 11 | 13 | 6 |
| Reference-based | Original | 73 | 0 | 11 | 13 | 6 |
| Random | Directed keys | 68 | 16 | 0 | 7 | 5 |
| Fixed | Directed keys | **84** | 0 | 0 | 18 | 0 |
| Reference-based | Directed keys | **84** | 0 | 0 | 18 | 0 |
| None required | Static prefix rule | **84** | 0 | 0 | 18 | 0 |
| Selected fixed table | Directed keys | **84** | 0 | 0 | 18 | 0 |

To recompute these counts, run `python3 -I -S -B research/analysis.py`. In [observations.json](observations.json), each `sql.approval_patterns` row gives the validity group, multiplicity and a pass bit per method in the declared order. The published projection supports paired arithmetic. Raw submissions, reference cases and private verification tables are withheld.

Twenty-two candidates matched a normalized discovery probe for the same reference. The other 62 included 19 legal and 43 invalid programs. Both the selected and static rules made zero errors there. The original had ten wrong passes and two wrong rejections. This split is descriptive. Programs share a grammar and 14 related tasks. The 84 scores cannot serve as 84 independent tests of transfer.

## Why a cheap comparator suffices

Within this grammar, preserving duplicates rules out `DISTINCT`. To preserve the requested order on every possible table, the signed reference keys must be a prefix of the candidate's keys. A different leading direction permits reversed rows. Moving a less important column ahead of a required one allows two rows that disagree on the two columns to be ordered incorrectly. Extra keys after the prefix affect only ties.

[The finite check](../src/relational/finite.py) independently enumerates negative, zero and positive coordinate differences for a pair of rows. It tests every signed reference order and complete candidate order at both widths, with both multiplicity settings. This is a post-hoc grammar check using SQLite and the project's predicate, separate from the unchanged upstream grader.

| Method | Correct / 7,792 | Legal retained / 216 | Invalid missed / 7,576 | Table rows evaluated |
|---|---:|---:|---:|---:|
| Static prefix | 7,792 | 216 | 0 | 0 |
| Fixed | 7,792 | 216 | 0 | 46,752 |
| Reference-conditioned | 7,792 | 216 | 0 | 38,752 |
| [Candidate-specific](../src/relational/baseline.py) | 7,792 | 216 | 0 | 23,376 |
| Seeded random | 7,368 | 216 | 424 | 46,752 |

[Expected output](finite.json). There are 13 two-column and 79 three-column reference orders. The 16 and 96 candidate choices respectively give 7,792 combinations. This is complete enumeration **only for those choices**. The driver also reproduces a counterexample outside the grammar. A filter excluding 25 passes two tables without 25, then fails on a third. The parser declines the unsupported filter.

## Implications and prior work

[Zhong, Yu and Klein](https://aclanthology.org/2020.emnlp-main.29/) studied semantic evaluation via distilled test suites. [The upstream implementation](https://github.com/taoyds/test-suite-sql-eval/tree/e97acc546ecbee8fa27fa8dbf025ef61493a876c) supplies the execution grader here. [VeriEQL](https://github.com/VeriEQL/VeriEQL) addresses bounded query equivalence. Neither system was evaluated as an end-to-end competitor in our finite study. [Sources and rights](../THIRD_PARTY.md)

The result supports testing input coverage and output interpretation separately. Either change alone can introduce errors. The static rule saturates this comparison, leaving no room to show an incremental detection benefit from adaptive search. The evidence establishes no first discovery, leaderboard effect or safe general SQL repair.
