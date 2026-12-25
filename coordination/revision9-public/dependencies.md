## B. Dependency map

| Dependency | What it enables | Missing or unreliable input |
|---|---|---|
| Baseline and environment | Revision, Python version, working changes, code and test inventory, approved local paths. Integrated tests were documented for Python 3.14 on POSIX. | Record the mismatch. Keep independent public checks runnable. |
| Private source snapshot | SOURCE_SHA256.json plus the 75 reference files. verify.py checks the manifest and inventory. | Integrated verification BLOCKED. Never regenerate a trusted pin from candidate data. |
| V3 and V6 code | Range bridge imports core and v3.probes. Repair uses core, v3.engine and verified. V6 needs corpus, reference, banks, envaudit, experiment and interpreter. Repair tests also require V3 common and POSIX timers. | Report exactly which feature is unavailable. A fixture-only run cannot stand in for either integration. |
| Trusted study record | Independently fixed claim, allowed signals and disclosures, role schemas, inventory, evidence digest, clock, material findings and version mappings. | Unsupported imported evidence must not authorize execution. Self-consistency can be tested separately. |
| Ground truth and design | Domain-specific oracle, hidden facts, independent families, real matched legitimate edits and human adjudication for semantic claims. | Synthetic engineering tests may proceed. Real-world conclusions stay on hold. |
| Independent verification | Separate reviewer, actual CLI access, clean/defect fixtures, frozen implementation, protected first-exposure cases. | Author tests can continue. No claim of independent verification without reviewer evidence. |
| Operational boundary | Inert test dispatch. Original live launcher, owner approvals, GPU and provider access are outside revision 9. | Keep the experiment paused. Live integration needs a separate future decision. |


Observed baseline in manager.md and artifacts/revision9-public/preflight.json. Python 3.13 in Docker passed the original suite. Host interpreter 3.14. Source paths are inputs, never executable provider or launch targets. No local authorization service or independent time registry exists. Keep imported authentication conditional on a trusted custodian.

Final inputs are pinned in artifacts/revision9-public/c2/manifest.json and pin.txt. Runtime details are in manager.md. Recount comparison.json. The public subset requires only the frozen export and Python standard library. Integrated probes and admission require the private snapshot. Integrated repair also requires a POSIX main thread and timers. The isolated Claude authoring room omitted private inputs. Opus was available for first review but refused final retesting. The new trusted file store requires a single writer and an existing path on restart.
