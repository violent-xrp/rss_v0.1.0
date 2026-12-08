# RSS Pact Alignment Map

_License: CC BY-ND 4.0 discipline material; see `../LICENSE/CC BY-ND 4.0.md` and `../pact/LICENSE_pact.md`._

This document tracks how the current kernel aligns with The Pact without amending The Pact itself.

The Pact remains the constitutional source. This file is a review surface: it records what the code currently enforces, what is disclosed as future hardening, and which gaps should be revisited before a Pact text update, v0.1.1, or v0.2.0.

Pact edits are version-sensitive project events. Do not rewrite Pact language during ordinary implementation work unless T-0 explicitly authorizes that change.

RSS versioning follows `docs/VERSIONING.md`: Code and releases use semver (0.1.x); -rc.N is release-candidate iteration toward that version; the Pact versions itself by section through the §7 amendment ceremony (§0.10.4), and a sealed Pact amendment surfaces as a project MINOR bump — never in the -rc suffix. Code may harden through release candidates without treating `-rc.N` as a Pact-edit counter or code-significance marker.

Pre-v0.1.0 discipline: code may keep improving where it makes the kernel more faithful, bounded, and provable. The Pact should not be treated as a brake on hardening, but Pact text edits before the tag should stay narrow. If code proof naturally requires a pre-tag Pact change, limit it to Section 7 ceremony viability, T-0 recovery authority, or immediately adjacent wording. Broader vocabulary cleanup, full-Pact integrity language, and accumulated section refinements belong in the v0.1.1 amendment plan unless a release-gate review proves v0.1.0 would otherwise be false.

## Constitutional Source

The root constitutional source starts at `pact/pact_section0_root_physics.md`.

The remaining Pact sections are organized by law surface:
- `pact/pact_section1_eight_seats.md`
- `pact/pact_section2_meaning_law.md`
- `pact/pact_section3_execution_law.md`
- `pact/pact_section4_hub_topology.md`
- `pact/pact_section5_tenant_containers.md`
- `pact/pact_section6_persistence_&_audit.md`
- `pact/pact_section7_amendment_evolution.md`

The current claim traceability surface is generated at `docs/claim_matrix.md`.

## Current Kernel Alignment

Section 0 editorial pass (v0.1.0 pre-canonization):
- The Section 0 cleanup is now present in `pact/pact_section0_root_physics.md`.
- Ten substantive additions landed: Section Scope, Constitutional vs. Implementation Language, Pact and Kernel Relationship, T-0 Recovery Authority, Internal Advisor Forward Fence, Pact as Living Document, Version Model, RSS and Products, the eleventh covenant principle "Recovery is Sovereign", and the Re-Founding aspirational acknowledgment.
- Foundational Failure is now framed as a definition with illustrative examples rather than a closed list.
- The Section 0 side of the T-0 recovery, internal advisor, product/kernel distinction, and version-model fences is in place; later sections may cross-reference or align with those fences without restating all of Section 0.

Section 0 integrity and Safe-Stop:
- Section 0 integrity is mechanically checked during constitution loading.
- The default runtime config binds Genesis to `pact/pact_section0_root_physics.md` and the current Section 0 hash; acceptance proof now covers live default-path verification, tamper-triggered Safe-Stop, and T-0 recovery after restoring the Section 0 artifact.
- Safe-Stop is persistent across restart in the current single-process SQLite-backed runtime.
- Safe-Stop clearing requires explicit `t0_command=True` today and now routes through the shared `authorize_t0(action, context)` seam. This is still a soft sovereign-command gate, not cryptographic/mechanical identity; the mechanical identity gate remains future hardening.
- Runtime boot now loads persisted TRACE history before emitting boot events even when `restore=False`, so session-boundary audit events continue the persisted chain instead of starting a mid-table root.
- Section 0 §0.8.4 bootstrap round-trip is code-proven for the current SQLite reference path: terms, synonyms, disallowed terms, global hub entries, consent records, TRACE events, TECTON container state, container hub entries, Safe-Stop/system state, and schema version restore through fresh bootstrap. Container persistence currently uses TECTON's explicit `save_to(...)` path before automatic restore; auto-save-on-mutation remains a future product/hardening decision, not part of the current claim.

Typed authority and directionality:
- The eight-seat model is represented in code as separate governance surfaces with bounded responsibilities.
- The runtime keeps model/advisor output subordinate to governed scope, consent, PAV construction, and TRACE.
- The model can inform; it does not grant scope, consent, seal law, or authorize side effects.

Most-restrictive outcome:
- SCOPE, OATH, PAV, REDLINE handling, Safe-Stop, and audit verification all favor fail-closed behavior.
- Missing consent returns denial rather than inferred authority.
- REDLINE and forbidden-source paths are excluded from advisory views rather than filtered after model output.

Drift discipline:
- TRACE, cold verification, TRUTH_REGISTER, CLAIM_DISCIPLINE, `docs/claim_matrix.md`, `docs/pact_code_map.md`, and `tools/crucible/sync_baseline.py` provide the current evidence discipline.
- The runner-truth rule keeps public counts tied to the acceptance harness instead of manual doc claims.
- `tools/crucible/sync_baseline.py` now treats missing/unparseable coverage as a failed proof by default; `--no-cov` is an explicit local opt-out, not a release-gate success path.

Domain agnosticism:
- The kernel is not construction-specific.
- Construction, legal, medical, and finance appear as demo/reference packs, not constitutional limits.
- Future tenant/domain packs must preserve the same Pact-to-kernel boundary.

Terminology/register boundary:
- "Seat" is doing useful architectural work: it names a fixed authority surface whose role survives implementation changes.
- "Council" is not a runtime actor today. There is no Council class, vote, or collective execution path; the operative structure is the eight seats, grouped by operational and constitutional rhythm.
- External-facing docs should translate formal Pact vocabulary into engineering language where useful: authority surface, governance module, routing boundary, amendment workflow, operator, and system owner.
- The Pact can keep its constitutional register, but reviewer/product surfaces should not require readers to learn every internal metaphor before they can evaluate the mechanics.

- Tier 2 subsystems now carry lowercase engineering handles (`exec`, `pav`, `hubtop`, `tecton`, `store`, `bridge`) as a docs/code convention only; Pact text is unchanged, and the handles carry no constitutional authority.
- Sigil universality is a future proposal only: `docs/proposals/SIGIL_SET_PROPOSAL.md` records encoding-stable candidate sets and an authority-marker concept, but current Pact glyphs, TECTON routing, tests, and Genesis anchoring are unchanged.

Section 1 / seat law:
- Fail-closed seat behavior is broadly represented through typed errors and structured halt/refusal returns.
- TRACE's dual role is implemented intentionally: runtime audit writes can reach TRACE directly so WARD failure cannot prevent audit recording.
- Runtime-mediated callbacks, such as OATH persistence-failure notification into TRACE, preserve the no-lateral-authority rule because the runtime bridges the concern; seats do not directly command each other.
- WARD registration now rejects seats that do not expose callable `status()` and `handle(task)` methods, so malformed seats fail before entering the routable seat registry.
- WARD hook protection is mechanically present for known protected task/result keys. Alteration, injection, and removal of protected task/result keys are rejected. This protection must be revisited whenever new governance-relevant fields are added.
- Operational seats and constitutional seats differ by rhythm, not rank. WARD, SCOPE, RUNE, OATH, CYCLE, and TRACE participate in governed request flow; SCRIBE and SEAL participate in drafting, review, canonization, and amendment surfaces.

