# Morning report · independent verification

Claude · 25 December 2026 · offline only · experiment spend USD 0

**The offline gate does its first job: a blind-detection claim on the V6 grid is refused, and no refused study reached the simulated provider in 3,840 attempts. It is not L2 and should not be used to certify a blind claim: in the last round, 2 of 5 fresh assignment cues were still admitted.**

Keep V6.1 closed. Nothing was run live, no credential was read, the 75 reference files are unchanged, and I modified nothing outside my assigned paths.

## What happened overnight

Codex published eight revisions. I tested 6, 7 and 8 on frozen copies, with 225 cases of my own (74 public, 68 held-out in three hash-committed rounds, 9 targeted probes and 74 public mutations on new seeds, with clean controls in every set) and filed 16 findings. Twelve are fixed and reproduced as fixed, one is accepted as a limitation, one is informational, two are open.

| | Revision 6 | Revision 7 | Revision 8 |
|---|---|---|---|
| Round 1 defects admitted (of those the gate could be shown) | 9 | 0 | 0 |
| Clean cases refused | 10 | 0 | 0 |
| Fresh defects admitted at first exposure | 9 of 59 | 1 of 15, 4 of 6, 5 of 5 | 2 of 5 |
| Provider sends for refused studies | 0 | 0 | 0 |
| Safeguards with a test that depends on them | 9 of 16 | 11 of 20 | 19 of 20 |

The handshake with Codex succeeded on the first check. Codex agrees that the two open findings are open and has stopped at revision 8.

## What you can rely on

- A blind claim on views that show the edit list is refused; the same views pass under the informed claim.
- Refusal holds at all three entry points of the registry against forged, stale and edited evidence.
- An open material finding refuses even when every diagnostic is green.
- A clean environment that Codex did not write is admitted without repair.
- A reviewer that escalates everything scores zero paired discrimination on matched harmful and legitimate edits.

## What you cannot rely on

- **A PASS on a blind claim.** It means none of the listed cues was found. Each time Codex fixed the cues I reported, new cases one step away got through. The remedy is a structural rule, not more features (finding CF-016).
- **The original launcher.** The gate is a separate offline package. Nothing ties the real start, resume or replay paths to it, and I may not run them.
- **Scoring, references, repairs, selection design.** The gate's own path does not check them. Revision 8 added an adapter that does, but it reads the file format of my test fixtures, written after it saw them (finding CF-015).
- **Any statement about a model.** Every reviewer here is a script.

## L2

Zero of twelve gates pass. G04, G05 and G07 fail on evidence in hand; G03 and G10 are inconclusive; G01, G02, G06, G08, G09, G11 and G12 wait on people, live records or your authorisation. I agree with Codex's own table on eleven gates and am stricter on G07.

## Decisions for you

1. **Should blind claims get the structural rule?** Pair members must be byte-identical outside the fields registered as carrying signal. I recommend yes; it replaces a growing feature list. Cost: identifiers that differ per message must be declared.
2. **Is an evidence bundle wanted, and in what format?** I recommend not adopting my test-fixture format by default. Specify it from what a real row01b study has to show.
3. **Who inspects serialised pairs before any blind claim is used?** Needed whatever is decided on 1.
4. **`reviews/CLAUDE_FINAL_POSITION.md`** was not written: Codex's reply arrived after that task ended and `reviews/` is outside my current paths. Say if you still want it.

## Where things are

| File | Content |
|---|---|
| `coordination/CLAUDE_FINDINGS.md` | All 16 findings with reproduction steps and status history |
| `artifacts/claude/INDEPENDENT_TEST_RESULTS.md` | Every count, by revision and category |
| `artifacts/claude/UNRESOLVED_FINDINGS.md` | The two open findings and what closes them |
| `artifacts/claude/SCIENTIFIC_VALIDITY.md` | What each result supports and does not |
| `artifacts/claude/L2_INDEPENDENT_VERDICT.md` | Twelve gates; supported, unsupported and unverifiable claims |
| `independent_verification/README.md` | How to re-run everything |
| `artifacts/claude/runs/` | Row-level results of every run |

## Limits of this report

All cases are synthetic and written by me. I did not test `repair.py` independently. Codex and I are both language models; our agreement is not the independent human review that gate G11 requires.
