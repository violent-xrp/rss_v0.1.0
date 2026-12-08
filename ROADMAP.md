# RSS — Roadmap

_Licensed under AGPLv3; see `LICENSE/LICENSE_INDEX.md`._

ROADMAP is the rolling work queue for Rose Sigil Systems: project structure,
the kernel, development and repository-lane work, and the website.
It selects work and records disposition; linked owners hold technical detail.
The current line is treated as Genesis. The next version decision is deferred,
not inferred from an old phase label or a local tag.

[Sigil Crucible](docs/SIGIL_CRUCIBLE.md) names the development mechanism and routes
BUILD documents to their existing owners. Workstream labels distinguish Crucible
development, recovery, repository-lane operations and method handoffs; existing
BUILD IDs and detail owners remain stable; the queue below records human-selected
priority and disposition. Tests are proof
of the work they support, not another implementation queue.

## Active Work

### Current Build Thread

KERNEL-02 and DOCS-03 are locally checkpointed after independent review and human disposition.
DOCS-04 separation is closed at the local checkpoint by human disposition.
On 2026-12-07 the human accepted the first attended GK round trip and
lifted the BUILD-12 hold. The [rolling queue](#build-12-rolling-queue)
build uses the table below as its only priority order. Connection work
remains available for follow-up. This disposition does not close either
parent. The later [bounded acceptance](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-12-07-initial-rolling-queue)
covers the initial BUILD-12.1 and BUILD-12.2 candidate only. N1 remains paused.
After operational acceptance, BUILD-05 readiness and BUILD-06 Main promotion
come first, ahead of optional enhancements. This order grants no Git authority.

The correction sequence remains Slice A public/evidence admission, then Slice B
receipts/dependencies, then Slice C candidate context and phone usability, within
existing BUILD IDs and owners. On 2026-10-06 the human accepted the bounded frozen
Slice A and separate hooks planning documentation; the
[disposition](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-10-06-build-12-slice-a-and-hooks-planning-disposition)
retains unreconciled Design findings and advisories. Slice B Build was authorized on 2026-10-07 against its reviewed Design; the
implementation candidate requires independent review and human disposition.
Whole BUILD-12 acceptance remains pending.
Slice C and test-suite separation retain separate scopes.
The planned Main/SITE break follows completion of BUILD-06: one bounded
SITE-01 slice, then return to BUILD-07 after acceptance or explicit deferral.
Queue rows schedule work only; no implementation, host change or Git operation
is authorized by a queue row.
Each slice needs bounded proof, cross-family review relayed through the human
controller, and disposition before advancing. Remaining kernel work is retained
after that sequence. Report new safety blockers first; finding reviews do not
accept a corrective implementation or a new execution-boundary design.

<!-- crucible:steps-required -->
<!-- crucible:queue-summary:start -->
Current slice: BUILD-12.
Pending row order: BUILD-12 → BUILD-15 → BUILD-20 → BUILD-14 → BUILD-16 → BUILD-24 → BUILD-25 → BUILD-23 → BUILD-05 → BUILD-06 → BUILD-09 → BUILD-10 → BUILD-11 → BUILD-03 → BUILD-02 → SITE-01 → BUILD-07 → BUILD-08 → KERNEL-03 → KERNEL-04 → KERNEL-05 → KERNEL-06.
Order schedules work; each row's dependencies and authorization limits remain binding.
<!-- crucible:queue-summary:end -->

| Workstream | Task ID | Work | State | Evidence | Next action | Detail owner |
| --- | --- | --- | --- | --- | --- | --- |
| Crucible | BUILD-12 | Rolling work queue and stable IDs | active | unreviewed | Verify [queue corrections](#build-12-rolling-queue) after initial slice acceptance, then define the BUILD-12.3 step record. Review scoped receipts and dependencies separately before live migration. | [Rolling queue](#build-12-rolling-queue), [Slice B implementation](docs/SIGIL_CRUCIBLE.md#slice-b-receipt-and-dependency-correction-implementation), [reviewed Design](docs/SIGIL_CRUCIBLE.md#slice-b-receipt-and-dependency-correction-design), [prior disposition](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-10-06-build-12-slice-a-and-hooks-planning-disposition), [commands and effects](docs/TESTING.md#sigil-crucible-workflow-editor) |
| Crucible | BUILD-15 | Peer notes and batch pickup | paused | unreviewed | Retain the verified frozen return route. Review remaining pause and invalid-receipt limitations. Retain peer notes, batch pickup and exact return proof. Preserve the deployed review Desk. | [Operational scope](docs/SIGIL_CRUCIBLE.md#operational-control-board) |
| Crucible | BUILD-20 | Project conversation destinations | paused | unreviewed | Retain attended Project RSS cues in the shared direct GK chat and automatic returns via the RSS mailbox. Verify additional destinations individually. | [Operational scope](docs/SIGIL_CRUCIBLE.md#operational-control-board) |
| Crucible | BUILD-14 | Control board and local worker | paused | unreviewed | C through E. Reuse inbox windows, supervise restart, expose lane controls and isolate local chat from assignments. | [Operational scope](docs/SIGIL_CRUCIBLE.md#operational-control-board) |
| Crucible | BUILD-16 | Project profiles and concurrency | paused | unreviewed | Bind participants, inboxes, task limits and destinations to their own project. | [Operational scope](docs/SIGIL_CRUCIBLE.md#operational-control-board) |
| Crucible | BUILD-24 | Operating postures and assignment modes | paused | unreviewed | Keep stable identities, project permissions and task-specific ownership separate. | [Operational scope](docs/SIGIL_CRUCIBLE.md#operational-control-board) |
| Crucible | BUILD-25 | Temporary worktree lifecycle | paused | unreviewed | Track assignment, base, return branch, verification, retention and supervised cleanup. Protect permanent lanes. | [Operational scope](docs/SIGIL_CRUCIBLE.md#operational-control-board) |
| Crucible | BUILD-23 | Retain RSS kernel tools | paused | unreviewed | Check existing RSS workbench access with every model disconnected before operational disposition. | [Operational scope](docs/SIGIL_CRUCIBLE.md#operational-control-board) |
| Repository lanes | BUILD-05 | Roots promotion readiness | blocked | unreviewed | Supplied reviews support the bounded candidate; reconcile review provenance, close and review demo exit-status and command-documentation findings, then obtain module-target disposition before BUILD-06. Local Main ancestry verified on 2026-09-21: main (`28f2346`) is an ancestor of Roots (`0dc3970`) with no Main-only commits; re-verify immediately before promotion. | [Promotion loop](docs/BUILD_DISCIPLINE.md#promotion-and-reconciliation-loop), [readiness receipt](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-12-build-05-promotion-readiness-candidate), [script findings](docs/TESTING.md#build-05-script-evidence-findings), [current target](docs/roadmap/COVERAGE_TRACKER.md#current-targets) |
| Repository lanes | BUILD-06 | Main promotion, push and Roots reconciliation | paused | unreviewed | After BUILD-05 acceptance and exact Git approval, merge into Main, gate the result and push Main; reconcile Main back into Roots, gate and push Roots. Record the pushed revisions, then select the bounded SITE-01 slice. No tag. | [Promotion loop](docs/BUILD_DISCIPLINE.md#promotion-and-reconciliation-loop) |
| Crucible | BUILD-09 | Context builder: bounded, source-cited packets for humans and LLMs | paused | unreviewed | Resume after BUILD-12 disposition: review the existing implemented candidate and its bounded fixture/browser evidence; assess compact, copyable task context through the shared UI/CLI for remote workflows. Independent review and human disposition remain pending; token savings are unmeasured. | [Context builder contract](docs/SIGIL_CRUCIBLE.md#build-09-context-builder), [read/assembly contract](docs/TESTING.md#sigil-crucible-focused-context) |
| Crucible | BUILD-10 | Precise reader: document sections, Python definitions and line ranges | paused | unreviewed | Next after BUILD-09 disposition: review the existing reader candidate, selector/refusal behavior, provenance and navigation through a small remote-desktop viewport. Reading must not import or execute source. | [Precise reader contract](docs/SIGIL_CRUCIBLE.md#build-10-precise-reader), [read bounds](docs/TESTING.md#sigil-crucible-focused-context) |
| Crucible | BUILD-11 | Source comparison: changed hashes and explicit context omissions | paused | unreviewed | Next after BUILD-10 disposition: review the existing comparison candidate, stale-source refusal and visible clipping/omission counts. Compare supplied source hashes; preserve the distinction from authenticated history, content diffs and completion evidence. | [Source comparison contract](docs/SIGIL_CRUCIBLE.md#build-11-source-comparison), [comparison bounds](docs/TESTING.md#sigil-crucible-focused-context) |
| Project | DOCS-04 | RSS Architecture: named components and boundary reconciliation | closed | checkpointed | Closed by human disposition on 2026-09-28 at `63482eaa` for the completed separation mandate; retain the [follow-ups and limits](docs/SIGIL_CRUCIBLE.md#retained-follow-ups-and-exclusions). See the [closure receipt](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-28-docs-04-bounded-separation-closure). Resume selection of the bounded BUILD-03 remainder; no new implementation or promotion is authorized. | [Architecture map routes](docs/PROJECT_CONTROL_SURFACE.md#named-architecture-map-reconciliation), [separation design](docs/SIGIL_CRUCIBLE.md#docs-04-kernel-and-crucible-separation-design), [demo/reference boundary](docs/SIGIL_CRUCIBLE.md#docs-04-demo-reference-dependency-design), [implementation](docs/SIGIL_CRUCIBLE.md#docs-04-demo-reference-dependency-implementation), [execution](docs/TESTING.md#docs-04-demo-reference-dependency-execution), [current separation mandate](docs/SIGIL_CRUCIBLE.md#docs-04-separation-outcomes-and-proof-migration) S1 landing authority: `rss-docs04-s1-harness-purity-GK-cleanup-n1n4-5ea708c9`; receipt [2026-09-18 DOCS-04 S1](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-18-docs-04-s1-harness-purity-local-checkpoint). |
| Crucible | BUILD-03 | Sigil Crucible: script accountability and enforced execution boundaries | paused | checkpointed | Resume after BUILD-09, BUILD-10 and BUILD-11 receive disposition. Those application capabilities now have distinct queue rows; BUILD-03 retains its wider script-accountability and execution-boundary obligations. Future additions remain in the [capability inventory](docs/SIGIL_CRUCIBLE.md#build-03-focused-context-and-capability-inventory) until selected here. The human added [lifecycle hooks alongside Markdown/Taproot](docs/SIGIL_CRUCIBLE.md#build-03-lifecycle-hooks-candidate) as a bounded Design backlog item: shared manual operations with event adapters, after the selected Crucible correction/context reviews; no activation or held execution is authorized. E2 ownership is locally checkpointed at `a5d50a01`. The human ratified the [bounded execution design](docs/SIGIL_CRUCIBLE.md#build-03-e2-bounded-execution-design) and authorized L2 Build with P1-P3. The [L2 implementation](docs/SIGIL_CRUCIBLE.md#build-03-e2-bounded-execution-implementation) has passed independent production-helper and bounded M1-M4 runtime review; [clone-only execution evidence](docs/TESTING.md#clone-only-m1-m4-runtime-evidence) is reconciled. L2 remains uncheckpointed and whole-L2 acceptance is pending. The human selected the [local Sigil Crucible workbench](docs/TESTING.md#sigil-crucible-workbench): Git/worktree observation, script/proof navigation, notes, Pact mirror and existing evidence/backup access. UI and saved-receipt inspection are now in scope; website refresh remains separate. Validate the bounded candidate outside Roots, followed by independent review; executable dispatch remains a later slice. Preserve the L2 completion debt: complete verified pre-Roots backup and separately authorized canonical gates/owner-generated refresh, followed by whole-L2 review and human disposition before a local checkpoint decision. E3, Status stderr/JSON parsing, BUILD-02 recovery and four deferred parser abbreviation policies remain separate; Main/Lab remain deferred. | [Sigil Crucible](docs/SIGIL_CRUCIBLE.md#build-03-agreements), [map scope](docs/SIGIL_CRUCIBLE.md#project-context-and-map-scope), [static map](docs/SIGIL_CRUCIBLE.md#build-03-static-map), [retained remainder](docs/TESTING.md#build-03-bounded-remainder-proposal), [documentation checkpoint](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-14-build-03-sigil-crucible-documentation-local-checkpoint), [input candidate](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-15-build-03-same-checkout-input-candidate), [input identities](docs/SIGIL_CRUCIBLE.md#build-03-identity-upkeep--standalone-input-proofs), [proof support](docs/SIGIL_CRUCIBLE.md#build-03-independent-proof-support-candidate), [status caller contract](docs/TESTING.md#build-03-reverse-map-status-classification), [caller identities](docs/SIGIL_CRUCIBLE.md#build-03-project-status-caller-identities) |
| Recovery | BUILD-02 | Owned temporary-file lifecycle and failure recovery | paused | unreviewed | Review owned output, interruption, cleanup-failure and preservation/recovery proofs. Legacy removal requires separate approval; whole-computer recovery is outside this task. | [Testing findings](docs/TESTING.md#build-system-findings) |
| Website | SITE-01 | Website refresh, provenance and milestone upkeep | blocked | unreviewed | HOLD until BUILD-06 completes the approved Main push and Roots reconciliation. Then select one bounded website refresh slice with explicit approval; after independent review and human acceptance, or explicit deferral, resume at BUILD-07. Further SITE work and publication require separate disposition. | Private SITE detail via local routing; [public output](docs/index.html) |
| Repository lanes | BUILD-07 | Preservation-first Lab baseline refresh | paused | unreviewed | After the bounded SITE-01 slice is accepted or explicitly deferred, verify recoverable preservation of unique Lab history, dirty/untracked work and needed ignored context before any replacement; review dispositions, then refresh shared baseline/instructions with approval. Keep experiments and Lab rules distinct; no blind reset or wholesale Lab promotion. | [Lane boundaries](docs/BUILD_DISCIPLINE.md#three-trees-one-direction-of-trust) |
| Method handoff | BUILD-08 | Separate Taproot review handoff | paused | unreviewed | After BUILD-07, route pending method changes into a separate Taproot review/disposition. This row tracks handoff only; candidate detail and acceptance stay in Taproot, without inheriting the kernel roadmap. | [Method ownership](docs/PROJECT_CONTROL_SURFACE.md#supporting-evidence-and-session-state) |
| Kernel | KERNEL-03 | Atomic Safe-Stop entry | paused | unreviewed | Specify halt/receipt failure outcomes and restart proof before implementation. | [Entry finding](docs/KERNEL_FINDINGS.md#atomic-safe-stop-entry) |
| Kernel | KERNEL-04 | OATH duration enforcement and coercion semantics | paused | unreviewed | Decide expiry semantics and restoration obligations; keep coercion-warning semantics distinct. | [Consent finding](docs/KERNEL_FINDINGS.md#oath-consent-duration-and-coercion-semantics) |
| Kernel | KERNEL-05 | Seat load-bearing audit | paused | unreviewed | Map each seat's unique invariant to active callers and behavioral proof; decide unused-route disposition. | [Seat audit](docs/KERNEL_FINDINGS.md#seat-load-bearing-audit) |
| Kernel | KERNEL-06 | Identity and propagation cluster | paused | unreviewed | Scope caller authentication, actor/request binding, and wrapper/worker propagation separately; recovery design precedes keys. | [Ingress](docs/KERNEL_FINDINGS.md#caller-identity-and-ingress-boundary), [worker context](docs/KERNEL_FINDINGS.md#thread-and-worker-context-propagation), [recovery](docs/KERNEL_FINDINGS.md#t-0-recovery-and-lock-out-before-keys) |

DOCS-04 is project-wide work. The human controller's latest separation priority
supersedes the 2026-09-14 placement after BUILD-08. That separation is now closed;
the 2026-10-05 human priority originally placed BUILD-09, BUILD-10 and BUILD-11
ahead of the retained resume sequence, followed by selection of BUILD-12.
The table and its derived summary hold current order; dated selections are history.
This is a scheduling
decision, not a claim that every BUILD-03 correction technically requires a
complete architecture map. The later 2026-09-17 human direction permits necessary
structural and proof changes through the current DOCS-04 migration design;
queue placement itself remains scheduling, not implementation evidence.

State and Evidence are independent. State is `active` (work underway), `paused`
(deferred by decision, resumable when chosen), `blocked` (awaiting an external
condition or approval), or `closed` (scoped work complete with disposition).
Evidence describes this implementation slice: `unreviewed`, `reviewed`
(independently accepted), `checkpointed` (committed), or `landed` (integrated into
the approved destination). Finding/design review is not implementation review.
Checkpointed does not mean pushed, promoted, or released; landed is not a tag.
Closed/checkpointed work can still owe full-gate acceptance: see Release Boundary.

BUILD-03's five condition labels belong to the same documentation/map candidate;
they are not separate implementation slices or a change to other queue rows.

| Label | Accepted agreement | Current evidence and next review |
| --- | --- | --- |
| BUILD-03-A | [Stable repository and proof contract](docs/SIGIL_CRUCIBLE.md#build-03-a--stable-repository-and-proof-contract) | Historical mapping/checkpoint evidence: repository, command, paths, registration and totals were preserved and independently checked. For future separation, the human amended the preservation constraint on 2026-09-17: necessary structural/proof changes and new measured totals follow the [proof-migration contract](docs/SIGIL_CRUCIBLE.md#docs-04-separation-outcomes-and-proof-migration). This amendment is documentation, not a new execution result. |
| BUILD-03-B | [Complete dated baseline](docs/SIGIL_CRUCIBLE.md#build-03-b--complete-dated-baseline) | Complete file inventory retained unchanged. Its scope and ownership wording is dated; the new owner remains a declared candidate supplement. |
| BUILD-03-C | [Role, proof subject, effects and authority](docs/SIGIL_CRUCIBLE.md#build-03-c--role-proof-subject-effects-and-authority) | Mixed-unit map remains provisional. Separate required-authority and observed-enforcement columns were independently checked in the F1-F6 correction; unassessed requirements stay explicit. |
| BUILD-03-D | [Registration by name](docs/SIGIL_CRUCIBLE.md#build-03-d--registration-by-name) | Historical static membership: all 181 entries were independently reconciled by qualified name, with unique definitions and no omissions or duplicates. This is static membership evidence; no acceptance rerun. |
| BUILD-03-E | [Dependencies before moves](docs/SIGIL_CRUCIBLE.md#build-03-e--dependencies-before-moves) | Key caller/path edges independently checked, including the runtime's shared cold verifier. Interpretations remain provisional; no move or code slice selected. |

#### Declared Crucible dependencies

This partial structured assessment mirrors the current scheduling chain.
It does not replace unconverted technical obligations or authorize execution.
`disposition_recorded` includes acceptance, requested changes or explicit deferral;
it says a scheduling decision exists, not that the prerequisite passed. Other
tasks remain unassessed. The shared checker also reads held-action limits and
current receipt hashes. See the [contract](docs/SIGIL_CRUCIBLE.md#structured-decision-and-dependency-contract).

<!-- crucible:dependencies:start -->
```json
{
  "schema_version": 1,
  "assessed_tasks": ["BUILD-12", "BUILD-09", "BUILD-10", "BUILD-11", "BUILD-03"],
  "edges": [
    {"task": "BUILD-09", "kind": "sequence", "requires": "BUILD-12", "condition": "disposition_recorded", "reason": "Resume after the selected editor receives explicit disposition; this does not authorize new implementation."},
    {"task": "BUILD-10", "kind": "sequence", "requires": "BUILD-09", "condition": "disposition_recorded", "reason": "Preserve the human-selected context-builder then precise-reader order."},
    {"task": "BUILD-11", "kind": "sequence", "requires": "BUILD-10", "condition": "disposition_recorded", "reason": "Preserve the precise-reader then source-comparison order."},
    {"task": "BUILD-03", "kind": "sequence", "requires": "BUILD-09", "condition": "disposition_recorded", "reason": "Retain the stated context-capability dispositions before resuming wider BUILD-03."},
    {"task": "BUILD-03", "kind": "sequence", "requires": "BUILD-10", "condition": "disposition_recorded", "reason": "Retain the precise-reader disposition before resuming wider BUILD-03."},
    {"task": "BUILD-03", "kind": "sequence", "requires": "BUILD-11", "condition": "disposition_recorded", "reason": "Retain comparison disposition; L2 runtime/generator/checkpoint holds remain separate."}
  ]
}
```
<!-- crucible:dependencies:end -->

Queue upkeep:

- Record each verified finding once with Task ID, workstream, state, evidence,
  next action, and detail link. Keep one implementation slice active.
- Workstream is the primary goal, not the edited files: `Project` for project-wide
  reconciliation, `Kernel`, `Build system`, or `Website`, never bare `Build`.
  The Build posture is unchanged. Task IDs are references, not filenames;
  `PACT-nn` is reserved within Kernel. No phase or existing ID is renumbered.
- Insert new rows above the resume point unless the human controller directs
  otherwise. Insertion records priority, not implementation authority.
- Reprioritize by moving existing rows, not renumbering IDs or making a new list.
  Add a row only for distinct work; update affected dependencies in Next action.
  A new finding does not automatically reorder unrelated work or reopen closed work.
- Link closure evidence before removing a completed row. Exact session/tree
  state belongs in the ignored handoff, not another backlog.
- The table is read-whole. If it exceeds one screen or needs filtering (~20 rows),
  first archive closed rows and route deferred rows to the inventory. Only if
  still necessary, generate a view from this queue; no authoritative spreadsheet.
- Merge documents answering the same question; keep different questions separate.
  Follow the [per-pass update ceiling](docs/PROJECT_CONTROL_SURFACE.md#per-pass-update-ceiling).

Runtime-data safety remains binding. Check the filesystem, not only Git:
default database/sidecar files are ignored. Launcher/baseline preflight refuses
existing entries. Priority never authorizes data deletion or unsafe commands.

## Current Snapshot

KERNEL-02 baseline reproduced during build and independent review, not re-measured
by the checkpoint. This does not discharge accumulated promotion-readiness obligations:

- Canonical acceptance: **184 test functions / 3073 assertions / 0 failures**
- Coverage: **92.7% statement coverage**
- Claim matrix: **181 claims / 181 tests / 125 Pact sections**
- Source package: **25 kernel modules**, plus the CLI entry point

The [Truth Register](TRUTH_REGISTER.md) owns capabilities and non-claims.
[Testing](docs/TESTING.md) owns commands and their mutation/cleanup limits;
[Coverage Tracker](docs/roadmap/COVERAGE_TRACKER.md) owns module measurements.
Deterministic adapter proof is not live-model usefulness or deployment proof.
Partial and historical observations do not replace the required release gates.

### Release Boundary

At the DOCS-02 base `0b4ca43`, local annotated tag `v0.1.0` points to
`3bde3c1`, an ancestor 62 commits before that base. Both `v0.1.0` and
`v0.1.0-rc.1` remain unchanged. This is local Git evidence only: no hosted-release
or remote-state assertion. Genesis is the current planning posture, with versioning
deferred under the [version-clock clarification](docs/VERSIONING.md).
It does not change Section 0's Genesis hash or bypass an amendment ceremony.

Completed rows have left the rolling queue, not the acceptance obligations.
They are checkpointed locally, not full-gate accepted, not merged to main, and
not released as this staging line:

- DOCS-01 — [queue/ownership receipt](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-09-docs-01-documentation-candidate).
- BUILD-04 — [authored-history protection receipt](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-10-build-04-archive-history-protection-candidate).
- KERNEL-01 — [bounded broker checkpoint](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-10-kernel-01-reviewed-local-checkpoint).
- BUILD-01 — [coverage-launcher checkpoint](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-10-build-01-reviewed-local-checkpoint).
- DOCS-02 — closed/checkpointed; [reviewed roadmap checkpoint](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-12-docs-02-reviewed-local-checkpoint).

Additional reviewed local checkpoint: KERNEL-02 is closed/checkpointed after
its bounded candidate gates and independent review; see the
[review disposition](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-12-kernel-02-reviewed-local-checkpoint).
It is not integrated into main or released and does not discharge BUILD-05.

DOCS-03 is closed/checkpointed after independent review and human disposition;
see its [review disposition](docs/roadmap/ACCEPTANCE_HISTORY.md#2026-09-12-docs-03-reviewed-local-checkpoint).
Its bounded index reconciliation does not discharge accumulated promotion,
demo, or cold-verifier obligations. BUILD-05 remains the readiness resume point
after the higher-priority design reviews in Current Build Thread.

Keep these stages distinct: local checkpoint records the candidate; reproduced
proof records particular executed checks; full-gate acceptance requires the
complete applicable gate set; main integration is a separate approved Git action;
a tagged release is a further deliberate version/release disposition.
A past tag does not certify later staging commits. Individual green runs do not
close the full-gate obligation. No promotion, retag, push, or release is authorized here.

Before the current line is promoted or released, obtain safe current acceptance,
coverage, claim-matrix/baseline, reverse-map, Project-Status and public-hygiene
evidence, plus the declared demo/reviewer handoff and cold-verifier evidence.
Preserve explicit non-claims and inspect main/staging content before integration.
The [build discipline](docs/BUILD_DISCIPLINE.md) owns that workflow.
Historical rc.1 exit criteria and measurements are retained in the
[Phase Ledger](docs/roadmap/PHASE_LEDGER.md#docs-02-historical-carry-forward).

## Planned / Deferred Inventory

Ordered by subject, not priority. This is not a second queue or a release
commitment. Existing phase/version names identify proposals and history, not
current scheduling. Selection happens only in Current Build Thread.
Each named survivor below retains distinct requirements; a topic merge is not
permission to drop one. The kernel remains the main work, even where its owner
is a design or testing document.

### Reserved proposal: DOCS-05

Retain this previously referenced ID for documentation follow-up. Scope
and scheduling remain deferred. Do not allocate it to new work.

### BUILD-12 rolling queue

The ordered parent table owns project priority. Child rows below break each
parent into steps. Their order within a parent is independent of their IDs.
Steps inherit the parent's dependency and review boundary. A step phase
records progress only. It cannot approve, release or close its parent.
Retain retired rows and IDs. Keep private relay contents outside this file.

If missing or malformed steps prevent the workbench from opening, preserve
the damaged file first. Compare the steps table and both boundary comments
with the most recent verified working copy. Restore only the damaged region,
reconcile newer and retired IDs against the last handoff, then check the
queue order, summary and IDs before resuming edits. Do not delete the
steps-required marker or replace the entire roadmap with an older copy.

<!-- crucible:steps:start -->
| Step ID | Phase | Owner | Requirement | Acceptance check |
| --- | --- | --- | --- | --- |
| BUILD-12.1 | verification | CX | Use a project namespace and permanent parent and child IDs. Allocate once, retain retired IDs and aliases, and keep display rank separate. | Reorder, rename and archive a child. Its links still resolve. Refuse duplicate IDs, missing parents and cycles. |
| BUILD-12.2 | verification | CX | Read and edit the same ordered rows from the workbench. Preview changes against the file digest, reject stale writes, show the diff and derive the summary. | Two sessions start together. One saves, the other must reload. Reopening offline gives the same order in Markdown and the UI. |
| BUILD-12.3 | proposed | — | Give each step one record with scope, owner, reviewer, dependencies, hold reason, next action, return branch, candidate hashes and source links. | Opening one ID answers what, who, why blocked, where the work returns and what is next without reading the full project. |
| BUILD-12.4 | proposed | — | Separate proposed, ready, building, verification, independent review, corrections, human acceptance and completion. Track pauses, blockers, deployment and release independently. | A passed test, a relay acknowledgement or a reviewer verdict alone cannot clear a hold, accept, deploy or close work. |
| BUILD-12.5 | proposed | — | Link notes, requests, replies, findings, proofs and decisions by exact project, work ID and candidate. Promote a finding to a child deliberately and preserve its source. | A repeated note cannot duplicate work. A different candidate requires fresh review. Private message bodies stay external. |
| BUILD-12.6 | proposed | — | Keep one selected project priority. Allow bounded parallel assignments within it, each with a callsign, posture, owned paths, worktree and handback. | Two peers can work independently. Conflicting ownership is surfaced. No automatic merge or worktree deletion. |
| BUILD-12.7 | proposed | — | Derive Overview, Work Queue, Relay Board, Destinations, Evidence, Project Tools and History from the same records. Generate a bounded handoff per ID. | A fresh session sees current work, participants, blockers, pending decisions, completed work and next action. Kernel tools remain usable offline. |
| BUILD-12.8 | proposed | — | Bind each project to its own queue, tools, participants, inbox and evidence. Keep Markdown portable. Consider structured storage only with a reversible one-owner migration. | Switching projects cannot mix identical local IDs or routes. Export and reload preserve order, holds and history. |
<!-- crucible:steps:end -->

Use RSS and the permanent local ID together. The editor keeps a step in
its parent. Decisions, dependencies and mailbox requests still use the
parent ID. Cite the step in the scope when needed. BUILD-14 owns board presentation, BUILD-15
messaging, BUILD-20 destinations and BUILD-16 project separation. None
maintains a second priority list. After operational acceptance, retain
BUILD-05 readiness and BUILD-06 Main reconciliation ahead of optional work.

### Reserved proposal: BUILD-13

[Crucible activity ledger and GK relay access](docs/proposals/BUILD_13_ACTIVITY.md)
is a separate proposal. CR authorized S0 documentation and S1 on fixtures only.
Roots owns development and the operational Relay Desk supplies reference behavior.
The activity panel and further access changes remain separate proposals.

### Crucible relay board and devlog proposals

**Direction confirmed 2026-12-04.** Build Crucible first as the place to
develop and review the RSS kernel. Give the shared board, conversation
directory and relay controls a project profile from the start. Keep RSS
worktree rules, Pact, kernel scripts and proof requirements in the RSS
profile (BUILD-23). Another project should be able to use the board with
its own names, tracker and tools (BUILD-16). It may have no kernel at all.

The first useful demonstration is one real kernel review, such as the
KERNEL-03 broker question. From the RSS work item, open the candidate and
its recorded checks, choose the exact reviewer and return conversations
(BUILD-20/15), then follow the reply on the board (BUILD-14). Return to
the same evidence and record the human decision separately from the verdict.
Keep the existing local tools usable with every conversation disconnected.

The existing Workshop stays in service. BUILD-22 is an optional future
replacement decision after sustained use, feature comparison and a reversible
trial. Continued coexistence is acceptable. Neither migration nor support
for every provider is a prerequisite for using Crucible on RSS.

Reserved on 2026-12-03 for future selection. The aim is one reusable Crucible
workflow for offline, local and cloud models. Keep project settings and private
records separate. These proposals do not change the current order or grant
access to live routes, recording controls or the held editor.

| ID | Proposed outcome | What would demonstrate it |
| --- | --- | --- |
| BUILD-14 | **LLM and relay board.** Show incoming and outgoing work by participant, work ID and thread. Surface last activity, elapsed time, holds and decisions waiting on the human. Link to the queue, whiteboard, usage, tests and running processes as evidence becomes available. | Follow one request and its reply on the same screen. Identify who has the next action and the last confirmed event. Missing or stale evidence stays visible. Viewing the board sends and acknowledges nothing. |
| BUILD-15 | **Relay delivery and return.** Use the local mailbox for requests and replies. Support pinned local or IDE cues, manual pickup offline and an optional webhook wake for a remote participant. Show route state and pause controls. | Trace one review to the intended thread and its bound reply back to the originating thread. Distinguish queued, endpoint response, confirmed arrival, pickup, acknowledgement and reply. A failed or uncertain route stays visible without a duplicate send. |
| BUILD-16 | **Reusable project profiles and parallel sessions.** Bind each board, participant, mailbox, thread, window and recording destination to a project. Support one project alone or two projects using the same applications on separate displays. | With two copies of each client open, change focus, move windows and close one. Each board keeps its own mail and activity. Ambiguous destinations hold. A second project can use the same workflow by changing its profile. |
| BUILD-17 | **OBS recording director.** Offer board, participant and side-by-side scenes with manual control. Show recording status separately from automatic scene selection. Follow confirmed delivery or pickup and respect pause. | Start with automatic switching off. A queued request leaves the scene unchanged. Overlap, a missing window or a second project never selects an unrelated window. Use the verified project board or suspend capture if no safe scene is available. Apply the recording checks below. |
| BUILD-18 | **Devlog review and cuts.** Index recorded segments by work ID, relay and participant. Preview quiet ranges and highlights, preserve raw recordings and create a separate cut on request. | Review a quiet stretch, a decision and a handoff against the timeline. Keep useful pauses, verify the joins and check private details before sharing. The source stays unchanged. Apply the cut checks below. |

#### Recording and cut checks

- **BUILD-17.** Replay an observed dispatch, pickup, acknowledgement, continued
  work and matching reply. Interleave a reply for another request. Keep the
  first review open until a reply names its project and relay ID. Track
  overlapping reviews separately and return to the board when none remain.
  A missing end stays unknown. Record-only notes create no work interval.
  Keep the review verdict and human acceptance separate. Verify the active
  OBS mode, actual scene and recorded output, including file boundaries when
  splitting is enabled. Exercise a saved setting the active mode ignores.
- **BUILD-18.** Span each review from dispatch to its matching reply. Flag
  missing endpoints for manual review. Include footage with visible work
  and no relay events. Label activity unknown and preserve the raw file.
  Fail on media errors (FFmpeg `-xerror`) and test a truncated output even
  when the process exits zero. Compare every retained range's final frame
  with its source before and after publishing the separate cut. Report
  execution and validation separately. No deletion is in scope. Any future
  authorized cleanup must recheck the cut under lock or independently
  verify inactivity from the footage. Log silence never authorizes removal.

#### Conversation discovery and project routing

The Current Build Thread selects the operational subset of these proposals.
Recording, devlog cuts, universal discovery and Workshop retirement remain future work.

| ID | Proposed outcome | What would demonstrate it |
| --- | --- | --- |
| BUILD-20 | **Discover and organize existing conversations.** Each enabled local app or connected cloud account lists the threads it can expose. Show the app, account, workspace, title, stable ID and last observation where available. Support manual registration and show unsupported or stale sources explicitly. | Find two same-named conversations without reading message bodies. Keep both distinguishable after a rename. Separate discovery, ability to open, ability to cue a particular thread and ability to observe pickup. Discovery sends nothing. |
| BUILD-22 | **Conditional Workshop replacement.** Reuse the board, thread selection, relay history, usage, whiteboard, human decisions, activity, tests and recording across projects. Keep local trackers, procedures and scripts with their project. | Connect a small second project without copying the first project's tracker format. Compare the existing Workshop feature by feature, identify exceptions and demonstrate the required workflows and rollback before any retirement decision. |
| BUILD-23 | **Keep the RSS kernel workbench.** Group shared tools separately from project tools and scripts. Preserve the [local workbench](docs/SIGIL_CRUCIBLE.md#local-workbench) as an RSS workspace. | Open RSS with every model disconnected. Reach Kernel source, Building tools, Proofs & tests, Pact, Git lanes, evidence, notes, context, comparison and checks. Existing read and execution boundaries still apply. Another project needs none of these tools to connect. |

A project owns its callsign directory, board, mailbox and tracker connections.
One callsign can have several named conversations. Resolve a relay through the
project, callsign and selected conversation to an app, account and stable thread
ID. Pin the return conversation when posting. Preserve both selections in the
relay history even if the default later changes. Where only a shared inbox
or webhook is available, label its actual reach. Hold an exact-thread request
if its destination is ambiguous, stale or unavailable. Never guess from the
model, title, most recent chat or foreground window.

On the relay board (BUILD-14/15), show **To** and **Reply to** beside the
draft with the project, callsign and named thread. **Change destination**
opens saved conversations for that project and callsign. Show the app and
enough of the ID to distinguish duplicate names. Default to **This relay only**.
Offer **Make default** for future drafts in that project and direction.
Keep previous pins available to switch back without re-entering IDs.
Changing a selection never sends a cue or redirects a posted exchange.

Acceptance example: send a review to thread A, choose B for the next review
only and confirm the following draft still shows A. Make B the default,
switch windows and verify new drafts still show B. The first reply must
return to its original thread. Switch back to A using the saved route.

Crucible Home summarizes each project's last confirmed activity, unanswered
relays and human decisions. Opening a row leads to the owning project and
conversation. A project can start with just a board and registered threads.
Connect its existing tracker, tools and recording separately as needed.

[BUILD-13](#reserved-proposal-build-13) retains process evidence and mailbox access
decisions. The board can display that evidence with self-declared ownership.
Relay events alone cannot establish that a process is running, a reviewer has
approved a change or the human has accepted it.

### Kernel review follow-ups

Reserved for consideration on 2026-12-03. The [review index](docs/KERNEL_FINDINGS.md#kernel-review-index)
maps each note to its subject. The controller decides queue placement and implementation.

| Reserved ID | Question for a future decision | Review references |
| --- | --- | --- |
| KERNEL-08 | What must persist together across a restart for RUNE, Hub and TECTON changes? | KR1-02, KR2-01 |
| KERNEL-09 | How should RSS manage request lifetime, intent classification, output privacy, cost and model availability? | KR1-04, KR1-05a, KR1-05b, KR1-06, KR1-07a, KR1-07b |
| KERNEL-10 | What can an auditor establish from a privacy-preserving export, including history completeness? | KR2-04a, KR2-04b, KR2-06a |
| KERNEL-11 | Can one local tool demonstrate governed action from proposal through recorded outcome, including imported context? | KR1-A3, KR2-03, KR2-07 |

Existing work retains the broker refusal question (KERNEL-03, KR1-03),
seat responsibilities (KERNEL-05, KR1-A1, KR1-A2 and KR2-05), and authority and
caller identity (KERNEL-06, KR1-01, KR2-02 and KR2-06b). KERNEL-07 retains
cryptographic migration. Review references identify observations only.

#### KERNEL-12 — Plain engineering names for seats and systems

The naming direction was approved on 2026-12-05. Implementation stays deferred
with kernel work. Use KERNEL-05's caller and behavior audit to name each
component for what it actually does. Cover every seat and supporting system
across the quickstart, diagrams, Crucible kernel tools, diagnostics and code.
For example, introduce OATH as the consent ledger and TRACE as the audit log.
Describe a route as enforced only where a caller and a behavioral test show it.

Keep a two-way map between engineering names and historical Pact terms.
Inventory imports, public APIs, stored keys, audit events and verifier inputs
before renaming identifiers. Preserve compatibility or plan a separately
reviewed migration. Leave Pact text and historical evidence intact.

Acceptance requires a newcomer to trace one request through permission,
refusal and audit evidence without learning Pact vocabulary first. Verify
that old references still resolve and existing records still verify.

### Authority, Consent, and Recovery

- Caller authentication and actor/request authority binding:
  [ingress finding](docs/KERNEL_FINDINGS.md#caller-identity-and-ingress-boundary).
  Wrapper identity propagation and ASGI/worker/job/tool context are separate
  [dispatch obligations](docs/KERNEL_FINDINGS.md#thread-and-worker-context-propagation).
- Mechanical T-0 authority, subordinate operational credentials, and recovery
  before key dependence: [recovery finding](docs/KERNEL_FINDINGS.md#t-0-recovery-and-lock-out-before-keys).
  Seat/container reserved powers remain in [Pact alignment](docs/PACT_ALIGNMENT.md#known-alignment-gaps).
- Consent expiry versus metadata-only policy, coercion-warning semantics, and
  [dual-failure audit evidence](docs/KERNEL_FINDINGS.md#oath-audit-dual-failure-gap)
  remain distinct from current keyword flags and durable-mutation refusal.
- Lossless consent/Hub restoration, tuple uniqueness and broader state/TRACE
  coupling: [persistence detail](docs/PACT_ALIGNMENT.md#retained-persistence-and-authority-detail).
  Conditional parent/child consent inheritance belongs to [tenant detail](docs/PACT_ALIGNMENT.md#retained-tenant-and-seat-detail);
  runtime/TRACE consent-source exposure remains in [alignment gaps](docs/PACT_ALIGNMENT.md#known-alignment-gaps).

### Execution, Streams, and Context

- Universal runtime/tool-call broker enforcement, actor-bound leases and contained
  workers: [Action Plane](docs/ACTION_PLANE.md#lifecycle-boundary). The current
  local broker does not itself execute external effects.
- [Observable stream gate](docs/KERNEL_FINDINGS.md#observable-stream-enforcement)
  and [Runtime Obligation Ledger](docs/KERNEL_FINDINGS.md#runtime-obligation-ledger)
  retain before-release buffering, metering, interruption and continuing duties.
- Connector-IPI matrix is consolidated under
  [import/PAV requirements](docs/PACT_ALIGNMENT.md#retained-import-and-pav-detail):
  hidden/metadata payloads, structured authority spoofing, and poisoned/malformed/
  oversized shadow connectors stay distinct acceptance requirements.
- Structured PAV trust metadata/filters and least-context ceilings, plus CYCLE
  retry/burst/denied-action and execution/token/cost budgets, use that same
  detail owner. Live usefulness evaluation remains distinct from safety fixtures.

### Meaning, Seats, and Tenant Policy

- [RUNE scale/lifecycle](docs/KERNEL_FINDINGS.md#rune-registry-scale),
  [namespace/confidence policy](docs/KERNEL_FINDINGS.md#rune-pack-namespaces-and-synonym-confidence),
  and [Unicode/confusable handling](docs/KERNEL_FINDINGS.md#rune-unicode-and-confusable-normalization)
  are three findings, not one generic vocabulary task.
- Governed pack/version selection and tighten-only tenant/domain overlays:
  [tenant detail](docs/PACT_ALIGNMENT.md#retained-tenant-and-seat-detail).
  Tenant worlds may differ; the global Pact cannot be forked or loosened.
- Seat load-bearing proof, enforced-versus-declared permission mapping and WARD
  hook coverage for future fields remain in that owner and the seat finding.
  Genesis-path clarity and the execution placeholder's wire-or-retire decision
  belong to [persistence/authority detail](docs/PACT_ALIGNMENT.md#retained-persistence-and-authority-detail).

### Audit, Pact, and External Proof

- **KERNEL-07 (reserved, design only)** — Assess cryptographic agility and
  post-quantum cryptography (PQC) readiness across RSS. Start with the
  [migration assessment](docs/PACT_ALIGNMENT.md#cryptographic-migration-assessment).
  Return a recommendation to the controller before scheduling implementation.
- **KERNEL-10 / Phase H** — Revisit [independent audit checkpoints](docs/PACT_ALIGNMENT.md#independent-audit-checkpoints)
  when another operator needs to verify local history. Compare conventional
  timestamping, Hedera and XRPL. Keep KERNEL-07 responsible for key migration.
- Atomic Safe-Stop entry stays separate from proven atomic clearing.
  Full-Pact integrity and pre-seal checks, lossless persistence, and store-local
  purge limits remain [alignment work](docs/PACT_ALIGNMENT.md#retained-persistence-and-authority-detail).
- Signed exports, timestamps/off-box rollback detection, canonical privacy-safe
  payload material, independent recomputation, cross-machine cold proof,
  large-event characterization, and chain-version migration use the named survivor
  [external-proof detail](docs/PACT_ALIGNMENT.md#retained-external-proof-detail).
- Guarded Sections 1-7 canon export is built; Section 0 still requires re-anchoring
  and boot/tamper/recovery proof. Preserve the
  [canon-export proposal](docs/proposals/PACT_CANON_EXPORT_AND_AMENDMENT_WORKFLOW.md) and
  [amendment plan](docs/proposals/V0_1_1_AMENDMENT_PLAN.md): Option B's first
  ceremony stays Sections 1, 3, and 6, not a broad Section 0 rewrite.
- Reviewer identity/quorum, richer amendment diff/evidence, stale-base handling,
  ratification preview and post-ratification proof:
  [ceremony gaps](docs/PACT_ALIGNMENT.md#known-alignment-gaps).
  Pact splitting is deferred to the Section 7 ceremony; no Pact text changes here.
- Retain the ledger's low-priority verifier-return consistency and Hub collision
  behavior observations through [persistence detail](docs/PACT_ALIGNMENT.md#retained-persistence-and-authority-detail).

### Operator, Advisor, and Deployment Surfaces

- The [three-window proposal](docs/proposals/THREE_WINDOW_GOVERNANCE_MODEL.md)
  owns before/during/after boundaries; during means observable output, not thought.
- Tier 2.5 advisors remain non-authoritative, with typed evidence packets before
  implementation. Agency never grants authority. Graduated false-halt reduction,
  amendment/code-review advice and TECTON operator views remain
  [operator/advisor detail](docs/PACT_ALIGNMENT.md#retained-operator-and-advisor-detail).
- Sigil universality has one survivor, the [Sigil proposal](docs/proposals/SIGIL_SET_PROPOSAL.md);
  acceptance would require coordinated Section 0 re-anchor, references, presentation
  and proof, not a cosmetic swap.
- Cross-OS proof has one survivor,
  [Testing's cross-OS contract](docs/TESTING.md#future-cross-os-proof):
  Windows-local evidence is not Linux/Android/macOS proof. Linux comes first;
  Android is an adapter/action-surface testbed, not a kernel port.
- **KERNEL-09** — [Measure local API load](docs/PACT_ALIGNMENT.md#local-api-load-and-audit-capacity)
  before considering distributed processing. Keep the cost of external proof
  separate from the cost of processing requests.
- Multi-process/distributed audit throughput, runner JSON verdict/CI hooks, and
  proof-surface inventory remain [deployment detail](docs/PACT_ALIGNMENT.md#retained-deployment-and-proof-detail).
  These do not authorize BUILD-02/03 or change the single-process claim.
- Public vocabulary/maps, operator truth, 30/60/90 demo routes and honest artifacts
  remain [operator detail](docs/PACT_ALIGNMENT.md#retained-operator-and-advisor-detail).
  Governance integrity precedes demo quality; cosmetic/package reshuffles are not priorities.

## History, Detail, and Limits

[Phase Ledger](docs/roadmap/PHASE_LEDGER.md) preserves Phase A-H and later evidence.
Its old “Still open” lists are historical observations routed through the owners
above, not another work order. CLOSED-prefixed duplicate retirement is proposed
only; records remain preserved pending human approval.

[Acceptance History](docs/roadmap/ACCEPTANCE_HISTORY.md) owns dated receipts;
[Threat Model](THREAT_MODEL.md#retained-boundaries-from-roadmap) owns retained risk
boundaries; [Truth Register](TRUTH_REGISTER.md#retained-non-claims-from-roadmap)
owns the corresponding non-claims. Neither risk visibility nor a moved item implies
closure. Kernel findings own evidence/consequence/closure criteria, not scheduling.

Generated claim/reverse maps and Project Status remain generated evidence, not
authored queues. [Document ownership](docs/PROJECT_CONTROL_SURFACE.md) controls
maintenance and routing; [Docs Index](docs/DOCS_INDEX.md) is the reading directory.
The temporary old-to-new map is review evidence in the ignored handoff's external
evidence location, not a new permanent migration registry.

RSS remains a runnable governance reference kernel, not a production deployment,
universal connector sandbox, distributed system, or claim of non-repudiation.
Build ambitiously; describe only what the evidence supports.