Section 2 / meaning law:
- RUNE's classification order matches the Pact: DISALLOWED, direct, substring, synonym, default.
- RUNE defaults unknown phrases to AMBIGUOUS and does not produce SEALED without registry/synonym membership.
- RUNE now exposes `scan_disallowed()` for payload-audit callers that need to detect bounded disallowed terms embedded inside longer strings; this preserves `classify()` exact-match disallowed semantics while giving future action-plane/broker work a safer anti-trojan primitive.
- RUNE anti-trojan scanning applies to definition updates as well as term creation. Legitimate descriptive uses can still pass through the explicit `force=True` override, and runtime restore treats persisted terms as rehydrated already-governed state so force-sealed terms survive restart.
- Runtime contextual reinjection is present: canonical `label: definition` term pairs are sent through the LLM adapter's `terms` parameter.
- MED and LOW synonym confidence are not yet behaviorally distinct in the returned `TermStatus`; both become AMBIGUOUS with the same confirmation wording. Distinct MED/LOW confirmation semantics are v0.1.1 design work, not a v0.1.0 claim.

Section 3 / execution law:
- Runtime stage tracking matches the Pact's execution pipeline: Stage 0 Safe-Stop through Stage 9 TRACE use stable `stage` and `stage_name` fields on structured halts.
- The main halt codes named by the Pact are represented in runtime behavior: `SAFE_STOP_ACTIVE`, `GENESIS_FAILURE`, `DISALLOWED_TERM`, `CONSENT_REQUIRED`, `RATE_LIMITED`, and `UNEXPECTED_ERROR`.
- Intent classification checks HIGH_RISK verbs before CONSTITUTIONAL verbs, matching the Pact's most-restrictive ordering for mixed-risk requests.
- Intent verb detection now matches Section 3.1.4: the execution state machine uses word-boundary / whole-word matching, not substring matching.
- Execution intents carry a SHA-256 `payload_hash` of the original text, and validation re-hashes `raw_text` before execution so tampered intent payloads fail closed.
- Runtime-created TTLs are bounded internally by intent class (`HIGH_RISK`, `CONSTITUTIONAL`, `REQUEST`), and Stage 4 validates both expiration and unreasonably distant TTLs before OATH/CYCLE/PAV/LLM.
- Runtime HIGH_RISK and CONSTITUTIONAL requests require elevated consent classes (`EXECUTE_HIGH_RISK` / `EXECUTE_CONSTITUTIONAL`) in addition to base `EXECUTE`; a base grant alone does not authorize elevated intents.
- Section 3 now fences `UNAUTHORIZED_INGRESS` as a pre-pipeline architectural rejection for non-GLOBAL container spoofing without the TECTON sentinel. It is tested, TRACE-recorded, and intentionally described below the stage table rather than as a numbered pipeline stage.
- Section 3 now names sustained audit-write failure as Constitutional Drift / persistent Safe-Stop behavior once consecutive failures cross `audit_failure_threshold`; a single write-ahead failure still aborts only the operation that triggered it.
- LLM fallback wording now matches the adapter: the deterministic offline fallback summarizes only governed PAV data, reports fallback state, refuses privacy-marked or unsupported queries, and does not echo raw user input.
- LLM response validation implements external-name replacement, REDLINE leak redaction plus TRACE flagging, governance artifact suppression, and fail-closed withholding when the REDLINE scan cannot run. The code now states this is downstream sanitation; upstream SCOPE/PAV/OATH boundaries remain the real enforcement surface.
- `rss.action` now provides a structured action-proposal and side-effect broker decision surface. It reviews proposed side effects through payload hash, TTL, tool policy, RUNE, OATH, CYCLE, and Safe-Stop gates; emits proposal/rejection/authorization/claim/revocation/result-import TRACE receipts; and imports claimed execution results as untrusted data-only evidence. It does not execute tools, persist leases across restart, auto-wire into `Runtime.process_request`, or claim universal connector enforcement.

Section 4 / hub topology and data governance:
- Hubs are represented as typed governance locations, not ordinary folders: `HubEntry` carries hub, original hub, REDLINE state, purge state, timestamp, version, and provenance.
- SCOPE envelope immutability is mechanically enforced with a frozen dataclass and tuple-backed `allowed_sources` / `forbidden_sources`.
- `ScopeEnvelope` currently exposes the nine expected runtime fields: token, task_id, allowed_sources, forbidden_sources, redline_handling, metadata_policy, container_id, expiration, and sovereign.
- PERSONAL access requires explicit sovereign construction in SCOPE; REDLINE remains excluded by PAV even when PERSONAL is sovereignly included.
- Query surfaces (`search()` and `governed_search()`) default-exclude REDLINE. Enumeration/identity surfaces (`list_hub()` and `get_entry()`) intentionally return complete state to governed callers that apply their own output policy.
- PAV construction excludes REDLINE and purged entries, tracks `redline_excluded` as a count, and records contributing hub names without emitting placeholder content for excluded entries.
- PAV construction now also records skipped-source metadata for forbidden sources, standard LEDGER exclusion, and hub-read failures; runtime responses surface the skipped-source count while omitting skipped content and exception messages.
- LEDGER exclusion is mechanical in standard PAV construction; brainstorming inclusion exists as a `PAVBuilder.build(..., brainstorming=True)` parameter, not as a first-class SCOPE envelope field.
- Untrusted imported content now adds `UNTRUSTED_IMPORT` provenance with source and wrapped SHA-256 digests; this is a kernel improvement beyond the older provenance event list.

Section 5 / tenant containers:
- Tenant data isolation is object-level, not tag-level: each `TenantContainer` owns a distinct `HubTopology` instance, while the shared runtime law remains global.
- Execution isolation uses `ACTIVE_HUBS: ContextVar` and token-based reset. `Runtime.hubs` is getter-only, so the old `runtime.hubs = c.hubs` global-mutation hazard is no longer the governing path.
- The current proof is honestly bounded: thread-level isolation, exception-safe restore, and main-thread fallback are tested. Section 5 now explicitly names the child-thread `ACTIVE_HUBS` context-inheritance edge and `contextvars.copy_context()` / worker re-binding mitigation; the code-level fix remains Phase F/H deployment work.
- ACTIVE profile immutability is mechanically enforced. `ContainerProfile` and nested `ContainerPermissions` lock on activation, `scope_policy` is wrapped in `MappingProxyType`, restored ACTIVE profiles are re-locked after SQLite round-trip, and sanctioned mutations go through `mutate_active_profile()` with a mandatory reason and `PROFILE_MUTATED` event.
- Container request lifecycle checks run before seat routing. SUSPENDED, ARCHIVED, DESTROYED, and other non-ACTIVE states return `CONTAINER_NOT_ACTIVE` before OATH or downstream seat logic.
- SUSPENDED containers preserve hub read access while blocking request processing; DESTROYED is the normal unreadable state. This keeps suspension operational rather than silently treating it as consent revocation or data destruction.
- The sigil registry contains the eight canonical seat sigils and supports reverse resolution from sigil to seat name. Invalid sigils are rejected before delegation.
- Current permission enforcement is explicit by field: `can_draft` gates SCRIBE, `can_request_seal` gates SEAL, `can_call_advisors` gates LLM/advisor invocation, `can_access_system_hub` composes with SCOPE allowed sources, and positive `max_requests_per_minute` values feed CYCLE.
- `risk_tier` is serialized profile metadata today; it is not yet a runtime decision point.
- Container TRACE views are filtered from the unified chain using exact-boundary artifact matching (`container_id` or `container_id:` prefix), not split per-container chains.
- `CONTAINER_REQUEST_*` dynamic event codes are accepted by TRACE/export categorization as the current dynamic-code exception for routed container requests.

