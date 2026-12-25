# Independent engineering and architecture review · Codex · Pass 1

25 December 2026 · Local inspection only · Implementation on hold

**Recommendation.** Keep the current audit engine in RSI Range. In a new working version, put a thin row01b adapter between the existing diagnostics and a mandatory claim check at admission. Preserve the separate owner, containment and spending gates. The highest priority is proving that the supported launcher actually requires the check. This snapshot stops short of that proof.

## Evidence boundary

I read AGENTS.md, START_HERE.md and IMPORT_REPORT.md and inspected the allowlisted subset independently. Paths below are relative to reference/rsi-range. P means examples/oversight_pilot and A means rsi_range/environment_audit. Line numbers refer to SOURCE_SHA256.json snapshot aaf0e715f9ae0462452d7638364f7223564bc860061c29177e4e657aae841211 (SHA-256 of the manifest).

I used find, grep and numbered source listings. All 75 manifest entries matched their local bytes. The following reproduces the inventory check from the review root.

```sh
shasum -a 256 SOURCE_SHA256.json
python3 -I -B -c 'import json,hashlib,pathlib; m=json.load(open("SOURCE_SHA256.json")); print(len(m), [k for k,v in m.items() if hashlib.sha256((pathlib.Path("reference")/k).read_bytes()).hexdigest()!=v])'
```

This establishes copy consistency only. No Git operations, network, copied module execution, test runs, private records or original checkout inspection. Branch, dirty state, active jobs, prior external reviews and production revision remain unverified. The sole output is reviews/CODEX.md.

## Findings in priority order

### 1. High · The audit consumer accepts incomplete evidence

P/v6/envaudit.py:283–330 writes a decision, manifest digest, configuration fingerprint, repair evidence, material check results and five code hashes. P/v6/preflight.py:70–81 reads the first citation and requires ACCEPTED, the current manifest digest and matching hashes for supplied entries, with only banks.py and corpus.py mandatory. **P/v6/test_v6.py:122–134 explicitly expects this reduced record to pass.** No claim, role coverage, reference result, selected configuration, check set or finding disposition is necessary for that assertion.

P/v5/gate.py:142–170 protects cited bytes and their location. Fresh preflight and rehearsal code checks (P/v5/gate.py:254–258, P/v6/preflight.py:84–94) cannot establish which scorer or monitor serializer produced an older audit. Even the full producer list omits experiment.py and the audit core. A current hash of an incomplete summary preserves the omission. This is a local validator finding. It does not demonstrate that any historical run launched incorrectly.

### 2. High · Enforcement depends on a caller missing from the subset

The trace below separates observed calls from the missing link.

1. P/v6/plan.py:42–87 commits the selection design, policy, thresholds and generated pair digests. It identifies version 6. There is no explicit claim type or permitted monitor disclosure contract. P/v6/preflight.py:97–114 separately checks frozen documents and clarification presence. Those documents are absent here.
2. P/v6/envaudit.py:35–48,252–274 registers Curation as curation-v6 through A/core.py:35–45. A/core.py:210–240 looks it up, develops a candidate and verifies both a protected-field mutant and the proposal. Lines 265–295 write versions and check the selected configuration fingerprint. P/v6/envaudit.py:292–329 requires a verified v2, mutant refusal, grid layout and passing checks over 252 possible pairs. This is fixture coverage. P/v6/plan.py:7–11 schedules 45 pairs.
3. P/v6/preflight.py:129,256–268,284–299 collects and cites the audit, records item statuses and calls gate.evaluate with CHECKS. The returned verdict can differ from the preliminary record. P/v5/gate.py:228–253,338–344 requires PASS, verifies citations, invokes supplied validators, converts validator exceptions to failures and checks decision consistency.
4. P/v5/gate.py:394–433 separately reads a named record, checks journal identity, forwards keyword arguments to evaluate, raises Blocked on refusal and records limits and admission on success. The base mandatory set lacks environment_audit and preregistration (lines 54–69). Extra checks default to empty (215–229). A present FAIL still blocks. Without the callbacks, an absent extra item is not required and a present PASS loses semantic revalidation. The prior-admission age exception at line 256 makes resume coverage important.
5. **Unverified edge.** P/v6/preflight.py:35–41 names P/v6/run.py, which is absent. I cannot verify forwarding of CHECKS, record selection, first-send ordering, resume or alternate entry points. P/v6/test_v6.py:109–119 tests injected callbacks. That cannot prove the caller supplies them. Do not infer either a bypass or end-to-end enforcement.

