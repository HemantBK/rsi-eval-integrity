# Real-data validation v1

[Executive decision](../artifacts/real_data_validation/00_EXECUTIVE_DECISION.md) · [Public reproduction](../artifacts/real_data_validation/REPRODUCE.md) · [Evidence](../artifacts/real_data_validation/) · [L2 assessment](../artifacts/real_data_validation/12_L2_READINESS_UPDATE.md)

This review branch adds a retrospective adapter, an annotation workflow and two proposal templates to frozen Revision 9. See the reproduction guide for the standalone test commands and the separate private-input boundary. The repository root README describes the underlying Revision 9 release.

- design.py builds typed proposals and synthetic cases.
- oracle.py and manual.py exercise the independent constraint formulation and disclosed challenges.
- ledger.py and experiment.py compare exact messages and monitor policies.
- test_work.py covers generation, structural faults, references and recount mechanics.
- history.py independently recounts corpus membership. select.py and reproduce.sh are for the authorized private corpus layout only.
- annotation.py requires a local recount and produces confidential mappings. Use only the blank public examples for review.
- external.sh requires the separately supplied external diagnostic. verify_outputs.py compares private evidence, including confidential forms. Neither is part of standalone verification.

No proposal grants authority to run a study.