Section 6 / persistence and audit:
- TRACE remains evidentiary rather than interpretive: events are recorded, retrieved, exported, and verified literally. The audit layer does not summarize, decide, or silently rewrite meaning.
- Append-only discipline is enforced at the governed application/interface layer. Local file-system or raw SQLite authority remains outside v0.1.0's mechanical boundary until Phase H anchoring/signing work.
- The hash chain rule is mechanically represented by `parent_hash == previous.content_hash`; live verification, boot verification, cold verification, and export paths all preserve that chain posture.
- v0.1.0 cold verification proves internal chain consistency, schema readability, insertion-order linkage, optional container-filtered views, optional registry coverage, and v2 stored-field recomputation for new TRACE rows. v1 historical rows remain linkage-only because their raw payloads were never persisted. v2 proves persisted-field integrity inside the SQLite record; it still does not prove payload-inclusive external recomputability because raw canonical payloads are not exported for third-party recomputation.
- Cold verification now treats a non-null first parent hash as a full-chain failure, so deleting the head row is detected. Filtered container views still allow an initial parent because they may legitimately begin mid-chain.
- New TRACE rows use `hash_version=2`: `content_hash` recomputes from timestamp, event code, authority, artifact ID, payload hash, byte length, and parent hash. Cold verification fails on missing v2 payload hashes, in-place field edits, and hash-version downgrade attempts; JSON export includes `payload_hash` and `hash_version` for visibility.
- The runtime `_log()` method is the handoff between Section 3 execution and Section 6 audit: if durable TRACE persistence fails, the operation aborts rather than quietly degrading.
- Consecutive audit-write failures are tracked through `audit_failure_threshold` and escalate to persistent Safe-Stop when the threshold is crossed. The default threshold is 3; `production_mode=True` forces the threshold to 1.
- `production_mode` is a real single switch in `RSSConfig.__post_init__`: it forces strict event-code validation, lowers audit failure threshold to 1, disables console logging, requires the Genesis file, and raises SQLite synchronous mode to `FULL`.
- SQLite persistence uses WAL mode, `check_same_thread=False`, and a process-local `RLock` around persistence operations. This is a single-process/threaded posture, not a distributed database guarantee.
- SQLite persistence accepts only whitelisted synchronous modes. Development defaults to `NORMAL`; `production_mode=True` forces `FULL`. `OFF` is rejected rather than becoming a hidden durability downgrade.
- Runtime TRACE writes now hold the audit-chain lock across event append and persistence, so concurrent governed writes serialize into a cold-verifiable chain in the current single-process runtime. This preserves integrity under threaded input; it is not a multi-process or distributed throughput claim.
- Section 6 implementation references now use the current package paths: `audit/log.py`, `audit/export.py`, `audit/verify.py`, and `persistence/sqlite.py`.
- Section 6 state-category lists now name amendment proposals and amendment records, aligning Schema Stability and Round-Trip wording with the implemented `amendment_proposals` / `amendment_records` tables and the critical amendment restore path.
- Cold export exists through `export_from_db()` and includes `chain_valid`, event summary, REDLINE artifact-id sanitization, JSON/text output, and SQLite source labeling.
- REDLINE export sanitization is token-boundary based: known REDLINE entry IDs are replaced in artifact identifiers without over-redacting unrelated larger tokens. Cold export collects REDLINE IDs through `Persistence.redline_entry_ids()` across both global and container hub tables, with legacy SQLite fallback retained for older persistence objects.
- Live TRACE exports now fail closed with `TraceExportSanitizationError` if REDLINE ID collection from hub topology fails, rather than falling back to an empty redaction set and producing a trusted-looking export.
- Runtime restore now reports skipped persisted records through `restore_skips`, structured `runtime.restore_warnings`, and stderr warnings, so malformed or duplicate restored terms, synonyms, consents, and hub entries are visible rather than silently swallowed.
- Hub provenance, including `UNTRUSTED_IMPORT` receipts with source/wrapped SHA-256 digests, is persisted through the `provenance` JSON column for both global and container hub entries.

Section 7 / amendment and evolution:
- Section 7 separates constitutional amendment from ordinary code synchronization. Code can harden between checkpoints; Pact text gains constitutional standing only through proposal, review, ratification, and sealing.
- SEAL implements the three-step ceremony: `propose_amendment()`, `review_amendment()`, and `ratify_amendment()`.
- Protected Section 0 amendments require `sovereign_override=True` at proposal time, surfacing elevated gravity before review or ratification.
- Review is a real gate: verdicts normalize to APPROVE/REJECT, blank reviewers are rejected, rejected proposals become terminal, and rejected proposals cannot be ratified.
- Ratification requires explicit `t0_command=True`, an APPROVE review verdict, and a non-terminal proposal. Repeat ratification returns `ALREADY_RATIFIED` and does not duplicate amendment history.
- Amendment proposals now run the external advisor attribution guard before proposal state is created, and ratification still flows through `seal()` with the same guard before canonizing the proposed text.
- Amendment restore recomputes the ratified canon text hash and refuses mismatched `proposed_text` / `new_hash` rows rather than reconstructing silently corrupted canon.
- When a TRACE callback is wired, proposal, review, and ratification emit the corresponding amendment event before mutating ceremony state. TRACE callback failure returns `AMENDMENT_TRACE_FAILED` and leaves proposal/canon/history state unchanged for that step.
- Amendment persistence is implemented for the Runtime-wired SEAL path: proposal objects, review state, ratified amendment records, queryable amendment history, and reconstructed canon state survive restart. The durable ordering is TRACE emission first, amendment persistence second, and in-memory mutation last; persistence failure returns `AMENDMENT_PERSISTENCE_FAILED` and leaves proposal/canon/history state unchanged for the failed step. Ratified proposal state and ratified amendment records persist through one explicit SQLite transaction, so the two-row ratification write commits or rolls back as a unit.
- The current ceremony persists sealed canon in SQLite amendment state. A guarded Sections 1-7 canon-to-file exporter now exists in `rss.audit.pact_canon_export`; Section 0 export remains deliberately separate because it requires Genesis re-anchor proof.
- Rejected amendment reviews emit `AMENDMENT_REJECTED` as the terminal review event rather than emitting both `AMENDMENT_REVIEWED` and `AMENDMENT_REJECTED`; audit queries that count reviewed proposals should count both event families.
- `AmendmentRecord` preserves the current required evidence surface: proposal ID, section ID, old/new versions, old/new hashes, rationale, ratification timestamp, sovereign override flag, reviewer, and review notes.
- Section-level versions increment independently (`v1.0`, `v1.1`, etc.) as sections are sealed. This is separate from project/release versions such as `v0.1.0` and future `v0.1.1`; the canonical three-clock model is recorded in `docs/VERSIONING.md` and Pact Section 0.10.4.
- The four ceremony event codes are registered in the TRACE export registry: `AMENDMENT_PROPOSED`, `AMENDMENT_REVIEWED`, `AMENDMENT_REJECTED`, and `AMENDMENT_RATIFIED`.
- The current amendment persistence proof reconstructs canon from the persisted ratified proposal text and AmendmentRecord. It does not yet add byte-level diff/evidence snapshots or post-ratification verifier reports.

## Known Alignment Gaps

T-0 mechanical identity:
- The Pact assigns sovereign authority to T-0 for certain actions.
- v0.1.0 discloses that some T-0 gates are soft command/convention boundaries rather than cryptographic or identity-checked mechanics.
- CLOSED for the first seam: Safe-Stop clearing and SEAL seal/ratification now route through a shared `authorize_t0(action, context)` chokepoint while preserving the current soft `t0_command=True` behavior.
- CLOSED for runtime RUNE vocabulary mutation: `save_term`, `save_synonym`, `save_disallowed`, and `remove_synonym` now route through the same `authorize_t0(action, context)` seam and require explicit soft `t0_command=True`.
- Remaining priority examples: seat creation/modification, broader container lifecycle authority, and cryptographic/mechanical identity proof. Future implementation should extend the seam to those Pact-reserved powers before adding identity attestation.
- Operational identities for TECTON deployments are separate from constitutional T-0 authority. Future user keys, rotation, revocation, and recovery should be deployment-governed/audited while remaining unable to amend the Pact or expand constitutional authority; keys should not be stored in repo files, Pact text, or TRACE payloads.

T-0 recovery and lock-out risk:
- Section 0 now carries the constitutional recovery fence: T-0 sovereign authority cannot be destroyed by technical identity failure, and future cryptographic gates should attest authority rather than become the only possible recovery path.
- Future cryptographic identity must not make T-0 sovereign authority unrecoverable through key loss, hardware-token failure, or credential-rotation mistakes.
- Cryptographic gates should be treated as attestation hardening, not as the only possible access path for the system owner.
- Any manual recovery or bypass path should be explicit, hard to invoke accidentally, and more auditable than a normal command, with reason and recovery context preserved in TRACE.
- The remaining gap is mechanical design before Phase H identity hardening, because a governance system that can permanently lock out its sovereign operator is not operationally honest.

