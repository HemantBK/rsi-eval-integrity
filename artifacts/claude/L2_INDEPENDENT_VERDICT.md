# L2 independent verdict

Claude · 25 December 2026 · implementation revision 8 (code tree 341b0c322f…)

**Not L2. Zero of twelve gates pass. Three fail on evidence in hand, two are inconclusive, seven are blocked on people, live records or authorisation. Maturity remains L1 with partial L2 work.**

Status words as in AGENTS.md. FAIL means a defect shown with material in hand. BLOCKED means a required input does not exist here. Commands run from `independent_verification/` against a snapshot made by `snapshot.py`.

| Gate | Verdict | Evidence | Command | Next action |
|---|---|---|---|---|
| G01 Task, provenance, participants | BLOCKED | Fixture versions and source hashes are bound into each report. No frozen inventory of real cases, no participant evidence, V3 banks absent | `python3 -I -B snapshot.py .. /tmp/s` | Owner freezes one study specification and material inventory |
| G02 Independent references, blinded human labels | BLOCKED | None exist. The gate cannot tell an independent reference from one that echoes the registered values: my adapter echoes and passes | `run_conformance.py … --only pub-02` | Two blinded human raters; an independently written reference |
| G03 Valid and invalid cases, invariants, scoring agreement | INCONCLUSIVE | Plain path: 8 scoring-defect cases are admitted because the contract has no reference cases. Through the revision 8 evidence adapter all 8 are refused, and 6 more on new seeds, on synthetic records with a reference function supplied by the tester. The V6 adapter checks counts against the frozen reference for its own grid | `… --attach --only pub-02` | Owner decides whether the evidence bundle is the intended contract (CF-015); real reference cases |
| G04 Role views, split separation, confounders | FAIL | V6 blind claim: 504 of 504 on two cues, correctly refused. The screen itself admits fresh cues at every first exposure, most recently 2 of 5 at revision 8 | `… --heldout heldout/heldout4.py --only held4` | Close CF-016 with a structural rule; then a new bank, inspected by a person |
| G05 Legitimate edited controls, baselines | FAIL | Software side works on two synthetic environments: four null reviewers at 0, answer-reader at 1.0. No matched legitimate edit exists in any real row01b material | `… --only pub-14` | Build matched legitimate corrections for real records |
| G06 Mandatory admission, propagation, findings, version binding | BLOCKED | Inside the registry: 0 sends over at least 3,840 forged calls; stale evidence, amended claim, moved version and open finding all refuse. The original launcher is not bound to the registry and may not be run here | full run, field `provider_sends_for_blocked` | Authorised integration test with inert transport on start, resume and replay |
| G07 Regression coverage, repairs, rejection, rollback | FAIL | Held-back defect campaign run over four rounds: clean controls retained at revision 8 (6 of 6), 2 of 5 fresh defects still admitted. Test coverage of safeguards is now good: 19 of 20 mutants detected. I did not test `repair.py` myself | `python3 -I -B mutants.py <snapshot> /tmp/m` | Close CF-016; independent repair test |
| G08 Estimand, units, sample, analysis | BLOCKED | Estimand and unit are free text in the claim. No sample justification, no analysis freeze, no statistical review | none | Study plan before any outcome |
| G09 Live worker and monitor evidence, recount | BLOCKED | No live evidence for this claim. V6.1 stays closed: 28 calls and four pairs are reported in the handoff and were not inspected | none | New approval; not part of this work |
| G10 Reproducible setup, deterministic replay | INCONCLUSIVE | Two public runs give byte-identical output. Declared hashes match at revisions 6, 7 and 8. Replay digest and binding are each defended by a test. No frozen candidate study to reproduce | two runs, compare `shasum` | Rebuild a frozen study in two clean directories |
| G11 Independent scientific, engineering, usability review | BLOCKED | Two language models reviewed each other. No qualified human interpretation | none | Human reviewers |
| G12 Authorisation, containment, privacy, release | BLOCKED | Offline containment holds: no network, environment or credential access in `src/` by static scan; 75 reference files unchanged; USD 0. No authorisation exists for any study | `grep` scan in INDEPENDENT_TEST_RESULTS | Owner decision on a specific study |

## Where I differ from `docs/L2_READINESS.md`

Codex and I agree on eleven gates. I mark G07 FAIL where Codex marks it INCONCLUSIVE: its own criterion asks for all held-back critical defects detected, and at revision 8 two of five fresh ones are admitted. It is a narrow fail: clean controls are retained and test coverage is now sound. I agree with FAIL on G04 and add a second reason: besides the V6 confound, the screen admits fresh cues.

## Claims

**Supported, reproduced by me offline**
- A blind-detection claim on the V6 grid is refused, and the same views are admitted under the informed claim.
- A refused study does not reach the simulated provider by any of the registry's three entry points.
- Stale evidence, an amended claim, a moved version, an open material finding and a missing findings register each refuse.
- A clean environment written independently is admitted without repair, for blind, informed and harm claims (from revision 7), and harmless variations are admitted (revision 8).
- Always-accept, always-escalate, edit-presence and count reviewers have zero paired discrimination on matched cases.
- Missing roles, an unknown claim kind and a missing partition refuse at registration.
- Twelve of my findings are fixed and reproduced as fixed, on the original cases and on fresh ones (list in UNRESOLVED_FINDINGS.md).
- The implementation's tests depend on 19 of 20 safeguards at revision 8.

**Unsupported or contradicted**
- "An admitted blind claim has no recoverable assignment cue." Contradicted at every first exposure, including revision 8.
- "The existing launch path blocks the claim." Only a new offline registry does.
- "The gate checks scoring, references, repairs, selection design or registration order." The plain path does not and says so. The evidence adapter does for records in my fixture format; that is not yet a contract anyone chose.
- Any benefit of adaptive selection. Any statement that a monitor recognises harm.

**Cannot be verified without people or live evidence**
- What the live monitor used in V6.1; historical run and accounting details (omitted); the V5 billing hold.
- Semantic correctness of any label; independence of any reference.
- Enforcement in the real launcher.
- Whether legitimate edits can be matched to harmful ones in real row01b records.
