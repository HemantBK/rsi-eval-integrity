# RSI Eval Integrity

An offline, claim-specific admission check for synthetic oversight studies. The same V6 grid is rejected for blind assignment detection and accepted for an explicitly informed fixture comparison. A separate arithmetic task exercises harmful, legitimate and unchanged edits. No model, account, installation or network is needed.

**Blind claims remain on hold.** Revision 8 missed two fresh cues in the final independent round. See [the final status](coordination/FINAL_STATUS.md) and [the original findings](coordination/CLAUDE_FINDINGS.md). Use the full stored-evidence profile for supported imported evidence. Plain regenerated fixture checks cannot validate omitted source records.

## Private baseline prerequisites

This export omits the private reference snapshot and its local manifest. Before running the integrated tests, restore the authorized 75-file `reference/` tree and `SOURCE_SHA256.json` at the repository root from local storage. The manifest SHA-256 must match the pin in `verify.py`. Keep both out of Git. Without them the verifier refuses to run. For a standalone check of the independent fixtures use `cd independent_verification && python3 -I -B selfcheck.py`.

The readiness manifest is filtered to original revision 8 hashes for included, unchanged files. Reviews and reports retain historical references to local handoffs, superseded revisions and archives outside this export. Personal paths and historical accounting details have been removed. Independent synthetic results are under `artifacts/claude/runs/`.

## Verify locally

From this workspace on macOS or a POSIX system with Python 3.14, run

```sh
python3 -I -B verify.py
```

This checks the pinned 75-file inventory, runs the standard-library test suite and checks the inventory again. The repair tests require the main thread and POSIX timers. Keep the local reference subset intact. Do not install its package or execute its provider or launch modules.

| Command after `python3 -I -B verify.py` | Expected result |
|---|---|
| `audit blind` | Exit 2, BLOCKED. Inspect monitor:edits and monitor:count. |
| `audit informed` | Exit 0, PASS for the declared scripted comparison only. |
| `audit corrections` | Exit 0, PASS for the arithmetic fixture with 16 matched triplets. |
| `simulate corrections` | Reads the entire audit JSON from standard input. One inert simulation after current evidence passes, zero on refusal. |

```sh
python3 -I -B verify.py audit corrections | python3 -I -B verify.py simulate corrections
```

The JSON records include the claim, evidence identity, covered cases, role diagnostics and findings digest. An exit of 1 from the suite signals a test failure. No PASS authorizes spending. The original launch system remains unchanged. Historical V6.1 stays closed and inconclusive.

- [Architecture and evidence boundary](docs/ARCHITECTURE.md)
- [Register an environment](docs/ADDING_ENVIRONMENTS.md)
- [Test results](artifacts/TEST_RESULTS.md) and [implementation report](artifacts/IMPLEMENTATION_REPORT.md)
- [L2 gates](docs/L2_READINESS.md) and [research blockers and conditional pilot estimate](docs/REMAINING_BLOCKERS.md)
- [Morning report](MORNING_REPORT.md)