Persistence versus external anchoring:
- Safe-Stop and TRACE persistence are real inside the current runtime store.
- A local attacker with file-system authority can still delete or replace local persistence artifacts.
- Phase H external signing/timestamp anchoring is the planned boundary for detecting off-box deletion or rollback.

Binary drift response:
- v0.1.0 favors halt/refusal when constitutional drift is detected.
- A future typed fault taxonomy should distinguish global halt, container halt, warning/concern, and recoverable drift classes without weakening the default fail-closed posture.

RUNE authorization surface:
- RUNE currently enforces normalization, sealed terms, disallowed phrases, synonym handling, and anti-trojan scanning.
- Runtime term, synonym, disallowed-phrase, and synonym-removal mutations now require explicit soft T-0 authorization through `authorize_t0(action, context)`.
- CLI vocabulary commands expose that same soft gate as `--t0-command` and print `T0_COMMAND_REQUIRED` instead of reporting false success when the flag is absent.
- Direct low-level RUNE service calls, bootstrap, and restore remain trusted internal state paths; this is not cryptographic identity proof.
- Per-pack synonym namespaces remain future hardening before domain packs can compose freely.
- Anti-trojan scanning currently checks definitions. Runtime proof now captures the actual advisor prompt payload and verifies constraints remain kernel metadata, not advisor/model context. If a future adapter reinjects constraints, the scanner contract must expand before that change lands.
- Embedded disallowed-term scanning is now available through `scan_disallowed()` for longer payload strings and is used by the action broker's payload audit. This proves the helper and broker review path, not production connector execution.
- Primary substring classification now prefers the longest bounded sealed-term match, so registration order cannot make a shorter term outrank a more specific phrase.
- Boundary-sensitive labels, including punctuation-heavy, apostrophe-like, internal-hyphen, combining-mark, and confusable inputs, need tests or validation as the registry grows.
- MED/LOW confidence behavior needs v0.1.1 resolution: preserve the Pact shape by adding explicit confirmation metadata/semantics, or amend future Pact text to collapse the confidence model to the states RSS actually uses.

OATH consent semantics:
- OATH has write-ahead consent persistence and fail-closed namespace validation.
- Duration is recorded but not yet enforced as expiry.
- `DENIED` is now an explicit consent state through `deny()`: a container-specific DENIED record overrides GLOBAL authorization and survives restore/restart without being upgraded. A GLOBAL `DENIED` is more restrictive than a container-specific AUTHORIZED and returns `GLOBAL_DENIAL` in detailed checks. `check(detailed=True)` exposes consent source as `CONTAINER`, `GLOBAL`, `GLOBAL_FALLBACK`, `GLOBAL_DENIAL`, `ABSENT`, or `ERROR` while preserving the existing string-return default.
- OATH's current urgency-word helper is now named as `detect_coercion_keyword_limited()` and returns `keyword_flagged`, avoiding the overclaim that a keyword hit proves coercion. Stronger governed coercion-warning semantics remain a v0.1.1 candidate.
- OATH `handle({"action": "authorize"})` now fails closed when `requester` is missing or blank instead of defaulting to T-0. Current proof verifies no consent record is created on missing identity and explicit requester flow still works.

Execution-law gaps:
- CLOSED: `UNAUTHORIZED_INGRESS` is now fenced in Section 3 as a pre-pipeline architectural rejection below the constitutional stage table.
- CLOSED: Section 3 now names the sustained-audit-failure threshold as Constitutional Drift / Safe-Stop behavior.

Data-governance gaps:
- Hard-purge irreversibility is true inside the current persistent store, but local backup restoration or database replacement can reintroduce pre-purge content until external anchoring/backup policy closes that deployment gap.
- Future API/operator/connector output boundaries must classify raw hub-returning helpers as either PAV-only/enumeration surfaces or boundary-output surfaces. Boundary-output helpers must apply REDLINE exclusion before content leaves governance.
- Section 4 now states that PAV carries REDLINE exclusion counts and contributing hub names without carrying REDLINE entry IDs. Future audit/export design should decide whether excluded-entry identity ever appears outside sovereign-only proof surfaces.
- LEDGER brainstorming support is builder-level today. Moving it into a first-class envelope field remains a future design decision.

Tenant-container gaps:
- ACTIVE profile mutation has structural immutability, reason enforcement, and audit emission, but the actor is still T-0 by trusted code path/convention rather than mechanical identity.
- Permission fields should stay visibly split between enforced and declared. `risk_tier` is declared metadata today; future policy must decide whether and how it affects runtime outcomes.
- Non-positive or malformed `max_requests_per_minute` values now fail at `ContainerPermissions` construction and TECTON profile-mutation boundaries. Invalid legacy persisted values sanitize visibly to the default on restore instead of silently repairing or crashing.
- OATH consent fallback source is available through structured `check(detailed=True)`, but it is not yet surfaced in the normal runtime response or TRACE as container-specific versus GLOBAL fallback. That operator-surface exposure remains future work.
- Dynamic TRACE event-code exceptions should remain tightly enumerated. `CONTAINER_REQUEST_*` is the current accepted dynamic prefix; any future dynamic prefix should be a deliberate registry change.

Persistence/audit gaps:
- Cold verification and cold export now prove chain consistency, export hygiene, and v2 persisted-field recomputation for new rows, not full payload-inclusive external recomputability. Any stronger claim requires exported canonical proof material that allows an independent verifier to recompute event hashes from payload material, plus REDLINE/privacy policy for what payload material may leave the runtime. Phase H needs signed/timestamped payload receipts or export bundles before that stronger claim is made.
- The minimum future external recomputation bundle would need the exact hash-envelope inputs: chain hash version, timestamp string, event code, authority, unsanitized artifact ID, normalized raw content payload or payload sidecar, parent hash, and canonical JSON serialization rules. The current `trace_events` table stores `payload_hash`, not raw content payload, so this is not a payload-authenticity or third-party recomputation proof claim.
- Any payload-inclusive export mode must define a privacy boundary before implementation: sovereign-only export, split payload sidecar, hash-only payload receipts for protected events, or another policy that prevents REDLINE/protected content from leaking through proof material.
- Direct SQLite replacement, rollback, backup restoration, or file deletion can still bypass local persistence truth. External anchoring is the boundary that makes off-box rollback detectable.
- Sustained audit failure is already treated as a Safe-Stop condition in code. Future Pact wording should explicitly connect this to Constitutional Drift rather than leaving it only as operational persistence failure.
- Thread safety is currently single-process with WAL plus process-local locks around persistence and audit-chain append/persist order. Multi-process and distributed persistence remain future posture, not current proof.
- Dynamic event-code handling should stay registry-bound. `CONTAINER_REQUEST_*` is the only current dynamic prefix; adding any new family should require explicit T-0/registry ceremony.
- Export sanitization currently targets REDLINE artifact-id leakage. It does not make REDLINE content externally recomputable or prove absence of other side channels without future export-policy hardening.