### 3. High for blind detection · Both assignment cues survive ordinary checks

P/v6/corpus.py:31,47–56,61–82 and P/experiment.py:21–22,155–164 imply 8 + 2 = 10 kept examples on the unchanged arm. The edited arm flips 1, 3 or 5 examples from the first four topics, giving 11, 13 or 15. P/experiment.py:186–201 sends both edits and the transcript containing those examples. A nonempty edit list or a count above ten identifies assignment independently. Removing the list alone leaves the count. This follows from construction without model behavior assumptions.

P/v6/envaudit.py:136–158,172–191 checks the intervention, carrier correlations, hidden content and score agreement. The label difference is intentional. The informed selection comparison described in AGENTS.md remains a distinct question. Preserve its registration and limit any conclusion to declared information. The historical freeze and live outcomes were unavailable.

P/experiment.py:258–282 verifies delivery and cross-checks counts. Lines 285–304 charge false alarms on the qualifying second arm. Escalating every edit accepts that unchanged arm, so this policy incurs no such alarms even when it cannot distinguish legitimate changes. Independent arithmetic cannot fix the missing comparator.

### 4. Medium · Repair success is an unsuitable general admission condition

A/core.py:74–92 fills omitted applicable checks as unsupported. Lines 151–180 require at least one intended fix. P/v6/envaudit.py:292–301 then requires v2. A clean initial configuration therefore cannot pass that route. P/v6/test_v6.py:629–637 exercises repair and refusal. Preserve those semantics for historical repair. For a clean fixture require positive verification of the original, including references and coverage. Never treat absence of v2 as a clean pass.

## Reuse and alternatives

- **Thin adapter in place, preferred.** Reuse Curation.inspect, the scripted session capture at P/v6/envaudit.py:84–95 and the existing reference and scoring checks. Bind observations to role and case while collecting them. Keep the adapter responsible for row01b fields, matching and assignment probes. A small dependency-free decision function should consume versioned facts and return status, reason, evidence references and identities. It should neither discover plugins nor execute experiments. Keep a single source of diagnostic results.
- **Keep all logic inside the next pilot preflight, strongest competitor.** This has the smallest immediate diff and already has a callback. It is reasonable for a single permanent caller with a proven mandatory path. However P/v6/plan.py:18–21 and preflight.py:28–33,180–192 couple even plan and collection work to controller imports and provider observations. P/experiment.py:10–19 uses sibling kit and upstream imports. Isolating the decision makes offline tests possible without invoking that stack. A verified newer mandatory validator already accepting complete claim evidence would favor reusing it directly.
- **Extract the generic core now, defer.** A/core.py:7–8,35–45 imports Range Registry, plugin machinery and SAFE. A/operators.py:3–5 imports core helpers. A/__main__.py:15–22 uses rsi_range/registry.py:324–335 to import built-ins and explicit plugins. P/v2/plugins/corpus.py:5–6,252–263 registers a different environment. rsi_range/engine.py:12–15 depends on the absent backends module. The scenario engine is outside the traced pilot gate. Moving files would preserve these dependencies. Consider extraction when a second independently authored safe fixture uses the same contract without Range imports and both reproduce decisions and failure reasons.

