# Identify the evaluator, or find a contradiction?

An investigator with a small query budget can spend it learning which evaluator it faces, or looking for replies that no correct evaluator could give. On a disclosed finite family the two goals come apart. A planner that looks one step ahead for a contradiction finds more faults than bisection, information-gain search or a fixed schedule at budgets 6 to 9. An exact dynamic program finds more still, and the advantage is gone by budget 10.

**Status.** A mathematical result on a constructed class that every method is given in full. Every number on this page is recomputed by [planning.py](planning.py) from the definitions below. Nothing here involves a model, documentation or a real evaluator. Run on 1 January 2027 under a registration frozen before the first measurement, amended once after a design critique and before any run.

## Setting

An evaluator is a table of accept or reject over cells 0 to 127.

* **Ordered family.** A clean evaluator accepts cell x exactly when x is at least a hidden threshold t, with t from 8 to 119. Every threshold is a legitimate alternative. A faulty evaluator is a clean one with a single flipped cell. It also accepts t-2 or t-3, or it rejects t+1 or t+2. That gives 112 clean and 448 faulty configurations.
* **Unordered family.** Cells lie on a ring. A clean evaluator accepts one hidden cell m. A faulty one also accepts m+1 or m+2. That gives 128 clean and 256 faulty configurations.

A **query** names one cell and returns the evaluator's reply. The **budget** q is the number of distinct cells queried. A **witness** is an accepted cell observed below a rejected cell in the ordered family, which no threshold rule of any threshold can produce, and two observed accepted cells in the unordered one. A fault is **detected** when the investigator's own replies contain a witness within the budget. The score is the number of faulty configurations detected, each counted once.

Four consequences of these definitions matter for reading the table.

1. **No method can accuse a clean evaluator.** Credit requires an observed witness and clean tables contain none. The zero false accusations reported below are a property of the scoring rule. They carry no information about any method.
2. **Knowledge that comes free cannot form a witness.** Every configuration rejects cells 0 to 4 and accepts cells 122 to 127. A witness needs an accepted cell below a rejected one, so those known replies can never supply either half. Bisection still uses the class boundaries to start its search, as every method may.
3. **The witness rule is slightly narrower than "no clean evaluator in this class".** Because thresholds are confined to 8 to 119, a single reply refutes the class for 10 of the 448 faults, for example an accepted cell 5. The rule used here does not credit that, for any method.
4. **The prior is the census.** Every planner weights all 560 configurations equally and is scored on all 448 faults. Configurations within a family are an exhaustive list, so no interval or significance test applies.

## Methods

| Method | Definition |
|---|---|
| Fixed ceiling | The most any fixed set of q cells can detect, by proof: 4(q-1) in the ordered family and 2q-3 in the unordered one. A contiguous block attains it. |
| Two-stage batch | k evenly spaced cells, then one contiguous block of q-k cells chosen from the first replies to detect the most consistent faults. k is chosen on the census, which favors this baseline. This is one restricted shape and not the best possible two-stage design. |
| Bisection | Binary search for the boundary between 7 and 120, then alternate outward from it. The corrected version starts the sweep on the two boundary cells. |
| Greedy | Generalized binary search. Query the cell that splits the consistent configurations most evenly. Ties go to the lowest cell. |
| Identification lookahead | Try each cell, let greedy play out the rest of the budget, and keep the cell that leaves the most configurations with a single consistent table. |
| Witness lookahead | The same enumeration, continuation and horizon. Keep the cell that leads to the most faults detected. Ties go to greedy's choice. |
| Exact optimum | Dynamic programming over consistent sets and the evidence gathered so far. The best any adaptive strategy can do. |

The two lookahead methods differ only in what they count at the end of the budget. That isolates the objective from the benefit of looking ahead. Identification here means one table remains. Two configurations can share a table, which is the subject of [the repair study](REPAIR_IDENTIFIABILITY.md).

## Results in the ordered family

Faults detected, of 448.

| Budget | Fixed ceiling | Two-stage batch | Bisection | Greedy | Identification lookahead | Witness lookahead | Exact optimum |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6 | 20 | 36 | 0 | 0 | 60 | 122 | 128 |
| 7 | 24 | 48 | 28 | 171 | 124 | 235 | 256 |
| 8 | 28 | 64 | 297 | 284 | 254 | 349 | 396 |
| 9 | 32 | 80 | 410 | 410 | 410 | 427 | 448 |
| 10 | 36 | 100 | 448 | 448 | 448 | 448 | 448 |
| 11 | 40 | 120 | 448 | 448 | 448 | 448 | 448 |
| 12 | 44 | 144 | 448 | 448 | 448 | 448 | 448 |

**The registered claim holds, and it is a modest claim.** The rule fixed in advance required the witness lookahead to beat the strongest of the five comparators by at least 23 faults on three of budgets 6 to 9, and in total. The margins are +62, +64, +52 and +17, and the totals are 1,133 against 938. Three things limit what this shows. The lookahead optimizes the scored quantity itself on a prior equal to the census. A lookahead over greedy cannot score below greedy, so only the size of the margin was at risk. And the implementer chose the fault offsets. The registration was written by the implementer and is not released, so a reader cannot check its timing or wording.

