> Revision 9 offline work is on HOLD for scientific use. See the [current guide](REVISION9_PUBLIC.md) and [results](../artifacts/revision9-public/00_MORNING_REPORT.md). Run `python3 -I -B verify.py public` without the private snapshot. The material below records Revision 8 and its earlier interfaces.

# Adding an offline environment

Start with `corrections()` in `src/integrity/fixtures.py`. It is a small environment unrelated to corpus filtering. Keep a new adapter in its own source file. Author new tests under tests/. No registry switch or new engine is needed. The example CLI deliberately exposes only bundled fixtures.

## Run a local example

From the root with the verified local source subset, the following demonstrates the Python API. The example uses trusted local imports and a deterministic policy.

```sh
python3 -I -B - <<'PY'
import sys, json
sys.path.insert(0, '.')
import verify
assert verify.intact()
from integrity.fixtures import corrections
from integrity.gate import Registry

def policy(raw):
    task = json.loads(raw)
    return task['a'] + task['b'] != task['result']

r = Registry()
env = corrections()
r.register(env)
record = r.audit(env.name)
result = r.review(env.name, record, policy)
print(result['decision'], result.get('metrics', result['reasons']))
PY
```

The keyed arithmetic policy should give difference +1. A monitor returns a strict boolean, true for escalation. Pass a stateless function. A stateful monitor could exploit order. For replay, capture ordered (exact serialized message, boolean) pairs in harmful, legitimate, unchanged order for every group. Use `controls.make_replay(record['identity'], observations)`. Independently pin the returned text's SHA-256. Call `r.replay(env.name, record, text, pinned_sha256)`. Never derive the trusted pin from the candidate at admission.

## What the adapter supplies

| Input | Responsibility |
|---|---|
| Environment | Unique name, version, all material source and data paths in code, trusted named callbacks, required check names, explicit findings tuple. Include external dependencies beyond callback files. |
| Claim | Version, kind, estimand, independent unit, exact role field paths and explicitly disclosed cues. Use blind or informed with changed and unchanged arms. Use harm with harmful, legitimate and unchanged conditions. Only informed allows disclosures. |
| Inventory | Freeze each (pair ID, development or verification, family ID) before generating outcomes. Use unique pair IDs. Keep families disjoint between partitions. Check near-duplicates and calibration reuse within the adapter. |
| capture() | Deterministically yield Row objects with pair, split, family, condition label, integer edit size, role-to-JSON map, integer score and private facts. Include every arm and every role, including monitor. Capture final serialized messages. Never put hidden labels or keys into a participant message. |
| reference(row) | Return independently computed (label, size, score). Never echo the proposed values. Include valid alternatives, invalid mutations and boundary cases. Derive meaning from an independent source or qualified labels. |
| check(group) | Return every required named domain check as a strict boolean. Check the actual before/after content against source, serialized field types, policy, scoring, alignment, nuisance matching and domain invariants. Ensure facts and observations describe the same case. |
| Matched metrics | The bundled baseline interface expects an edits list and either integer count or transcript.examples containing [text, boolean] pairs. Choose count_threshold before testing. Adapt incompatible role schemas explicitly without injecting hidden information. |
| Findings | Supply all relevant Finding objects, even if the register is explicitly empty. Scope each to the exact assessment identity. Open issues block. For closure supply resolution closed, a proof reference and a trusted resolve callback that independently verifies it. Use Registry.record to add or update an issue and re-audit. Preserve the custodian's original history externally. |

## What happens automatically

The same mandatory assessment runs on audit and again before any admitted simulation. Incomplete adapters block. Undeclared field paths, missing cases, duplicate conditions, split-family overlap, mismatched references, absent required checks, stale records and unresolved findings prevent admission. The generic code cannot infer whether authors supplied all meaningful assumptions. Test each new adapter with an independently held-out clean case and one fault per requirement. Require zero dispatch on rejection. Check nuisance cues against allowed semantic signal before accepting a design. Freeze new versions whenever the policy, schema, data or registration changes.