Amendment/evolution gaps:
- Amendment persistence now survives restart, but the persisted record remains intentionally lean: it does not yet include byte-level diff content, dependency/evidence snapshots, runtime environment, full pre-seal drift report, or post-ratification verification report.
- Reviewer identity is a string today. There is no reviewer credentialing, section-scoped reviewer authorization, signer binding, proposer/reviewer separation, or multi-reviewer quorum yet.
- Proposal lifecycle states are minimal: PROPOSED, REVIEWED, RATIFIED, and REJECTED. There is no WITHDRAWN, DEFERRED, SUPERSEDED, EXPIRED, or stale-base state.
- There is no read-only ratification preview/dry-run step that shows the exact diff, expected hashes, version transition, integrity result, and AmendmentRecord before T-0 commits.
- Parallel amendments against the same section are not handled explicitly. A proposal reviewed against an older section version is not automatically marked stale if another amendment lands first.
- There is no post-ratification self-test that proves the new canon hash, version counter, TRACE event, persistence state, and cold verifier posture all match the expected result.
- CLOSED for diagnostic: `rss.audit.pact_canon_drift` now provides a read-only Pact/canon drift report comparing `pact/*.md` file hashes with sealed DB canon hashes and reporting no-canon, in-sync, file-ahead, or canon-ahead states. It does not export canon to files or mutate Genesis.
- CLOSED for Sections 1-7: `rss.audit.pact_canon_export` provides a guarded canon-to-file path with dry-run default, explicit section targeting, stale-base refusal, atomic writes, soft T-0 write gating, and post-export drift compatibility. Section 0 export remains a protected lock-out path because any file write must pair with Genesis re-anchor plus boot, tamper, and recovery verification.

Pact embedding / reverse traceability gaps:
- CLOSED for generated reverse traceability: `tools/crucible/build_pact_code_map.py` now generates `docs/pact_code_map.md` from source references back to Pact sections, including unmatched code references, Pact sections without source refs, and modules without Pact refs.
- Section 0 integrity is mechanically checked; full-Pact integrity across Sections 1-7 is not yet treated as the same boot/request-time invariant.
- Amendment pre-seal integrity should eventually verify the whole Pact surface, not only the root Genesis artifact, before new law is sealed.
- Public hygiene now checks reverse-map freshness locally; a future pre-commit or CI gate should run the same baseline sync, claim-matrix, and Pact-reference checks before review rather than after publication.

Internal advisor layer / Tier 2.5 gap:
- RSS currently treats external models as Tier 3: they may inform but cannot authorize, grant scope, create consent, seal law, or execute side effects.
- Section 0 now carries the Internal Advisor Forward Fence: future internal advisor modules may translate external model analysis into structured, auditable advisory packets before the kernel or T-0 sees it.
- Internal advisors should be modules, not seats: no constitutional authority, no direct command power, domain-bounded input/output contracts, TRACE-recorded invocations, and hash-bound outputs.
- The primary design purpose is false-positive halt reduction through graduated response: `SERVE`, `NARROW`, `ESCALATE`, then `HALT`. This should make gates better informed without weakening the fail-closed authority boundary.
- Principle for future wording: automate assessment, never authorization. Advisors may classify, summarize, narrow, and recommend; they may not grant, approve, expand scope, seal law, call tools, or execute side effects.
- Amendment and code-consistency review is a natural Tier 2.5 use case: advisors can compare proposed Pact text, implementation evidence, and test coverage, but T-0 and the kernel remain the only authorization surfaces.
- This also preserves the useful multi-voice review instinct while keeping external model output outside the authority boundary.
- If this layer becomes real, later Pact work should decide where it sits in the tier model, how advisor output enters amendment/review workflows, which advisor classes are required for protected-section changes, and how TRACE proves that human/kernel authorization remained separate from advisor assessment.

Structured Action Proposal / side-effect broker boundary:
- `rss.action` now implements typed `ActionProposal` construction and an in-process `SideEffectBroker` decision surface. This is a broker review and receipt surface, not execution.
- The broker re-enters governance for proposed side effects through payload hash, TTL, registered tool policy, RUNE embedded-disallowed scan, OATH consent/source checks, CYCLE rate limits, and Safe-Stop checks.
- Claim-time revalidation shares those current checks except CYCLE, which is charged only at review. New governance refusals remain unclaimed; a later retry must pass again within the existing proposal and authorization TTLs. This is sequential checking, not an atomic snapshot through external execution.
- The broker emits TRACE receipts for proposal, rejection, authorization, claim refusal, claim, revocation, and result import. These codes are registered in `audit/export.py`.
- Authorization receipts are single-use, short-lived, and in-process. They are not durable/restart-surviving leases and do not yet bind a cryptographic actor identity.
- Execution result import enters through `save_untrusted_content()` as data-only evidence; result text does not become authority. The KERNEL-02 candidate separates observed expiry from successful claim and publishes claimed state only after the durable claim log returns. This is sequential write-ahead ordering, not a transaction across lease issuance/revocation, result storage, crashes or concurrent calls; `ACTION_PLANE.md` owns the remaining lifecycle limits.
- RSS still makes no claim that model/advisor text can directly execute tools, files, APIs, network calls, or other external effects. External execution wrappers, connector sandboxes, runtime `process_request` integration, and universal per-tool-call enforcement remain future work.
- Future architecture should use the three-window vocabulary from `docs/proposals/THREE_WINDOW_GOVERNANCE_MODEL.md`: before model exposure, during observable output generation, and after output action governance.
- Do not describe RSS as observing model "thinking" unless future code has access to hidden model internals. Current/future application-layer wording should refer to observable streamed output, token/chunk boundaries, and proposed side effects.
- Future Pact wording should define agentic systems explicitly: an external model operating in an action loop with tool access remains Tier 3. Agency is not authorization.
- Future side-effect work should route model/operator output into the typed proposal object rather than free-text execution. The current minimum fields are proposal ID, source task ID, action class, tool name, target resource, payload, container binding, creation time, payload hash, and TTL/expiration.
- Before any side effect executes, the proposed action should re-enter SCOPE/permission checks, RUNE, execution validation, OATH, and CYCLE. The current broker covers the local decision surface; execution containment and external wrapper enforcement remain future.
- TRACE records the proposal lifecycle separately from result import today. Execution receipts and verifier reports remain future because the kernel still does not execute external actions.
- Tool-return or connector-result ingestion remains a separate indirect-prompt-injection surface; executed results must enter through governed untrusted-content import paths before advisory use.
- A future Runtime Obligation Ledger should record active constraints after authorization: container, actor/request, consent source, lease TTL, budget, payload hash, result-import requirement, verification requirement, and TRACE obligations. This would track obligations; it would not create authority.

Seat interface:
- WARD's protocol expects seats to expose `status()` and `handle(task)`.
- CYCLE, OATH, SCRIBE, SEAL, SCOPE, RUNE, TRACE, and WARD currently expose both.
- SCOPE and RUNE remain direct law services on the runtime request path, but now also expose conservative WARD-compatible adapters for standard routing and CNS snapshots. Direct runtime invocation remains an execution-path choice, not an interface exception.

CYCLE fail-closed behavior:
- CYCLE strict mode can fail loud on unregistered domains.
- `handle({"action": "check_rate"})` uses the non-strict path today.
- Runtime-stage internal CYCLE failures are now tested: an injected `check_rate_limit()` exception returns `UNEXPECTED_ERROR` at Stage 6 / CYCLE rather than silently permitting the request.
- CYCLE load reporting now includes both aggregate counts (`domains_tracked`, `total_recent_calls`) and a `per_domain` load breakdown. Real anomaly, budget-exhaustion, retry-loop, or entropy-style complexity metrics remain future hardening, not a v0.1.0 claim.
- Token/cost control is also future hardening, not a v0.1.0 claim. The intended direction is for CYCLE to meter request/tool/PAV-token budgets while PAV remains a least-context evidence packet rather than an unbounded prompt dump.

SEAL external attribution policy:
- SEAL has an external advisor attribution scanner that rejects authoring/authority attribution patterns rather than bare name mentions.
- The scanner now rejects generic external-advisor/model authorship and authority-attribution phrases at proposal and sealing surfaces, including common verb/preposition/actor evasions, while preserving bare non-authority mentions. More obfuscated or high-distance laundering patterns remain future hardening if the ceremony surface expands.

Amendment planning hygiene:
- The Pact text candidate list below is an inventory, not a ratification order.
- `docs/proposals/V0_1_1_AMENDMENT_PLAN.md` is the current section-ordered amendment plan for v0.1.1; it groups candidates by Pact section and orders them by dependency.
- The plan should distinguish code-backed amendments, wording-only clarifications, deferred candidates, and rejected/no-change decisions.
- This prevents the eventual ceremony from becoming a freeform rewrite session after the candidate list has grown past easy working memory.