**The objective matters, not only the lookahead.** With identical computation the identification lookahead detects fewer faults than plain greedy at budgets 7 and 8. Looking ahead toward the wrong goal made detection worse.

**The exact optimum dominates the lookahead.** It detects 128, 256, 396 and 448 faults at budgets 6 to 9. The lookahead reaches between 88% and 95% of that. At budget 9 the exact policy detects every fault, one query sooner than any heuristic. It takes under a minute per budget on a laptop. For a disclosed finite class of this size the exact policy is the method to use, and the lookahead has no remaining role.

**The advantage is confined to tight budgets.** From budget 10 every adaptive method detects all 448 faults.

**A lookahead built on bisection is much weaker.** Continuing with corrected bisection in place of greedy gives 26, 157, 298 and 410. This was the second and last variant tried.

### Checking the exact recurrence

The recurrence keeps the set of consistent configurations, the lowest accepted cell and the highest rejected cell. For each candidate cell it adds, over the two replies, either the consistent faults if a witness now exists or the value of the remaining problem. Four checks support it.

* [Brute force](planning.py) over complete reply histories gives the same value on 12-cell and 14-cell ordered families and a 10-cell ring at budgets up to 4.
* It is never below any policy's score and never decreases with budget, on the reduced instance and at full size.
* Reordering the configurations leaves it unchanged.
* Doubling every faulty configuration doubles it, so configurations that share a table keep separate weight.

### Why a fixed set cannot exceed 4(q-1)

A fixed set S detects a fault only if it contains the flipped cell c and a partner. For a wrongly accepted cell the partner is a rejected cell just above c, so S must contain c+1 or, for the wider fault, c+2. For a wrongly rejected cell it is an accepted cell just below. A cell is the flipped cell of at most four faults. The highest element of S has no partner above and the lowest none below, so each serves at most two. The total is at most 4(q-2)+4. A contiguous block away from the ends attains it. Exhaustive search over all 134,596 six-cell sets on a 24-cell instance gives exactly 20.

## Three controls on what the replies contribute

Each control shows the policy altered replies and scores it on the real ones. The registration asked that a control change the cells queried on at least half of the faults. All three do at budgets 7 and above. At budget 6 the masked and neighboring controls on the lookahead change fewer than half and are uninformative by that rule.

| Budget | Greedy, own replies | Greedy, all replies shown as reject | Greedy, replies of the next threshold | Greedy, replies 37 thresholds away | Witness lookahead, own | Lookahead, next threshold |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 4 | 97 | 0 | 122 | 92 |
| 7 | 171 | 8 | 190 | 0 | 235 | 203 |
| 8 | 284 | 11 | 405 | 0 | 349 | 270 |
| 9 | 410 | 12 | 408 | 0 | 427 | 402 |
| 10 | 448 | 15 | 409 | 0 | 448 | 409 |
| 12 | 448 | 15 | 409 | 0 | 448 | 409 |

Masking and a distant subject's replies destroy detection, so replies are being used. Replies from one threshold along still allow 409 of 448 detections at generous budgets, so part of what feedback supplies is the approximate position of the boundary.

**The apparent reversal at budget 8 is an artifact.** Greedy shown the next threshold's replies detects 405 faults, more than the 284 it detects with its own. Shown the previous threshold's replies it detects 207, fewer than its own, and 360 at generous budgets. Breaking ties toward the highest cell swaps the two directions exactly. The effect is an interaction between a one-cell offset and the order of probes. It is not evidence that approximate replies are better than exact ones. The value 405 also exceeds the exact optimum of 396 without contradiction: the optimum bounds strategies that see only the evaluator's own replies, and this control imports information from another evaluator.

| Budget | Own replies | Next threshold, low ties | Previous threshold, low ties | Next, high ties | Previous, high ties |
|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 97 | 111 | 111 | 97 |
| 7 | 171 | 190 | 173 | 173 | 190 |
| 8 | 284 | 405 | 207 | 207 | 405 |
| 9 | 410 | 408 | 359 | 359 | 408 |
| 10 | 448 | 409 | 360 | 360 | 409 |
| 12 | 448 | 409 | 360 | 360 | 409 |

The previous-threshold direction was added after a review of this page and was not registered.

## The unordered family has no room above simple search

| Budget | Fixed ceiling | Stride, then neighbors | Greedy | Witness lookahead | Adaptive optimum |
|---:|---:|---:|---:|---:|---:|
| 8 | 13 | 22 | 22 | 22 | 22 |
| 12 | 21 | 38 | 38 | 38 | 38 |

