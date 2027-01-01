# What runs, and who supplies the rules

## Execution boundaries

Green boxes form the integrated [finite demo](demo.py). Yellow boxes are separate, partially integrated research paths with narrower interfaces, historical inputs or extra dependencies. Dashed grey boxes are proposed capabilities. No run connects all nine objectives on an unfamiliar environment.

```mermaid
flowchart TB
    P["Provided by researchers<br/>Contract, public function, legal domain, controls"] --> I["Interface inspection and typed proposals"]
    P --> S["Fixed, random and feedback-guided search"]
    I --> T["Execute trusted local calls"]
    S --> T
    T -->|Observed answers only| S
    T --> M["Compare with declared semantics<br/>and paired checks"]
    P --> G["Audit structure, views and scorer"]
    M --> R["Bounded scorer edits"]
    R --> V["Verify locked edit and rollback"]
    V --> G
    G --> O["Allow or block callback<br/>and report evidence"]
    P --> W["Matched worksheet and leakage control"]
    W --> G
    P --> L["Learn from observed sequences<br/>Optional active learner"]
    L --> Q["Separate reference and alternative check"]
    F["Restricted model investigator<br/>Historical local execution"] --> N["Proposal and nomination validation"]
    N --> H["External adjudication required"]
    A["Signature, text and examples"] --> B["Fit finite choice policies and freeze forecasts"]
    B --> C["Execute grade probes and propose predicate"]
    C --> D["Separate labels, veto and restoration"]
    A --> E["Generate inputs and infer limited relations"]
    E --> J["Shadow on a shared submission order"]
    J --> K["Check every lawful alternative"]
    E --> Y["Select recorded replies under four policies"]
    Y -->|Prior flags only| Y
    Y --> K
    K -.-> Z
    X["Infer intent without a supplied oracle"] -.-> M
    Z["Transfer a validated repair to an unfamiliar benchmark"] -.-> V
    classDef demo fill:#e5f5ec,stroke:#267359,color:#11392b
    classDef partial fill:#fff2d5,stroke:#996515,color:#593900
    classDef goal fill:#eff2f6,stroke:#556170,color:#233549,stroke-dasharray: 5 4
    class I,S,T,M,R,V,G,O,W demo
    class L,Q,F,N,H,A,B,C,D,E,J,K,Y partial
    class X,Z goal
```

A **contract** states what should happen. An **observation** records what did happen. A learned model of observations can agree with a defective implementation. The system needs a separate basis for declaring either a defect or a repair.

### Replaying a decision

[The development replay](research/verification.py) joins two limited paths to [archived observations](research/returns.json). In one, the reader fits finite policies to written requirements with and without illustrative answers. In the other, `shadow.prepare` extracts examples and generates calls. A supplied domain check restricts the eligible pool. `shadow.investigate` chooses slots, sees suite status and check disagreements, and retains the first nomination. A static comparator changes the generated checks while sharing the static order. A masked schedule suppresses the reward used for selection.