Pact text candidates:
- The kernel already enforces immutable SCOPE envelopes through frozen dataclasses and tuple fields; Pact alignment should stay explicit where this law lives.
- OATH revocation persistence symmetry is stronger than a generic "authorize/revoke must persist" statement; future Pact wording should name both phantom grants and phantom revocations as forbidden split-brain states.
- TRACE full-envelope hashing is stronger than generic hash chaining; future Pact wording should preserve that specificity.
- Runtime-mediated callbacks should be named as allowed only when the runtime, not a peer seat, bridges the event.
- Typed fault taxonomy should eventually distinguish global halt, container halt, structured concern, and recoverable drift while preserving fail-closed defaults.
- CLOSED for Section 0: Foundational Failure examples are now explicit as illustrative, not exhaustive. Any future root-physics violation that fits the definition is Foundational Failure and triggers Safe-Stop even if the example list has not yet been amended.
- CLOSED: Section 3 removed the misplaced duplicate §3.3.1 language during the execution-law cleanup.
- CLOSED: Section 3 replaced the implementation verification table with a non-numeric pointer to `docs/claim_matrix.md`; volatile proof counts stay in generated/release evidence.
- Section 3 should clarify WARD's bootstrap relationship: seven domain/operational seats register with WARD, while WARD remains the routing/enforcement infrastructure rather than a peer in the execution sequence.
- Section 3 should still acknowledge LLM invocation states more precisely: disabled, available-and-called, unavailable/failed with governed fallback. The Section 3.7.4 fallback rewrite corrected the false echo behavior but did not fully enumerate invocation states.
- Operational configuration values that T-0 may change without Pact amendment (verb lists, TTL windows, model/timeout settings, audit-failure threshold) should be exposed in an evidence doc or generated snapshot rather than hidden only in `config.py`.
- CLOSED: Section 4's provenance event list now includes `UNTRUSTED_IMPORT` and is framed as illustrative/non-exhaustive current reference events.
- Section 4 should fence hard-purge irreversibility as store-local until Phase H external anchoring and backup/restore policy are in place.
- CLOSED: Section 4 now specifies REDLINE behavior by output boundary: PAV-only/enumeration helpers may return raw entries to governed callers; boundary-output helpers must exclude REDLINE before exposure.
- CLOSED: Section 4 now states that PAV carries REDLINE exclusion counts and contributing hubs, not REDLINE entry IDs.
- Section 4 should clarify any "advisory/model output" wording as advisory views, PAV, or model-facing inputs so it does not imply semantic/paraphrase-proof final-response protection. Stage 8 remains downstream heuristic sanitation; the deterministic guarantee is REDLINE omission before model-facing context is built.
- Section 4's section-boundary style is a useful model for later Pact amendments: name the constitutional surface, then name exactly what the current reference implementation enforces and what remains non-end-to-end.
- Section 5 already uses the stronger later-section style. Future edits should preserve its "current proof / not yet proven" concurrency boundary instead of flattening it into a generic isolation claim.
- Section 5 should keep token-based ContextVar reset as the named proven mechanism for container delegation, because direct value reassignment does not carry the same nested-context safety.
- Section 5 should distinguish enforced permissions from declared metadata and should name `risk_tier` as not load-bearing until a runtime decision point exists.
- Section 5 / Section 6 event-code language should enumerate dynamic TRACE prefixes rather than allowing open-ended dynamic event classes.
- Section 5 consent wording should eventually require an auditable consent source when OATH resolves through GLOBAL fallback instead of a container-specific grant.
- Section 5 product-vs-constitutional distinction: container ownership is operational authority within a deployment, not constitutional authority over the kernel. The Section 0 side is now in place through RSS and Products: products must honor Pact invariants, may not amend the Pact, must keep operational role identifiers separate from constitutional tier vocabulary, and constitutional T-0 vs. operational ownership are distinct roles. Section 5 wording can align with that fence later.
- Section 6 should explicitly cross-reference sustained audit-write failure threshold escalation to Section 0 Constitutional Drift / Safe-Stop logic.
- CLOSED: Section 6 now describes the current thread-safety mechanism concretely: WAL, `check_same_thread=False`, process-local re-entrant lock, and the single-process boundary.
- Section 6 dynamic event-code wording should say that `CONTAINER_REQUEST_*` is the current dynamic pattern and that future patterns require explicit registration.
- Section 6 export sanitization wording should enumerate what is sanitized today: REDLINE entry IDs in TRACE artifact identifiers for both live and cold exports, using token-boundary replacement.
- Section 6 should preserve the distinction between cold verification, cold export, and future payload-inclusive external recomputability. Pact wording should say the current verifier proves stored parent-link continuity; it should not claim third-party payload-inclusive recomputation until canonical export bundles, privacy policy, and verifier tests exist.
- CLOSED for public docs: `docs/VERSIONING.md` now clarifies the relationship between section-level versions and project/release versions. Future Pact wording may cross-reference Section 0.10.4 from Section 7, but the current public model is no longer ambiguous.
- CLOSED: Section 7 now reflects the current code-backed dual guard for external advisor attribution: proposal-time rejection creates no actionable proposal state, and ratification still flows through SEAL's seal guard.
- CLOSED: Section 7 now reflects the current code-backed amendment persistence: proposals, review state, ratified records, queryable history, and reconstructed canon state survive restart.
- CLOSED: Section 7 now reflects the current code-backed ceremony write-ahead discipline: TRACE emits first, durable amendment state writes second, and proposal/canon/history state does not mutate when TRACE or persistence fails.
- Section 7 should add lifecycle states for real governance queues: WITHDRAWN, DEFERRED, SUPERSEDED, EXPIRED, and a stale-base/conflict state if section versions advance under an open proposal.
- Section 7 should add a ratification preview/dry-run concept and post-ratification verification report before TECTON exposes amendment ceremony in a product UI.
- Section 7 AmendmentRecord structure should eventually include diff, dependency/evidence snapshot, environment snapshot, pre-seal drift report, and post-seal verification outcome.
- Section 7 should be reconciled with Section 0's Sovereign Edit language: Section 0 changes require direct T-0 sovereign override, but the current protected-section model still expects SEAL/TRACE evidence rather than a silent shortcut. Future wording should preserve both truths.
- Section 7 amendment authority belongs to constitutional T-0: future Pact wording should clarify that amendment ceremony authority is reserved to Pact T-0 (constitutional sovereign), not deployment-level operational ownership. A customer running TECTON cannot amend the Pact through their deployment. Coordinate with the Section 0 product fence.
- Section 7 / Phase H identity wording should cross-reference Section 0 recovery authority: cryptographic proof should strengthen attestation while preserving auditable recovery paths, and should not make T-0 recovery authority destructible by technical identity failure.
- Future Pact wording should extend integrity protection beyond Section 0: all Pact sections should be hash-checked, and amendment ceremony should refuse to seal new law while any section's integrity is uncertain.
- CLOSED for Section 0: internal advisors are now fenced from seats and external models. If a Tier 2.5 advisory layer is introduced, later sections can elaborate how advisors translate and structure evidence without holding authority.
- Council vocabulary strip: Option B is selected for the first v0.1.1 amendment ceremony test case. Ceremony 1 should cover Sections 1, 3, and 6 only, replacing or narrowing "Council" language where current code already supports the clearer wording. Section 0 remains deferred to a dedicated Genesis-aware ceremony with re-anchor proof. This keeps the first ceremony bounded while still exercising amendment persistence and ceremony machinery end-to-end.

## Retained Persistence and Authority Detail

