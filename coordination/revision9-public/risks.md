# Risk register and route inventory

Initial review before modifications. verify.py checks the private tree then runs unittest or Registry.audit, or reads JSON and calls Registry.execute with list.append. Registry.review delegates to execute then matched with raw strings. Registry.replay validates replay before review, which can mask failed admission. Registry.record mutates only one in-memory mapping. Registration never dispatches. assess is a pure diagnostic. controls.paired and matched score callbacks outside the registry without study authority. select reads a complete synthetic table. repair writes local V3 traces and returns a candidate or rollback, with no execution authority. Independent adapters can currently omit evidence and invoke simulated callbacks. No live or resume path exists here.

Open risks beyond checklist counts include shared generator errors in a frozen reference, post-hoc choice among valid contracts, complete evidence carrying an invented chronology, same-name test substitutions, stale reports after a failed command, biased selection ties, replay with precomputed labels and callback state persisting between reviews. A successful diagnostic says nothing about transmissions, timing or retries outside the captured messages. Joint false positive rate cannot be inferred by adding overlapping case counts. Retain holds unless directly resolved.

## C2 disposition

| Risk | Evidence | Resolution |
|---|---|---|
| Infrastructure credited as science | c2/negative.txt, prerequisites.txt, routes.json | Structured protocol verified for tested failures. Unsupported raw stderr receives no credit. |
| Frozen source or test substitution | c2/manifest.json and test_snapshot | Closed for tested byte changes under an external pin. Trust in manifest custodian remains. |
| Post-hoc recipe choice | adapters/registration.py and c1/claude.md | Fixed external scenario mapping for disclosed tests. HOLD general intake without independent review. |
| Shared generator or permitted semantic cue | c2/regression.ndjson tt-* | HOLD arbitrary external tasks. Need independent generator and human semantics. |
| Vanishing findings | c1/reproduce-store.txt and c2/routes.json | Resolved in a common trusted store. HOLD competing stores, concurrent updates or rollback. |
| Monitor order or replay leakage | test_recorded_presentations, mon-D-* | Ordinary order baselines refused. HOLD malicious callbacks and live session isolation. |
| Future data or cheap selection proxy | test_selection_future, 08_ADAPTIVE_EVALUATION.md | Synthetic only. No superiority interpretation. |
| Repair rollback or output reuse | c2/repair.ndjson | Resolved for fixture. No promotion authority. |
| Worker access and first-exposure bias | c2/claude-blocker.txt, 04_INDEPENDENT_VERIFICATION.md | Independent retest blocked. Original bank now disclosed. |
