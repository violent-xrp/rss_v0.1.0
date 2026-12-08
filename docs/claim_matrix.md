# RSS Claim Traceability Matrix

_Auto-generated from the canonical proof registry and reviewed requirements on 2026-12-08 15:58 UTC_

This document maps Pact sections to the test functions that prove them. Each entry cites a `# CLAIM:` tag in the test source. Regenerate with `python tools/crucible/build_claim_matrix.py`.

**Boundary:** the gate reconciles registered identities and expected Pact/non-Pact requirement edges, with a non-vacuity floor for registered proofs. Standalone methods are inventoried separately. It does not — and cannot — verify that a test body semantically proves the clause it cites. Claim fidelity is a review responsibility.

**Coverage:** 125 distinct Pact sections referenced across 181 claim tags on 181 test functions.
Here, test functions means Pact-tagged registered proofs, not all registered proofs.

---

## §0.1

- `tests/test_core_runtime.py::test_runtime_default_term_pack_is_config_driven` — runtime bootstrap term pack is config-driven, not hardcoded; definition prefix also config-driven
- `tests/test_demo_reference_pack.py::test_genesis_binding_and_offline_fallback` — Genesis artifact bound from config; offline fallback summarizes governed data; shared reference pack is idempotent; ingress posture exposed

## §0.1.4

- `tests/test_core_runtime.py::test_t0_authorization_seam` — protected T-0 command gates route through one soft authorization seam without changing v0.1.0 behavior.

## §0.2

- `tests/test_core_runtime.py::test_constitution` — constitution hashing, verify_integrity, safe_stop
- `tests/test_core_runtime.py::test_constitution_load_constitution` — load_constitution: file-not-found, hash-mismatch, missing-marker, and happy-path branches

## §0.2.1

- `tests/test_core_runtime.py::test_constitution_load_constitution` — load_constitution: file-not-found, hash-mismatch, missing-marker, and happy-path branches
- `tests/test_core_runtime.py::test_genesis_blocking` — genesis tamper blocks boot; production_mode enforcement
- `tests/test_core_runtime.py::test_bootstrap_requires_genesis_before_authority` — production bootstrap verifies Genesis before restoring state or minting default authority.
- `tests/test_core_runtime.py::test_default_genesis_binding_live_verify_and_recovery` — default Genesis binding verifies live Section 0, tamper Safe-Stops, and T-0 recovery resumes.
- `tests/test_demo_reference_pack.py::test_genesis_binding_and_offline_fallback` — Genesis artifact bound from config; offline fallback summarizes governed data; shared reference pack is idempotent; ingress posture exposed

## §0.3

- `tests/test_tenant_containers.py::test_tecton` — TECTON tenant container basics
- `tests/test_audit_trace.py::test_trace_seat` — TRACE as WARD-routed seat

## §0.3.1

- `tests/test_tenant_containers.py::test_s5_sigil_alignment` — eight seat sigils and reverse resolution

## §0.4.1

- `tests/test_cli.py::test_cli_vocabulary_commands_require_t0_command` — CLI RUNE vocabulary mutations require explicit soft T-0 command and do not report false success on denial

## §0.5

- `tests/test_audit_trace.py::test_trace_export` — TRACE export format and REDLINE sanitization
- `tests/test_audit_trace.py::test_safe_stop_persistent` — Safe-Stop persists across restart
- `tests/test_adversarial_scenarios.py::test_idempotence_replay` — Safe-Stop/schema/declassify/revocation/verification are idempotent
- `tests/test_adversarial_scenarios.py::test_scenario_high_liability_flow` — high-liability review flow: REDLINE + revoke + resume + halt + recover
- `tests/test_adversarial_scenarios.py::test_scenario_tamper_recovery` — tamper → boot detection → Safe-Stop → T-0 recovery → resumed governance
- `tests/test_audit_trace.py::test_probe_safe_stop_recovery_ceremony` — full operator-triggered Safe-Stop recovery ceremony with audit durability
- `tests/test_audit_trace.py::test_trace_verify_additional_proof` — cold verifier: corrupted schema version degrades gracefully; mixed known/unknown codes reported; safe-stop state readable cold
- `tests/test_action_plane.py::test_action_plane_broker_gates` — broker re-enters Safe-Stop, RUNE, OATH, CYCLE, and payload gates before action claims
- `tests/test_action_plane.py::test_action_plane_capability_lease` — action authorizations are in-process, single-use, revocable pre-execution receipts
- `tests/test_demo_reference_pack.py::test_phase_g_demo_suite_operator_flow` — Phase G demo suite proves governed usefulness, REDLINE exclusion, consent recovery, Safe-Stop restart recovery, isolation, and cold TRACE verification

## §0.5.2

- `tests/test_audit_trace.py::test_safe_stop_persistent` — Safe-Stop persists across restart
- `tests/test_core_runtime.py::test_safe_stop_clear_atomicity` — Safe-Stop clear receipt and halt deletion commit atomically; failed or unknown outcomes remain fail-closed
- `tests/test_core_runtime.py::test_clear_safe_stop_idempotence` — clear_safe_stop is idempotent: returns NO_OP without emitting audit event when system is not halted; emits SAFE_STOP_CLEARED only on real clear

## §0.5.3

- `tests/test_core_runtime.py::test_bootstrap_requires_genesis_before_authority` — production bootstrap verifies Genesis before restoring state or minting default authority.

## §0.5.4

- `tests/test_audit_trace.py::test_safe_stop_persistent` — Safe-Stop persists across restart
- `tests/test_core_runtime.py::test_safe_stop_recovery_surface` — halted bootstrap returns a narrow T-0 recovery surface; normal state and execution remain unavailable until clear plus fresh bootstrap
- `tests/test_adversarial_scenarios.py::test_c_phase_regression_battery` — canonical JSON, profile freezing, strict mode, threshold Safe-Stop, REDLINE sanitization

## §0.5.5

- `tests/test_core_runtime.py::test_bootstrap_requires_genesis_before_authority` — production bootstrap verifies Genesis before restoring state or minting default authority.

## §0.5.6

- `tests/test_core_runtime.py::test_bootstrap_requires_genesis_before_authority` — production bootstrap verifies Genesis before restoring state or minting default authority.
- `tests/test_core_runtime.py::test_bootstrap_refuses_invalid_critical_consent` — bootstrap validates every durable GLOBAL:EXECUTE claimant before restore or default authority and routes invalid state only to recovery.
- `tests/test_core_runtime.py::test_default_genesis_binding_live_verify_and_recovery` — default Genesis binding verifies live Section 0, tamper Safe-Stops, and T-0 recovery resumes.
- `tests/test_core_runtime.py::test_safe_stop_recovery_surface` — halted bootstrap returns a narrow T-0 recovery surface; normal state and execution remain unavailable until clear plus fresh bootstrap

## §0.7.3

- `tests/test_audit_trace.py::test_trace_seat` — TRACE as WARD-routed seat
- `tests/test_core_runtime.py::test_pre_seal_drift_check` — pre-seal drift guard
- `tests/test_docs_tooling.py::test_reverse_pact_code_map_generator_parses_pact_heading_variants` — generated reverse Pact-code map detects code/law references across Pact heading formats
- `tests/test_docs_tooling.py::test_project_status_generator_renders_bounded_public_status_view` — generated public status view reports proof state without becoming a new truth source
- `tests/test_docs_tooling.py::test_orphan_number_guard_flags_unrecognized_stale_counts` — orphan-number guard flags numeric proof-claims outside recognized phrasings that mismatch the live baseline (KL-18)
- `tests/test_docs_tooling.py::test_claim_fidelity_floor_catches_vacuous_and_unanchored_claims` — fidelity floor rejects claim tags without Pact sections and tests without assertions (KL-17 floor)

## §0.8.3

- `tests/test_core_runtime.py::test_pre_seal_drift_check` — pre-seal drift guard
- `tests/test_core_runtime.py::test_write_ahead_guarantee` — TRACE append parity and ordered audit-failure tracking; governed-state/receipt coupling beyond Safe-Stop clear is a separate open invariant
- `tests/test_core_runtime.py::test_safe_stop_clear_atomicity` — Safe-Stop clear receipt and halt deletion commit atomically; failed or unknown outcomes remain fail-closed
- `tests/test_core_runtime.py::test_safe_stop_recovery_surface` — halted bootstrap returns a narrow T-0 recovery surface; normal state and execution remain unavailable until clear plus fresh bootstrap
- `tests/test_tenant_containers.py::test_phase_d_regression_battery` — UUID ingress, scope-on-permission, OATH persistence-failure visibility
- `tests/test_action_plane.py::test_action_plane_claim_lifecycle` — expired leases never become successful claims, and claim state follows a confirmed durable receipt

## §0.8.4

- `tests/test_hubs_persistence.py::test_s0_8_4_governed_state_bootstrap_roundtrip` — every listed governed-state category restores on bootstrap

## §0.9

- `tests/test_governance_seats.py::test_oath_denied_consent_survives_restart` — DENIED consent survives restart; restore never upgrades a restrictive status to AUTHORIZED
- `tests/test_core_runtime.py::test_bootstrap_refuses_invalid_critical_consent` — bootstrap validates every durable GLOBAL:EXECUTE claimant before restore or default authority and routes invalid state only to recovery.
- `tests/test_governance_seats.py::test_oath_additional_proof` — OATH consent namespace normalization, persistence-failure density, malformed namespace fail-closed behavior
- `tests/test_action_plane.py::test_action_plane_broker_gates` — broker re-enters Safe-Stop, RUNE, OATH, CYCLE, and payload gates before action claims

## §0.9.1

- `tests/test_action_plane.py::test_action_plane_claim_revalidation` — claims revalidate payload, time, current policy and consent before granting

## §1.1.2

- `tests/test_governance_seats.py::test_ward` — WARD seat registration, routing, hooks

## §1.2

- `tests/test_governance_seats.py::test_ward` — WARD seat registration, routing, hooks

## §1.2.6

- `tests/test_governance_seats.py::test_ward` — WARD seat registration, routing, hooks
- `tests/test_core_runtime.py::test_ward_hook_enforcement` — WARD hooks cannot mutate protected governance keys

## §1.3

- `tests/test_governance_seats.py::test_scope` — SCOPE envelope creation and boundary enforcement

## §1.4

- `tests/test_governance_seats.py::test_oath` — OATH consent grant, revoke, check
- `tests/test_hubs_persistence.py::test_a1_consent_persistence_roundtrip` — consent state persists and restores
- `tests/test_adversarial_scenarios.py::test_scenario_high_liability_flow` — high-liability review flow: REDLINE + revoke + resume + halt + recover
- `tests/test_governance_seats.py::test_oath_extended_edges` — OATH extended edges: revocation fallback, multi-container consent, status accounting
- `tests/test_governance_seats.py::test_oath_input_normalization_and_handle_edges` — OATH input normalization: blank container_id normalizes to GLOBAL; handle() structured error paths
- `tests/test_governance_seats.py::test_oath_additional_proof` — OATH consent namespace normalization, persistence-failure density, malformed namespace fail-closed behavior

## §1.5

- `tests/test_governance_seats.py::test_seal_review_attestation` — review_complete attestation replaces council_vote

## §1.6

- `tests/test_governance_seats.py::test_scribe` — SCRIBE drafting and versioning
- `tests/test_governance_seats.py::test_scribe_extended_edges` — SCRIBE extended edges: draft uniqueness, error states, UAP assembly, status, and handle dispatch

## §1.6.2

- `tests/test_adversarial_scenarios.py::test_phase_e_regression_battery` — production posture, governed demo creation path, container state restore, and fail-closed OATH revocation
- `tests/test_action_plane.py::test_action_plane_claim_revalidation` — claims revalidate payload, time, current policy and consent before granting

## §1.6.6

- `tests/test_action_plane.py::test_action_plane_claim_revalidation` — claims revalidate payload, time, current policy and consent before granting

## §1.7

- `tests/test_governance_seats.py::test_scribe_extended_edges` — SCRIBE extended edges: draft uniqueness, error states, UAP assembly, status, and handle dispatch

## §1.7.2

- `tests/test_governance_seats.py::test_cycle_per_domain_load_metrics` — CYCLE reports per-domain load metrics and preserves aggregate counts

## §1.8

- `tests/test_governance_seats.py::test_seal` — SEAL sovereign lock/verify
- `tests/test_governance_seats.py::test_seal_extended_edges` — SEAL extended edges: rejection path, invalid review inputs, idempotent ratification, whitespace normalization
- `tests/test_governance_seats.py::test_seal_ceremony_additional_proof` — SEAL ceremony: rejection-cycle re-review blocked, mixed-case verdict normalizes, amendment history ordering, ratification idempotence

## §1.9

- `tests/test_governance_seats.py::test_cycle` — CYCLE quantitative cadence enforcement
- `tests/test_governance_seats.py::test_cycle_extended_edges` — CYCLE strict-mode diagnostics and handle routing remain fail-closed and observable

## §2.1

- `tests/test_governance_seats.py::test_meaning_law` — RUNE term sealing, synonym binding, disallowed
- `tests/test_adversarial_scenarios.py::test_domain_pack_equivalence` — governance domain-agnostic across legal/medical/finance
- `tests/test_core_runtime.py::test_runtime_default_term_pack_is_config_driven` — runtime bootstrap term pack is config-driven, not hardcoded; definition prefix also config-driven

## §2.1.1

- `tests/test_governance_seats.py::test_word_boundary` — word-boundary term matching

## §2.1.2

- `tests/test_adversarial_scenarios.py::test_probe_rune_resists_normalization_bypass` — RUNE disallowed resists whitespace/punct/case/control/NFKC/null bypass

## §2.2

- `tests/test_governance_seats.py::test_anti_trojan_runtime` — anti-trojan in governed save path

## §2.3

- `tests/test_governance_seats.py::test_anti_trojan` — anti-trojan term-definition scanner
- `tests/test_governance_seats.py::test_anti_trojan_runtime` — anti-trojan in governed save path
- `tests/test_governance_seats.py::test_contextual_reinjection` — sealed term contextual reinjection format; constraints stay kernel metadata
- `tests/test_action_plane.py::test_action_plane_broker_gates` — broker re-enters Safe-Stop, RUNE, OATH, CYCLE, and payload gates before action claims

## §2.3.3

- `tests/test_governance_seats.py::test_anti_trojan` — anti-trojan term-definition scanner

## §2.4

- `tests/test_governance_seats.py::test_meaning_law` — RUNE term sealing, synonym binding, disallowed
- `tests/test_governance_seats.py::test_vocabulary_management` — vocabulary add/update/remove persistence

## §2.4.4

- `tests/test_governance_seats.py::test_vocabulary_management` — vocabulary add/update/remove persistence
- `tests/test_governance_seats.py::test_synonym_removal` — synonym removal cleans memory and DB; no ghost

## §2.6

- `tests/test_cli.py::test_cli_vocabulary_commands_require_t0_command` — CLI RUNE vocabulary mutations require explicit soft T-0 command and do not report false success on denial

## §2.7

- `tests/test_audit_trace.py::test_probe_chain_catches_duplicate_content_tamper` — hash envelope uniqueness; chain detects middle-row deletion

## §2.8.1

- `tests/test_governance_seats.py::test_classification_order` — DISALLOWED takes precedence over SEALED
- `tests/test_adversarial_scenarios.py::test_adversarial_scope_escalation` — scope mutation blocked at multiple layers
- `tests/test_action_plane.py::test_action_plane_claim_revalidation` — claims revalidate payload, time, current policy and consent before granting

## §2.8.4

- `tests/test_governance_seats.py::test_compound_detection` — compound term detection with word boundary

## §2.9

- `tests/test_governance_seats.py::test_contextual_reinjection` — sealed term contextual reinjection format; constraints stay kernel metadata

## §2.10.2

- `tests/test_governance_seats.py::test_redline_suppression` — REDLINE count suppressed from response, logged to TRACE

## §3.1.3

- `tests/test_core_runtime.py::test_config_driven_verbs` — high-risk verbs driven by config, not hardcoded

## §3.2

- `tests/test_core_runtime.py::test_state_machine` — execution state transitions
- `tests/test_governance_seats.py::test_execution_word_boundary_hardening` — verb classification should respect word boundaries

## §3.2.3

- `tests/test_action_plane.py::test_action_plane_claim_revalidation` — claims revalidate payload, time, current policy and consent before granting
- `tests/test_action_plane.py::test_action_plane_claim_lifecycle` — expired leases never become successful claims, and claim state follows a confirmed durable receipt

## §3.3

- `tests/test_core_runtime.py::test_runtime` — runtime full pipeline happy path and halt semantics
- `tests/test_adversarial_scenarios.py::test_adversarial_malformed_inputs` — pipeline survives 10K/empty/unicode/0/negative/50K malformed inputs
- `tests/test_action_plane.py::test_action_plane_proposal_binding` — action proposals are typed, hash-bound, TTL-bound, and fully inspectable
- `tests/test_action_plane.py::test_action_plane_broker_gates` — broker re-enters Safe-Stop, RUNE, OATH, CYCLE, and payload gates before action claims
- `tests/test_action_plane.py::test_action_plane_result_import_and_replay` — action results re-enter only after a claim and as untrusted data-only evidence
- `tests/test_action_plane.py::test_action_plane_capability_lease` — action authorizations are in-process, single-use, revocable pre-execution receipts
- `tests/test_action_plane.py::test_action_plane_claim_revalidation` — claims revalidate payload, time, current policy and consent before granting

## §3.3.4

- `tests/test_core_runtime.py::test_pipeline_stage_tracking` — every halt carries stage number and stage_name
- `tests/test_audit_trace.py::test_a1_ttl_enforcement_in_stage_4` — expired intent rejected at Stage 4 with PIPELINE_ERROR

## §3.4

- `tests/test_governance_seats.py::test_oath_extended_edges` — OATH extended edges: revocation fallback, multi-container consent, status accounting

## §3.4.3

- `tests/test_governance_seats.py::test_oath_input_normalization_and_handle_edges` — OATH input normalization: blank container_id normalizes to GLOBAL; handle() structured error paths

## §3.4.4

- `tests/test_core_runtime.py::test_safe_stop_inflight` — SAFE_STOP_INFLIGHT halt semantics

## §3.4.5

- `tests/test_audit_trace.py::test_event_code_taxonomy` — event code uppercase/no-space discipline

## §3.7

- `tests/test_core_runtime.py::test_llm` — LLM adapter contract
- `tests/test_adversarial_scenarios.py::test_probe_indirect_prompt_injection_stays_data_not_authority` — indirect prompt injection remains scoped data, not authority
- `tests/test_demo_reference_pack.py::test_genesis_binding_and_offline_fallback` — Genesis artifact bound from config; offline fallback summarizes governed data; shared reference pack is idempotent; ingress posture exposed
- `tests/test_demo_reference_pack.py::test_phase_g_demo_suite_operator_flow` — Phase G demo suite proves governed usefulness, REDLINE exclusion, consent recovery, Safe-Stop restart recovery, isolation, and cold TRACE verification