These requirements retain detail moved out of ROADMAP, not another queue.
[Current Build Thread](../ROADMAP.md#current-build-thread) alone owns scheduling.

- Lossless consent and Hub persistence remains distinct from critical-consent
  namespace validation. Preserve consent scope, duration, and grant-time fidelity
  and governed Hub state across restart; decide and prove tuple uniqueness for
  action/container consent rather than relying only on the stored key.
- [Atomic Safe-Stop entry](KERNEL_FINDINGS.md#atomic-safe-stop-entry) owns that
  bounded finding. Broader governed-state/TRACE coupling remains a separate
  requirement; the completed clear transaction does not establish it generally.
- Preserve the [Known Alignment Gaps](#known-alignment-gaps) requirements for
  full-Pact boot/request integrity and pre-seal refusal while any section is
  uncertain, the soft T-0 seam's remaining seat/container powers, and auditable
  recovery before identity keys become load-bearing.
- Resolve two carried observations explicitly rather than implying closure:
  the hot verifier returns a boolean while the cold verifier returns a detail
  dictionary; Hub persistence uses `INSERT OR REPLACE`, with theoretical UUID
  collision risk, where `INSERT OR ABORT` would be more fail-loud. Either retain
  the current behavior with rationale or prove an approved change.
- Clarify the two Genesis verification surfaces (`verify_genesis` and
  `load_constitution`) so the canonical production route stays obvious. Decide
  whether `ExecutionStateMachine.execute()` is obsolete and removable or an
  explicitly non-wired future placeholder; a documentation move decides neither.

## Retained Import and PAV Detail

- The connector proof matrix must retain PDF metadata/hidden text, HTML hidden
  spans/alt text, email MIME parts, RAG neighbor chunks, tool returns, and Unicode
  invisible/confusable content. Imported JSON/YAML/tool-return authority spoofing
  must not create consent, expand scope, or authorize side effects.
- Before live connector claims expand, shadow browser/email/API/RAG/tool-return
  adapters must exercise poisoned, malformed, oversized, metadata-hidden, and
  authority-spoofing payloads. Existing data-only import proof is not that matrix.
- Preserve structured PAV trust metadata so `instruction_status` survives as
  data, plus entry-level filters by provenance, `source_type`, and
  `instruction_status`, not only hub name. Define entry-count, character/token
  estimate, source, and total-context ceilings; audit/history material remains
  outside model-facing context unless explicitly scoped in.
- CYCLE budget/anomaly proof must distinguish retry loops, repeated denied
  actions, abnormal bursts, execution-budget exhaustion, and token/cost budget
  exhaustion from simple request cadence. The existing
  [three-window proposal](proposals/THREE_WINDOW_GOVERNANCE_MODEL.md#build-sequence)
  owns the context/budget architecture, not an assertion of implemented control.
- Keep the existing [Known Alignment Gaps](#known-alignment-gaps) decision on a
  dedicated global/container `UNTRUSTED_IMPORT` restore proof separate from the
  already-proven persistence-row round trip.

## Retained Tenant and Seat Detail

- Governed pack selection/versioning needs an explicit contract when multiple
  demo worlds or tenant-specific packs exist. Tighten-only tenant/domain overlays
  may constrain terms, scope, permissions, consent, hubs, and packs; they may not
  loosen or fork the global constitutional floor.
- The field-by-field enforced/declared permission map remains in
  [Current Kernel Alignment](#current-kernel-alignment). Keep `risk_tier` visibly
  separate from load-bearing permissions until a decision point is proven.
- OATH nested consent inheritance is conditional on TECTON gaining parent/child
  container hierarchy, not an unconditional new consent requirement.
- The [seat load-bearing audit](KERNEL_FINDINGS.md#seat-load-bearing-audit) owns
  unique-invariant review. The current WARD protected-key proof must be revisited
  when new governance-relevant task/result fields are introduced; interface
  conformance alone is not proof that every seat is load-bearing.

## Retained External Proof Detail

- [Known Alignment Gaps](#known-alignment-gaps) retains the canonical export
  inputs, REDLINE/privacy policy, payload-sidecar alternatives, and verifier
  requirements. Local cold validity and stored-field recomputation must not be
  promoted into payload-inclusive third-party recomputation claims.
- Preserve signing, timestamp anchoring, and stronger off-box audit posture,
  alongside cross-machine audit portability and larger-event-count verification
  characterization. Require an explicit chain-version migration ceremony when
  `CHAIN_HASH_VERSION` changes; local migration scaffolding is not that proof.
- Single-process audit locking does not establish multi-process/distributed
  throughput. Generated status freshness likewise does not replace semantic
  review of claims, even when every mechanical check is current.

### Cryptographic migration assessment

The [Pact's hash rule](../pact/pact_section6_persistence_%26_audit.md#638-hash-algorithm)
requires explicit migration and continued verification of historical records.
TRACE already distinguishes record formats. The [mixed-chain fixture](../tests/test_audit_trace.py)
checks linkage for historical v1 rows and recomputation for v2 rows. Both use
SHA-256. This establishes a compatibility pattern. A change in cryptographic
algorithm or signing key needs its own evidence.

- Inventory the uses of hashes, signatures and key establishment separately.
  Cover TRACE and the offline verifier, Pact and SEAL records, OATH and broker
  decisions, Hub import receipts, Crucible and relay evidence, and external
  services. Identify the owner of each dependency, the lifetime of its records,
  what a verifier can establish, and any missing signer or key provenance.
- Evaluate where standardized post-quantum signatures or key establishment
  would serve a real requirement. Separate local content integrity from proof
  of who approved an action. Identify which decisions belong to the operator,
  which belong to a provider, and which existing hashes can stay in place.
- Specify a fixture that preserves original records across an approved change,
  verifies each record under its recorded rules, and reports the limits of
  legacy evidence. Compare runtime and offline results for a mixed history,
  unknown algorithms, retired keys, interrupted migration and downgrade attempts.
- Return a per-system recommendation to the controller with costs, evidence gaps and the
  smallest useful pilot, or a reason to defer. Any implementation, key change
  or Pact amendment requires separate authorization.

Use [Ripple's migration roadmap](https://ripple.com/insights/post-quantum-readiness-on-the-xrp-ledger/)
as a case study in keeping an identity stable while rotating its signing keys.
Recheck the deployed algorithms, supported versions and test-network evidence
when revisiting this question. A provider target date cannot establish that
an RSS receipt will remain verifiable. Document how a verifier finds the key
and rules applicable at signing time after a rotation or retirement.

### Independent audit checkpoints

Phase H asks when a second party needs evidence that survives replacement
of the local database. First demonstrate local TRACE verification and a
specific need for an independent witness, such as two separately operated
RSS installations comparing the same approved export. Keep policy, consent,
private records and the ability to work offline under local control.

Compare the same batch of local records across these alternatives:

| Candidate | Question for the comparison |
| --- | --- |
| Local signed checkpoint retained independently | Can an operator-controlled copy on a second system meet the requirement? Who controls that copy and how is its freshness established? |
| Independent timestamp service | Can a timestamp receipt establish existence by a given time at acceptable cost and with adequate long-term verification? |
| [Hedera Consensus Service](https://hedera.com/service/consensus-service/) | Does consensus ordering of submitted checkpoints add value across operators? Which evidence must be retained to verify the order later? |
| [XRPL transaction memo](https://xrpl.org/docs/references/protocol/transactions/common-fields) | Can a compact commitment in a validated transaction meet the same requirement? What payment, account linkage and permanent metadata would it entail? |

For a future offline comparison, retain a versioned local record of the
batch boundary, event count, TRACE head, verification rules and receipt.
Consider publishing only a commitment to that record. Exclude raw requests,
prompts, replies, consent records, personal identifiers and private keys.
Assess whether submission timing, account linkage or predictable inputs
could still reveal private activity. Compare cost per batch, confirmation
delay, retention, verification without the original provider and recovery
after an outage. Show pending and confirmed checkpoints separately.

A verifier should distinguish an intact history through the checkpoint, an
older restored copy, a later unconfirmed interval and unavailable evidence.
An independent receipt can support a claim about when a commitment existed.
It cannot establish that every event was logged, that its contents were true
or that the user authorized an action. Report the least complex adequate
option, including continued local operation. No network has been selected.

## Retained Operator and Advisor Detail

- The internal-advisor contract in [Known Alignment Gaps](#known-alignment-gaps)
  must retain typed evidence, concern kind, severity, proposed response class
  (`SERVE` / `NARROW` / `ESCALATE` / `HALT`), source-advisor attribution, packet
  hash, explicit authority set to none, and TRACE-recorded invocation/output.
  Define this packet before advisor execution; neither advice nor agentic loops
  permit mutation, tool use, or side effects without the action-plane boundary.
- Proposed operator surfaces retain amendment queues, ratification previews,
  drift indicators, cold-verifier reports, consent-source views, and
  recovery/bypass receipts. Existing amendment detail and the
  [canon-export proposal](proposals/PACT_CANON_EXPORT_AND_AMENDMENT_WORKFLOW.md)
  own the richer reports and separate Genesis-aware Section 0 path; no UI is
  claimed built by this inventory.
- Keep the [30/60/90-minute reviewer path](demo/DEMO_HANDOFF.md#306090-minute-reviewer-path)
  focused on governed retrieval, refusal, isolation, recovery, cold verification,
  and artifact inspection. Maintain the [external vocabulary map](EXTERNAL_MAP.md)
  and [NIST AI RMF map](NIST_AI_RMF_MAPPING.md) as reviewer aids, not certification
  or production-compliance claims; product language must not outrun kernel proof.
- Existing [sigil migration detail](proposals/SIGIL_SET_PROPOSAL.md#migration-map)
  and [Runtime Obligation Ledger fields](proposals/THREE_WINDOW_GOVERNANCE_MODEL.md#runtime-obligation-ledger)
  remain their proposal owners' responsibility rather than repeated designs here.

## Retained Deployment and Proof Detail

- Linux is the first cross-OS CI target: canonical acceptance, public hygiene,
  reverse Pact-code-map freshness, cold verification, file-write paths, and
  guarded canon export must each be exercised before portability claims expand.
  [Testing guidance](TESTING.md#future-cross-os-proof) owns command selection and
  OS-sensitive paths, newline/hash behavior, WAL/locks, replacement, subprocesses,
  and encoding. Android remains an adapter/action-surface testbed, not a kernel
  port; macOS proof follows Windows/Linux rather than being assumed.
- Retain runner JSON verdict export for independent tooling/CI cross-checks and
  pre-commit/CI hooks for baseline sync, claim-matrix drift, and Pact-reference
  extraction once those commands are stable. These are future proof surfaces,
  not permission to execute generators during a documentation pass.
- Live-adapter usefulness evaluation is separate from deterministic governance
  proof: score answers against expected PAV evidence markers while preserving
  refusal and isolation boundaries. A constrained model can still under-answer;
  neither fluent fallback nor one safe demo proves production answer quality.

### Local API load and audit capacity

Start from one local process with SQLite and TRACE. Define the expected
request sizes, sustained arrival rate and burst length for one actual API
workflow. Measure completed requests per second, queue depth, median and
95th-percentile latency, audit writes per request, storage growth and time
to verify the resulting history offline. Record the machine, workload and
sample size. No capacity figure has been established here.

Compare idle, steady, burst and recovery periods. Account for accepted,
delayed and refused work and reconcile each outcome with local audit evidence.
Identify the limiting stage before considering bounded queues, backpressure,
additional workers or partitioning. Recheck ordering and completeness before
claiming any gain beyond the current single-process boundary. Evaluate
checkpoint batching separately, including the time since the last independent
receipt. A witness outage must be visible without implying local history
has gained independent confirmation.

## Version Watch

The version labels below are retained legacy inventory, not scheduling; use [ROADMAP's Current Build Thread](../ROADMAP.md#current-build-thread) and its current Genesis/version-deferred posture for disposition.

Before v0.1.1:
- The S0-S2 pre-tag mechanical OATH/RUNE gaps listed in `ROADMAP.md` are closed; keep future work version-sensitive rather than silently amending the Pact.
- Section 3 execution-intent hardening is closed in code: HIGH_RISK precedence is proven, payload hashes are re-verified during validation, and far-future TTLs are rejected on externally constructed intents.
- CLOSED: Section 0 §0.8.4 round-trip coverage is proven for the current reference persistence path. Keep future lifecycle auto-save semantics explicit if TECTON changes from explicit `save_to(...)` to automatic persistence.
- Carry Section 4's output-boundary rule into future API/operator/connector work before adding raw hub-returning public surfaces.
- Decide whether LEDGER brainstorming belongs in SCOPE as a first-class envelope field or remains a PAV-builder-only expert mode.
- Keep the Section 5 permission map current as fields move from declared metadata to enforced behavior.
- CLOSED: non-positive or malformed container rate limits are rejected at creation/mutation boundaries and invalid legacy persisted values sanitize visibly on restore.
- CLOSED: WARD protected-field hook tests now cover alteration, injection, and removal.
- CLOSED at OATH API boundary: consent-source reporting exists through structured `check(detailed=True)`; decide later whether runtime responses and TRACE should surface that source.
- Keep Section 6 audit/export claims split between internal consistency, cold export, and future external recomputability.
- Decide whether `UNTRUSTED_IMPORT` round-trip needs a dedicated global/container restore test beyond the current persistence-row proof.
- Keep production-mode behavior in the generated or evidence docs if more flags join the one-switch posture.
- CLOSED: amendment persistence landed before any substantial Pact v0.1.1 amendment ceremony. Keep future enhancements aligned with the proven SEAL ceremony ordering: TRACE emission first, durable proposal/history write second, in-memory mutation last.
- CLOSED: section-version versus project-version model is decided and documented in `docs/VERSIONING.md`; keep future amendment work aligned with Section 0.10.4 rather than encoding Pact changes in `-rc.N`.
- Add a future structured amendment preview/report API as the substrate for a TECTON amendment UI.
- Design the T-0 recovery/lock-out posture before adding cryptographic identity gates: keys should attest authority, not become the only way the sovereign operator can recover the system.
- Add or schedule full-Pact integrity checks and pre-commit/CI drift gates; reverse Pact-reference extraction now exists as generated local tooling.
- Preserve the vocabulary rule: keep "seat" as the authority-surface term, prefer operational/constitutional seat classes over broad Council language, and translate formal Pact language for external readers.
- Before any v0.1.1 amendment ceremony, review `docs/proposals/V0_1_1_AMENDMENT_PLAN.md` so the long candidate list is handled deliberately rather than edited from memory.
- Before extending canon-to-file export, review `docs/proposals/PACT_CANON_EXPORT_AND_AMENDMENT_WORKFLOW.md` so richer Section 1-7 operator reporting and the separate Section 0 Genesis path stay distinct.
- Before expanding public before/during/after language, review `docs/proposals/THREE_WINDOW_GOVERNANCE_MODEL.md` so stream-boundary claims do not become hidden-reasoning claims.
- CLOSED: SCOPE/RUNE now expose WARD-compatible `status()` and `handle(task)` adapters while remaining direct law services on the runtime request path.
- Add or schedule tests for WARD hook protected-field coverage and RUNE confidence/edge-token behavior.
- Keep this file aligned with any new tests that prove additional Pact clauses.
- Do not expand README or release claims beyond `docs/claim_matrix.md` and the current acceptance runner.

Before v0.2.0:
- Revisit whether Pact wording should be updated after the kernel has mechanical T-0 identity gates, stronger connector boundaries, and a more mature external anchoring posture.
- Enumerate which T-0 powers have mechanical gates, which are still convention-bound, and which require external trust anchoring.
- Decide whether an internal advisor layer belongs in v0.2.0: structured, auditable, non-authoritative modules that translate external model analysis into governed packets for operator review, reduce false-positive halts through graduated response, and keep assessment separate from authorization.
- Add agent terminology to the future tier model: agentic loops and tool access remain Tier 3, and agency is not authorization.
- Treat Pact text changes as a deliberate version step, not as routine documentation cleanup.

## Rule

The Pact states the law. The kernel proves what is currently enforced. This document tracks the distance between those two without pretending the distance is zero.