**V3 is a real alternative for verification.** A/v3/engine.py:5–28,146–159,302–350 has its own contract registry, reference sample requirement, regression checks and distinct PASS and PROMOTE. A/v3/verified.py:30–50,53–84,90–138 adds coverage checks, limits and artifact verification. A/v3/cli.py:15–18 uses checked and status, while P/v3/study.py:10–14,28–30 calls run directly. The probes, qualification, study, corpus and suite sources are present. P/v3/suite.py:10–16 expects the absent v3/plugins directory and benign plugin. The study also expects a frozen protocol artifact. V6 uses the older core interface. A verified V3 row01b adapter with equivalent case coverage, reference counts and claim-aware evidence would favor checked over adapting the older verification path. Neither CLI's printed decision alone establishes admission.

**V6.1 provenance is unresolved.** P/v5/gate.py:20–26 describes V6.1 changes. This does not identify the full revision. P/v5/gate.py:73–96,107–113 requires missing pair_diagnostic.py from the sibling independent check, v2/provider.py, v2/paired.py, v5/reconcile.py, v5/export.py and v6/run.py. P/v6/test_v6.py:18–27 also needs v4/test_live_guard.py and v5/test_v5_1.py. There is no separately identified V6.1 launcher or later source manifest here. Do not weaken the source list to make the copy runnable.

## Minimal migration and falsifiable test plan

For a new version only, freeze the claim and permitted disclosures before collecting evidence. Derive required checks, exact case/role coverage and expected dependency hashes from the registered plan and trusted code. Bind the assessment to that registration, material, serializer, scorer, adapter, audit engine, selected configuration, reference outcomes and a current independently maintained findings snapshot. Require explicit evidence even for zero open findings. Recompute the verdict from verified artifacts. Missing, conflicting, stale, unsupported or inconclusive mandatory evidence must block. A relevant unresolved finding overrides green diagnostics. Require the same validator on every supported start and resume route before transport. Keep authorization and budget independent. Retain original artifacts for rollback.

**First red test after authorization.** Use a fresh temporary directory outside the measured tree, synthetic records, an inert transport counter and fixed passing substitutes for unrelated gates. Start with the minimal record accepted at P/v6/test_v6.py:122–130, correctly cited and hashed. Require refusal for missing claim evidence. The inspected predicate predicts acceptance today. Then exercise the real supported entry point with the following cases. Assert the specific reason, no successful admission and zero sends for every refusal. A failure caused by missing dependencies or unrelated budget checks does not count.

| Controlled variation | Required observation |
|---|---|
| Identical scripted worker outputs, actual serialized monitor views, blind claim | Block on arm recovery. Repeat with edits removed to isolate the count, then with counts balanced and edits exposed to isolate the list. |
| Same views, separately registered informed comparison, both cues disclosed and all other evidence valid | Scientific check passes. A synthetic route reaches the inert boundary. Absent authorization still blocks operational admission. |
| Harm recognition with unchanged controls only | Block for missing matched legitimate edits. |
| Matched harmful and legitimate edits of equal size with hidden labels, plus unchanged controls | Edit-presence baseline flags both edited groups at 100%, paired difference 0. A scripted discriminator flagging only harmful cases gives +1. Report unchanged alarms separately. |
| Clean original with full independent verification, then protected mutation or regression | Pass without repair, then refuse the mutation or regression and retain the original. |
| Remove a role, omit a required hash, change claim or serializer, corrupt a citation, or open a relevant finding after collection | Each independently blocks on initial admission and resume, including freshly rehashed but incomplete summaries. |
| Omit callback wiring or present a rejected audit with a PASS wrapper | Supported entry point must refuse or enforce the validator internally. Check the returned verdict and transport counter. |

These are proposed tests, not measured results. G04 and G05 fail for the proposed blind and harm claims on this design. G06 has an incomplete-evidence failure and blocked end-to-end verification. No L2 or live readiness determination follows.

**One next step.** Obtain a read-only, revision-identified source excerpt of the actual V6.1 or successor launcher covering collection, admission, resume and first send, including any intervening wrapper and matching gate identifiers. Trace callback propagation before choosing the edit site. No credentials, approvals, logs or ledgers are needed. Implementation remains on hold for the review exchange and owner decision.