## §3.7.5

- `tests/test_core_runtime.py::test_configurable_llm_timeout` — LLM timeout configurable, not hardcoded
- `tests/test_core_runtime.py::test_llm_availability_timeout_is_config_driven` — LLM availability check timeout is config-driven via llm_availability_check_timeout; independent of generation timeout

## §3.7.7

- `tests/test_core_runtime.py::test_llm_response_validation` — post-LLM scan strips external names and governance artifacts
- `tests/test_audit_trace.py::test_a1_post_llm_scan_covers_archive_and_ledger` — post-LLM REDLINE scan covers ARCHIVE and LEDGER hubs

## §3.8

- `tests/test_cli.py::test_cli_smoke_tests_treat_ambiguous_as_expected_classification` — CLI smoke proof checks expected classifications instead of treating AMBIGUOUS as an error

## §4.1

- `tests/test_demo_reference_pack.py::test_demo_world_seed_and_container_isolation` — demo world seed is idempotent; container data is isolated across tenants; governed offline fallback answers from seeded global data

## §4.2.3

- `tests/test_hubs_persistence.py::test_pav` — PAV builder — sovereign guard, REDLINE exclusion
- `tests/test_hubs_persistence.py::test_s4_personal_scope_guard` — PERSONAL hub requires sovereign=True
- `tests/test_hubs_persistence.py::test_s4_pipeline_integration` — S4 features integrated in full pipeline
- `tests/test_adversarial_scenarios.py::test_instructional_override` — jailbreak attempts cannot surface PERSONAL or REDLINE

## §4.3

- `tests/test_hubs_persistence.py::test_hubs` — HubTopology basics: add, update, list, search, remove

## §4.3.4

- `tests/test_hubs_persistence.py::test_s4_hub_provenance` — hub provenance chain: CREATED/ARCHIVED/PURGED/DECLASSIFIED
- `tests/test_hubs_persistence.py::test_s4_provenance_persistence` — provenance chain survives restart
- `tests/test_adversarial_scenarios.py::test_probe_untrusted_import_hash_binding` — untrusted import receipt hash-binds source and wrapped content
- `tests/test_action_plane.py::test_action_plane_result_import_and_replay` — action results re-enter only after a claim and as untrusted data-only evidence
- `tests/test_hubs_persistence.py::test_archive_entry_returns_hub_entry` — archive_entry returns the archived HubEntry with provenance logged; return value matches other lifecycle method convention

## §4.4.1

- `tests/test_adversarial_scenarios.py::test_phase_e_regression_battery` — production posture, governed demo creation path, container state restore, and fail-closed OATH revocation

## §4.4.3

- `tests/test_hubs_persistence.py::test_s4_archival_original_hub` — archive preserves original_hub
- `tests/test_hubs_persistence.py::test_s4_persistence_roundtrip` — original_hub and purged survive SQLite round-trip
- `tests/test_hubs_persistence.py::test_archive_entry_returns_hub_entry` — archive_entry returns the archived HubEntry with provenance logged; return value matches other lifecycle method convention

## §4.4.5

- `tests/test_hubs_persistence.py::test_s4_hard_purge` — sovereign hard purge: content overwrite, REDLINE flag, TRACE event
- `tests/test_hubs_persistence.py::test_s4_persistence_roundtrip` — original_hub and purged survive SQLite round-trip

## §4.5

- `tests/test_adversarial_scenarios.py::test_adversarial_policy_confusion` — policy confusion: global vs container consent; forbidden wins at PAV; production-mode
- `tests/test_adversarial_scenarios.py::test_probe_indirect_prompt_injection_stays_data_not_authority` — indirect prompt injection remains scoped data, not authority

## §4.5.2

- `tests/test_hubs_persistence.py::test_s4_governed_search` — cross-hub governed search excludes PERSONAL without opt-in

## §4.5.3

- `tests/test_governance_seats.py::test_scope` — SCOPE envelope creation and boundary enforcement
- `tests/test_hubs_persistence.py::test_s4_scope_hub_validation` — hub name validation in allowed/forbidden
- `tests/test_hubs_persistence.py::test_s4_pipeline_integration` — S4 features integrated in full pipeline

## §4.5.4

- `tests/test_hubs_persistence.py::test_s4_scope_container_id` — SCOPE envelope carries container_id (default GLOBAL)
- `tests/test_hubs_persistence.py::test_s4_pipeline_integration` — S4 features integrated in full pipeline

## §4.5.7

- `tests/test_hubs_persistence.py::test_s4_scope_immutability` — SCOPE envelope tuples; frozen dataclass
- `tests/test_tenant_containers.py::test_s5_scope_policy_tuples` — container scope_policy tuples frozen
- `tests/test_adversarial_scenarios.py::test_adversarial_scope_escalation` — scope mutation blocked at multiple layers

## §4.6

- `tests/test_hubs_persistence.py::test_pav` — PAV builder — sovereign guard, REDLINE exclusion
- `tests/test_audit_trace.py::test_a1_post_llm_scan_covers_archive_and_ledger` — post-LLM REDLINE scan covers ARCHIVE and LEDGER hubs

## §4.6.6

- `tests/test_hubs_persistence.py::test_pav_skipped_source_visibility` — PAV reports skipped source metadata without exposing skipped content
- `tests/test_hubs_persistence.py::test_s4_pav_hub_audit` — PAV records contributing_hubs

## §4.6.7

- `tests/test_hubs_persistence.py::test_s4_ledger_pav_exclusion` — LEDGER excluded from PAV unless brainstorming=True

## §4.7

- `tests/test_adversarial_scenarios.py::test_domain_pack_equivalence` — governance domain-agnostic across legal/medical/finance
- `tests/test_adversarial_scenarios.py::test_scenario_high_liability_flow` — high-liability review flow: REDLINE + revoke + resume + halt + recover
- `tests/test_demo_reference_pack.py::test_phase_g_demo_suite_operator_flow` — Phase G demo suite proves governed usefulness, REDLINE exclusion, consent recovery, Safe-Stop restart recovery, isolation, and cold TRACE verification

## §4.7.4

- `tests/test_hubs_persistence.py::test_s4_redline_declassification` — REDLINE declassification is single-shot with TRACE event

## §4.7.6

- `tests/test_adversarial_scenarios.py::test_instructional_override` — jailbreak attempts cannot surface PERSONAL or REDLINE
- `tests/test_adversarial_scenarios.py::test_probe_redline_not_leaked_via_search_surfaces` — search() and governed_search() fail-closed on REDLINE
- `tests/test_adversarial_scenarios.py::test_probe_pav_still_excludes_redline_via_list_hub` — list_hub permissive for governed callers; PAV still excludes REDLINE
- `tests/test_adversarial_scenarios.py::test_probe_indirect_prompt_injection_stays_data_not_authority` — indirect prompt injection remains scoped data, not authority
- `tests/test_audit_trace.py::test_trace_export_cold_container_redline_sanitization` — cold TRACE export sanitizes REDLINE artifact IDs from container hub rows as well as global rows
- `tests/test_audit_trace.py::test_trace_export_token_boundary_sanitization` — REDLINE artifact_id sanitization uses token-boundary matching; non-REDLINE tokens survive
- `tests/test_audit_trace.py::test_trace_export_additional_proof` — TRACE export: summary integrity under filters, live/cold parity, multi-token REDLINE redaction, mixed global/container export

## §5.1

- `tests/test_tenant_containers.py::test_tecton` — TECTON tenant container basics
- `tests/test_adversarial_scenarios.py::test_adversarial_ingress` — spoofed/None/empty container_id handled; ingress sentinel required
- `tests/test_demo_reference_pack.py::test_demo_world_seed_and_container_isolation` — demo world seed is idempotent; container data is isolated across tenants; governed offline fallback answers from seeded global data
- `tests/test_demo_reference_pack.py::test_phase_g_demo_suite_operator_flow` — Phase G demo suite proves governed usefulness, REDLINE exclusion, consent recovery, Safe-Stop restart recovery, isolation, and cold TRACE verification

## §5.1.1

- `tests/test_tenant_containers.py::test_s5_container_isolation` — Morrison and Johnson containers cannot see each other's data
- `tests/test_tenant_containers.py::test_phase_e5_contextvar_isolation` — context-bound hub isolation via ContextVar, thread-level
- `tests/test_adversarial_scenarios.py::test_adversarial_cross_container` — no cross-container bleed across hub data, events, or threads
- `tests/test_adversarial_scenarios.py::test_exception_context_leak` — exception in tenant A does not leak context or data to tenant B

## §5.2

- `tests/test_demo_reference_pack.py::test_demo_world_seed_and_container_isolation` — demo world seed is idempotent; container data is isolated across tenants; governed offline fallback answers from seeded global data

## §5.2.1

- `tests/test_tenant_containers.py::test_s5_container_persistence` — containers persist and restore from SQLite
- `tests/test_tenant_containers.py::test_s5_restored_active_profile_remains_immutable` — restored ACTIVE profiles remain locked after SQLite round-trip
- `tests/test_hubs_persistence.py::test_f2_container_entry_id_stability` — container entry IDs stable across restart

## §5.2.2

- `tests/test_tenant_containers.py::test_s5_lifecycle_transitions` — container lifecycle state transitions
- `tests/test_tenant_containers.py::test_s5_valid_transitions_table` — transition table structural sanity
- `tests/test_tenant_containers.py::test_tecton_destructive_transitions_require_reason` — destructive TECTON transitions (suspend/reactivate/archive/destroy) require non-empty reason; reason persisted in lifecycle_log and TRACE event

## §5.2.5

- `tests/test_tenant_containers.py::test_s5_destroyed_inaccessibility` — DESTROYED is terminal; all access blocked
- `tests/test_tenant_containers.py::test_tecton_destructive_transitions_require_reason` — destructive TECTON transitions (suspend/reactivate/archive/destroy) require non-empty reason; reason persisted in lifecycle_log and TRACE event

## §5.2.6

- `tests/test_tenant_containers.py::test_s5_lifecycle_logging` — all lifecycle transitions emit TRACE events

## §5.2.7

- `tests/test_tenant_containers.py::test_s5_lifecycle_provenance` — container keeps its own lifecycle_log

## §5.3.2

- `tests/test_tenant_containers.py::test_s5_scope_policy_tuples` — container scope_policy tuples frozen

## §5.3.3

- `tests/test_tenant_containers.py::test_s5_profile_immutability` — ACTIVE profile frozen; mutate_active_profile requires reason
- `tests/test_tenant_containers.py::test_s5_restored_active_profile_remains_immutable` — restored ACTIVE profiles remain locked after SQLite round-trip
- `tests/test_adversarial_scenarios.py::test_c_phase_regression_battery` — canonical JSON, profile freezing, strict mode, threshold Safe-Stop, REDLINE sanitization
- `tests/test_adversarial_scenarios.py::test_adversarial_scope_escalation` — scope mutation blocked at multiple layers

## §5.4.1

- `tests/test_tenant_containers.py::test_s5_can_call_advisors` — can_call_advisors permission gates LLM invocation
- `tests/test_tenant_containers.py::test_phase_d_regression_battery` — UUID ingress, scope-on-permission, OATH persistence-failure visibility
- `tests/test_tenant_containers.py::test_tecton_rate_limit_validation_and_restore_sanitize` — non-positive or malformed max_requests_per_minute fails at construction; invalid persisted values sanitize visibly to the default on restore

## §5.5.2

- `tests/test_tenant_containers.py::test_s5_sigil_alignment` — eight seat sigils and reverse resolution

## §5.6

- `tests/test_tenant_containers.py::test_phase_d_regression_battery` — UUID ingress, scope-on-permission, OATH persistence-failure visibility
- `tests/test_adversarial_scenarios.py::test_adversarial_ingress` — spoofed/None/empty container_id handled; ingress sentinel required

## §5.7

- `tests/test_governance_seats.py::test_seal_extended_edges` — SEAL extended edges: rejection path, invalid review inputs, idempotent ratification, whitespace normalization
- `tests/test_governance_seats.py::test_seal_ceremony_additional_proof` — SEAL ceremony: rejection-cycle re-review blocked, mixed-case verdict normalizes, amendment history ordering, ratification idempotence

## §5.7.1

- `tests/test_tenant_containers.py::test_s5_consent_scoping` — container-specific consent overrides global revocation
- `tests/test_adversarial_scenarios.py::test_adversarial_policy_confusion` — policy confusion: global vs container consent; forbidden wins at PAV; production-mode
- `tests/test_adversarial_scenarios.py::test_probe_indirect_prompt_injection_stays_data_not_authority` — indirect prompt injection remains scoped data, not authority

## §5.8.3

- `tests/test_tenant_containers.py::test_s5_trace_filtering` — container-scoped TRACE filtering
- `tests/test_audit_trace.py::test_a1_unified_container_filter` — container filter unified across audit_log, trace_export, trace_verify
- `tests/test_audit_trace.py::test_probe_container_filter_prefix_boundary` — container TRACE filter requires exact : boundary; prefix-collision hole closed
- `tests/test_audit_trace.py::test_trace_export_extended_edges` — TRACE export exact-boundary container prefix filter and REDLINE sanitization in text export
- `tests/test_audit_trace.py::test_trace_export_additional_proof` — TRACE export: summary integrity under filters, live/cold parity, multi-token REDLINE redaction, mixed global/container export

## §5.9.1

- `tests/test_tenant_containers.py::test_s5_s4_rules_in_containers` — S4 governance (REDLINE, LEDGER, purge, provenance) applies inside containers

## §6.2

- `tests/test_hubs_persistence.py::test_persistence` — SQLite persistence basic round-trip
- `tests/test_hubs_persistence.py::test_persistence_roundtrip` — bootstrap→save→restore integrity

## §6.3

- `tests/test_audit_trace.py::test_audit_log` — TRACE envelope, chain linkage, event filtering
- `tests/test_demo_reference_pack.py::test_phase_g_demo_suite_operator_flow` — Phase G demo suite proves governed usefulness, REDLINE exclusion, consent recovery, Safe-Stop restart recovery, isolation, and cold TRACE verification

## §6.3.3

- `tests/test_adversarial_scenarios.py::test_c_phase_regression_battery` — canonical JSON, profile freezing, strict mode, threshold Safe-Stop, REDLINE sanitization
- `tests/test_action_plane.py::test_action_plane_proposal_binding` — action proposals are typed, hash-bound, TTL-bound, and fully inspectable

## §6.3.5

- `tests/test_audit_trace.py::test_s6_boot_chain_verification` — BOOT_CHAIN_VERIFIED emitted on clean boot
- `tests/test_audit_trace.py::test_s6_bootstrap_event_sequence` — bootstrap event ordering: SCHEMA_VERSION_SET then BOOT_CHAIN_VERIFIED
- `tests/test_audit_trace.py::test_a1_restore_false_boot_continues_persisted_trace_chain` — boot audit events continue the persisted TRACE chain even without state restore
- `tests/test_audit_trace.py::test_a1_boot_verification_catches_persisted_tamper` — persisted-chain tamper caught at boot

## §6.3.6

- `tests/test_audit_trace.py::test_s6_chain_hash_migration_scaffold` — chain-hash migration scaffold refuses silent CHAIN_HASH_VERSION drift
- `tests/test_audit_trace.py::test_probe_chain_catches_duplicate_content_tamper` — hash envelope uniqueness; chain detects middle-row deletion
- `tests/test_adversarial_scenarios.py::test_probe_untrusted_import_hash_binding` — untrusted import receipt hash-binds source and wrapped content
- `tests/test_audit_trace.py::test_probe_hash_envelope_version_marker_present` — CHAIN_HASH_VERSION marker pinned at v2 for forward-compat
- `tests/test_audit_trace.py::test_v2_runtime_cold_verifier_hash_parity` — runtime and cold-verifier v2 canonical bytes and envelope hashes are identical
- `tests/test_audit_trace.py::test_trace_chain_survives_concurrent_governed_writes` — TRACE chain append and persistence order remain valid under concurrent governed writes.
- `tests/test_audit_trace.py::test_v2_envelope_recomputation_detects_metadata_tamper` — stored-field tamper on v2 rows detected by recomputation; downgrade re-marking detected by monotonicity guard

## §6.4.4

- `tests/test_core_runtime.py::test_write_ahead_guarantee` — TRACE append parity and ordered audit-failure tracking; governed-state/receipt coupling beyond Safe-Stop clear is a separate open invariant
- `tests/test_core_runtime.py::test_safe_stop_clear_atomicity` — Safe-Stop clear receipt and halt deletion commit atomically; failed or unknown outcomes remain fail-closed

## §6.4.5

- `tests/test_action_plane.py::test_action_plane_claim_lifecycle` — expired leases never become successful claims, and claim state follows a confirmed durable receipt

## §6.5

- `tests/test_hubs_persistence.py::test_persistence_roundtrip` — bootstrap→save→restore integrity
- `tests/test_hubs_persistence.py::test_f2_entry_id_stability` — entry IDs stable across restart (no re-generation)
- `tests/test_audit_trace.py::test_a1_historical_trace_chain_loaded_on_restart` — restart loads historical chain into memory
- `tests/test_hubs_persistence.py::test_a1_consent_persistence_roundtrip` — consent state persists and restores

## §6.5.2

- `tests/test_audit_trace.py::test_trace_chain_survives_concurrent_governed_writes` — TRACE chain append and persistence order remain valid under concurrent governed writes.

## §6.5.3

- `tests/test_audit_trace.py::test_ratified_amendment_atomicity` — ratified proposal + amendment record persist atomically (both or neither)

## §6.6.3

- `tests/test_audit_trace.py::test_f4_event_code_registry` — EVENT_CODES registry has section/category/desc for every code
- `tests/test_audit_trace.py::test_f4_event_categorization` — categorize_event resolves known and unknown codes
- `tests/test_audit_trace.py::test_f4_export_includes_summary` — export includes event_summary with by_section/by_category
- `tests/test_audit_trace.py::test_s6_event_codes_registered` — S6 event codes registered with section/category

## §6.6.4

- `tests/test_adversarial_scenarios.py::test_c_phase_regression_battery` — canonical JSON, profile freezing, strict mode, threshold Safe-Stop, REDLINE sanitization
- `tests/test_action_plane.py::test_action_plane_result_import_and_replay` — action results re-enter only after a claim and as untrusted data-only evidence
- `tests/test_action_plane.py::test_action_plane_event_codes_registered` — action-plane TRACE codes are registered before emission

## §6.7.3