Feedback helps here, since 22 exceeds the fixed ceiling of 13. That ceiling counts pairs at ring distance 1 or 2 inside q cells, which a contiguous block maximizes, and holds when q is at most n-2. Planning does not, and there is a short proof. Until the first accepted cell every reply is a rejection, so the queries up to that point form one fixed sequence. An acceptance at the i-th query leaves at most four faults consistent, each needing a different further cell, and q-i queries remain. No strategy can detect more than the sum of min(q-i, 4) over the queries, which is 22 at budget 8 and 38 at budget 12. On a ring of at least 3q cells, queries spaced so that their neighborhoods do not overlap attain it. The stride baseline uses a spacing of five. Greedy and a plain stride already do, so a better planner has nothing to gain. The exact recurrence agrees with this formula on a 24-cell ring.

## Bisection at the boundary

The first bisection baseline missed one fault at every budget. It treated cell 7 as known and never queried it, so a wrongly accepted cell 6 under threshold 8 was never seen beside a rejection. Starting the sweep on the boundary cells repairs this, and the score at budgets 10 and above rises from 447 to 448. The correction also lowers the score at budget 7 from 30 to 28, which we did not predict. Both versions are reported by the script.

## What was fixed in advance

Fixed before the first run: both families, the comparators, the decision rule with its threshold of 23, the two controls, the single lookahead variant and the attempt at an exact optimum. Five predictions were written down and all five held. These records are the implementer's and are not released.

Added after the results: the closed form for the unordered optimum, greedy with ties broken high, the order and duplication checks, the distant control at every budget, the previous-threshold control and the comparison with the earlier selector. Breaking ties high changes no greedy score at budgets 6 to 12.

**The repository's earlier search rule does not beat conventional search.** [The selector](../src/integrity/search.py) used in earlier studies, run on this family with `--selector`, never exceeds greedy. Given the two end cells free it detects 0, 280 and 392 faults at budgets 7, 8 and 9, below greedy's 171, 284 and 410. At budgets 8 and 9 it is also below bisection's 297 and 410. Left unchanged it spends two queries on the end cells, whose replies every configuration shares, and detects nothing below budget 10. Greedy or bisection should be preferred to it.

## What this does not show

* **The class is supplied.** Every method receives the clean class, the fault class, the base rates and the budget. Nothing is inferred from documentation or behavior. The planners are matched to a prior that is also the scoring census.
* **One author, one constructed family.** The fault offsets were chosen by the implementer, knowing that bisection needs seven queries on this domain. A different fault class would move every number.
* **No new algorithm is claimed.** Generalized binary search, one-step rollout and dynamic programming over consistent hypotheses are standard. That identifying a hypothesis can be wasteful when only a decision is needed is the starting point of work on equivalence-class and decision-region active learning. We have not implemented or compared those methods, and whether one of them would match the exact policy here is open. Finding a violating pair with one-sided error is also the setting of monotonicity testing, and adaptive group testing is a close relative. We have not compared with either.
* **No transfer, no multi-agent result and no real evaluator.** The study says nothing about unfamiliar environments.

## Related work

Checked against the cited sources for authors, title, year and the stated claim. This is not a literature review.

* Robert Nowak, [The Geometry of Generalized Binary Search](https://arxiv.org/abs/0910.4397), IEEE Transactions on Information Theory 57(12), 2011. The greedy rule used here.
* Daniel Golovin, Andreas Krause and Debajyoti Ray, [Near-Optimal Bayesian Active Learning with Noisy Observations](https://arxiv.org/abs/1010.3091), 2010. Shows generalized binary search can perform poorly with noisy observations and introduces the equivalence-class objective EC2.
* Shervin Javdani, Yuxin Chen, Amin Karbasi, Andreas Krause, J. Andrew Bagnell and Siddhartha Srinivasa, [Near Optimal Bayesian Active Learning for Decision Making](https://arxiv.org/abs/1402.5886), AISTATS 2014. Chooses tests to drive uncertainty into a single decision region, with hypotheses allowed in several regions.
* Yuxin Chen, Shervin Javdani, Amin Karbasi, J. Andrew Bagnell, Siddhartha Srinivasa and Andreas Krause, [Submodular Surrogates for Value of Information](https://mlanthology.org/aaai/2015/chen2015aaai-submodular), AAAI 2015. A surrogate objective for the same decision problem.
* Dimitri Bertsekas, John Tsitsiklis and Cynara Wu, [Rollout Algorithms for Combinatorial Optimization](https://www.mit.edu/~jnt/Papers/J066-97-rollout.pdf), Journal of Heuristics 3, 1997. The lookahead construction.

## Reproduce

```sh
python3 -I -S -B research/planning.py --quick
python3 -I -S -B research/planning.py
python3 -I -S -B research/planning.py --json
python3 -I -S -B research/planning.py --selector
```

The first command takes about ten seconds and prints a 24-cell instance with the exhaustive and brute-force checks. The second prints every table on this page and took four and a half minutes on CPython 3.11. [The tests](../tests/test_planning.py) cover the definitions, the reduced instance and the inexpensive full-size columns. The lookahead and exact columns at full size are checked by running the script.