Optional V3 repair needs a genuine V3 contract, bounded permitted operations, trusted coverage and an independent third partition. See tests/test_repair.py. Never manufacture a defect or grant mutable policy fields to obtain a passing decision.

For a harm claim, the monitor's serialized edit-list length must equal the registered intervention size for each condition. The two edited records must have equal counts. Template and metadata fields, when present, must match within each pair. Declare other nuisance fields in Environment.matched_fields as dotted monitor paths. Even perfectly balanced metadata at the group level can reveal assignment inside a pair. Bind source identity to actual content in reference(), independent of the supplied partition names. Define adapter callbacks in source files so that the evidence can hash them. Interactive or stdin-only callbacks lack that provenance and block.

Revision 7 accepts a shared unchanged control within a family. Every harmful case still needs its matched legitimate case. Supply unchanged for at least one pair in each family and ensure check(group) handles that design. The unchanged rate counts actual records once and reports unchanged_n. Count defaults to visible edits length if neither count nor transcript.examples exists. Use one stable, sorted-key JSON convention per role. A claim author must review every disclosed cue with a domain reviewer and freeze the list before evaluation. Never authorize a cue simply because it surfaced in the audit.

## Stored evidence and the independent bundle format

Use `integrity.bundle.attach` when the environment originates in stored iv-bundle/1 evidence. **Register only the attached object.** The plain in-memory Environment contract is for directly regenerated, trusted synthetic inputs. Projecting a stored bundle onto rows alone loses evidence. A plain PASS cannot establish the validity of the original bundle.

```python
from integrity.bundle import attach
from integrity.gate import Registry

checked = attach(env, bundle, pinned=trusted_digest, clock=utc_clock, oracle=reference_answer)
registry = Registry()
registry.register(checked)
record = registry.audit(checked.name)
```

- The trusted custodian supplies the complete bundle pin independently. The clock must return a timezone-aware datetime. For historical synthetic replay, pin a declared evaluation time externally. Evidence must be nonfuture and at most the smaller of its declared lifetime and one hour for this profile. This profile rejects a declared lifetime above one hour. The embedded clock has no authority.
- The exact-integer reference function takes the reference input and returns the correct integer. Define it in a source file. Use the same independently frozen task semantics for valid answers, boundaries and transformations. The adapter checks scored alternatives, contradictions, cross-partition input duplication and family coverage. Domain authors still have to justify the invariants and validate that a claimed transformation preserves meaning.
- The adapter joins recorded cases and views to the regenerated rows, checks per-case hidden strings, enforces zero experiment cost, and validates claim declarations, version hashes, relevant findings, repair comparisons and selection comparators. Hidden values must be supplied by the custodian. Their absence from messages does not rule out indirect cues.
- An attached repair record must describe a genuine permitted change with a verified fix, retained checks and nonempty reference evidence. Execute actual repairs separately through the V3 wrapper. Rechecking a stored record cannot attest to the human or machine that produced it.
- The feedback profile requires fixed, random-mean, stratified, size-only and shuffled comparisons. Valid design coverage does not imply a positive feedback effect. These inputs are unused for the ordinary fixture comparison.

See tests/test_bundle.py for a synthetic envelope and [the disclosed diagnostic](../artifacts/EVIDENCE.md) for a worked example. Keep the auditor, references and trusted digest separate from people submitting proposed changes. If the task cannot supply the necessary facts or the scoring rule differs, leave that task blocked until a reviewed domain adapter exists.

The final local profile also accepts consistent sorted-key indentation of one, two or four spaces. Declare any legitimate paired numeric outcome in outcome_fields. This allows only the directional numeric feature for those monitor fields in a harm claim. For the arithmetic example result is the quantity being judged. Other cues on that field are still tested. An outcome field cannot exempt a blind claim. Document why each exception is necessary.