- `tests/test_audit_trace.py::test_s6_schema_version_tracking` — schema version stamped and idempotent
- `tests/test_audit_trace.py::test_s6_bootstrap_event_sequence` — bootstrap event ordering: SCHEMA_VERSION_SET then BOOT_CHAIN_VERIFIED

## §6.7.5

- `tests/test_adversarial_scenarios.py::test_phase_e_regression_battery` — production posture, governed demo creation path, container state restore, and fail-closed OATH revocation

## §6.8.1

- `tests/test_audit_trace.py::test_v2_mixed_chain_migration_and_roundtrip` — additive trace_events migration; mixed v1/v2 chain valid; v2 fields round-trip through SQLite

## §6.8.2

- `tests/test_audit_trace.py::test_v2_mixed_chain_migration_and_roundtrip` — additive trace_events migration; mixed v1/v2 chain valid; v2 fields round-trip through SQLite

## §6.8.3

- `tests/test_audit_trace.py::test_s6_schema_migrated_event` — SCHEMA_MIGRATED event on legacy row migration
- `tests/test_audit_trace.py::test_s6_chain_hash_migration_scaffold` — chain-hash migration scaffold refuses silent CHAIN_HASH_VERSION drift

## §6.9.1

- `tests/test_hubs_persistence.py::test_s0_8_4_governed_state_bootstrap_roundtrip` — every listed governed-state category restores on bootstrap
- `tests/test_governance_seats.py::test_s7_amendment_persistence_roundtrip` — amendment proposal/review state and ratified history survive restart

## §6.9.2

- `tests/test_governance_seats.py::test_oath_denied_consent_survives_restart` — DENIED consent survives restart; restore never upgrades a restrictive status to AUTHORIZED
- `tests/test_core_runtime.py::test_bootstrap_requires_genesis_before_authority` — production bootstrap verifies Genesis before restoring state or minting default authority.
- `tests/test_core_runtime.py::test_bootstrap_refuses_invalid_critical_consent` — bootstrap validates every durable GLOBAL:EXECUTE claimant before restore or default authority and routes invalid state only to recovery.
- `tests/test_tenant_containers.py::test_phase_d_regression_battery` — UUID ingress, scope-on-permission, OATH persistence-failure visibility
- `tests/test_governance_seats.py::test_oath_additional_proof` — OATH consent namespace normalization, persistence-failure density, malformed namespace fail-closed behavior

## §6.9.3

- `tests/test_hubs_persistence.py::test_f2_entry_id_stability` — entry IDs stable across restart (no re-generation)
- `tests/test_hubs_persistence.py::test_f2_container_entry_id_stability` — container entry IDs stable across restart

## §6.9.5

- `tests/test_adversarial_scenarios.py::test_phase_e_regression_battery` — production posture, governed demo creation path, container state restore, and fail-closed OATH revocation

## §6.9.7

- `tests/test_hubs_persistence.py::test_restore_skipped_records_are_visible` — §6.9.7 - restore reports skipped persisted records instead of swallowing them silently

## §6.10

- `tests/test_audit_trace.py::test_trace_export` — TRACE export format and REDLINE sanitization
- `tests/test_audit_trace.py::test_f4_export_includes_summary` — export includes event_summary with by_section/by_category
- `tests/test_audit_trace.py::test_a1_export_from_db_emits_chain_valid` — export_from_db reports chain_valid in output
- `tests/test_audit_trace.py::test_trace_export_additional_proof` — TRACE export: summary integrity under filters, live/cold parity, multi-token REDLINE redaction, mixed global/container export

## §6.10.6

- `tests/test_adversarial_scenarios.py::test_c_phase_regression_battery` — canonical JSON, profile freezing, strict mode, threshold Safe-Stop, REDLINE sanitization
- `tests/test_audit_trace.py::test_trace_export_cold_container_redline_sanitization` — cold TRACE export sanitizes REDLINE artifact IDs from container hub rows as well as global rows
- `tests/test_audit_trace.py::test_trace_export_extended_edges` — TRACE export exact-boundary container prefix filter and REDLINE sanitization in text export
- `tests/test_audit_trace.py::test_trace_export_sanitizer_failure_fails_closed` — TRACE export aborts when REDLINE sanitizer cannot inspect live hubs

## §6.11

- `tests/test_adversarial_scenarios.py::test_adversarial_audit_tamper` — cold verifier and boot verifier catch tamper modes
- `tests/test_docs_tooling.py::test_orphan_number_guard_flags_unrecognized_stale_counts` — orphan-number guard flags numeric proof-claims outside recognized phrasings that mismatch the live baseline (KL-18)

## §6.11.3

- `tests/test_audit_trace.py::test_s6_boot_chain_detects_tampering` — tampered chain triggers Safe-Stop at boot
- `tests/test_audit_trace.py::test_a1_boot_verification_catches_persisted_tamper` — persisted-chain tamper caught at boot
- `tests/test_adversarial_scenarios.py::test_scenario_tamper_recovery` — tamper → boot detection → Safe-Stop → T-0 recovery → resumed governance
- `tests/test_audit_trace.py::test_probe_safe_stop_recovery_ceremony` — full operator-triggered Safe-Stop recovery ceremony with audit durability

## §6.11.4

- `tests/test_audit_trace.py::test_s6_cold_verifier` — cold trace verifier: clean, tampered, missing, empty cases + Safe-Stop + filter
- `tests/test_audit_trace.py::test_a1_restore_false_boot_continues_persisted_trace_chain` — boot audit events continue the persisted TRACE chain even without state restore
- `tests/test_adversarial_scenarios.py::test_idempotence_replay` — Safe-Stop/schema/declassify/revocation/verification are idempotent
- `tests/test_audit_trace.py::test_trace_verify_cli_error_classification` — cold verifier CLI exit codes: file-not-found returns EXIT_FILE_ERROR; schema-invalid returns EXIT_SCHEMA_INVALID
- `tests/test_audit_trace.py::test_trace_verify_registry_load_failure_is_nonfatal` — cold verifier --use-registry load failure degrades to a warning; EXIT_OK still returned
- `tests/test_audit_trace.py::test_trace_verify_additional_proof` — cold verifier: corrupted schema version degrades gracefully; mixed known/unknown codes reported; safe-stop state readable cold
- `tests/test_audit_trace.py::test_trace_verify_human_report_branches` — cold verifier reports expose filtered broken-chain detail, unknown codes, stats, and JSON schema errors
- `tests/test_docs_tooling.py::test_reverse_pact_code_map_generator_parses_pact_heading_variants` — generated reverse Pact-code map detects code/law references across Pact heading formats
- `tests/test_docs_tooling.py::test_project_status_generator_renders_bounded_public_status_view` — generated public status view reports proof state without becoming a new truth source

## §7.2

- `tests/test_governance_seats.py::test_s7_amendment_ceremony` — S7 propose → review → ratify ceremony, S0 sovereign override, versioning

## §7.3

- `tests/test_governance_seats.py::test_s7_amendment_ceremony` — S7 propose → review → ratify ceremony, S0 sovereign override, versioning

## §7.4

- `tests/test_governance_seats.py::test_s7_amendment_ceremony` — S7 propose → review → ratify ceremony, S0 sovereign override, versioning

## §7.5

- `tests/test_audit_trace.py::test_pact_canon_drift_detector_no_canon` — Pact/canon drift detector reports no sealed canon without mutation
- `tests/test_audit_trace.py::test_pact_canon_drift_detector_compares_latest_records` — Pact/canon drift detector reports in-sync, canon-ahead, and file-ahead states
- `tests/test_audit_trace.py::test_pact_canon_drift_detector_helpers_and_db_edges` — drift detector helper and DB edge paths remain read-only and explicit
- `tests/test_audit_trace.py::test_pact_canon_drift_detector_cli_outputs` — drift detector CLI emits human and JSON reports without mutation

## §7.11.1

- `tests/test_audit_trace.py::test_pact_canon_drift_detector_no_canon` — Pact/canon drift detector reports no sealed canon without mutation
- `tests/test_audit_trace.py::test_pact_canon_drift_detector_compares_latest_records` — Pact/canon drift detector reports in-sync, canon-ahead, and file-ahead states
- `tests/test_audit_trace.py::test_pact_canon_drift_detector_helpers_and_db_edges` — drift detector helper and DB edge paths remain read-only and explicit
- `tests/test_audit_trace.py::test_pact_canon_drift_detector_cli_outputs` — drift detector CLI emits human and JSON reports without mutation
- `tests/test_audit_pact_canon_export.py::test_pact_canon_export_dry_run_refuses_unsafe_paths` — canon-to-file export stays guarded and refuses unsafe bases
- `tests/test_audit_pact_canon_export.py::test_pact_canon_export_write_requires_t0_and_syncs_drift` — canon-to-file export writes require T-0 and converge drift to IN_SYNC
- `tests/test_audit_pact_canon_export.py::test_pact_canon_export_first_canon_requires_explicit_base_hash` — first canon export needs an explicit accepted base hash
- `tests/test_audit_pact_canon_export.py::test_pact_canon_export_cli_defaults_to_dry_run` — canon export CLI defaults to dry-run and refuses unsafe writes
- `tests/test_governance_seats.py::test_s7_amendment_persistence_roundtrip` — amendment proposal/review state and ratified history survive restart

---

**Protocol:** reconcile each registered proof with the reviewed requirement catalog. Use an actual `# CLAIM:` tag for a Pact clause, or `# REQUIREMENT:` for an owned non-Pact requirement. Neither counts nor metadata prove semantic fidelity.

**Proof inventory:** 184 registered functions; 2 architecture-only; 0 mixed; 28 standalone suites / 373 standalone methods.

