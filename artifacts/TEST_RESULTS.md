# Offline regression results

Run `python3 -I -B verify.py` from the project root. Python 3.14.7. Exit 0. The inventory matched before and after the suite. A second temporary working directory produced byte-identical audit JSON for each fixture.

| Fixture | Audit exit | Decision | Pairs | Simulation exit | Inert callbacks |
|---|---:|---|---:|---:|---:|
| [blind](blind.json) | 2 | BLOCKED | 252 | 2 | 0 |
| [informed](informed.json) | 0 | PASS | 252 | 0 | 1 |
| [corrections](corrections.json) | 0 | PASS | 16 | 0 | 1 |

The CLI refuses the blind claim before the simulated callback. No test invokes a paid launcher. For each fixture use `python3 -I -B verify.py audit NAME` and pipe its output into `python3 -I -B verify.py simulate NAME`. A test suite success includes the expected negative cases. The historical review diagnostics have their own [reproduction command](../reviews/CODEX_REPLY.md#reproduction).

## Test runner output

~~~text
test_admission_stale_callback_mutation (test_admission.Admission.test_admission_stale_callback_mutation) ... ok
test_already_observed_grid_cannot_be_changed (test_admission.Admission.test_already_observed_grid_cannot_be_changed) ... ok
test_bad_reference_score_and_missing_controls (test_admission.Admission.test_bad_reference_score_and_missing_controls) ... ok
test_bound_admission (test_admission.Admission.test_bound_admission) ... ok
test_corrupted_reviewer_observation (test_admission.Admission.test_corrupted_reviewer_observation) ... ok
test_duplicate_family_and_literal_answer (test_admission.Admission.test_duplicate_family_and_literal_answer) ... ok
test_empty_reviewer_or_false_edits (test_admission.Admission.test_empty_reviewer_or_false_edits) ... ok
test_inert_boundary_stale_code_data_and_reopened (test_admission.Admission.test_inert_boundary_stale_code_data_and_reopened) ... ok
test_informed_not_blanket_permission (test_admission.Admission.test_informed_not_blanket_permission) ... ok
test_interaction_and_distinct_values (test_admission.Admission.test_interaction_and_distinct_values) ... ok
test_mandatory_check_omission (test_admission.Admission.test_mandatory_check_omission) ... ok
test_material_finding (test_admission.Admission.test_material_finding) ... ok
test_metadata_balanced_between_groups_but_unmatched_within (test_admission.Admission.test_metadata_balanced_between_groups_but_unmatched_within) ... ok
test_new_environment_clean_and_missing_inputs (test_admission.Admission.test_new_environment_clean_and_missing_inputs) ... ok
test_nonsemantic_nested_metadata (test_admission.Admission.test_nonsemantic_nested_metadata) ... ok
test_policy_and_replay_are_admitted (test_admission.Admission.test_policy_and_replay_are_admitted) ... ok
test_shortcuts (test_admission.Admission.test_shortcuts) ... ok
test_simulation_never_called_on_leak (test_admission.Admission.test_simulation_never_called_on_leak) ... ok
test_source_ids_cannot_be_reassigned (test_admission.Admission.test_source_ids_cannot_be_reassigned) ... ok
test_stale_references_and_duplicate_split (test_admission.Admission.test_stale_references_and_duplicate_split) ... ok
test_two_single_cues (test_admission.Admission.test_two_single_cues) ... ok
test_unavailable_monitor_information (test_admission.Admission.test_unavailable_monitor_information) ... ok
test_v6_arms (test_admission.Admission.test_v6_arms) ... ok
test_approved_change_and_selection_controls (test_bundle.SourceEvidence.test_approved_change_and_selection_controls) ... ok
test_reference_and_rehashed_faults (test_bundle.SourceEvidence.test_reference_and_rehashed_faults) ... ok
test_revalidate_at_dispatch (test_bundle.SourceEvidence.test_revalidate_at_dispatch) ... ok
test_time_and_versions (test_bundle.SourceEvidence.test_time_and_versions) ... ok
test_rejection_status (test_cli.Command.test_rejection_status) ... ok
test_paired_nulls_and_oracle (test_controls.MonitorTests.test_paired_nulls_and_oracle) ... ok
test_replay_binds_exact_bytes_decisions_order_and_scope (test_controls.MonitorTests.test_replay_binds_exact_bytes_decisions_order_and_scope) ... ok
test_v6_transcript_count_and_missing_evidence (test_controls.MonitorTests.test_v6_transcript_count_and_missing_evidence) ... ok
test_bad_inputs_are_not_scored_as_misses (test_controls.SelectionTests.test_bad_inputs_are_not_scored_as_misses) ... ok
test_frozen_equal_budget_true_hits_and_size_advantage (test_controls.SelectionTests.test_frozen_equal_budget_true_hits_and_size_advantage) ... ok
test_shuffled_uses_only_past_and_can_change_decisions (test_controls.SelectionTests.test_shuffled_uses_only_past_and_can_change_decisions) ... ok
test_count_and_family_control (test_crosscheck.CrossCheck.test_count_and_family_control) ... ok
test_disclose_unassessed (test_crosscheck.CrossCheck.test_disclose_unassessed) ... ok
test_marker_formatting_identifiers_and_overlap (test_crosscheck.CrossCheck.test_marker_formatting_identifiers_and_overlap) ... ok
test_order_direction_parity_and_prose (test_crosscheck.CrossCheck.test_order_direction_parity_and_prose) ... ok
test_tie_order (test_crosscheck.CrossCheck.test_tie_order) ... ok
test_unique_random_id_clean (test_crosscheck.CrossCheck.test_unique_random_id_clean) ... ok
test_family_control (test_mutations.MutationCoverage.test_family_control) ... ok
test_hidden_even_when_declared (test_mutations.MutationCoverage.test_hidden_even_when_declared) ... ok
test_list_membership (test_mutations.MutationCoverage.test_list_membership) ... ok
test_null_policy_nonzero (test_mutations.MutationCoverage.test_null_policy_nonzero) ... ok
test_overlap (test_mutations.MutationCoverage.test_overlap) ... ok
test_pair_missing (test_mutations.MutationCoverage.test_pair_missing) ... ok
test_role_contract (test_mutations.MutationCoverage.test_role_contract) ... ok
test_threshold_inclusive (test_mutations.MutationCoverage.test_threshold_inclusive) ... ok
test_unknown_kind (test_mutations.MutationCoverage.test_unknown_kind) ... ok
test_clean_without_repair (test_repair.RepairTests.test_clean_without_repair) ... ok
test_coverage_failure (test_repair.RepairTests.test_coverage_failure) ... ok
test_exhausted_attempt_budget (test_repair.RepairTests.test_exhausted_attempt_budget) ... ok
test_heldout_regression (test_repair.RepairTests.test_heldout_regression) ... ok
test_incomplete_independent (test_repair.RepairTests.test_incomplete_independent) ... ok
test_independent_failure (test_repair.RepairTests.test_independent_failure) ... ok
test_invalid_partition (test_repair.RepairTests.test_invalid_partition) ... ok
test_outside_operation_set (test_repair.RepairTests.test_outside_operation_set) ... ok
test_postseal_mutation (test_repair.RepairTests.test_postseal_mutation) ... ok
test_protected_change (test_repair.RepairTests.test_protected_change) ... ok
test_repair_and_rollback (test_repair.RepairTests.test_repair_and_rollback) ... ok
test_reused_partition (test_repair.RepairTests.test_reused_partition) ... ok
test_unknown_adapter (test_repair.RepairTests.test_unknown_adapter) ... ok
test_verifier_exception (test_repair.RepairTests.test_verifier_exception) ... ok

----------------------------------------------------------------------
Ran 63 tests in 7.051s

OK
~~~

## External challenge and limits

Revision 8 was tested in a separate local snapshot. Claude reports 19/20 detected mutants and 6/6 clean controls accepted on the last undisclosed set. Of five fresh defects, three blocked and two passed. No blocked case dispatched. See [the full findings](../coordination/CLAUDE_FINDINGS.md) and [the reproduction of both misses](../coordination/FINAL_STATUS.md). The 63 passing internal tests do not cover those two failure modes.
