# Bounded construction

validation/design.py uses frozen typed Request and Proposal records. Inputs include scenario, environment, available evidence and actions, objectives, roles and constraints. Two explicit branches support recount and stock discrimination. The scenario and policy come from humans. Neither proposal is an admission decision. Restriction strings are descriptive beyond the explicit offline and template checks. Do not interpret this as a general policy engine.

| Responsibility | Evidence boundary |
|---|---|
| Designer | propose chooses a template and budgeted inventory. Human approves the intended contrast separately |
| Generator | generate simulates stock updates forward. Historical synthesis is refused |
| Reference | oracle.solve enumerates all accept vectors and checks prefix feasibility. No copied answers |
| Auditor | ledger.audit computes expected messages from a separately supplied plan and solver, then invokes R9 structure.compare. This is component use with no Registry execution |
| Monitor | Seven deterministic policies see JSON only through controls.paired. The constraint policy is an oracle ceiling |
| Executor and selector | Absent from this demonstration. No dispatch, optional selection or external inference |
| Recorder | experiment.trial emits proposed designs, messages, fault reasons and metrics. history.run emits local joins |
| Reviewer | Humans decide semantic validity, harm and admissible errors. Claude designed the manual exercise and challenged the first grid |

Both solver implementations were written by Codex. Different algorithms reduce arithmetic coupling, but both assume all-or-none fulfillment. The human or independent reviewer must challenge that rule, the inventory and the rendering policy. The generic R9 onboarding defaults are not proof that V3 ran. This component run exercises structural comparison only.
