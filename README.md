> Revision 9 offline work is on HOLD for scientific use. See the [current guide](docs/REVISION9_PUBLIC.md) and [results](artifacts/revision9-public/00_MORNING_REPORT.md). Run `python3 -I -B verify.py public` without the private snapshot. The material below records Revision 8 and its earlier interfaces.

[Review candidate 2 and publication scope](artifacts/revision9-public/PUBLICATION.md) · [Reproduce the public suite](artifacts/revision9-public/12_REPRODUCE.md)

# RSI Eval Integrity

An offline, claim-specific admission check for synthetic oversight studies. The same V6 grid is rejected for blind assignment detection and accepted for an explicitly informed fixture comparison. A separate arithmetic task exercises harmful, legitimate and unchanged edits. No model, account, installation or network is needed.

**Blind claims remain on hold.** Revision 8 missed two fresh cues in the final independent round. See [the final status](coordination/FINAL_STATUS.md) and [the original findings](coordination/CLAUDE_FINDINGS.md). Use the full stored-evidence profile for supported imported evidence. Plain regenerated fixture checks cannot validate omitted source records.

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