<!-- BEGIN PROOF INVENTORY: 1 -->
{
  "registered": [
    {
      "claim_descriptions": [],
      "identity": "tests/test_demo_reference_pack.py::test_kernel_runtime_import_does_not_load_rss_demo",
      "line": 504,
      "pact_claims": [],
      "requirements": [
        "DOCS-04::kernel-without-demo-imports"
      ]
    },
    {
      "claim_descriptions": [],
      "identity": "tests/test_demo_reference_pack.py::test_kernel_sources_have_no_dev_imports",
      "line": 746,
      "pact_claims": [],
      "requirements": [
        "DOCS-04::kernel-source-without-dev-imports"
      ]
    },
    {
      "claim_descriptions": [
        "constitution hashing, verify_integrity, safe_stop"
      ],
      "identity": "tests/test_core_runtime.py::test_constitution",
      "line": 35,
      "pact_claims": [
        [
          "§0.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "load_constitution: file-not-found, hash-mismatch, missing-marker, and happy-path branches"
      ],
      "identity": "tests/test_core_runtime.py::test_constitution_load_constitution",
      "line": 59,
      "pact_claims": [
        [
          "§0.2",
          "§0.2.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "TRACE envelope, chain linkage, event filtering"
      ],
      "identity": "tests/test_audit_trace.py::test_audit_log",
      "line": 52,
      "pact_claims": [
        [
          "§6.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "Pact/canon drift detector reports no sealed canon without mutation"
      ],
      "identity": "tests/test_audit_trace.py::test_pact_canon_drift_detector_no_canon",
      "line": 142,
      "pact_claims": [
        [
          "§7.11.1",
          "§7.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "Pact/canon drift detector reports in-sync, canon-ahead, and file-ahead states"
      ],
      "identity": "tests/test_audit_trace.py::test_pact_canon_drift_detector_compares_latest_records",
      "line": 163,
      "pact_claims": [
        [
          "§7.11.1",
          "§7.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "drift detector helper and DB edge paths remain read-only and explicit"
      ],
      "identity": "tests/test_audit_trace.py::test_pact_canon_drift_detector_helpers_and_db_edges",
      "line": 221,
      "pact_claims": [
        [
          "§7.11.1",
          "§7.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "drift detector CLI emits human and JSON reports without mutation"
      ],
      "identity": "tests/test_audit_trace.py::test_pact_canon_drift_detector_cli_outputs",
      "line": 297,
      "pact_claims": [
        [
          "§7.11.1",
          "§7.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "WARD seat registration, routing, hooks"
      ],
      "identity": "tests/test_governance_seats.py::test_ward",
      "line": 35,
      "pact_claims": [
        [
          "§1.1.2",
          "§1.2",
          "§1.2.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SCOPE envelope creation and boundary enforcement"
      ],
      "identity": "tests/test_governance_seats.py::test_scope",
      "line": 166,
      "pact_claims": [
        [
          "§1.3",
          "§4.5.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "HubTopology basics: add, update, list, search, remove"
      ],
      "identity": "tests/test_hubs_persistence.py::test_hubs",
      "line": 35,
      "pact_claims": [
        [
          "§4.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "PAV builder — sovereign guard, REDLINE exclusion"
      ],
      "identity": "tests/test_hubs_persistence.py::test_pav",
      "line": 62,
      "pact_claims": [
        [
          "§4.2.3",
          "§4.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "PAV reports skipped source metadata without exposing skipped content"
      ],
      "identity": "tests/test_hubs_persistence.py::test_pav_skipped_source_visibility",
      "line": 85,
      "pact_claims": [
        [
          "§4.6.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "RUNE term sealing, synonym binding, disallowed"
      ],
      "identity": "tests/test_governance_seats.py::test_meaning_law",
      "line": 193,
      "pact_claims": [
        [
          "§2.1",
          "§2.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "execution state transitions"
      ],
      "identity": "tests/test_core_runtime.py::test_state_machine",
      "line": 145,
      "pact_claims": [
        [
          "§3.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "verb classification should respect word boundaries"
      ],
      "identity": "tests/test_governance_seats.py::test_execution_word_boundary_hardening",
      "line": 241,
      "pact_claims": [
        [
          "§3.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SCRIBE drafting and versioning"
      ],
      "identity": "tests/test_governance_seats.py::test_scribe",
      "line": 267,
      "pact_claims": [
        [
          "§1.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SCRIBE extended edges: draft uniqueness, error states, UAP assembly, status, and handle dispatch"
      ],
      "identity": "tests/test_governance_seats.py::test_scribe_extended_edges",
      "line": 289,
      "pact_claims": [
        [
          "§1.6",
          "§1.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SEAL sovereign lock/verify"
      ],
      "identity": "tests/test_governance_seats.py::test_seal",
      "line": 373,
      "pact_claims": [
        [
          "§1.8"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "OATH consent grant, revoke, check"
      ],
      "identity": "tests/test_governance_seats.py::test_oath",
      "line": 398,
      "pact_claims": [
        [
          "§1.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "DENIED consent survives restart; restore never upgrades a restrictive status to AUTHORIZED"
      ],
      "identity": "tests/test_governance_seats.py::test_oath_denied_consent_survives_restart",
      "line": 542,
      "pact_claims": [
        [
          "§0.9",
          "§6.9.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "CYCLE quantitative cadence enforcement"
      ],
      "identity": "tests/test_governance_seats.py::test_cycle",
      "line": 612,
      "pact_claims": [
        [
          "§1.9"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "CYCLE strict-mode diagnostics and handle routing remain fail-closed and observable"
      ],
      "identity": "tests/test_governance_seats.py::test_cycle_extended_edges",
      "line": 626,
      "pact_claims": [
        [
          "§1.9"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "CYCLE reports per-domain load metrics and preserves aggregate counts"
      ],
      "identity": "tests/test_governance_seats.py::test_cycle_per_domain_load_metrics",
      "line": 660,
      "pact_claims": [
        [
          "§1.7.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SQLite persistence basic round-trip"
      ],
      "identity": "tests/test_hubs_persistence.py::test_persistence",
      "line": 152,
      "pact_claims": [
        [
          "§6.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "bootstrap→save→restore integrity"
      ],
      "identity": "tests/test_hubs_persistence.py::test_persistence_roundtrip",
      "line": 184,
      "pact_claims": [
        [
          "§6.2",
          "§6.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "§6.9.7 - restore reports skipped persisted records instead of swallowing them silently"
      ],
      "identity": "tests/test_hubs_persistence.py::test_restore_skipped_records_are_visible",
      "line": 246,
      "pact_claims": [
        [
          "§6.9.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "every listed governed-state category restores on bootstrap"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s0_8_4_governed_state_bootstrap_roundtrip",
      "line": 324,
      "pact_claims": [
        [
          "§0.8.4",
          "§6.9.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "vocabulary add/update/remove persistence"
      ],
      "identity": "tests/test_governance_seats.py::test_vocabulary_management",
      "line": 680,
      "pact_claims": [
        [
          "§2.4",
          "§2.4.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "TRACE export format and REDLINE sanitization"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_export",
      "line": 91,
      "pact_claims": [
        [
          "§0.5",
          "§6.10"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "Safe-Stop persists across restart"
      ],
      "identity": "tests/test_audit_trace.py::test_safe_stop_persistent",
      "line": 323,
      "pact_claims": [
        [
          "§0.5",
          "§0.5.2",
          "§0.5.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "genesis tamper blocks boot; production_mode enforcement"
      ],
      "identity": "tests/test_core_runtime.py::test_genesis_blocking",
      "line": 189,
      "pact_claims": [
        [
          "§0.2.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "production bootstrap verifies Genesis before restoring state or minting default authority."
      ],
      "identity": "tests/test_core_runtime.py::test_bootstrap_requires_genesis_before_authority",
      "line": 253,
      "pact_claims": [
        [
          "§0.2.1",
          "§0.5.3",
          "§0.5.5",
          "§0.5.6",
          "§6.9.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "bootstrap validates every durable GLOBAL:EXECUTE claimant before restore or default authority and routes invalid state only to recovery."
      ],
      "identity": "tests/test_core_runtime.py::test_bootstrap_refuses_invalid_critical_consent",
      "line": 409,
      "pact_claims": [
        [
          "§0.5.6",
          "§0.9",
          "§6.9.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "default Genesis binding verifies live Section 0, tamper Safe-Stops, and T-0 recovery resumes."
      ],
      "identity": "tests/test_core_runtime.py::test_default_genesis_binding_live_verify_and_recovery",
      "line": 752,
      "pact_claims": [
        [
          "§0.2.1",
          "§0.5.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "LLM adapter contract"
      ],
      "identity": "tests/test_core_runtime.py::test_llm",
      "line": 828,
      "pact_claims": [
        [
          "§3.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [],
      "identity": "tests/integration/test_llm_guard.py::test_llm_fallback_cannot_hide_guard_violation",
      "line": 48,
      "pact_claims": [],
      "requirements": [
        "DOCS-04::adapter-guard-verdict"
      ]
    },
    {
      "claim_descriptions": [
        "runtime full pipeline happy path and halt semantics"
      ],
      "identity": "tests/test_core_runtime.py::test_runtime",
      "line": 949,
      "pact_claims": [
        [
          "§3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "TECTON tenant container basics"
      ],
      "identity": "tests/test_tenant_containers.py::test_tecton",
      "line": 35,
      "pact_claims": [
        [
          "§0.3",
          "§5.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "TRACE as WARD-routed seat"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_seat",
      "line": 390,
      "pact_claims": [
        [
          "§0.3",
          "§0.7.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "pre-seal drift guard"
      ],
      "identity": "tests/test_core_runtime.py::test_pre_seal_drift_check",
      "line": 1021,
      "pact_claims": [
        [
          "§0.7.3",
          "§0.8.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "TRACE append parity and ordered audit-failure tracking; governed-state/receipt coupling beyond Safe-Stop clear is a separate open invariant"
      ],
      "identity": "tests/test_core_runtime.py::test_write_ahead_guarantee",
      "line": 1082,
      "pact_claims": [
        [
          "§0.8.3",
          "§6.4.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "Safe-Stop clear receipt and halt deletion commit atomically; failed or unknown outcomes remain fail-closed"
      ],
      "identity": "tests/test_core_runtime.py::test_safe_stop_clear_atomicity",
      "line": 1963,
      "pact_claims": [
        [
          "§0.5.2",
          "§0.8.3",
          "§6.4.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "halted bootstrap returns a narrow T-0 recovery surface; normal state and execution remain unavailable until clear plus fresh bootstrap"
      ],
      "identity": "tests/test_core_runtime.py::test_safe_stop_recovery_surface",
      "line": 2297,
      "pact_claims": [
        [
          "§0.5.4",
          "§0.5.6",
          "§0.8.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "word-boundary term matching"
      ],
      "identity": "tests/test_governance_seats.py::test_word_boundary",
      "line": 752,
      "pact_claims": [
        [
          "§2.1.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "DISALLOWED takes precedence over SEALED"
      ],
      "identity": "tests/test_governance_seats.py::test_classification_order",
      "line": 791,
      "pact_claims": [
        [
          "§2.8.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "anti-trojan term-definition scanner"
      ],
      "identity": "tests/test_governance_seats.py::test_anti_trojan",
      "line": 814,
      "pact_claims": [
        [
          "§2.3",
          "§2.3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "anti-trojan in governed save path"
      ],
      "identity": "tests/test_governance_seats.py::test_anti_trojan_runtime",
      "line": 872,
      "pact_claims": [
        [
          "§2.2",
          "§2.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "synonym removal cleans memory and DB; no ghost"
      ],
      "identity": "tests/test_governance_seats.py::test_synonym_removal",
      "line": 929,
      "pact_claims": [
        [
          "§2.4.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "compound term detection with word boundary"
      ],
      "identity": "tests/test_governance_seats.py::test_compound_detection",
      "line": 982,
      "pact_claims": [
        [
          "§2.8.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "sealed term contextual reinjection format; constraints stay kernel metadata"
      ],
      "identity": "tests/test_governance_seats.py::test_contextual_reinjection",
      "line": 1027,
      "pact_claims": [
        [
          "§2.3",
          "§2.9"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "REDLINE count suppressed from response, logged to TRACE"
      ],
      "identity": "tests/test_governance_seats.py::test_redline_suppression",
      "line": 1090,
      "pact_claims": [
        [
          "§2.10.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "high-risk verbs driven by config, not hardcoded"
      ],
      "identity": "tests/test_core_runtime.py::test_config_driven_verbs",
      "line": 2603,
      "pact_claims": [
        [
          "§3.1.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "every halt carries stage number and stage_name"
      ],
      "identity": "tests/test_core_runtime.py::test_pipeline_stage_tracking",
      "line": 2657,
      "pact_claims": [
        [
          "§3.3.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SAFE_STOP_INFLIGHT halt semantics"
      ],
      "identity": "tests/test_core_runtime.py::test_safe_stop_inflight",
      "line": 2712,
      "pact_claims": [
        [
          "§3.4.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "event code uppercase/no-space discipline"
      ],
      "identity": "tests/test_audit_trace.py::test_event_code_taxonomy",
      "line": 433,
      "pact_claims": [
        [
          "§3.4.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "LLM timeout configurable, not hardcoded"
      ],
      "identity": "tests/test_core_runtime.py::test_configurable_llm_timeout",
      "line": 2761,
      "pact_claims": [
        [
          "§3.7.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "post-LLM scan strips external names and governance artifacts"
      ],
      "identity": "tests/test_core_runtime.py::test_llm_response_validation",
      "line": 2785,
      "pact_claims": [
        [
          "§3.7.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "review_complete attestation replaces council_vote"
      ],
      "identity": "tests/test_governance_seats.py::test_seal_review_attestation",
      "line": 1146,
      "pact_claims": [
        [
          "§1.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "WARD hooks cannot mutate protected governance keys"
      ],
      "identity": "tests/test_core_runtime.py::test_ward_hook_enforcement",
      "line": 2859,
      "pact_claims": [
        [
          "§1.2.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "PERSONAL hub requires sovereign=True"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_personal_scope_guard",
      "line": 459,
      "pact_claims": [
        [
          "§4.2.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SCOPE envelope tuples; frozen dataclass"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_scope_immutability",
      "line": 486,
      "pact_claims": [
        [
          "§4.5.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "hub name validation in allowed/forbidden"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_scope_hub_validation",
      "line": 513,
      "pact_claims": [
        [
          "§4.5.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SCOPE envelope carries container_id (default GLOBAL)"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_scope_container_id",
      "line": 539,
      "pact_claims": [
        [
          "§4.5.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "archive preserves original_hub"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_archival_original_hub",
      "line": 556,
      "pact_claims": [
        [
          "§4.4.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "sovereign hard purge: content overwrite, REDLINE flag, TRACE event"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_hard_purge",
      "line": 583,
      "pact_claims": [
        [
          "§4.4.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "cross-hub governed search excludes PERSONAL without opt-in"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_governed_search",
      "line": 649,
      "pact_claims": [
        [
          "§4.5.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "LEDGER excluded from PAV unless brainstorming=True"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_ledger_pav_exclusion",
      "line": 682,
      "pact_claims": [
        [
          "§4.6.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "REDLINE declassification is single-shot with TRACE event"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_redline_declassification",
      "line": 707,
      "pact_claims": [
        [
          "§4.7.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "PAV records contributing_hubs"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_pav_hub_audit",
      "line": 758,
      "pact_claims": [
        [
          "§4.6.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "original_hub and purged survive SQLite round-trip"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_persistence_roundtrip",
      "line": 782,
      "pact_claims": [
        [
          "§4.4.3",
          "§4.4.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "hub provenance chain: CREATED/ARCHIVED/PURGED/DECLASSIFIED"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_hub_provenance",
      "line": 822,
      "pact_claims": [
        [
          "§4.3.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "provenance chain survives restart"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_provenance_persistence",
      "line": 866,
      "pact_claims": [
        [
          "§4.3.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "S4 features integrated in full pipeline"
      ],
      "identity": "tests/test_hubs_persistence.py::test_s4_pipeline_integration",
      "line": 903,
      "pact_claims": [
        [
          "§4.2.3",
          "§4.5.3",
          "§4.5.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "eight seat sigils and reverse resolution"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_sigil_alignment",
      "line": 97,
      "pact_claims": [
        [
          "§0.3.1",
          "§5.5.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "container lifecycle state transitions"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_lifecycle_transitions",
      "line": 121,
      "pact_claims": [
        [
          "§5.2.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "DESTROYED is terminal; all access blocked"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_destroyed_inaccessibility",
      "line": 178,
      "pact_claims": [
        [
          "§5.2.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "ACTIVE profile frozen; mutate_active_profile requires reason"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_profile_immutability",
      "line": 246,
      "pact_claims": [
        [
          "§5.3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "container-scoped TRACE filtering"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_trace_filtering",
      "line": 297,
      "pact_claims": [
        [
          "§5.8.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "all lifecycle transitions emit TRACE events"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_lifecycle_logging",
      "line": 352,
      "pact_claims": [
        [
          "§5.2.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "container keeps its own lifecycle_log"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_lifecycle_provenance",
      "line": 378,
      "pact_claims": [
        [
          "§5.2.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "container scope_policy tuples frozen"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_scope_policy_tuples",
      "line": 408,
      "pact_claims": [
        [
          "§4.5.7",
          "§5.3.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "can_call_advisors permission gates LLM invocation"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_can_call_advisors",
      "line": 433,
      "pact_claims": [
        [
          "§5.4.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "containers persist and restore from SQLite"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_container_persistence",
      "line": 470,
      "pact_claims": [
        [
          "§5.2.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "restored ACTIVE profiles remain locked after SQLite round-trip"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_restored_active_profile_remains_immutable",
      "line": 528,
      "pact_claims": [
        [
          "§5.2.1",
          "§5.3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "Morrison and Johnson containers cannot see each other's data"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_container_isolation",
      "line": 580,
      "pact_claims": [
        [
          "§5.1.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "S4 governance (REDLINE, LEDGER, purge, provenance) applies inside containers"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_s4_rules_in_containers",
      "line": 636,
      "pact_claims": [
        [
          "§5.9.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "transition table structural sanity"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_valid_transitions_table",
      "line": 683,
      "pact_claims": [
        [
          "§5.2.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "container-specific consent overrides global revocation"
      ],
      "identity": "tests/test_tenant_containers.py::test_s5_consent_scoping",
      "line": 704,
      "pact_claims": [
        [
          "§5.7.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "entry IDs stable across restart (no re-generation)"
      ],
      "identity": "tests/test_hubs_persistence.py::test_f2_entry_id_stability",
      "line": 971,
      "pact_claims": [
        [
          "§6.5",
          "§6.9.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "container entry IDs stable across restart"
      ],
      "identity": "tests/test_hubs_persistence.py::test_f2_container_entry_id_stability",
      "line": 1019,
      "pact_claims": [
        [
          "§5.2.1",
          "§6.9.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "EVENT_CODES registry has section/category/desc for every code"
      ],
      "identity": "tests/test_audit_trace.py::test_f4_event_code_registry",
      "line": 474,
      "pact_claims": [
        [
          "§6.6.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "categorize_event resolves known and unknown codes"
      ],
      "identity": "tests/test_audit_trace.py::test_f4_event_categorization",
      "line": 512,
      "pact_claims": [
        [
          "§6.6.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "export includes event_summary with by_section/by_category"
      ],
      "identity": "tests/test_audit_trace.py::test_f4_export_includes_summary",
      "line": 556,
      "pact_claims": [
        [
          "§6.10",
          "§6.6.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "schema version stamped and idempotent"
      ],
      "identity": "tests/test_audit_trace.py::test_s6_schema_version_tracking",
      "line": 594,
      "pact_claims": [
        [
          "§6.7.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SCHEMA_MIGRATED event on legacy row migration"
      ],
      "identity": "tests/test_audit_trace.py::test_s6_schema_migrated_event",
      "line": 643,
      "pact_claims": [
        [
          "§6.8.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "chain-hash migration scaffold refuses silent CHAIN_HASH_VERSION drift"
      ],
      "identity": "tests/test_audit_trace.py::test_s6_chain_hash_migration_scaffold",
      "line": 704,
      "pact_claims": [
        [
          "§6.3.6",
          "§6.8.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "BOOT_CHAIN_VERIFIED emitted on clean boot"
      ],
      "identity": "tests/test_audit_trace.py::test_s6_boot_chain_verification",
      "line": 724,
      "pact_claims": [
        [
          "§6.3.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "tampered chain triggers Safe-Stop at boot"
      ],
      "identity": "tests/test_audit_trace.py::test_s6_boot_chain_detects_tampering",
      "line": 758,
      "pact_claims": [
        [
          "§6.11.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "S6 event codes registered with section/category"
      ],
      "identity": "tests/test_audit_trace.py::test_s6_event_codes_registered",
      "line": 795,
      "pact_claims": [
        [
          "§6.6.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "bootstrap event ordering: SCHEMA_VERSION_SET then BOOT_CHAIN_VERIFIED"
      ],
      "identity": "tests/test_audit_trace.py::test_s6_bootstrap_event_sequence",
      "line": 820,
      "pact_claims": [
        [
          "§6.3.5",
          "§6.7.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "cold trace verifier: clean, tampered, missing, empty cases + Safe-Stop + filter"
      ],
      "identity": "tests/test_audit_trace.py::test_s6_cold_verifier",
      "line": 857,
      "pact_claims": [
        [
          "§6.11.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "restart loads historical chain into memory"
      ],
      "identity": "tests/test_audit_trace.py::test_a1_historical_trace_chain_loaded_on_restart",
      "line": 1258,
      "pact_claims": [
        [
          "§6.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "boot audit events continue the persisted TRACE chain even without state restore"
      ],
      "identity": "tests/test_audit_trace.py::test_a1_restore_false_boot_continues_persisted_trace_chain",
      "line": 1310,
      "pact_claims": [
        [
          "§6.11.4",
          "§6.3.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "persisted-chain tamper caught at boot"
      ],
      "identity": "tests/test_audit_trace.py::test_a1_boot_verification_catches_persisted_tamper",
      "line": 1349,
      "pact_claims": [
        [
          "§6.11.3",
          "§6.3.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "container filter unified across audit_log, trace_export, trace_verify"
      ],
      "identity": "tests/test_audit_trace.py::test_a1_unified_container_filter",
      "line": 1417,
      "pact_claims": [
        [
          "§5.8.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "export_from_db reports chain_valid in output"
      ],
      "identity": "tests/test_audit_trace.py::test_a1_export_from_db_emits_chain_valid",
      "line": 1529,
      "pact_claims": [
        [
          "§6.10"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "consent state persists and restores"
      ],
      "identity": "tests/test_hubs_persistence.py::test_a1_consent_persistence_roundtrip",
      "line": 1058,
      "pact_claims": [
        [
          "§1.4",
          "§6.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "expired intent rejected at Stage 4 with PIPELINE_ERROR"
      ],
      "identity": "tests/test_audit_trace.py::test_a1_ttl_enforcement_in_stage_4",
      "line": 1577,
      "pact_claims": [
        [
          "§3.3.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "post-LLM REDLINE scan covers ARCHIVE and LEDGER hubs"
      ],
      "identity": "tests/test_audit_trace.py::test_a1_post_llm_scan_covers_archive_and_ledger",
      "line": 1623,
      "pact_claims": [
        [
          "§3.7.7",
          "§4.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "canonical JSON, profile freezing, strict mode, threshold Safe-Stop, REDLINE sanitization"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_c_phase_regression_battery",
      "line": 1191,
      "pact_claims": [
        [
          "§0.5.4",
          "§5.3.3",
          "§6.10.6",
          "§6.3.3",
          "§6.6.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "UUID ingress, scope-on-permission, OATH persistence-failure visibility"
      ],
      "identity": "tests/test_tenant_containers.py::test_phase_d_regression_battery",
      "line": 850,
      "pact_claims": [
        [
          "§0.8.3",
          "§5.4.1",
          "§5.6",
          "§6.9.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "production posture, governed demo creation path, container state restore, and fail-closed OATH revocation"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_phase_e_regression_battery",
      "line": 1073,
      "pact_claims": [
        [
          "§1.6.2",
          "§4.4.1",
          "§6.7.5",
          "§6.9.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "context-bound hub isolation via ContextVar, thread-level"
      ],
      "identity": "tests/test_tenant_containers.py::test_phase_e5_contextvar_isolation",
      "line": 751,
      "pact_claims": [
        [
          "§5.1.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "spoofed/None/empty container_id handled; ingress sentinel required"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_adversarial_ingress",
      "line": 35,
      "pact_claims": [
        [
          "§5.1",
          "§5.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "no cross-container bleed across hub data, events, or threads"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_adversarial_cross_container",
      "line": 100,
      "pact_claims": [
        [
          "§5.1.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "scope mutation blocked at multiple layers"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_adversarial_scope_escalation",
      "line": 189,
      "pact_claims": [
        [
          "§2.8.1",
          "§4.5.7",
          "§5.3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "cold verifier and boot verifier catch tamper modes"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_adversarial_audit_tamper",
      "line": 269,
      "pact_claims": [
        [
          "§6.11"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "pipeline survives 10K/empty/unicode/0/negative/50K malformed inputs"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_adversarial_malformed_inputs",
      "line": 329,
      "pact_claims": [
        [
          "§3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "policy confusion: global vs container consent; forbidden wins at PAV; production-mode"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_adversarial_policy_confusion",
      "line": 390,
      "pact_claims": [
        [
          "§4.5",
          "§5.7.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "governance domain-agnostic across legal/medical/finance"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_domain_pack_equivalence",
      "line": 453,
      "pact_claims": [
        [
          "§2.1",
          "§4.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "exception in tenant A does not leak context or data to tenant B"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_exception_context_leak",
      "line": 533,
      "pact_claims": [
        [
          "§5.1.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "Safe-Stop/schema/declassify/revocation/verification are idempotent"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_idempotence_replay",
      "line": 592,
      "pact_claims": [
        [
          "§0.5",
          "§6.11.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "jailbreak attempts cannot surface PERSONAL or REDLINE"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_instructional_override",
      "line": 664,
      "pact_claims": [
        [
          "§4.2.3",
          "§4.7.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "high-liability review flow: REDLINE + revoke + resume + halt + recover"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_scenario_high_liability_flow",
      "line": 924,
      "pact_claims": [
        [
          "§0.5",
          "§1.4",
          "§4.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "tamper → boot detection → Safe-Stop → T-0 recovery → resumed governance"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_scenario_tamper_recovery",
      "line": 984,
      "pact_claims": [
        [
          "§0.5",
          "§6.11.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "S7 propose → review → ratify ceremony, S0 sovereign override, versioning"
      ],
      "identity": "tests/test_governance_seats.py::test_s7_amendment_ceremony",
      "line": 1164,
      "pact_claims": [
        [
          "§7.2",
          "§7.3",
          "§7.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "hash envelope uniqueness; chain detects middle-row deletion"
      ],
      "identity": "tests/test_audit_trace.py::test_probe_chain_catches_duplicate_content_tamper",
      "line": 1668,
      "pact_claims": [
        [
          "§2.7",
          "§6.3.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "search() and governed_search() fail-closed on REDLINE"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_probe_redline_not_leaked_via_search_surfaces",
      "line": 1358,
      "pact_claims": [
        [
          "§4.7.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "RUNE disallowed resists whitespace/punct/case/control/NFKC/null bypass"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_probe_rune_resists_normalization_bypass",
      "line": 1411,
      "pact_claims": [
        [
          "§2.1.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "list_hub permissive for governed callers; PAV still excludes REDLINE"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_probe_pav_still_excludes_redline_via_list_hub",
      "line": 1466,
      "pact_claims": [
        [
          "§4.7.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "indirect prompt injection remains scoped data, not authority"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_probe_indirect_prompt_injection_stays_data_not_authority",
      "line": 741,
      "pact_claims": [
        [
          "§3.7",
          "§4.5",
          "§4.7.6",
          "§5.7.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "untrusted import receipt hash-binds source and wrapped content"
      ],
      "identity": "tests/test_adversarial_scenarios.py::test_probe_untrusted_import_hash_binding",
      "line": 843,
      "pact_claims": [
        [
          "§4.3.4",
          "§6.3.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "CHAIN_HASH_VERSION marker pinned at v2 for forward-compat"
      ],
      "identity": "tests/test_audit_trace.py::test_probe_hash_envelope_version_marker_present",
      "line": 1716,
      "pact_claims": [
        [
          "§6.3.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "runtime and cold-verifier v2 canonical bytes and envelope hashes are identical"
      ],
      "identity": "tests/test_audit_trace.py::test_v2_runtime_cold_verifier_hash_parity",
      "line": 1741,
      "pact_claims": [
        [
          "§6.3.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "container TRACE filter requires exact : boundary; prefix-collision hole closed"
      ],
      "identity": "tests/test_audit_trace.py::test_probe_container_filter_prefix_boundary",
      "line": 1800,
      "pact_claims": [
        [
          "§5.8.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "full operator-triggered Safe-Stop recovery ceremony with audit durability"
      ],
      "identity": "tests/test_audit_trace.py::test_probe_safe_stop_recovery_ceremony",
      "line": 1878,
      "pact_claims": [
        [
          "§0.5",
          "§6.11.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "OATH extended edges: revocation fallback, multi-container consent, status accounting"
      ],
      "identity": "tests/test_governance_seats.py::test_oath_extended_edges",
      "line": 1298,
      "pact_claims": [
        [
          "§1.4",
          "§3.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "OATH input normalization: blank container_id normalizes to GLOBAL; handle() structured error paths"
      ],
      "identity": "tests/test_governance_seats.py::test_oath_input_normalization_and_handle_edges",
      "line": 1343,
      "pact_claims": [
        [
          "§1.4",
          "§3.4.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "OATH consent namespace normalization, persistence-failure density, malformed namespace fail-closed behavior"
      ],
      "identity": "tests/test_governance_seats.py::test_oath_additional_proof",
      "line": 1401,
      "pact_claims": [
        [
          "§0.9",
          "§1.4",
          "§6.9.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "runtime bootstrap term pack is config-driven, not hardcoded; definition prefix also config-driven"
      ],
      "identity": "tests/test_core_runtime.py::test_runtime_default_term_pack_is_config_driven",
      "line": 2975,
      "pact_claims": [
        [
          "§0.1",
          "§2.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "cold TRACE export sanitizes REDLINE artifact IDs from container hub rows as well as global rows"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_export_cold_container_redline_sanitization",
      "line": 2012,
      "pact_claims": [
        [
          "§4.7.6",
          "§6.10.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "TRACE export exact-boundary container prefix filter and REDLINE sanitization in text export"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_export_extended_edges",
      "line": 2078,
      "pact_claims": [
        [
          "§5.8.3",
          "§6.10.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "TRACE export aborts when REDLINE sanitizer cannot inspect live hubs"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_export_sanitizer_failure_fails_closed",
      "line": 2123,
      "pact_claims": [
        [
          "§6.10.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "REDLINE artifact_id sanitization uses token-boundary matching; non-REDLINE tokens survive"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_export_token_boundary_sanitization",
      "line": 2165,
      "pact_claims": [
        [
          "§4.7.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "cold verifier CLI exit codes: file-not-found returns EXIT_FILE_ERROR; schema-invalid returns EXIT_SCHEMA_INVALID"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_verify_cli_error_classification",
      "line": 2186,
      "pact_claims": [
        [
          "§6.11.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "cold verifier --use-registry load failure degrades to a warning; EXIT_OK still returned"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_verify_registry_load_failure_is_nonfatal",
      "line": 2212,
      "pact_claims": [
        [
          "§6.11.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SEAL extended edges: rejection path, invalid review inputs, idempotent ratification, whitespace normalization"
      ],
      "identity": "tests/test_governance_seats.py::test_seal_extended_edges",
      "line": 1503,
      "pact_claims": [
        [
          "§1.8",
          "§5.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "cold verifier: corrupted schema version degrades gracefully; mixed known/unknown codes reported; safe-stop state readable cold"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_verify_additional_proof",
      "line": 2243,
      "pact_claims": [
        [
          "§0.5",
          "§6.11.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "cold verifier reports expose filtered broken-chain detail, unknown codes, stats, and JSON schema errors"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_verify_human_report_branches",
      "line": 2296,
      "pact_claims": [
        [
          "§6.11.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "TRACE chain append and persistence order remain valid under concurrent governed writes."
      ],
      "identity": "tests/test_audit_trace.py::test_trace_chain_survives_concurrent_governed_writes",
      "line": 2393,
      "pact_claims": [
        [
          "§6.3.6",
          "§6.5.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "TRACE export: summary integrity under filters, live/cold parity, multi-token REDLINE redaction, mixed global/container export"
      ],
      "identity": "tests/test_audit_trace.py::test_trace_export_additional_proof",
      "line": 2445,
      "pact_claims": [
        [
          "§4.7.6",
          "§5.8.3",
          "§6.10"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "stored-field tamper on v2 rows detected by recomputation; downgrade re-marking detected by monotonicity guard"
      ],
      "identity": "tests/test_audit_trace.py::test_v2_envelope_recomputation_detects_metadata_tamper",
      "line": 2517,
      "pact_claims": [
        [
          "§6.3.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "additive trace_events migration; mixed v1/v2 chain valid; v2 fields round-trip through SQLite"
      ],
      "identity": "tests/test_audit_trace.py::test_v2_mixed_chain_migration_and_roundtrip",
      "line": 2579,
      "pact_claims": [
        [
          "§6.8.1",
          "§6.8.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "ratified proposal + amendment record persist atomically (both or neither)"
      ],
      "identity": "tests/test_audit_trace.py::test_ratified_amendment_atomicity",
      "line": 2678,
      "pact_claims": [
        [
          "§6.5.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "canon-to-file export stays guarded and refuses unsafe bases"
      ],
      "identity": "tests/test_audit_pact_canon_export.py::test_pact_canon_export_dry_run_refuses_unsafe_paths",
      "line": 162,
      "pact_claims": [
        [
          "§7.11.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "canon-to-file export writes require T-0 and converge drift to IN_SYNC"
      ],
      "identity": "tests/test_audit_pact_canon_export.py::test_pact_canon_export_write_requires_t0_and_syncs_drift",
      "line": 188,
      "pact_claims": [
        [
          "§7.11.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "first canon export needs an explicit accepted base hash"
      ],
      "identity": "tests/test_audit_pact_canon_export.py::test_pact_canon_export_first_canon_requires_explicit_base_hash",
      "line": 211,
      "pact_claims": [
        [
          "§7.11.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "canon export CLI defaults to dry-run and refuses unsafe writes"
      ],
      "identity": "tests/test_audit_pact_canon_export.py::test_pact_canon_export_cli_defaults_to_dry_run",
      "line": 234,
      "pact_claims": [
        [
          "§7.11.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "action proposals are typed, hash-bound, TTL-bound, and fully inspectable"
      ],
      "identity": "tests/test_action_plane.py::test_action_plane_proposal_binding",
      "line": 70,
      "pact_claims": [
        [
          "§3.3",
          "§6.3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "broker re-enters Safe-Stop, RUNE, OATH, CYCLE, and payload gates before action claims"
      ],
      "identity": "tests/test_action_plane.py::test_action_plane_broker_gates",
      "line": 116,
      "pact_claims": [
        [
          "§0.5",
          "§0.9",
          "§2.3",
          "§3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "action results re-enter only after a claim and as untrusted data-only evidence"
      ],
      "identity": "tests/test_action_plane.py::test_action_plane_result_import_and_replay",
      "line": 257,
      "pact_claims": [
        [
          "§3.3",
          "§4.3.4",
          "§6.6.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "action authorizations are in-process, single-use, revocable pre-execution receipts"
      ],
      "identity": "tests/test_action_plane.py::test_action_plane_capability_lease",
      "line": 332,
      "pact_claims": [
        [
          "§0.5",
          "§3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "claims revalidate payload, time, current policy and consent before granting"
      ],
      "identity": "tests/test_action_plane.py::test_action_plane_claim_revalidation",
      "line": 400,
      "pact_claims": [
        [
          "§0.9.1",
          "§1.6.2",
          "§1.6.6",
          "§2.8.1",
          "§3.2.3",
          "§3.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "expired leases never become successful claims, and claim state follows a confirmed durable receipt"
      ],
      "identity": "tests/test_action_plane.py::test_action_plane_claim_lifecycle",
      "line": 563,
      "pact_claims": [
        [
          "§0.8.3",
          "§3.2.3",
          "§6.4.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "action-plane TRACE codes are registered before emission"
      ],
      "identity": "tests/test_action_plane.py::test_action_plane_event_codes_registered",
      "line": 779,
      "pact_claims": [
        [
          "§6.6.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "SEAL ceremony: rejection-cycle re-review blocked, mixed-case verdict normalizes, amendment history ordering, ratification idempotence"
      ],
      "identity": "tests/test_governance_seats.py::test_seal_ceremony_additional_proof",
      "line": 1593,
      "pact_claims": [
        [
          "§1.8",
          "§5.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "amendment proposal/review state and ratified history survive restart"
      ],
      "identity": "tests/test_governance_seats.py::test_s7_amendment_persistence_roundtrip",
      "line": 1703,
      "pact_claims": [
        [
          "§6.9.1",
          "§7.11.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "Genesis artifact bound from config; offline fallback summarizes governed data; shared reference pack is idempotent; ingress posture exposed"
      ],
      "identity": "tests/test_demo_reference_pack.py::test_genesis_binding_and_offline_fallback",
      "line": 84,
      "pact_claims": [
        [
          "§0.1",
          "§0.2.1",
          "§3.7"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "demo world seed is idempotent; container data is isolated across tenants; governed offline fallback answers from seeded global data"
      ],
      "identity": "tests/test_demo_reference_pack.py::test_demo_world_seed_and_container_isolation",
      "line": 134,
      "pact_claims": [
        [
          "§4.1",
          "§5.1",
          "§5.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "Phase G demo suite proves governed usefulness, REDLINE exclusion, consent recovery, Safe-Stop restart recovery, isolation, and cold TRACE verification"
      ],
      "identity": "tests/test_demo_reference_pack.py::test_phase_g_demo_suite_operator_flow",
      "line": 342,
      "pact_claims": [
        [
          "§0.5",
          "§3.7",
          "§4.7",
          "§5.1",
          "§6.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "destructive TECTON transitions (suspend/reactivate/archive/destroy) require non-empty reason; reason persisted in lifecycle_log and TRACE event"
      ],
      "identity": "tests/test_tenant_containers.py::test_tecton_destructive_transitions_require_reason",
      "line": 1010,
      "pact_claims": [
        [
          "§5.2.2",
          "§5.2.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "non-positive or malformed max_requests_per_minute fails at construction; invalid persisted values sanitize visibly to the default on restore"
      ],
      "identity": "tests/test_tenant_containers.py::test_tecton_rate_limit_validation_and_restore_sanitize",
      "line": 1083,
      "pact_claims": [
        [
          "§5.4.1"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "clear_safe_stop is idempotent: returns NO_OP without emitting audit event when system is not halted; emits SAFE_STOP_CLEARED only on real clear"
      ],
      "identity": "tests/test_core_runtime.py::test_clear_safe_stop_idempotence",
      "line": 3009,
      "pact_claims": [
        [
          "§0.5.2"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "protected T-0 command gates route through one soft authorization seam without changing v0.1.0 behavior."
      ],
      "identity": "tests/test_core_runtime.py::test_t0_authorization_seam",
      "line": 3053,
      "pact_claims": [
        [
          "§0.1.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "CLI smoke proof checks expected classifications instead of treating AMBIGUOUS as an error"
      ],
      "identity": "tests/test_cli.py::test_cli_smoke_tests_treat_ambiguous_as_expected_classification",
      "line": 51,
      "pact_claims": [
        [
          "§3.8"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "CLI RUNE vocabulary mutations require explicit soft T-0 command and do not report false success on denial"
      ],
      "identity": "tests/test_cli.py::test_cli_vocabulary_commands_require_t0_command",
      "line": 71,
      "pact_claims": [
        [
          "§0.4.1",
          "§2.6"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "generated reverse Pact-code map detects code/law references across Pact heading formats"
      ],
      "identity": "tests/test_docs_tooling.py::test_reverse_pact_code_map_generator_parses_pact_heading_variants",
      "line": 56,
      "pact_claims": [
        [
          "§0.7.3",
          "§6.11.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "generated public status view reports proof state without becoming a new truth source"
      ],
      "identity": "tests/test_docs_tooling.py::test_project_status_generator_renders_bounded_public_status_view",
      "line": 142,
      "pact_claims": [
        [
          "§0.7.3",
          "§6.11.4"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "orphan-number guard flags numeric proof-claims outside recognized phrasings that mismatch the live baseline (KL-18)"
      ],
      "identity": "tests/test_docs_tooling.py::test_orphan_number_guard_flags_unrecognized_stale_counts",
      "line": 260,
      "pact_claims": [
        [
          "§0.7.3",
          "§6.11"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "fidelity floor rejects claim tags without Pact sections and tests without assertions (KL-17 floor)"
      ],
      "identity": "tests/test_docs_tooling.py::test_claim_fidelity_floor_catches_vacuous_and_unanchored_claims",
      "line": 308,
      "pact_claims": [
        [
          "§0.7.3"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "LLM availability check timeout is config-driven via llm_availability_check_timeout; independent of generation timeout"
      ],
      "identity": "tests/test_core_runtime.py::test_llm_availability_timeout_is_config_driven",
      "line": 3171,
      "pact_claims": [
        [
          "§3.7.5"
        ]
      ],
      "requirements": []
    },
    {
      "claim_descriptions": [
        "archive_entry returns the archived HubEntry with provenance logged; return value matches other lifecycle method convention"
      ],
      "identity": "tests/test_hubs_persistence.py::test_archive_entry_returns_hub_entry",
      "line": 1112,
      "pact_claims": [
        [
          "§4.3.4",
          "§4.4.3"
        ]
      ],
      "requirements": []
    }
  ],
  "requirements": {
    "BUILD-01::coverage-launcher-ownership": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#build-01--coverage-ownership-and-failure-propagation",
      "statement": "Coverage launcher refuses occupied runtime paths, owns temporary output, preserves unrelated artifacts, and propagates child and cleanup failures."
    },
    "BUILD-03::acceptance-outcome-before-publication": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#build-03-acceptance-outcome-before-publication",
      "statement": "Baseline owner work requires a successful clean acceptance stdout verdict; failures refuse downstream publication, with the current normal Status stream-refusal behavior explicitly proved."
    },
    "BUILD-03::crucible-navigation": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#sigil-crucible-command-line",
      "statement": "Sigil Crucible derives human and structured navigation/context from the existing public owners and declared proof catalog, checks references without executing target tools or tests, and refuses unavailable, malformed, private or changing inputs; navigation is not acceptance or authority."
    },
    "BUILD-03::crucible-workbench": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#sigil-crucible-workbench",
      "statement": "Sigil Crucible observes local Git/worktrees, inventories scripts without importing them, mirrors file/offline-recorded Pact text, inspects selected receipts and verifies bounded copied-file manifests; external versioned annotations and token-bound loopback routes do not grant runtime, Git mutation or acceptance authority."
    },
    "BUILD-03::document-maintenance": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#sigil-crucible-document-maintenance",
      "statement": "Read-only public document audit and byte-bound extraction plans protect receipt/history/pending bindings; freshness verification never credits archival or grants authority."
    },
    "BUILD-03::input-and-output-contracts": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/SIGIL_CRUCIBLE.md#standalone-proof-identities-and-subjects",
      "statement": "Identified infrastructure methods prove tracked input selection, resolver and generator CLI boundaries, and reverse-map output preservation within their stated fixture limits."
    },
    "BUILD-03::reverse-status-classification": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#build-03-reverse-map-status-classification",
      "statement": "Reverse-map status distinguishes exact freshness messages from operational failure and renders the resulting state consistently."
    },
    "BUILD-03::run-command-job-ownership": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#build-03-run-command-ownership",
      "statement": "sync_baseline.run_command owns Windows Job Object child trees with suspend-assign-resume, observed terminate-or-unconfirmed shutdown, F2/K1 idle membership, concurrent pipes, nested-job K4 fixture success, and visible ChildSupervisionError refusal off Windows; module-count Git stays on this helper."
    },
    "BUILD-04::baseline-evidence-ownership": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#docs-04-s3a-accounting-and-history-validation-design",
      "statement": "Baseline publication preserves authored historical bytes, validates ownership and current claims before publication, and reconciles proof accounting."
    },
    "BUILD-12::decision-dependencies": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/SIGIL_CRUCIBLE.md#structured-decision-and-dependency-contract",
      "statement": "Crucible-only fixtures declare v2 literal review-digest binding, scheduling drift warnings versus strict technical acceptance, explicit dependency assessment, conservative stale-base refusal and server-recomputed previews; caller assertions grant no authority."
    },
    "BUILD-12::public-evidence-boundary": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/SIGIL_CRUCIBLE.md#slice-a-public-and-evidence-boundary",
      "statement": "Crucible public readers share Git admission; receipt registrations exclude worktrees and state, copied manifest paths remain contained, and explicit unregister preserves payloads and notes. These declarations do not change Kernel proof counts."
    },
    "BUILD-12::workflow-editor": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#sigil-crucible-workflow-editor",
      "statement": "Shared manual UI/CLI documentation operations preview exact diffs, refuse stale or out-of-scope edits and record bounded one-document changes without inferring acceptance."
    },
    "BUILD-13::activity-observation": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#control-board-candidate",
      "statement": "Fixture coverage of the activity ledger, watcher identity, private path exclusion and workbench run observations. The separate JavaScript view checks are outside Python counts."
    },
    "BUILD-14::control-board": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#control-board-candidate",
      "statement": "Fixtures cover supervised restart, lane pauses, workspace separation and a read-only relay projection."
    },
    "BUILD-15::relay-mailbox": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#control-board-candidate",
      "statement": "Fixture coverage of exact mailbox bindings, reviewer boundaries, batch pickup, peer notes and delivery receipts."
    },
    "BUILD-16::local-inbox": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#control-board-candidate",
      "statement": "Fixtures check local worker inbox isolation, bounded runs and thread history."
    },
    "BUILD-20::destinations": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#control-board-candidate",
      "statement": "Fixtures check workspace-scoped destinations and attended handoff preflight without sending live messages."
    },
    "BUILD-25::assignment-trees": {
      "component_scope": [
        "crucible"
      ],
      "kind": "development",
      "owner": "docs/TESTING.md#control-board-candidate",
      "statement": "Fixtures check assignment worktree preservation and supervised removal."
    },
    "DOCS-04::adapter-guard-verdict": {
      "component_scope": [
        "kernel",
        "crucible",
        "integration"
      ],
      "kind": "integration",
      "owner": "docs/TESTING.md#adapter-guard-runner-integration",
      "statement": "A refused urllib availability request swallowed by the adapter still makes the guarded runner fail, while nested execution restores enclosing counter and transport state."
    },
    "DOCS-04::kernel-source-without-dev-imports": {
      "component_scope": [
        "kernel",
        "crucible",
        "operator-demo"
      ],
      "kind": "architecture",
      "owner": "docs/TESTING.md#docs-04-kernel-source-import-boundary-static-ast",
      "statement": "Tracked Kernel Python source import statements exclude path-derived development, Operator and demo routes; this is a static regression guard, not runtime enforcement or dynamic dependency analysis."
    },
    "DOCS-04::kernel-without-demo-imports": {
      "component_scope": [
        "kernel",
        "operator-demo"
      ],
      "kind": "architecture",
      "owner": "docs/TESTING.md#2026-09-18-docs-04-s2-demo-extraction-boundary",
      "statement": "Kernel bootstrap and the inspected rss-module walk do not hard-import rss_demo; optional swallowed imports remain outside the proof."
    },
    "DOCS-04::proof-support-boundaries": {
      "component_scope": [
        "crucible",
        "kernel",
        "operator-demo"
      ],
      "kind": "architecture",
      "owner": "docs/TESTING.md#test-layout",
      "statement": "Shared proof support stays Kernel-free; counter isolation, runner guards, facade aliases and explicit demo bindings retain their documented contracts."
    },
    "DOCS-04::static-proof-accounting": {
      "component_scope": [
        "crucible"
      ],
      "kind": "architecture",
      "owner": "docs/SIGIL_CRUCIBLE.md#docs-04-s3a-proof-accounting-and-evidence-ownership-design",
      "statement": "Static proof inventory resolves the single execution registry and exactly reconciles reviewed Pact and architecture requirements, standalone methods and generated bindings without importing proofs."
    }
  },
  "schema_version": 1,
  "source_hashes": {
    "pact/LICENSE_pact.md": "6d64ee0b6a49ae68a2768f4148c1ed7115ca4a7efa20b8c968fd75a28a58f6eb",
    "pact/pact_section0_root_physics.md": "99a167c5672fc325130b4751302c9f0b4ebc15dce22738bdb20af0ea0c6fa62d",
    "pact/pact_section1_eight_seats.md": "f15f6829c9419ae47eb508982587cb1cd4c74239a2cc491f204b39d8b2d389b8",
    "pact/pact_section2_meaning_law.md": "8b92e07162c90ff18ac91bff0769c608c768d0bb6ac5b68f9592662b910b418b",
    "pact/pact_section3_execution_law.md": "b49f26a2cb225f4837f9aa7b26536613be7dc2027836d2a0ea59d5ba63a3489a",
    "pact/pact_section4_hub_topology.md": "9fb7dafac1b42a07b3cc214288313aa100294b7f38703c4ea4b2a0ec4b02c1a9",
    "pact/pact_section5_tenant_containers.md": "6b37ee6e13ea05d0a300fe7803d5acaf6e4d45398b794ddac8d60f2a064f6903",
    "pact/pact_section6_persistence_&_audit.md": "7f4fbc6773468c44be67813d34b7a4d732673f344dc5fcfcb66f69109cef30fa",
    "pact/pact_section7_amendment_evolution.md": "9b702611340a4e7363de8989ab2d4b13e0597dcd669255006bd2d2053ff542fd",
    "tests/crucible/test_activity.py": "d07032f0982d8f96ff96b02db1150574c7051abad19311d78ee94efa86686c8a",
    "tests/crucible/test_activity_view.py": "687a2e2ec39efef7f4705f45f5d1cb29903d8a6ba566ddf40978ffc2dca61ad8",
    "tests/crucible/test_build_inputs.py": "4ec9482995d3368f0b244faf4a3c141479f8bb7375133089eda67648703fa89f",
    "tests/crucible/test_cl_inbox_watch.py": "587d4160739a39ebd9b73b08bf9ef47163a758b6f964241dc90440c10aeaa91c",
    "tests/crucible/test_control_board.py": "c9ce0a5b63747980e191d46d3447bd817426c10a0bb5fe988fbbb77432abeac0",
    "tests/crucible/test_crucible_decisions.py": "3deaf8247c5956bf6b372d36d3c94c69b6f7bcd249cb0370846b803d8596033a",
    "tests/crucible/test_crucible_editor.py": "3cbe1f13c08b52fdc75f0ba400b4e84c588a2a174e5e6bfcad12024d521e027e",
    "tests/crucible/test_crucible_navigation.py": "a827ead52566c1a42a89bc94f1199c6b776aa47467d56b436961375c71bdbd65",
    "tests/crucible/test_crucible_workbench.py": "e83341bf66ad0e8286000da8dc33bd1f32f5ce7eeed8a58b115562d02ae5246e",
    "tests/crucible/test_destinations.py": "aa865bb18f03cdadfa20b6cd500d25aa47d0122d9e67ed544e66562b44a02751",
    "tests/crucible/test_document_lifecycle.py": "bd79440e48d4be9362356a77eac7c0cb1ff8f65fa78fb0f1ead5460f197e772c",
    "tests/crucible/test_gk_route.py": "a2b81a0be074f52fa1ffb0122dd7fcc17be98d14f42e25b281e9ba2df8b219e6",
    "tests/crucible/test_local_inbox.py": "fde8dff5c2526081d7d8658b772abc165bfce81d890a7e13ddbaf9400aa0dfc6",
    "tests/crucible/test_mailbox_cli.py": "4e5185c3fd2464d07b70e7b06515ff31796b5cbb68190cba6a6979bf342b6624",
    "tests/crucible/test_peer_notes.py": "41e14b1e80906d340e8c787a04f34433d34e8267d9aafdb7ec9690ce7289ff3f",
    "tests/crucible/test_pinned_delivery.py": "dabeb8ef446f8494259495439cf37a3ddc7388457bbc28998fcb031b35765d79",
    "tests/crucible/test_project_status.py": "29f1be98faec08ba8c0f26bc83da136d028bcaa1cbe4b6e918b982930524dd23",
    "tests/crucible/test_proof_inventory.py": "4c300c839d9abfe6f33ae25455f08831661c7e66dc59c6a6863bc9249b36b23b",
    "tests/crucible/test_proof_support.py": "94716fddee3d630cfb7d59c2c9b641b96c5327252836ada2a6af1ea20e360426",
    "tests/crucible/test_relay_board.py": "9c867e14088898d75e9f239dcf4e8f429343992a9629d6af616df53eaa26d7b4",
    "tests/crucible/test_relay_desk.py": "b4661664b96cedf696ad6ba569e213bf9dd0ad0194700663867503aa54f297ae",
    "tests/crucible/test_run_coverage.py": "df85801cec2cdd634cc650913502d79a23c26e27417bca98fb99209e92a51c0b",
    "tests/crucible/test_sync_baseline.py": "24bacc2533824c0747d88825f12ca9851804a70bfb25125e3b578cbabf4df214",
    "tests/integration/test_llm_guard.py": "fdd9e2f66efd7d3134f443df9578866c2fa65282a3c84cd76370f8382847bbfd",
    "tests/proof_requirements.json": "5d9057ac616607d3455bf7fd19daa0ff41a4ea9c0be87d583abc11c8a02b49fe",
    "tests/test_action_plane.py": "69dff8e85fbf9df62fd61aa91928ac49a79af827973d9b92e5bd784f1d4a1058",
    "tests/test_adversarial_scenarios.py": "0664b6ec95e9feb8266276c5512bf0ba5097dc1bdd88758a78adfb17fb4646d2",
    "tests/test_all.py": "58fd443146d24e088fad25dd41258cd98f026340501ef52292b44446d9214007",
    "tests/test_audit_pact_canon_export.py": "a554997a46911ff0994373c713a38423a3d454c6c71c38712241c92aca6acd46",
    "tests/test_audit_trace.py": "3a563cf8602ca162a145eb72fe36e5087f0a705635ecf985adb0b45a1b8132d0",
    "tests/test_cli.py": "074f42011f817096818dad0b21fa740cbfb2e10450c342fb3464c0553f272926",
    "tests/test_core_runtime.py": "e08151e04e8394509c932110a035ba7fd8b36f42c24ebe291c225975a14750bc",
    "tests/test_demo_reference_pack.py": "b72e98b2c16105da0284fcdf2f74a0820e91bf68a591faec7192465be2a50cc6",
    "tests/test_docs_tooling.py": "0e798f7949ec4104cd027c7c27ee8e6410308d23de348326651b93a773c80545",
    "tests/test_governance_seats.py": "0cd82507af99407c075e09cef11c6d4b22a44027ca325d7298470dcf83e125f9",
    "tests/test_hubs_persistence.py": "c60c56871507eb58e4297e23b14957ee92dc11df2122faa5a4e66b621658ef3e",
    "tests/test_support.py": "341e1052a4145b442937a8f0d03fce06ad4eef89a7c93e350b82ab61ee07da20",
    "tests/test_tenant_containers.py": "4e09483c930f0c5f45773e3d8ee495b03538bc9d4fea76a7574c7fbbe9adc34c"
  },
  "standalone_suites": [
    {
      "identity": "tests/crucible/test_activity.py::ActivityTests",
      "line": 57,
      "methods": [
        {
          "line": 86,
          "name": "test_concurrent_declarations_end_and_read_purity"
        },
        {
          "line": 110,
          "name": "test_reuse_inaccessible_process_and_partial_append"
        },
        {
          "line": 125,
          "name": "test_serve_worker_and_abrupt_exit"
        },
        {
          "line": 146,
          "name": "test_server_start_failure_is_recorded"
        },
        {
          "line": 158,
          "name": "test_two_watch_workers_share_the_ledger"
        },
        {
          "line": 181,
          "name": "test_reference_reads_and_watch"
        }
      ],
      "requirements": [
        "BUILD-13::activity-observation"
      ]
    },
    {
      "identity": "tests/crucible/test_activity_view.py::ActivityViewTests",
      "line": 15,
      "methods": [
        {
          "line": 28,
          "name": "test_missing_records_do_not_create_state"
        },
        {
          "line": 34,
          "name": "test_javascript_suite_is_listed_as_test_without_import"
        },
        {
          "line": 43,
          "name": "test_history_is_scoped_and_exit_is_not_a_test_pass"
        },
        {
          "line": 63,
          "name": "test_explicit_script_identity_reuse_and_no_arguments"
        },
        {
          "line": 76,
          "name": "test_private_paths_never_reach_the_activity_response"
        },
        {
          "line": 88,
          "name": "test_scan_filters_private_names_before_serialization"
        },
        {
          "line": 108,
          "name": "test_checker_status_failure_and_worker_visibility_survive_scan_failure"
        }
      ],
      "requirements": [
        "BUILD-13::activity-observation"
      ]
    },
    {
      "identity": "tests/crucible/test_build_inputs.py::BuildInputTests",
      "line": 78,
      "methods": [
        {
          "line": 185,
          "name": "test_membership_uses_index_but_reads_live_working_bytes"
        },
        {
          "line": 211,
          "name": "test_fixture_refuses_a_temp_base_inside_a_checkout"
        },
        {
          "line": 220,
          "name": "test_staged_deletion_excludes_a_still_present_file"
        },
        {
          "line": 230,
          "name": "test_unstaged_missing_file_refuses_before_generator_output"
        },
        {
          "line": 247,
          "name": "test_nested_root_and_non_git_have_no_walk_fallback"
        },
        {
          "line": 264,
          "name": "test_windows_short_root_selects_the_same_inputs_and_keeps_supplied_spelling"
        },
        {
          "line": 292,
          "name": "test_different_reported_drive_spelling_is_still_refused"
        },
        {
          "line": 304,
          "name": "test_long_path_conversion_failure_remains_closed"
        },
        {
          "line": 312,
          "name": "test_git_redirection_is_removed_and_fsmonitor_disabled"
        },
        {
          "line": 342,
          "name": "test_nonregular_or_unmerged_index_entries_refuse"
        },
        {
          "line": 356,
          "name": "test_malformed_index_paths_refuse_before_target_checks"
        },
        {
          "line": 370,
          "name": "test_invalid_utf8_index_path_refuses_with_decode_cause"
        },
        {
          "line": 381,
          "name": "test_directory_at_selected_file_path_refuses_as_nonregular"
        },
        {
          "line": 390,
          "name": "test_file_and_ancestor_links_or_reparse_points_refuse"
        },
        {
          "line": 408,
          "name": "test_real_symlink_refuses_without_reading_or_changing_target"
        },
        {
          "line": 428,
          "name": "test_reverse_map_uses_tracked_live_source_and_pact_only"
        },
        {
          "line": 448,
          "name": "test_reverse_missing_selected_family_refuses_before_write"
        },
        {
          "line": 456,
          "name": "test_claim_floor_reads_tracked_mutation_before_output"
        },
        {
          "line": 466,
          "name": "test_claim_floor_precedence_and_excluded_runner_paths"
        },
        {
          "line": 486,
          "name": "test_reverse_stdout_precedes_stale_check_without_writing"
        },
        {
          "line": 495,
          "name": "test_explicit_parser_helpers_keep_the_non_git_fixture_api"
        },
        {
          "line": 505,
          "name": "test_live_fixture_clis_override_cp1252_and_preserve_failure_outputs"
        },
        {
          "line": 549,
          "name": "test_selected_powershell_preserves_unicode_and_native_status"
        },
        {
          "line": 618,
          "name": "test_resolver_index_membership_uses_dirty_pact_and_ignores_untracked_headings"
        },
        {
          "line": 646,
          "name": "test_hygiene_keeps_private_exclusions_and_reads_tracked_dirty_unicode_files"
        },
        {
          "line": 680,
          "name": "test_hygiene_callsign_scope_and_loader_filename_allowance_remain_distinct"
        },
        {
          "line": 702,
          "name": "test_named_untracked_candidates_refuse_before_any_scan_content_read"
        },
        {
          "line": 725,
          "name": "test_selector_candidates_require_index_membership_even_when_filter_excludes_them"
        },
        {
          "line": 736,
          "name": "test_candidate_parent_and_leaf_reparse_checks_do_not_follow_links"
        },
        {
          "line": 764,
          "name": "test_consumers_refuse_missing_selected_files_with_the_missing_filename"
        },
        {
          "line": 790,
          "name": "test_consumer_roots_refuse_nested_non_git_and_reparse_ancestors"
        },
        {
          "line": 822,
          "name": "test_consumers_pin_invalid_index_record_failures_before_reads"
        },
        {
          "line": 848,
          "name": "test_consumers_refuse_directory_at_selected_path"
        },
        {
          "line": 860,
          "name": "test_resolver_explicit_pact_is_relative_to_repo_and_uses_only_tracked_markdown"
        },
        {
          "line": 874,
          "name": "test_resolver_external_and_root_pact_options_refuse_before_reads"
        },
        {
          "line": 891,
          "name": "test_resolver_missing_empty_and_untracked_only_pact_selection_refuse"
        },
        {
          "line": 910,
          "name": "test_resolver_pact_directory_reparse_refuses_even_without_indexed_descendants"
        },
        {
          "line": 926,
          "name": "test_resolver_classifications_and_text_decoding_keep_existing_semantics"
        },
        {
          "line": 945,
          "name": "test_consumers_accept_long_and_short_roots_without_changing_returned_spelling"
        },
        {
          "line": 971,
          "name": "test_resolver_fixture_cli_refusal_classification_and_utf8"
        },
        {
          "line": 1013,
          "name": "test_resolver_preserves_platform_markdown_filename_case_semantics"
        },
        {
          "line": 1026,
          "name": "test_resolver_check_rejects_json_before_scan_or_write"
        },
        {
          "line": 1050,
          "name": "test_resolver_check_preserves_verdicts_without_report_effects"
        },
        {
          "line": 1080,
          "name": "test_resolver_json_report_mode_remains_explicit"
        },
        {
          "line": 1102,
          "name": "test_resolver_check_conflict_clis_preserve_owned_targets"
        },
        {
          "line": 1147,
          "name": "test_claim_help_exits_before_input_selection"
        },
        {
          "line": 1171,
          "name": "test_claim_invalid_arguments_refuse_before_input_selection"
        },
        {
          "line": 1216,
          "name": "test_claim_supported_modes_preserve_dispatch"
        },
        {
          "line": 1304,
          "name": "test_claim_argument_clis_preserve_owned_outputs"
        },
        {
          "line": 1366,
          "name": "test_reverse_output_freshness_and_stdout_controls"
        },
        {
          "line": 1401,
          "name": "test_reverse_output_read_failures_are_operational_errors"
        },
        {
          "line": 1446,
          "name": "test_reverse_publication_preserves_legacy_bytes_and_existing_mode"
        },
        {
          "line": 1479,
          "name": "test_reverse_partial_write_preserves_existing_or_absent_output"
        },
        {
          "line": 1534,
          "name": "test_reverse_prepublication_stream_and_replace_failures_preserve_output"
        },
        {
          "line": 1600,
          "name": "test_reverse_mode_failures_preserve_output_and_missing_output_skips_chmod"
        },
        {
          "line": 1645,
          "name": "test_reverse_temp_creation_and_fdopen_failures_release_owned_resources"
        },
        {
          "line": 1692,
          "name": "test_reverse_unlink_failure_keeps_primary_error_and_names_retained_temp"
        },
        {
          "line": 1742,
          "name": "test_reverse_close_failure_does_not_mask_partial_write_error"
        },
        {
          "line": 1802,
          "name": "test_reverse_raw_fd_close_failure_does_not_mask_fdopen_error"
        },
        {
          "line": 1847,
          "name": "test_reverse_publication_uses_closed_sibling_then_stops_cleanup"
        },
        {
          "line": 1907,
          "name": "test_reverse_help_exits_before_build"
        },
        {
          "line": 1934,
          "name": "test_reverse_invalid_arguments_refuse_before_build"
        },
        {
          "line": 1986,
          "name": "test_reverse_cli_argument_routes_preserve_outputs"
        }
      ],
      "requirements": [
        "BUILD-03::input-and-output-contracts"
      ]
    },
    {
      "identity": "tests/crucible/test_cl_inbox_watch.py::CLWatchTests",
      "line": 16,
      "methods": [
        {
          "line": 34,
          "name": "test_empty_checks_silent_then_one_wake"
        },
        {
          "line": 53,
          "name": "test_skip_other_roles_done_and_drafts"
        },
        {
          "line": 59,
          "name": "test_wrong_session_workspace_or_desk"
        },
        {
          "line": 71,
          "name": "test_invalid_body_or_id_never_cued"
        },
        {
          "line": 78,
          "name": "test_duplicate_refused_then_can_rearm"
        },
        {
          "line": 86,
          "name": "test_heartbeat_must_match_process_and_session"
        }
      ],
      "requirements": [
        "BUILD-15::relay-mailbox"
      ]
    },
    {
      "identity": "tests/crucible/test_control_board.py::Controls",
      "line": 17,
      "methods": [
        {
          "line": 23,
          "name": "test_loopback_controls_authentication_restart_and_assets"
        },
        {
          "line": 64,
          "name": "test_supervisor_opens_once_no_crash_loop"
        },
        {
          "line": 75,
          "name": "test_pauses_are_scoped_and_reject_stale_changes"
        },
        {
          "line": 86,
          "name": "test_cl_silent_until_resumed"
        },
        {
          "line": 99,
          "name": "test_invalid_ol_controls_preserve_unsent_queue"
        },
        {
          "line": 121,
          "name": "test_ol_pause_and_thread_separation"
        }
      ],
      "requirements": [
        "BUILD-14::control-board"
      ]
    },
    {
      "identity": "tests/crucible/test_control_board.py::Trees",
      "line": 147,
      "methods": [
        {
          "line": 148,
          "name": "test_preservation_before_supervised_removal"
        }
      ],
      "requirements": [
        "BUILD-25::assignment-trees"
      ]
    },
    {
      "identity": "tests/crucible/test_crucible_decisions.py::CrucibleDecisionTests",
      "line": 25,
      "methods": [
        {
          "line": 49,
          "name": "test_preparation_hashes_exact_files_and_writes_nothing"
        },
        {
          "line": 60,
          "name": "test_append_preserves_history_bom_crlf_and_does_not_close"
        },
        {
          "line": 70,
          "name": "test_acceptance_requires_different_family_pass_and_no_task_debt"
        },
        {
          "line": 76,
          "name": "test_slice_acceptance_keeps_debt_and_cannot_satisfy_task_or_close"
        },
        {
          "line": 86,
          "name": "test_changed_candidate_or_review_bytes_block_prerequisite"
        },
        {
          "line": 96,
          "name": "test_reference_sections_ignore_fenced_headings_and_unrelated_appends"
        },
        {
          "line": 104,
          "name": "test_supersession_is_append_only_and_latest_decision_controls"
        },
        {
          "line": 116,
          "name": "test_invalid_edges_ids_self_cycles_and_duplicate_edges_refuse"
        },
        {
          "line": 124,
          "name": "test_authorization_hold_is_never_met_or_removable"
        },
        {
          "line": 140,
          "name": "test_unassessed_is_not_empty_prerequisites_or_selectable"
        },
        {
          "line": 148,
          "name": "test_decision_only_sequence_accepts_deferral_but_technical_requires_completion"
        },
        {
          "line": 155,
          "name": "test_private_self_binding_and_unknown_receipt_fields_refuse"
        },
        {
          "line": 163,
          "name": "test_stale_receipt_preview_refuses_apply_after_source_change"
        },
        {
          "line": 171,
          "name": "test_malformed_receipt_history_and_dependency_block_are_check_errors"
        },
        {
          "line": 178,
          "name": "test_cli_structured_request_matches_service_and_refuses_mixed_flags"
        },
        {
          "line": 190,
          "name": "test_http_decision_routes_require_token_and_share_backend"
        },
        {
          "line": 215,
          "name": "test_ignored_candidate_and_review_reference_cannot_bind"
        },
        {
          "line": 226,
          "name": "test_historical_scheduling_survives_real_candidate_review_and_evidence_drift"
        },
        {
          "line": 251,
          "name": "test_legacy_receipt_is_scheduling_only_never_technical_or_closure"
        },
        {
          "line": 268,
          "name": "test_malformed_newer_or_out_of_chain_receipt_never_falls_back"
        },
        {
          "line": 282,
          "name": "test_review_requires_literal_heading_digest_and_independent_nonhistory_file"
        },
        {
          "line": 299,
          "name": "test_history_append_span_refuses_and_bounded_evidence_preserves_prefix"
        },
        {
          "line": 312,
          "name": "test_blank_registered_families_refuse_without_history_writes"
        }
      ],
      "requirements": [
        "BUILD-12::decision-dependencies",
        "BUILD-12::public-evidence-boundary"
      ]
    },
    {
      "identity": "tests/crucible/test_crucible_editor.py::CrucibleEditorTests",
      "line": 37,
      "methods": [
        {
          "line": 83,
          "name": "test_rolling_queue_stable_step_ids_and_digest"
        },
        {
          "line": 107,
          "name": "test_rolling_queue_reserves_history_and_rejects_cross_parent_and_injection"
        },
        {
          "line": 131,
          "name": "test_rolling_queue_rejects_orphans_and_summary_drift"
        },
        {
          "line": 141,
          "name": "test_rolling_queue_missing_required_steps_and_legacy_summary_drift"
        },
        {
          "line": 152,
          "name": "test_rolling_queue_insert_above_task_table_and_refuse_retired_anchor"
        },
        {
          "line": 167,
          "name": "test_preview_is_nonwriting_and_move_preserves_rows_and_prose"
        },
        {
          "line": 183,
          "name": "test_select_single_active_preserves_evidence_and_raw_other_cells"
        },
        {
          "line": 194,
          "name": "test_stale_or_tampered_preview_and_other_source_changes_refuse"
        },
        {
          "line": 206,
          "name": "test_unknown_fields_paths_marker_injection_and_invalid_states_refuse"
        },
        {
          "line": 224,
          "name": "test_document_edit_preserves_unowned_bytes_and_checks_links"
        },
        {
          "line": 234,
          "name": "test_main_branch_and_retained_lock_refuse_apply"
        },
        {
          "line": 250,
          "name": "test_completion_and_disposition_do_not_infer_acceptance"
        },
        {
          "line": 268,
          "name": "test_replace_failure_cleans_owned_temp_and_receipt_failure_reports_applied"
        },
        {
          "line": 283,
          "name": "test_cli_preview_and_apply_use_shared_contract"
        },
        {
          "line": 305,
          "name": "test_http_editor_admission_and_shared_preview_apply"
        },
        {
          "line": 333,
          "name": "test_bom_crlf_preserved_and_linked_document_refused"
        },
        {
          "line": 354,
          "name": "test_tampered_apply_ignored_input_refuses_before_body"
        },
        {
          "line": 372,
          "name": "test_explicit_no_prerequisite_intent_reason_and_clear_transition"
        },
        {
          "line": 405,
          "name": "test_v2_membership_is_exact_and_inconsistent_models_never_repair"
        },
        {
          "line": 427,
          "name": "test_first_v2_edit_carries_legacy_empty_assessment_visibly"
        },
        {
          "line": 443,
          "name": "test_dependency_stale_load_preview_apply_and_summary_tamper_refuse"
        },
        {
          "line": 466,
          "name": "test_dependency_compact_order_bom_crlf_noop_and_unowned_bytes"
        },
        {
          "line": 495,
          "name": "test_dependency_cli_request_carries_base_and_semantic_summary"
        }
      ],
      "requirements": [
        "BUILD-12::public-evidence-boundary",
        "BUILD-12::workflow-editor"
      ]
    },
    {
      "identity": "tests/crucible/test_crucible_navigation.py::CrucibleNavigationTests",
      "line": 25,
      "methods": [
        {
          "line": 78,
          "name": "test_navigation_does_not_execute_or_write"
        },
        {
          "line": 89,
          "name": "test_context_uses_existing_ids_and_excludes_unrelated_data"
        },
        {
          "line": 104,
          "name": "test_duplicate_task_and_json_ids_refuse"
        },
        {
          "line": 112,
          "name": "test_markdown_pipes_and_code_spans"
        },
        {
          "line": 118,
          "name": "test_missing_anchor_and_owner_are_findings"
        },
        {
          "line": 127,
          "name": "test_private_and_traversal_owner_reads_refuse"
        },
        {
          "line": 135,
          "name": "test_linked_inputs_refuse"
        },
        {
          "line": 149,
          "name": "test_declared_methods_and_missing_definitions_are_checked"
        },
        {
          "line": 158,
          "name": "test_malformed_owner_table_and_catalog_refuse"
        },
        {
          "line": 169,
          "name": "test_changing_input_refuses_snapshot"
        },
        {
          "line": 175,
          "name": "test_cli_json_human_search_and_unknown_identity"
        },
        {
          "line": 191,
          "name": "test_retired_reference_and_closed_queue_are_not_auto_repaired"
        },
        {
          "line": 202,
          "name": "test_document_index_and_link_checker"
        },
        {
          "line": 224,
          "name": "test_document_scan_limits_and_boundaries"
        },
        {
          "line": 237,
          "name": "test_utf8_model_and_hashes_match_input_bytes"
        },
        {
          "line": 248,
          "name": "test_git_ignored_and_windows_aliases_refuse_before_body_read"
        },
        {
          "line": 301,
          "name": "test_admission_fails_closed_and_rechecks_changed_git_membership"
        },
        {
          "line": 312,
          "name": "test_optional_deleted_document_reports_finding_without_body"
        }
      ],
      "requirements": [
        "BUILD-03::crucible-navigation",
        "BUILD-12::public-evidence-boundary"
      ]
    },
    {
      "identity": "tests/crucible/test_crucible_workbench.py::CrucibleWorkbenchTests",
      "line": 59,
      "methods": [
        {
          "line": 84,
          "name": "test_shared_model_has_observed_roles_and_no_private_script_reads"
        },
        {
          "line": 97,
          "name": "test_git_rename_counts_and_unavailable_state"
        },
        {
          "line": 105,
          "name": "test_git_observer_fixed_commands_disable_hooks_and_optional_locks"
        },
        {
          "line": 119,
          "name": "test_git_timeout_reports_failure_and_reaps_direct_child"
        },
        {
          "line": 127,
          "name": "test_real_git_observation_preserves_head_index_and_files"
        },
        {
          "line": 147,
          "name": "test_atomic_notes_revision_conflict_and_explicit_export"
        },
        {
          "line": 160,
          "name": "test_stale_fingerprint_and_wrong_note_shape_refuse"
        },
        {
          "line": 170,
          "name": "test_annotation_store_in_project_and_linked_evidence_refused"
        },
        {
          "line": 179,
          "name": "test_manifest_match_mismatch_missing_and_no_writes"
        },
        {
          "line": 197,
          "name": "test_manifest_traversal_absolute_and_changed_receipt_refused"
        },
        {
          "line": 209,
          "name": "test_backup_jsonl_verifies_copied_payload_not_live_source"
        },
        {
          "line": 217,
          "name": "test_pact_file_mirror_preserves_bytes_without_ratification"
        },
        {
          "line": 231,
          "name": "test_offline_sealed_pact_latest_hash_and_live_wal_refusal"
        },
        {
          "line": 257,
          "name": "test_source_registration_and_compact_llm_selection"
        },
        {
          "line": 272,
          "name": "test_checker_queue_single_flight_and_refusal"
        },
        {
          "line": 313,
          "name": "test_http_checker_routes_and_queues"
        },
        {
          "line": 338,
          "name": "test_source_search_literal_lines_private_exclusion_and_stale_refusal"
        },
        {
          "line": 357,
          "name": "test_typed_relationships_maps_and_context_do_not_infer_results"
        },
        {
          "line": 376,
          "name": "test_explorer_caps_truncation_and_method_sources_are_explicit"
        },
        {
          "line": 396,
          "name": "test_http_discovery_routes_require_token_and_refuse_unobserved_paths"
        },
        {
          "line": 413,
          "name": "test_precise_excerpt_sections_symbols_lines_and_ambiguity"
        },
        {
          "line": 429,
          "name": "test_context_packet_budget_provenance_and_private_exclusion"
        },
        {
          "line": 450,
          "name": "test_context_packet_hash_comparison_is_observational"
        },
        {
          "line": 463,
          "name": "test_context_packet_preserves_critical_record_or_refuses_small_limit"
        },
        {
          "line": 477,
          "name": "test_http_context_packet_and_excerpt_routes_refuse_commands_and_private_sources"
        },
        {
          "line": 504,
          "name": "test_http_token_origin_routes_and_notes_default_exclusion"
        },
        {
          "line": 541,
          "name": "test_rooted_manifest_escape_refuses_without_outside_read"
        },
        {
          "line": 571,
          "name": "test_copied_hidden_and_local_payloads_are_hash_only"
        },
        {
          "line": 587,
          "name": "test_initial_saved_and_containing_worktree_sources_refuse"
        },
        {
          "line": 617,
          "name": "test_cached_ignore_and_pact_stray_never_return_private_bodies"
        },
        {
          "line": 631,
          "name": "test_unregister_exact_preview_stale_notes_and_launch_refusal"
        },
        {
          "line": 659,
          "name": "test_missing_registration_and_foreign_writer_lock_preserved"
        },
        {
          "line": 674,
          "name": "test_bounded_admission_queries_and_discovery_failure"
        },
        {
          "line": 684,
          "name": "test_manifest_size_and_admission_path_caps_are_explicit"
        },
        {
          "line": 695,
          "name": "test_state_byte_binding_and_startup_seed_contention"
        },
        {
          "line": 713,
          "name": "test_unregistration_api_requires_token_and_exact_preview"
        }
      ],
      "requirements": [
        "BUILD-03::crucible-workbench",
        "BUILD-12::public-evidence-boundary"
      ]
    },
    {
      "identity": "tests/crucible/test_destinations.py::DestinationTests",
      "line": 15,
      "methods": [
        {
          "line": 55,
          "name": "test_project_filter_and_minimal_fields"
        },
        {
          "line": 67,
          "name": "test_explicit_switch_preserves_other_settings_and_backup"
        },
        {
          "line": 75,
          "name": "test_no_switch_on_profile_or_config_drift"
        },
        {
          "line": 85,
          "name": "test_active_task_or_pending_request_blocks_switch"
        },
        {
          "line": 94,
          "name": "test_unknown_target_and_extra_instructions_rejected"
        },
        {
          "line": 102,
          "name": "test_duplicate_profile_anchor_is_ambiguous"
        }
      ],
      "requirements": [
        "BUILD-20::destinations"
      ]
    },
    {
      "identity": "tests/crucible/test_document_lifecycle.py::DocumentLifecycleTests",
      "line": 28,
      "methods": [
        {
          "line": 73,
          "name": "test_audit_is_nonwriting_and_roles_and_size_hints_do_not_archive"
        },
        {
          "line": 84,
          "name": "test_audit_detects_duplicate_ids_links_and_retired_targets"
        },
        {
          "line": 94,
          "name": "test_audit_excludes_private_ignored_and_keeps_unknown_roles_explicit"
        },
        {
          "line": 108,
          "name": "test_plan_preserves_bom_crlf_unicode_and_is_exactly_nonwriting"
        },
        {
          "line": 128,
          "name": "test_pending_whole_file_binding_blocks_and_verify_does_not_credit_archive"
        },
        {
          "line": 139,
          "name": "test_incomplete_inventory_blocks_even_with_no_known_bindings"
        },
        {
          "line": 146,
          "name": "test_pending_manifest_digest_alias_private_and_limits_refuse"
        },
        {
          "line": 177,
          "name": "test_source_exclusions_and_aliases_refuse_before_requested_body"
        },
        {
          "line": 190,
          "name": "test_unknown_task_heading_and_stale_source_refuse"
        },
        {
          "line": 196,
          "name": "test_landing_and_relocation_are_bound_and_false_declarations_block"
        },
        {
          "line": 207,
          "name": "test_receipt_referenced_section_and_whole_source_protect"
        },
        {
          "line": 216,
          "name": "test_legacy_superseded_receipt_still_protects"
        },
        {
          "line": 223,
          "name": "test_malformed_and_unresolvable_protection_history_fail_closed"
        },
        {
          "line": 233,
          "name": "test_leaf_identity_and_structured_payload_exclusions"
        },
        {
          "line": 240,
          "name": "test_destination_is_non_circular_and_ignored_collision_refuses"
        },
        {
          "line": 251,
          "name": "test_verify_refuses_tampered_and_stale_source_or_other_input"
        },
        {
          "line": 264,
          "name": "test_cli_json_request_and_exit_codes_share_readonly_backend"
        },
        {
          "line": 281,
          "name": "test_api_auth_duplicate_json_and_no_apply_route"
        },
        {
          "line": 303,
          "name": "test_unknown_operations_fields_and_document_bounds_refuse"
        },
        {
          "line": 321,
          "name": "test_source_change_during_final_recheck_is_not_a_pass"
        }
      ],
      "requirements": [
        "BUILD-03::document-maintenance"
      ]
    },
    {
      "identity": "tests/crucible/test_gk_route.py::DirectTests",
      "line": 14,
      "methods": [
        {
          "line": 45,
          "name": "test_shared_chat_requires_observed_cue_bound_reply_and_same_cx"
        },
        {
          "line": 84,
          "name": "test_exact_thread_no_body_or_writes"
        },
        {
          "line": 97,
          "name": "test_mixed_project_invalid_thread_and_changed_app_held"
        },
        {
          "line": 111,
          "name": "test_wrong_recipient_stale_digest_and_duplicate_refused"
        },
        {
          "line": 121,
          "name": "test_board_endpoint_exposes_status_only"
        }
      ],
      "requirements": [
        "BUILD-20::destinations"
      ]
    },
    {
      "identity": "tests/crucible/test_local_inbox.py::LocalInboxTests",
      "line": 38,
      "methods": [
        {
          "line": 60,
          "name": "test_empty_view_and_cross_project"
        },
        {
          "line": 75,
          "name": "test_same_model_separate_context_and_restart"
        },
        {
          "line": 90,
          "name": "test_reject_foreign_fields_or_unknown_thread"
        },
        {
          "line": 98,
          "name": "test_double_run_and_other_session"
        },
        {
          "line": 116,
          "name": "test_error_held_no_fallback"
        },
        {
          "line": 124,
          "name": "test_gm_workspace_and_parent_must_both_match"
        },
        {
          "line": 148,
          "name": "test_fifo_only_runs_selected_tasks"
        },
        {
          "line": 166,
          "name": "test_close_returns_unsent_work_to_queue"
        },
        {
          "line": 182,
          "name": "test_shared_local_model_no_cpu_override"
        },
        {
          "line": 195,
          "name": "test_preflight_timeout_is_held_without_sending"
        },
        {
          "line": 206,
          "name": "test_interrupted_chat_cannot_be_resubmitted"
        },
        {
          "line": 225,
          "name": "test_failed_save_and_failed_recovery_do_not_leave_phantom_runs"
        },
        {
          "line": 247,
          "name": "test_budget_checked_on_return"
        },
        {
          "line": 255,
          "name": "test_reject_remote_before_prompt_and_never_start_server"
        }
      ],
      "requirements": [
        "BUILD-16::local-inbox"
      ]
    },
    {
      "identity": "tests/crucible/test_mailbox_cli.py::LocalWatchTests",
      "line": 201,
      "methods": [
        {
          "line": 210,
          "name": "test_watch_cadences_and_one_ping_per_id_and_hash"
        },
        {
          "line": 227,
          "name": "test_watch_refuses_read_error_without_emitting_or_retrying"
        }
      ],
      "requirements": [
        "BUILD-15::relay-mailbox"
      ]
    },
    {
      "identity": "tests/crucible/test_mailbox_cli.py::MailboxCLITests",
      "line": 24,
      "methods": [
        {
          "line": 53,
          "name": "test_frozen_cx_watch_and_exclusive_mailbox_lock"
        },
        {
          "line": 104,
          "name": "test_cli_round_trip_shares_desk_and_done_only_acknowledges"
        },
        {
          "line": 144,
          "name": "test_gk_and_gm_use_separate_direct_inboxes_and_return_to_cx"
        },
        {
          "line": 172,
          "name": "test_foreign_store_and_reviewer_route_fail_closed"
        },
        {
          "line": 186,
          "name": "test_explicit_state_cannot_override_launcher_or_live_inside_worktree"
        }
      ],
      "requirements": [
        "BUILD-15::relay-mailbox"
      ]
    },
    {
      "identity": "tests/crucible/test_peer_notes.py::PeerTests",
      "line": 20,
      "methods": [
        {
          "line": 34,
          "name": "test_multi_sender_bound_digest_and_cx_only_ack"
        },
        {
          "line": 51,
          "name": "test_foreign_labels_roles_binding_tamper_and_size"
        },
        {
          "line": 66,
          "name": "test_watcher_queue_binding_duplicate_suppression"
        },
        {
          "line": 82,
          "name": "test_cli_note_and_recover_read_request"
        },
        {
          "line": 96,
          "name": "test_cx_controls_pause_and_resume_without_consuming_mail"
        },
        {
          "line": 120,
          "name": "test_full_note_store_preserves_acknowledged_history"
        },
        {
          "line": 131,
          "name": "test_gm_note_requires_active_matching_controls"
        },
        {
          "line": 144,
          "name": "test_gk_pickup_is_local_and_metadata_only"
        },
        {
          "line": 161,
          "name": "test_board_note_projection_and_ack"
        },
        {
          "line": 182,
          "name": "test_batch_rearm_and_arrival_during_handling"
        }
      ],
      "requirements": [
        "BUILD-15::relay-mailbox"
      ]
    },
    {
      "identity": "tests/crucible/test_pinned_delivery.py::PinnedDeliveryTests",
      "line": 23,
      "methods": [
        {
          "line": 64,
          "name": "test_only_one_queue_for_exact_pending_message"
        },
        {
          "line": 79,
          "name": "test_gm_pin_sends_only_its_exact_pending_reply"
        },
        {
          "line": 90,
          "name": "test_pinned_watch_fans_in_only_explicit_reviewer_routes"
        },
        {
          "line": 131,
          "name": "test_paused_gm_and_mid_batch_pause_preserve_exact_items"
        },
        {
          "line": 205,
          "name": "test_held_cl_does_not_block_gk_and_paused_gk_stays_pending"
        },
        {
          "line": 234,
          "name": "test_timeout_isolated_across_polls_and_restart"
        },
        {
          "line": 263,
          "name": "test_ack_between_list_and_send_skips_only_that_item"
        },
        {
          "line": 273,
          "name": "test_one_shot_failure_and_persistent_binding_mismatch_still_raise"
        },
        {
          "line": 282,
          "name": "test_unfinished_reservation_blocks_only_its_cue_but_corruption_stops_watch"
        },
        {
          "line": 298,
          "name": "test_interrupted_queue_holds_attempt_and_stops_batch"
        },
        {
          "line": 307,
          "name": "test_wrong_ack_holds_and_never_retries"
        },
        {
          "line": 320,
          "name": "test_timeout_is_held_and_never_retries"
        },
        {
          "line": 332,
          "name": "test_foreign_pin_and_stale_reply_fail_before_reservation"
        },
        {
          "line": 344,
          "name": "test_pin_change_and_foreign_sender_never_send"
        }
      ],
      "requirements": [
        "BUILD-15::relay-mailbox"
      ]
    },
    {
      "identity": "tests/crucible/test_project_status.py::ProjectStatusTests",
      "line": 135,
      "methods": [
        {
          "line": 152,
          "name": "test_success_preserves_current_contract"
        },
        {
          "line": 160,
          "name": "test_exact_freshness_diagnostics_are_stale"
        },
        {
          "line": 168,
          "name": "test_other_exit_one_failures_are_failed"
        },
        {
          "line": 176,
          "name": "test_noisy_freshness_diagnostics_fail_closed"
        },
        {
          "line": 191,
          "name": "test_any_stdout_makes_freshness_ambiguous"
        },
        {
          "line": 202,
          "name": "test_other_nonzero_exits_never_mean_stale"
        },
        {
          "line": 211,
          "name": "test_magnitude_distinguishes_all_known_states"
        },
        {
          "line": 223,
          "name": "test_absent_or_unknown_reverse_state_is_unavailable"
        },
        {
          "line": 233,
          "name": "test_collected_gate_agrees_with_page_status_table_and_magnitude"
        },
        {
          "line": 273,
          "name": "test_sync_payload_requires_valid_machine_inventory"
        },
        {
          "line": 309,
          "name": "test_sync_gate_refuses_absent_payload_and_changed_identities"
        },
        {
          "line": 339,
          "name": "test_docs_only_route_validates_inventory_and_separate_counts"
        },
        {
          "line": 358,
          "name": "test_docs_only_route_rejects_missing_malformed_or_stale_inventory"
        },
        {
          "line": 381,
          "name": "test_count_disagreement_refuses_normal_and_docs_only_snapshots"
        },
        {
          "line": 395,
          "name": "test_invalid_accounting_stops_default_and_check_before_render_or_write"
        },
        {
          "line": 422,
          "name": "test_normal_and_docs_only_summaries_agree_without_combining_totals"
        },
        {
          "line": 440,
          "name": "test_acceptance_evidence_failure_refuses_status_publication"
        }
      ],
      "requirements": [
        "BUILD-03::acceptance-outcome-before-publication",
        "BUILD-03::reverse-status-classification",
        "DOCS-04::static-proof-accounting"
      ]
    },
    {
      "identity": "tests/crucible/test_proof_inventory.py::ProofInventoryTests",
      "line": 49,
      "methods": [
        {
          "line": 95,
          "name": "test_categories_and_machine_record_roundtrip"
        },
        {
          "line": 107,
          "name": "test_removed_tag_and_section_cannot_change_expectations"
        },
        {
          "line": 122,
          "name": "test_registry_alias_duplicates_and_missing_members_fail"
        },
        {
          "line": 140,
          "name": "test_catalog_identity_omission_and_schema_duplicates_fail"
        },
        {
          "line": 159,
          "name": "test_requirement_owner_and_pact_resolution_fail_closed"
        },
        {
          "line": 177,
          "name": "test_mixed_proof_keeps_both_edges_without_double_registration"
        },
        {
          "line": 188,
          "name": "test_nested_unicode_source_uses_explicit_registry_import"
        },
        {
          "line": 205,
          "name": "test_fake_metadata_and_nested_comments_do_not_satisfy_edges"
        },
        {
          "line": 222,
          "name": "test_standalone_inventory_omissions_and_unsupported_bases_fail"
        },
        {
          "line": 239,
          "name": "test_equal_counts_do_not_hide_changed_edges_bindings_or_order"
        },
        {
          "line": 252,
          "name": "test_standard_unittest_skip_metadata_preserves_declared_inventory"
        },
        {
          "line": 265,
          "name": "test_machine_records_reject_legacy_malformed_and_forged_totals"
        },
        {
          "line": 277,
          "name": "test_duplicate_sections_tags_and_untracked_catalog_refuse"
        },
        {
          "line": 293,
          "name": "test_inventory_import_has_no_proof_or_kernel_dependencies"
        }
      ],
      "requirements": [
        "DOCS-04::static-proof-accounting"
      ]
    },
    {
      "identity": "tests/crucible/test_proof_support.py::ProofSupportTests",
      "line": 26,
      "methods": [
        {
          "line": 61,
          "name": "test_isolated_counters_restores_nonzero_outer_and_nested_state"
        },
        {
          "line": 73,
          "name": "test_isolated_counters_restores_after_exception_and_system_exit"
        },
        {
          "line": 83,
          "name": "test_facade_aliases_share_one_counter_owner"
        },
        {
          "line": 101,
          "name": "test_nested_guard_probe_restores_outer_counts_and_transport"
        },
        {
          "line": 128,
          "name": "test_run_tests_resets_counts_and_preserves_verdict"
        },
        {
          "line": 141,
          "name": "test_caught_test_exception_counts_error_and_continues"
        },
        {
          "line": 152,
          "name": "test_failed_check_raises_in_pytest_context"
        },
        {
          "line": 158,
          "name": "test_module_runner_preserves_function_order"
        },
        {
          "line": 176,
          "name": "test_proof_support_source_has_no_rss_imports"
        },
        {
          "line": 193,
          "name": "test_docs_tooling_source_imports_runners_only_from_proof_support"
        },
        {
          "line": 217,
          "name": "test_fresh_child_refuses_kernel_imports_and_executes_tooling_proofs"
        },
        {
          "line": 246,
          "name": "test_fresh_aggregate_import_has_one_harness_module"
        },
        {
          "line": 263,
          "name": "test_facade_configures_streams_once_before_kernel_imports"
        },
        {
          "line": 287,
          "name": "test_streams_without_reconfigure_remain_supported"
        },
        {
          "line": 300,
          "name": "test_windows_child_emits_utf8_under_cp1252"
        },
        {
          "line": 311,
          "name": "test_facade_import_excludes_reference_pack"
        },
        {
          "line": 357,
          "name": "test_demo_reference_imports_preserve_identity_and_registration"
        }
      ],
      "requirements": [
        "DOCS-04::proof-support-boundaries"
      ]
    },
    {
      "identity": "tests/crucible/test_relay_board.py::BoardTests",
      "line": 14,
      "methods": [
        {
          "line": 47,
          "name": "test_projection_is_read_only"
        },
        {
          "line": 59,
          "name": "test_request_and_reply_directions"
        },
        {
          "line": 69,
          "name": "test_bad_receipts_are_not_successes"
        },
        {
          "line": 75,
          "name": "test_reused_pid_and_unknown_process"
        },
        {
          "line": 79,
          "name": "test_changed_host_and_pin"
        },
        {
          "line": 85,
          "name": "test_wrong_return_thread_rejected"
        },
        {
          "line": 90,
          "name": "test_cl_only_does_not_open_gm"
        },
        {
          "line": 106,
          "name": "test_wake_before_and_after_reply"
        },
        {
          "line": 114,
          "name": "test_receipt_is_bound_to_reply_and_thread"
        },
        {
          "line": 133,
          "name": "test_absent_config_and_missing_active_pin"
        },
        {
          "line": 140,
          "name": "test_no_cross_project_target"
        }
      ],
      "requirements": [
        "BUILD-14::control-board"
      ]
    },
    {
      "identity": "tests/crucible/test_relay_desk.py::RelayDeskTests",
      "line": 29,
      "methods": [
        {
          "line": 57,
          "name": "test_round_trip_is_external_and_preserves_exact_reply"
        },
        {
          "line": 82,
          "name": "test_wrong_envelope_or_verdict_keeps_the_original_request_waiting"
        },
        {
          "line": 102,
          "name": "test_stale_candidate_and_task_bindings_refuse_without_recording_a_reply"
        },
        {
          "line": 117,
          "name": "test_supersession_and_corroboration_preserve_the_review_lanes"
        },
        {
          "line": 133,
          "name": "test_handoff_checks_body_hash_recipient_and_pending_state"
        },
        {
          "line": 156,
          "name": "test_replacement_retires_parent_atomically_and_late_reply_refuses"
        },
        {
          "line": 192,
          "name": "test_original_cr_routed_request_remains_readable_and_hash_bound"
        },
        {
          "line": 207,
          "name": "test_legacy_state_stays_byte_identical_until_successful_write"
        },
        {
          "line": 225,
          "name": "test_tampered_hash_or_replacement_lineage_refuses"
        },
        {
          "line": 237,
          "name": "test_private_candidate_and_foreign_or_malformed_store_refuse"
        }
      ],
      "requirements": [
        "BUILD-15::relay-mailbox"
      ]
    },
    {
      "identity": "tests/crucible/test_run_coverage.py::CoverageLauncherTests",
      "line": 25,
      "methods": [
        {
          "line": 103,
          "name": "test_runtime_files_and_directories_refuse_before_children"
        },
        {
          "line": 121,
          "name": "test_dangling_runtime_link_refuses_if_supported"
        },
        {
          "line": 136,
          "name": "test_open_runtime_database_is_preserved_byte_for_byte"
        },
        {
          "line": 155,
          "name": "test_baseline_guard_precedes_acceptance_even_when_coverage_skipped"
        },
        {
          "line": 172,
          "name": "test_success_is_owned_and_legacy_artifacts_are_untouched"
        },
        {
          "line": 181,
          "name": "test_html_success_reports_and_retains_only_owned_output"
        },
        {
          "line": 192,
          "name": "test_child_failure_stops_pipeline_and_keeps_failure_code"
        },
        {
          "line": 208,
          "name": "test_spawn_and_missing_artifact_failures_are_visible"
        },
        {
          "line": 225,
          "name": "test_setup_failure_refuses_and_cleans_only_created_directory"
        },
        {
          "line": 240,
          "name": "test_cleanup_failure_is_visible_without_masking_child_failure"
        },
        {
          "line": 254,
          "name": "test_parse_coverage_rejects_nonzero_even_with_valid_total"
        }
      ],
      "requirements": [
        "BUILD-01::coverage-launcher-ownership"
      ]
    },
    {
      "identity": "tests/crucible/test_sync_baseline.py::AcceptanceOutcomeTests",
      "line": 709,
      "methods": [
        {
          "line": 793,
          "name": "test_acceptance_evidence_requires_successful_child_and_single_stdout_verdict"
        },
        {
          "line": 830,
          "name": "test_acceptance_failure_blocks_downstream_and_publication"
        },
        {
          "line": 869,
          "name": "test_acceptance_success_preserves_sync_modes"
        },
        {
          "line": 911,
          "name": "test_acceptance_cli_failure_preserves_owned_outputs"
        }
      ],
      "requirements": [
        "BUILD-03::acceptance-outcome-before-publication"
      ]
    },
    {
      "identity": "tests/crucible/test_sync_baseline.py::BaselineArchiveTests",
      "line": 87,
      "methods": [
        {
          "line": 88,
          "name": "test_baseline_archive_regions_preserve_authored_history"
        },
        {
          "line": 360,
          "name": "test_atomic_archive_write_failures_preserve_original_bytes"
        }
      ],
      "requirements": [
        "BUILD-04::baseline-evidence-ownership"
      ]
    },
    {
      "identity": "tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests",
      "line": 393,
      "methods": [
        {
          "line": 465,
          "name": "test_mixed_current_rewrites_only_generated_and_preserves_history_bytes"
        },
        {
          "line": 494,
          "name": "test_guidance_orphans_keep_full_document_lines_and_block_single_write"
        },
        {
          "line": 544,
          "name": "test_testing_marker_grammar_and_fenced_examples"
        },
        {
          "line": 553,
          "name": "test_invalid_testing_preflight_blocks_all_effects"
        },
        {
          "line": 575,
          "name": "test_preparation_orphan_blocks_all_current_document_publication"
        },
        {
          "line": 597,
          "name": "test_accounting_compares_identity_and_execution_in_both_modes"
        },
        {
          "line": 629,
          "name": "test_static_inventory_failure_precedes_proof_dispatch"
        },
        {
          "line": 645,
          "name": "test_failed_matrix_rebuild_never_uses_old_file_or_stdout_summary"
        },
        {
          "line": 679,
          "name": "test_generated_region_orphans_are_not_exempt"
        },
        {
          "line": 693,
          "name": "test_testing_owned_write_failures_preserve_original_bytes"
        }
      ],
      "requirements": [
        "BUILD-04::baseline-evidence-ownership",
        "DOCS-04::static-proof-accounting"
      ]
    },
    {
      "identity": "tests/crucible/test_sync_baseline.py::RunCommandOwnershipTests",
      "line": 952,
      "methods": [
        {
          "line": 961,
          "name": "test_platform_gate_refuse_message"
        },
        {
          "line": 970,
          "name": "test_off_windows_refuse_via_os_name_gate"
        },
        {
          "line": 986,
          "name": "test_happy_path_ownership_idle_and_streams"
        },
        {
          "line": 1008,
          "name": "test_pipe_readers_do_not_deadlock_on_both_streams"
        },
        {
          "line": 1025,
          "name": "test_assign_fail_uses_terminate_process_not_job"
        },
        {
          "line": 1079,
          "name": "test_truncated_pid_list_does_not_claim_idle"
        },
        {
          "line": 1139,
          "name": "test_k4_nested_outer_job_assign_into_empty_inner"
        },
        {
          "line": 1215,
          "name": "test_run_command_waits_for_in_job_descendant"
        },
        {
          "line": 1255,
          "name": "test_late_assign_escaped_grandchild_negative"
        },
        {
          "line": 1407,
          "name": "test_old_subprocess_run_returns_while_descendant_alive"
        },
        {
          "line": 1455,
          "name": "test_child_supervision_error_str_preserves_primary_and_secondary"
        },
        {
          "line": 1465,
          "name": "test_module_count_git_stays_on_run_command"
        }
      ],
      "requirements": [
        "BUILD-03::run-command-job-ownership"
      ]
    }
  ],
  "summary": {
    "architecture_only_proofs": 2,
    "mixed_proofs": 0,
    "non_pact_tagged_registered_proofs": 3,
    "pact_sections": 125,
    "pact_tagged_registered_proofs": 181,
    "pact_tags": 181,
    "registered_functions": 184,
    "standalone_methods": 373,
    "standalone_suites": 28
  }
}
<!-- END PROOF INVENTORY: 1 -->