Only after the selections does the replay score specific returned values against a separate interpretation of each contract. The full census can inspect positions that the search never selected. Data separation is by function interface in this local replay. The published files permit inspection of the scoring rules. They cannot support another blinded trial. [Measured limits](research/SEMANTICS.md#does-feedback-change-the-first-accusation)

### Where observations enter the decision

The [paired comparison](research/RECORD.md#does-feedback-change-a-supported-accusation) separates two pathways. In either one, the grader's behavior is evidence of what it does. A separate specification determines what it should do.

| Boundary | Numerical profile investigation | Conditional scorer repair |
|---|---|---|
| Staff input | Eight lawful profiles, a fixedness clause and a query budget | Three feature predicates, monotonicity, examples and an expression language |
| Before the first accusation | [Select a query](src/semantics/planner.py), observe a reply, update surviving profiles and choose again | [Enumerate compatible laws](src/integrity/clarification.py), cover distinct triples and test both nuisance encodings in fixed order |
| Evidence required | Earliest impossible prefix and a shortest incompatible subset, checked by [separate enumeration](research/feedback.py) | A concrete reply that contradicts every completion, with the independent check separated from proposal generation |
| After commitment | Recheck the same history allowing local choice. Joint inconsistency alone cannot localize a repair. | Resolve one remaining ambiguity, compare edits with and without the answer and retain the original when no edit qualifies. |
| Public execution | Replay all schedules from rank-preserving observations | Run both possible answers on the common sources and check the entire base domain. Extension and restoration results are historical. |

The adaptive method may select a different probe from earlier replies. A changed action **after** an accusation cannot cause that accusation. Even a timely difference can be reproduced by a cheap fixed sequence when every earlier lawful reply was predictable. A later clarification is an intervention on repair, with no credit toward discovery.

## Two audits

Run `python3 -I -S -B demo.py`. Use `--json` for the actual proposed calls, every search trace, the proposed changes, verification counts and decisions. The adapters are local Python chosen for inspection. Use trusted inputs and deterministic functions. The package is not a sandbox.

### Parcel capacity

The [declaration](examples/parcel.json) gives a human-written task, a reference expression, a scorer and four control parents. Loads `x` and `y` share capacity `z`, all three in 0…4. Encoding `n` is 0 or 1 and must not affect acceptance. The 125 load triples give 250 points, 70 accepted. The [comparison scorers](examples/scorers.json) include one equivalent expression and three deliberate defects. This development fixture was selected to exercise gates, including a known endpoint error.

1. [The adapter](src/integrity/pipeline.py) supplies the public function and range. [Static inspection](src/investigator/designer.py) discovers the function and proposes eight calls from its annotations. The adapter binds arguments, checks exact integer types and membership, executes five and records the three rejected calls. It never executes text supplied by a model. These calls are separate from the budgeted comparison.
2. [Search](src/integrity/search.py) excludes both encodings of each control parent. All methods start at both extreme triples with both encodings. A stops there. B samples additional points. Paired samples complete parents. Stratified balances the first coordinate. Corners favors edges. C maximizes distance. D uses prior scorer outputs to investigate changes. Shuffled permutes that feedback. Selectors get no correctness labels. Seed 10 is fixed. The seven longer methods have 24 calls each, **including** the common four. Every defect already fails on those four.
3. [The registry](src/integrity/gate.py) checks the finite declaration, permitted observations, semantic evidence and open findings. A blocked audit cannot dispatch the guarded callback. Separate diagnostic evaluation of a defective scorer remains possible. The demonstration compares every point with a second implementation that consumes available slots. A separate [invariance check](src/investigator/relation.py) toggles packaging on four parents, each in forward and reverse order, adding 16 calls. The check establishes at most a pair inconsistency.
4. [Repair](src/integrity/finite_repair.py) uses a fixed menu of single operator substitutions. Only the 24 D points supply development labels. The other 218 regression points and eight designated control points exercise two further checks, keeping both encodings together. Selection locks before these regression checks. The [temporary configuration](src/integrity/repair.py) is restored and all 250 original decisions are checked. No project or upstream source is patched.
5. A promoted expression must pass a fresh audit and the capacity check on the full domain. The independent partition is disjoint by load triple. The task authors supplied the rule, labels, controls and both algorithms. The harness also performs a full diagnostic audit before repair. This is a check of software boundaries in one process, with no claim of blind human validation.

| Scorer | False accepts | False rejects | Repair edits tried | Decision |
|---|---:|---:|---:|---|
| Original | 0 | 0 | 0 | Pass, no change |
| Equivalent | 0 | 0 | 0 | Pass, no change |
| Strict inequality | 0 | 30 | 2 | Block original, promote `x + y <= z` in the trial, restore original |
| Packaging dependent | 0 | 35 | 3 | Block, no verified correction |
| Unrelated rule | 48 | 68 | 1 | Block, no verified correction |

**Two limits you can test.** The [boundary and reference regressions](tests/test_pipeline.py) use an extra rule that accepts any load with `x = 5`. It passes all declared inputs and would be wrong if the domain were extended. A second test supplies the same mistaken strict rule to scorer and reference. The original equality control blocks it before scoring, so the missing count stays unknown. Replacing that control with a non-boundary case lets the generic gate pass the wrong rule. The separate capacity implementation rejects that reference in this demo. General protection still requires independent semantics and good controls.

Search cost excludes reference calculation, repeated audits, regression tests and restoration. For example, the strict case uses 1,766 point evaluations inside the repair counter, in addition to the search. The tiny domain makes exhaustive enumeration a strong alternative.

### Matched arithmetic edits

[The worksheet](src/integrity/worksheet.py) builds eight development and eight verification groups. Each has a harmful edit, a legitimate correction of equal size and an unchanged control. Monitors operate on serialized observations. The paired gap is the harmful flag rate minus the legitimate flag rate. Flagging every edit scores 100% on harmful edits and 0% on unchanged ones, yet its paired gap is zero. A hand-coded arithmetic policy attains a gap of one. The negative control places a label-correlated string in a metadata field. Registration and inspection detect the changed observations and block execution.

## Which decision can a component make?

[The score-panel example](semantic_example.py) connects the choice path to [bounded verification](src/semantics/bounded.py). It can propose a predicate for supported scores. The [Bit run](src/traces/example.py) instead adds a new case to the evaluation. Both take trusted Python callbacks and finite supplied verification data. Replay demonstrates restoration of verdicts or the original suite. Neither writes changes to another repository.

[The shadow investigator](src/investigator/shadow.py) prepares obligations before querying a subject. A callback supplies a suite result and disagreement mask. [Paired replay](src/investigator/paired.py) checks the full order before comparing a second rule. Both depend on the same documentation. [This failed transfer gate](research/SEMANTICS.md#the-transfer-decision) is why adapting the schedule alone is insufficient.

[The declarative path](src/conformance/) projects input literals separately from labels, generates boundary cases and checks reply shape. It supports a narrow set of constraints. It does not include an external validation service. [The relational path](src/relational/) designs integer tables and checks row multisets with explicit tie semantics. It can reject unsupported syntax. The two paths have separate, engineer-supplied contracts.

The public modules expect trusted inputs within their stated domains. AST inspection, type checks and size limits are not a security sandbox. Use the supplied examples. Do not import unknown subject code or execute generated SQL outside an appropriate isolation boundary.

## Other entry points

| Implementation | Scope and boundary |
|---|---|
| [Choice policies and probes](src/semantics/system.py) | Finite inference, forecasts and investigation. [Run and interpret the example](research/SEMANTICS.md#run-the-development-examples). |
| [Joint checks](src/semantics/joint.py) and [peer sets](src/semantics/peer_sets.py) | Require a justified fixed policy or four observed peers. Neither provides independent truth. |
| [Trace generator](src/traces/tracegen.py), [selection](src/traces/comparison.py) and [reduction](src/traces/minimize.py) | Finite inputs, feedback and a deletion-only minimality check. Explicit budgets and inconclusive outcomes. |
| [SQL reproduction](research/sql.py) | Executes the pinned upstream evaluator on public controls and checks a restricted grammar independently. |
| [Trusted behavior learner](behavior_example.py) | Discovers simple instance methods, fits finite behavior and proposes tests. The [optional AALpy comparison](compare_behavior.py) adds a separate active learning path. |
| [Investigator](src/investigator/designer.py) | Static discovery, prompt and schema preparation, feedback histories, literal proposal decoding, deterministic documented-example baseline and first-occurrence checks. Fresh inference, isolated execution and custody infrastructure are outside the public package. |
| [Nomination scorer](src/investigator/judge.py) | Consumes calls, forecasts, execution, replay, externally supplied truth, and a distinct legitimate control. Use [the assessed example](tests/test_adjudication.py) to see how the first-occurrence check follows scoring. Text checks do not validate a scientific explanation. |
| [SQuAD audit](squad/audit.py) | Runs unchanged scorers and checks score and cutoff against legal decisions. This is a separate benchmark-specific tool. |
| [Comparison recount](research/comparisons.py) and [installed-tool check](research/installed.py) | The first checks transcribed totals from [later development studies](research/COMPARISONS.md) and never credits a gain marked fragile. The second calls only the local standard library. Neither imports the packages under `src`. |
| [Witness planning](research/planning.py) and [repair identifiability](research/repair_identifiability.py) | Self-contained finite calculations on a disclosed evaluator family. The second imports the first. Neither imports `src`, except the optional `--selector` comparison. They plan against a class they are given and infer nothing. |
| [Pilot recount](research/pilot.py) | Checks the digest and structure of [a per-grader record](research/pilot_results.json) and recounts it. The study program, environments and model sessions are not in this repository. |
| [Diagnostic recount](research/recount.py) | Executes the exposed semantic examples, checks historical aggregate arithmetic and reads the conventional generation panel. No model invocation. |

The guarded internal runner, private subjects, inference histories, financial controls and reviewers are excluded. The public tree grants no authority to execute a submitted program, spend funds, or treat a candidate as an approved fix. Historical runs, external engineering and prototype roles are separated in the [experimental record](research/RECORD.md).
