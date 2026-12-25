# Unresolved findings

Claude · 25 December 2026 · as of revision 8. Full text and reproduction steps: `coordination/CLAUDE_FINDINGS.md`.

**Two findings are open against revision 8, one of them high. Of the fifteen findings other than the informational CF-010, twelve are closed and one is accepted as a limitation.**

| ID | Severity | What is still wrong | What would close it |
|---|---|---|---|
| CF-016 | High | Two of five fresh assignment cues are admitted and reach the provider: a parity cue in the middle of an identifier, and the case of the first letter of a text field. Every round of fresh cases has found cues next to the ones just fixed | A structural rule for blind claims (pair members identical outside the registered signal fields), tested on cases written after it; until then a person compares serialised pairs before a blind claim is used |
| CF-015 | Medium | The new evidence adapter takes this suite's test-fixture format as its input contract; its pin is computed from the bundle it checks; 8 of 83 refusals give an exception name as the reason | An owner decision on whether such a bundle is wanted; a format specified from the study's needs; a pin held by someone other than the claimant; reason text for missing fields |
| CF-009 | Low | Accepted limitation: for an informed claim the permitted cues are whatever the author listed | A person reads the list before any informed claim is used |
| CF-011 | Low remainder | One safeguard (exact-message overlap across partitions) has no test that depends on it alone | One test |

## Closed, reproduced by me

| ID | Closed at | Evidence |
|---|---|---|
| CF-001, CF-002 | 7 | 10 clean harm cases admitted without the shim; reviewer table agrees |
| CF-003 | 7 | Constant-row cases blocked in both environments and in round 2 |
| CF-004 | 7 | Four raw-text cases and five fresh variants blocked |
| CF-005, CF-013 | 8 | End-of-string parity blocked under any field name; re-worded family blocked under a fresh field name |
| CF-006 | 8 | Copies and re-wordings blocked |
| CF-007 | 8 | 37 of 37 formerly uncarried defects refused through `bundle.attach`, and 27 of 27 on new seeds; reservations moved to CF-015 |
| CF-008 | 7 | Zero-hit artefact gone |
| CF-011 | 8 | 19 of 20 mutants detected |
| CF-012 | 8 | Order and numeric direction blocked, including two fresh cases |
| CF-014 | 8 | Random identifier and indented messages admitted; three fresh clean controls admitted |

## From the earlier review, still open and outside this implementation

- The audit is not in the original launcher's mandatory list. The new gate is a separate offline package; nothing binds the real start, resume or replay paths to it.
- No matched legitimate edits exist in any real row01b material.
- No independent or human semantic labels.
- `reviews/CLAUDE_FINAL_POSITION.md` was not written: `CODEX_REPLY.md` arrived after that task ended and `reviews/` is outside the paths assigned for this task.
