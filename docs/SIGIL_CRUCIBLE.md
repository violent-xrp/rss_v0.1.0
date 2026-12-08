# Sigil Crucible

## Operational control board

On 2026-12-05 the human selected these slices. [ROADMAP](../ROADMAP.md#current-build-thread)
owns priority. All implementations here remain local candidates until independent
review of the actual files and human disposition. Keep the deployed Desk and
Workshop available. The kernel and N1 pause are unchanged. On 2026-12-07
the human released BUILD-12 for the rolling queue build.

| Slice | Scope and evidence required |
| --- | --- |
| BUILD-15 A | A registered peer initiates a private RSS note to CX. Show direction, identity, digest-bound pickup and one pinned cue. Separate queue acceptance from visible arrival. Only CX may acknowledge its inbox. A note has no effect on workflow state or approval. |
| BUILD-15 B | One silent local pickup loop wakes for a batch. Each request has its own hash and read acknowledgement. Recover picked-up work independently of unread work. Prove concurrent arrivals and restart recovery. |
| BUILD-14 C | Sidebar, board and pop-out share an inbox per project. Preserve drafts when focusing. Explain stale tokens without replaying a write. |
| BUILD-14 D | Supervise an explicit restart. Open a browser only on initial launch. Separate CR's requested pauses from observed worker state for pickup, returns, local runs and GK. Preserve history and in-flight outcomes. |
| BUILD-14 E / BUILD-16 | OL is the local worker. Keep private conversations and assignments distinct in each project. Share the installed service. Demonstrate isolation before claiming shared scheduling. Reuse the Workshop interaction pattern independently. |
| BUILD-20 F / BUILD-15 | Show GK RSS Team as unavailable until verified. Identify a CLI session, cloud agent or routine independently. Keep IDs and secrets external. Use local mailbox pickup when direct targeting cannot be established. Require a real authorized round trip before enabling any live route. |
| BUILD-24 | Taproot owns RSS identities. Record project, callsign, standing posture and assignment independently. Primary Builder integrates, Peers own bounded work, Local Worker drafts and Advisor analyzes. Each project controls permissions, concurrency, return paths and independent review. |
| BUILD-25 | Register each temporary assignment before provisioning. Preserve the owner, task, thread reference, base revision and return lane. Check files, return ancestry, evidence and idle status before supervised removal. Keep permanent lanes and unrelated trees outside cleanup. |
| BUILD-23 | With model services offline, retain source, checks, queue, evidence, notes, comparisons, Git and project-specific tools. Never require the RSS kernel for another project's board. |

Review a slice against a fresh file manifest. CL can review CX work independently.
Preserve failures and rerun affected checks after corrections. CR decides acceptance.
After operational acceptance resume BUILD-05, then BUILD-06. Include untracked
work in the readiness inventory. Verify the exact reviewed revisions and protect
local files before any separately approved landing. Recording, devlog edits and
Workshop retirement are outside this milestone.

See [candidate operations and tests](TESTING.md#control-board-candidate).

_Licensed under AGPLv3; see [license](../LICENSE/LICENSE_INDEX.md)._

Rose Sigil Systems (RSS) is the overall project. Sigil Crucible names RSS's
development mechanism: the instructions and tools used to build, test, measure
and review the kernel and related code. Its responsibility is external to the
kernel's runtime role, while the executable tools remain versioned alongside
the code they check. In conventional engineering language, it is a development
and verification toolchain. Existing scripts provide parts of that mechanism;
its consolidated responsibility map is a design candidate, not a new runtime
capability.

**The name and BUILD-03-A through BUILD-03-E constraints are human-selected.
The documentation/map candidate and both correction deltas received independent
PASS reviews. The 2026-09-17 [separation mandate](#docs-04-separation-outcomes-and-proof-migration)
amends the earlier preservation constraints for future separation work; prior
reviews retain their original scope. Classifications remain provisional;
ROADMAP owns checkpoint state and remaining decisions.**

This document owns Crucible's identity, responsibility contract and BUILD
document routes. [ROADMAP](../ROADMAP.md#current-build-thread) alone owns task
selection, state and disposition. [TESTING](TESTING.md) owns runnable commands,
effects and detailed execution evidence. [BUILD_DISCIPLINE](BUILD_DISCIPLINE.md)
owns review and promotion procedure. The [external terminology map](EXTERNAL_MAP.md#development-terminology)
translates the names without renaming code.

## Read-only document maintenance

Manual Tools and the shared CLI now expose `lifecycle.audit`, `lifecycle.plan`
and `lifecycle.verify` as an unaccepted implementation candidate. Audit inventories
public documents, roles and structural findings; classification gaps remain explicit.
Plan binds a selected leaf section, exact source diff, payload-derived destinations,
landed references and an explicitly complete pending-binding inventory. Verification
recomputes that plan against current inputs; a current blocked plan remains blocked.
Neither operation writes project data, creates archives or confers approval.

[DOCUMENT_LIFECYCLE](DOCUMENT_LIFECYCLE.md#read-only-maintenance-candidate) owns
preservation and exclusions; [TESTING](TESTING.md#sigil-crucible-document-maintenance)
owns request format, commands and proof limits. The first owner correction preserves
historical link bytes and uses routing metadata/pointers instead. Archive discovery,
apply/recovery, hooks, closure v3 and the separate Kernel outcome Design remain later
scopes. This candidate has no new queue, scheduling change or Kernel execution.

## Command-line navigation foundation

The human selected a Sigil Crucible application foundation on 2026-10-05, holding
the UI and website. The executable entry is tools/crucible/sigil_crucible.py;
it lists and searches the existing tools, tasks, documents, requirements and
declared proofs, inspects an identity, produces compact task context and checks
navigation references. Human text and JSON use the same derived model.

The [command-line owner](TESTING.md#sigil-crucible-command-line) records commands,
side effects, candidate proof identity and limits. Existing owner documents and
proof registration remain authoritative. This is a working-file reader rather
than a new queue, acceptance engine or script launcher. It does not load private
handoffs or infer execution approval from a green navigation check. The UI,
artwork, website, execution dispatch and saved evidence adapters remain separate.

## Local workbench

The human selected the local application UI, Git/worktree observation, script and
proof navigation, evidence/backup access, notes and a Pact mirror on 2026-10-05.
This supersedes the initial foundation's UI hold. Website refresh remains outside
this slice. tools/crucible/sigil_crucible.py serve provides the loopback browser
workbench; workbench provides the same observations as text/JSON for other tools.
The [workbench owner](TESTING.md#sigil-crucible-workbench) carries launch commands,
write effects, fixture identities, evidence adapters and exact limits.

The UI visualizes local commit parents and repository lanes, discovers public
scripts from Git's cached/nonignored selection and reads their source as data.
Proofs are linked to existing requirements and source files. Selected external
receipts and backup manifests are inspectable; their declarations remain distinct
from a current copied-byte check. No script, kernel gate, backup creation, restore,
generator or Git mutation is dispatched by the application.

The workbench separates Kernel source, Building tools and Proofs & tests in
navigation. Its Work queue derives pending work and closed disposition history
from ROADMAP's stable IDs and distinct responsibility workstreams. It does not
create a second scheduling owner or reopen completed separation work. Public
document paths identify documents, existing task IDs identify work, and heading
anchors identify sections; explicit document IDs are displayed when present.
The fixed read-only checker has a single-worker session queue, source-bound
findings and visible failure states. This checker queue is not a general script
runner or an execution authorization mechanism. The testing owner records its
bounded link/ID checks and remaining semantic limitations.

Every displayed identity has local notes and an observation-specific review
checkbox. The external annotation store is not project truth or another queue.
Human and LLM context derives from the same model; annotation export is explicit.
The Pact panel mirrors the existing Pact files without editing them. A selected
closed offline kernel database can supply the latest recorded sealed amendments
for Sections 1-7; unavailable seals, live sidecars and text/hash mismatches remain
visible limits. A file mirror alone does not establish latest ratified canon.

Taproot remains the separate reusable method owner. Its selected public sources
and Git history can be observed; the workbench neither embeds its private route
nor promotes its rules into kernel authority. Kernel source stays under src/rss/;
this application and its tests stay outside that runtime boundary.

### Source discovery and map library

Global search reads the selected public document, source, tool, test, working
Pact, method-document and receipt text. Results identify paths, lines and input
hashes and open a source reader at the selected line. Private handoffs and local
annotations are excluded. Source selection caps and omissions are displayed;
the library does not claim to contain every file or private project record.
Project and selected method readers use Git public admission; explicitly selected
external receipts remain labelled external recovery/evidence material. See the
[Slice A boundary](#slice-a-public-and-evidence-boundary) for these distinct policies.

The map library derives its entries and section routes from existing Markdown.
Owner surfaces, generated views, historical records and proposals retain their
own roles. Workflow navigation points to the existing work, testing, threat,
claim and method owners. These views organize reading without moving files,
retiring documents or creating another scheduling registry.

Relationships and context packets distinguish declared requirement/proof edges,
declared Pact claims, document links/path citations and static Python imports.
Selected receipt text mentions are search aids, not associated passing results.
These connections help investigate a reference monitor's authority checks,
entrypoints, bypasses and failure paths; they do not establish complete mediation,
tamper resistance, actual runtime imports or acceptance. The UI and search/trace
CLI share this model. Context packets exclude private notes.

The [testing owner](TESTING.md#sigil-crucible-source-discovery) records commands,
read bounds and source-discovery fixture scope. Canonical gates, independent
review, generated refresh and human disposition remain separate.

### BUILD-12 shared workflow editor

Open **Build order** to see the pending rows in ROADMAP order across all
workstreams. The selected task also appears on Overview. Filtering keeps
the original ranks. Expand a task to see its next action, declared
dependencies and steps. Copy handoff includes the source digest and marks
truncation. Use Sources & notes for the owner's references. Search an ID
to find roadmap mentions outside the ordered table. The index includes
existing task families and shows a source line without assigning status.

Use **+ Task** with an existing row from the same workstream and ID family.
The editor proposes the next number above references in ROADMAP and
acceptance history. Keep reserved IDs in those sources. New work starts
paused and unreviewed. Use **+ Step** to allocate within a parent. Moving
or editing a step preserves its ID. Retired steps remain visible. A step
owner is a label, not an assignment or permission. The task is still the
unit of dependencies, relay binding, dispositions and completion. The
phase field cannot record acceptance. Alias resolution, promotion of
existing reserved proposals, assignment conflicts and cross-project
migration are outside this slice.

The hold was lifted for development. Older hold statements below describe
earlier review boundaries. No decision on the older Slice B implementation
or live dependency migration follows from this change.

The human selected a shared queue/documentation editor and manual operator tools
on 2026-10-05. ROADMAP remains the single queue; the editor moves existing IDs,
selects one active slice, updates next actions or pause/block state, and replaces
only designated Workflow notes blocks in this document or TESTING. It never
rewrites arbitrary owner prose, generated catalogs, Pact or kernel source.

The UI and CLI call the same operations. Preview shows an exact diff and binds
all checked input hashes; apply revalidates them and writes one document plus an
external receipt. A cooperative external lock coordinates Crucible clients;
exclusive operator control is still required against other writers. There is
no hostile-writer sandbox, authenticated approval or multi-document transaction.

Completion preparation is read-only. Closing a row requires an active task and
the latest structured accepted-task receipt with matching source bindings.
The editor checks declared receipt fields and hashes, not their meaning or the
caller's authority. It preserves the evidence label and retains the closed row
with its link. Passing checks do not close work. Task dependencies in prose
remain binding; reordering does not resolve them automatically. Independent
review and human disposition of this editor candidate remain pending.

#### Structured decision and dependency contract

The human selected the receipt form and dependency checker within BUILD-12 on
2026-10-05. The UI's Decisions & dependencies view and shared CLI bind explicit
public candidate files, exact scope and a slice/task completion boundary. The
question is: accept those bytes for that scope, request changes, or defer?
Slice acceptance can retain obligations and never closes a task. Task acceptance
requires no remaining in-scope obligations. None grants execution permission.

Structured records append to the existing
[acceptance history](roadmap/ACCEPTANCE_HISTORY.md#2026-10-07-structured-decision-record-format-v2);
old prose is retained unchanged and is not automatically translated. Each record
has a stable decision ID, candidate hashes, public review/evidence references,
declared model families and review outcome, a public human-decision summary,
remaining obligations and the latest superseded receipt ID for the same task.
Accepted records require a declared PASS from a different model family. This is
caller-recorded provenance, not authentication, signature verification or
semantic validation of review contents. Preparation is never approval; an LLM
must not check the existing-human-decision box without an actual human decision.
Private/external evidence can be inspected elsewhere in the workbench, but must
be reconciled into public owner sections before public receipt linking.

The owned ROADMAP dependency block uses existing task IDs. Technical edges
require matching accepted task completion. Sequence edges can require completion
or merely a recorded decision, including deferral or requested changes; their
reason must explain that choice. Authorization edges are always reported held;
this editor cannot remove an existing hold or grant its permission. The checker
refuses unknown IDs, self-dependencies, duplicate edges and cycles. Unassessed
tasks are explicit, rather than inferred to have no prerequisites. The initial
partial conversion covers the current Crucible scheduling chain only; historical
and later task dependencies remain human-owned prose until assessed.

Historical `disposition_recorded` scheduling remains satisfied with visible drift
warnings when candidate/review/evidence bytes change or disappear. Technical
`accepted_task` and closure require a current matching v2 accepted-task receipt;
v1 is visibly legacy scheduling evidence only. Malformed receipt history or an
invalid supersession chain refuses all readiness without fallback. Candidate selection reports omissions;
it does not prove that all relevant source was selected. Do not bind append-only
history as candidate bytes or a whole-file evidence reference. Evidence references
into history must select an earlier bounded heading section; any section spanning
the append destination refuses. Review references must select an independent
heading section outside decision history and candidate files, containing the full
candidate SHA-256 token. Literal presence is not semantic review validation.
Bounded earlier sections remain stable when unrelated sections are appended. Binding ROADMAP as candidate source will become stale
when a queue edit changes its bytes; select implementation files deliberately.
Readiness never activates work, upgrades evidence or closes a task. Queue
selection refuses unassessed or unmet nonauthorization prerequisites. A task with
only authorization holds may be selected for disposition as `eligible_with_holds`;
its unresolved holds still prevent closure and grant no action permission. Manual
preview/apply remains necessary for both receipt and dependency edits.

Tools exposes supported operator features with stable handles, inputs, effects,
limits, manual entry points and notes. Internal helpers stay internal; legacy
script inventory is not executable dispatch. The existing reader, context,
search, static-check and observation features are manually accessible alongside
the editor. No second queue, database, watcher or remote service is added.
Taproot remains the reusable method owner, observed read-only.

[TESTING](TESTING.md#sigil-crucible-workflow-editor) owns commands and fixture
scope. Runtime, generator, backup and Git-write holds remain separate.

#### Workflow notes

<!-- crucible:workflow-notes:start -->
Technical editor notes belong here; ROADMAP alone owns task scheduling and
disposition. Do not place another backlog or private operator material here.
<!-- crucible:workflow-notes:end -->

### BUILD-03 focused context and capability inventory

The human selected a shared human/LLM context service on 2026-10-05. The current
candidate adds bounded source packets, precise Markdown-section/Python-symbol/
line readers and source-hash comparison with a supplied earlier packet. Its
packet retains the selected record's next action and evidence label in full or
refuses a limit that cannot fit them. The UI and CLI share this code; private
notes and handoffs are excluded. Packet size is measured in Unicode characters,
not tokens. Source text remains untrusted data, never execution permission.

Taproot stays the public method owner. Context assembly references the selected
method source and project authority boundaries alongside project detail owners;
it does not copy Taproot into a second policy registry. ROADMAP alone selects
work. The [context contract](TESTING.md#sigil-crucible-focused-context) owns
commands, read bounds, fixture subjects and evidence limitations.

The human assigned the three existing application capabilities BUILD-09,
BUILD-10 and BUILD-11 on 2026-10-05. ROADMAP owns their order and disposition;
these contracts identify the scope without duplicating that queue. The existing
candidate and its prior validation are not new implementation or acceptance
evidence merely because task IDs were added. BUILD-03 retains the wider
script-accountability and execution-boundary work.

#### BUILD-09 Context builder

Assemble bounded, source-cited packets for humans and LLMs from a known record.
Retain the declared next action and evidence label in full or refuse a limit
that cannot fit them. Include source paths, hashes and selected line spans;
exclude private notes/handoffs. Character counts are not token measurements.
The shared UI/CLI behavior and proof limits follow the context contract above.

#### BUILD-10 Precise reader

Open an existing Markdown section, a unique Python definition or a positive
line range by source identity. Report its complete source hash, included lines
and clipping. Refuse unknown/private sources and ambiguous definitions; never
import or execute the inspected source. Use the same readers in the UI and CLI.

#### BUILD-11 Source comparison

Compare current source hashes with caller-supplied earlier packet bindings.
Show changed sources and explicitly report context omissions and comparison
entries excluded by the size limit. Refuse stale selected source observations.
This is hash comparison, not authenticated history, a content diff, an execution
result or permission to proceed.

#### Remote and small-screen workflow requirements

The three capabilities must support navigation by task/source ID, compact
copyable packets and citations, and equivalent CLI access for an LLM working
without the desktop UI. Review small-viewport readability and reachable controls
through an existing remote-desktop session. Direct phone/network access has not
been implemented or verified: the current service is desktop-local loopback.
A future access design needs its own scope and authentication decision.

The remaining capability inventory records proposals, not ordered work or an
authorization grant. Promote a needed distinct slice into ROADMAP using its
existing queue-upkeep rule; retain existing IDs and dependencies.

| Capability | Current disposition | Selection trigger and owner |
| --- | --- | --- |
| Lifecycle hooks alongside Markdown and Taproot | Proposed for a bounded Design under BUILD-03; no installation, activation or installed-support claim | After the selected Crucible correction/context reviews, scope shared manual checks and thin event adapters; [hook proposal](#build-03-lifecycle-hooks-candidate) owns RSS scope; Taproot retains reusable method |
| Read-only LLM connector, such as an MCP adapter over the same readers | Proposed; no server installation or client connection is claimed | Select when shared CLI/API context is stable and repeated shell access is a measured usability problem; Crucible owns connector behavior |
| Context quality and efficiency comparisons | Proposed; no token savings measured | Compare reproducible tasks, correctness, supplied context, tool calls and elapsed time; use model-reported usage only where exposed; Crucible owns development measurement |
| Execution receipts tied to authorized runs | Proposed; general dispatch remains held | Requires the separately selected execution/ownership boundary and evidence-retention policy; keep failure, uncertainty and partial results visible in TESTING |
| Runtime model-usage collection | Proposed; current adapter retains response text, not cumulative usage | Requires a separate adapter/runtime slice; Crucible may present receipts, while Kernel enforcement needs its own approved invariants and proofs |

Avoid adding duplicate catalogs, task registries or inferred completion states.
Changes to need or priority are human scheduling decisions informed by evidence;
an application's suggested next step does not grant permission to perform it.

#### BUILD-03 Lifecycle hooks candidate

Human direction on 2026-10-06 adds this proposed capability under the existing
BUILD-03 owner. ROADMAP selects work; the current Slice A/B/C sequence and
BUILD-09/10/11 dispositions retain their order. This is a Design backlog item,
not an installed hook, a tested integration or permission to run held commands.

A hook invokes a script when a supported event occurs. The initial Design is
limited to session start/resume context, relevant-document checks, and an end-of-work
summary. Reuse public readers, context assembly and ID/link/dependency checks;
show stale or missing owners and references instead of silently rewriting them.
Produce bounded reports or proposed diffs from canonical sources. Automatic
task closure, receipt approval, roadmap moves and document deletion are excluded.

Taproot owns reusable operating method and surface compatibility records;
Crucible owns RSS adapters and tool contracts. Markdown remains the policy and
content owner. Each adapter calls one shared, manually callable operation,
listed under Tools with its inputs, effects, limits, outputs and failure behavior.
Use existing IDs and owners; do not add a second queue or copy policy per tree.

Before activation, Design must verify the installed Codex/Claude surface and
event coverage, explicitly select each target worktree, and define bounded
time/context budgets, debouncing and failure reporting. Check re-entry, stale
source and unsupported-event cases on owned fixtures. Main/Lab and Taproot
deployment retain their own scopes. No global or inherited activation is assumed.
Held runtime/generator/Git actions remain held when requested through a hook.
Hooks are workflow support; their incomplete coverage does not establish Kernel
reference-monitor enforcement. Token savings and reduced maintenance are unmeasured.

Source guidance: [Codex lifecycle hooks](https://learn.chatgpt.com/docs/hooks),
[Claude lifecycle hooks](https://code.claude.com/docs/en/hooks) and
[Git hook limitations](https://git-scm.com/docs/gitfaq). Installed support has
not been verified in this scope; no hooks have been enabled by this change.

## Project context and map scope

For the current closure decision, use the
[DOCS-04 closure disposition](#docs-04-closure-disposition). The earlier
[assessment](#docs-04-closure-assessment), maps and source bindings retain
their declared dates and scope.

This owner maps Sigil Crucible's development and proof responsibilities. The
[architecture reconciliation route](PROJECT_CONTROL_SURFACE.md#named-architecture-map-reconciliation)
coordinates the wider project and runtime views through their existing owners.
Use [canonical RSS terms](EXTERNAL_MAP.md#core-translation) and
[subsystem handles](SUBSYSTEM_HANDLES.md#canonical-handles) first, with familiar
engineering descriptions as explanations. Descriptive boxes in the development
diagram do not assign new component names.

The complete dated inventory accounts for its recorded Roots revision. It does
not establish project-wide coverage of every lane or future component. The
broader map must declare its inspected scope and unresolved boundaries. It does
not add a prerequisite to a separately selected, bounded BUILD-03 correction.

## BUILD document routes

All BUILD IDs are routed through this document to their existing owners.
Routing does not make every BUILD task part of Sigil Crucible: repository-lane
operations retain their promotion and lane owners, and the separate reusable
operating method remains with Taproot. These routes do not duplicate the queue,
change another item's state or move its files. Historical receipts keep their
original wording. Kernel findings remain with [Kernel Findings](KERNEL_FINDINGS.md).

| Subject | Document or evidence owner |
| --- | --- |
| Current BUILD selection and disposition | [ROADMAP](../ROADMAP.md#current-build-thread) |
| BUILD-01 coverage ownership and failure propagation | [TESTING](TESTING.md#build-01--coverage-ownership-and-failure-propagation) |
| BUILD-02 temporary-file lifecycle and recovery | [TESTING findings](TESTING.md#build-system-findings) |
| BUILD-03 responsibility and dependency mapping | [Five agreements](#build-03-agreements), [static map](#build-03-static-map) |
| BUILD-03 input-selection and execution remainder | [Retained proposal](TESTING.md#build-03-bounded-remainder-proposal), [commands and effects](TESTING.md#build-03-command-and-effect-inventory) |
| BUILD-04 archive/generated ownership | [TESTING](TESTING.md#build-04--archive-history-and-generated-ownership) |
| BUILD-05 promotion-readiness evidence | [TESTING](TESTING.md#build-05-script-evidence-findings), [coverage target](roadmap/COVERAGE_TRACKER.md#current-targets) |
| BUILD-06 promotion/reconciliation; BUILD-07 Lab refresh | [Promotion procedure](BUILD_DISCIPLINE.md#promotion-and-reconciliation-loop), [lane boundaries](BUILD_DISCIPLINE.md#three-trees-one-direction-of-trust) |
| BUILD-08 separate method handoff | [Method ownership](PROJECT_CONTROL_SURFACE.md#supporting-evidence-and-session-state) |
| BUILD-09 context builder | [Context builder contract](#build-09-context-builder), [context commands and bounds](TESTING.md#sigil-crucible-focused-context) |
| BUILD-12 shared workflow editor | [Editor contract](#build-12-shared-workflow-editor), [manual commands and effects](TESTING.md#sigil-crucible-workflow-editor) |
| BUILD-10 precise reader | [Precise reader contract](#build-10-precise-reader), [reader commands and bounds](TESTING.md#sigil-crucible-focused-context) |
| BUILD-11 source comparison | [Source comparison contract](#build-11-source-comparison), [comparison commands and bounds](TESTING.md#sigil-crucible-focused-context) |
| Canonical acceptance, standalone suites and gate commands | [TESTING](TESTING.md#canonical-runner) |
| Complete dated file baseline | [Sigil Component Inventory](BUILD_COMPONENT_INVENTORY.md) |
| Original proof and checkpoint receipts | [Acceptance History](roadmap/ACCEPTANCE_HISTORY.md) |

## BUILD-03 agreements

These are five labeled acceptance conditions within BUILD-03, not five new
workstreams. ROADMAP records their current evidence state. All implementation
and promotion boundaries remain explicit.

### BUILD-03-A — Stable repository and proof contract

The original mapping/checkpoint work preserved one repository, the aggregate
command, source paths, proof bodies, registration, CLAIM tags, verdict and totals.
Those preservation results remain evidence for their dated candidates.

**Amended by human direction, 2026-09-17:** future Kernel/Crucible separation may
change proof behavior, layout, registration, commands and totals when needed.
Use the current [proof-migration contract](#docs-04-separation-outcomes-and-proof-migration).
Compatibility is assessed and deliberately retained or replaced; it is not a
blanket requirement to keep the old structure. Continue within the existing
repository unless repository topology is separately selected.

Review condition: reconcile old requirements and evidence to the new design,
identify intentional compatibility changes, and regenerate affected measurements
from actual execution. A documentation-only change supplies no new acceptance,
assertion or coverage result.

### BUILD-03-B — Complete dated baseline

Retain the complete 123-path [file inventory](BUILD_COMPONENT_INVENTORY.md) as
the dated baseline, including its provisional and mixed labels. It remains
unchanged by this pass. Concentrate new analysis on mixed units rather than
replacing the inventory with inferred directory rules.

The baseline's ownership and untracked-candidate sentences are dated context.
This document now owns the responsibility rules; TESTING retains commands and
execution evidence. The baseline's one-candidate statement describes its earlier
scope, not the current working-tree inventory. Its earlier naming-only update
is retained and did not relabel the 123 tracked-path entries.

The only new repository file in the mapping pass was this owner, labeled
`documentation` with subject `Crucible responsibility and build routing`.
It is a candidate supplement, not an automatically staged input. An eventual
rules-and-exceptions view must demonstrate complete accounting before replacing
the baseline. Baseline labels describe the earlier draft; refinements below
do not silently rewrite it.

### BUILD-03-C — Role, proof subject, effects and authority

Record separately:

| Field | Meaning | Rule |
| --- | --- | --- |
| Role | What a unit does | Use the existing responsibility vocabulary; retain mixed roles when needed. |
| Proof subject | Which behavior a test checks | Classify per function; fixture imports alone do not determine the subject. |
| Effects | What it may read or change | Multiple labels may apply; record target and conditions. |
| Required authority | What permission the operation requires | A requirement is not evidence that it is authenticated or enforced. |
| Observed enforcement | What source checks or guards actually exist | Name the check and its limit; an absent or uninspected check stays explicit. |

Effect labels used below are `memory`, `console`, `process-state`,
`file-read`, `file-write`, `database-read`, `database-write`,
`network` and `child-process`. `unknown` is a limit, not a safe default.
"Owned temporary" describes an intended target, not enforced containment.
T-0 belongs in the authority field and may accompany several effects.

The role vocabulary remains `kernel`, `operator`, `tooling`, `test`,
`harness`, `example`, `specification`, `workflow`, `documentation`,
`generated` and `repository`. A shared verifier may serve kernel and operator
callers. A harness serves proofs; it does not itself acquire every proof's
subject. "Mixed" calls for inspection, not automatic splitting.

### BUILD-03-D — Registration by name

For the current registry, resolve every entry through its import binding to a
unique top-level definition. Compare qualified names both ways; check duplicates,
unresolved bindings and unregistered definitions. The current representation and
order may change under the [proof-migration contract](#docs-04-separation-outcomes-and-proof-migration).
A replacement runner/registry must have its own complete membership check and
explain changed identities, grouping, order and reporting units.

The [registration reconciliation](#registration-reconciliation) establishes
static membership for its dated candidate. It does not establish that tests
execute, that assertions are sufficient, or that historical totals were rerun.

### BUILD-03-E — Dependencies before moves

Map imports, calls, data/output effects and consumers of paths before declaring
an edge defective or selecting a move. Operator-to-demo integration may be
intentional. Source location alone does not establish a runtime dependency.

A reviewed map precedes selecting one bounded implementation. Resolver/hygiene
input selection remains a candidate on its current paths; compatibility choices
in the [retained proposal](TESTING.md#build-03-bounded-remainder-proposal) remain
open. Naming is settled and need not delay a selected correctness repair.

## BUILD-03 static map

**Static map, started 2026-09-14; harness revalidated 2026-09-17.**
The original analysis at `f2ef219` parsed 64 tracked Python files with the
standard library and did not import project modules or execute proof bodies.
Function subjects and boundary interpretations remain provisional; direct source
relationships are distinguished from proposed placement.

The affected current facade, demo-import, tooling and loader anchors below use
the [accounting candidate source hashes](#accounting-candidate-source-bindings).
Earlier implementation tables retain their dated source/run bindings.
The combined-hygiene child-command anchor was revalidated for the 2026-09-15
input-selection candidate; its child-command list is unchanged. The claim-selector
anchor now uses the [argument-candidate source binding](#standalone-proof-identities-and-subjects).
The reverse-map scope anchor uses the [F2 source binding](TESTING.md#reverse-output-source-binding).
Other map anchors and the preserved registration appendix retain their `f2ef219` binding. The
appendix is a dated baseline, including its pre-separation tooling line numbers.

The implementation and its independent static review reconciled all 181 names.
The later argument slice changed no source under `tests/`. The DOCS-04 import
slice freshly reconciles all 181 qualified names and preserves registry bytes.
Revalidate affected current-map anchors after any referenced source changes.
Changes under `tests/`, including `tests/test_all.py`, also require fresh static
name reconciliation.

This pass covers command dispatch, the shared harness, registration, reference
data, measurement and consumers of paths. Audit services and demo helpers are
included where those edges lead. It is not a complete dynamic call graph,
security audit or assessment of every assertion.


### Overview of observed relationships

```mermaid
flowchart LR
    CLI["Operator CLI"] --> Runtime["Kernel runtime"]
    CLI --> Demo["Demo suite"]
    Demo --> Runtime
    Runtime --> Verify["Shared cold verifier"]
    Registry["Aggregate registry"] --> Harness["test_support facade"]
    Registry --> Tooling["Tooling proofs"]
    Harness --> ProofSupport["proof_support runner"]
    Tooling --> ProofSupport
    Harness --> Runtime
    Registry --> DemoProof["Demo/reference proofs"]
    DemoProof --> Harness
    DemoProof --> Reference["Reference data helpers"]
    Coverage["Coverage launcher"] --> Registry
```

Arrows summarize inspected calls or imports. They do not establish isolation,
independent authority or permission to move components.

### Command and service responsibilities

The full invocation/effect inventory remains in
[TESTING](TESTING.md#build-03-command-and-effect-inventory). The following rows
add symbol/caller distinctions rather than replacing that command inventory.
Effects are conditional on the called route; CLI bootstrap effects accumulate
with command-specific effects.

Both tables below separate required authority from observed enforcement.
`Unassessed` means this pass did not establish the permission requirement; it
does not mean permission is unnecessary. The final column retains caller/context
facts and describes enforcement only where a specific check was inspected.

| Unit / source anchor | Role | Potential effects | Required authority | Observed enforcement / caller context |
| --- | --- | --- | --- | --- |
| [CLI dispatch / bootstrap](../src/main.py#L418) | operator | database-read, database-write, console | Unassessed. | Every dispatch bootstraps first. The restore set at line 424 includes operational/demo commands; default test and unknown commands use restore=False. A command name does not make startup read-only. |
| [run_tests](../src/main.py#L52) | operator + smoke proof | database-write, console | Unassessed. | Ten classification requests use use_llm=False. The CLI calls this function; it is not canonical acceptance. No command rename is selected. |
| [demo_scope_policy_for](../src/main.py#L94) | example | memory | Unassessed. | Called by run_demo to choose a demo scope policy; not an independent runtime authority. |
| [run_demo](../src/main.py#L110) | operator + example | database-write, console, network | Unassessed. | Loads reference data, accepts interactive input and calls the runtime. Network use follows the adapter path; startup itself was not exercised. |
| [run_demo_suite](../src/main.py#L138) | operator + example | process-state, database-write, file-write, console | Unassessed. | Adds repository root to sys.path and calls examples.demo_suite.build_demo_report(live_llm=False). Its demo database is separate from the already bootstrapped CLI runtime. |
| [show_status](../src/main.py#L152) | operator | database-read, console, network | Unassessed. | Inspects runtime state and calls llm.is_available(); add the dispatch bootstrap effects for CLI use. |
| [_print_t0_denial](../src/main.py#L179) | operator presentation | console | Unassessed. | Formats a runtime denial. It does not authenticate a caller. |
| [add_term](../src/main.py#L189), [add_synonym](../src/main.py#L260), [remove_synonym_cmd](../src/main.py#L300), [disallow_term](../src/main.py#L325) | operator | database-read, database-write, console | T-0 command intent for vocabulary mutation. | Pass an explicit --t0-command boolean to runtime methods and inspect denial results. This is the current soft T-0 seam, not caller authentication. |
| [add_entry](../src/main.py#L235) | operator | database-write, console | Unassessed. | Calls save_hub_entry; no separate --t0-command option is implemented here. Do not infer the vocabulary-command contract applies to every mutation. |
| [list_terms](../src/main.py#L348), [list_hub](../src/main.py#L369) | operator | memory, database-read, console | Unassessed. | Read supplied runtime objects. CLI use still includes bootstrap. |
| [export_trace](../src/main.py#L394) | operator | database-read, file-write, console | Unassessed. | Calls export_from_db with a caller-selected/default file; it is distinct from Pact canon export. |
| [restricted recovery clear](../src/main.py#L439), [normal clear-safe-stop](../src/main.py#L479) | operator | database-write, console | T-0 command intent for recovery. | Dispatch directly supplies t0_command=True for recovery. No authenticated principal is established by this static flag. |
| [verify_trace_file](../src/rss/audit/verify.py#L457), [read_safe_stop_state](../src/rss/audit/verify.py#L564) | shared service: kernel / operator | database-read | Unassessed. | The verifier uses _open_readonly at line 148. Runtime.verify_pre_emission_boot_chain imports verify_trace_file at runtime.py:618; read_safe_stop_state also serves operator/demo callers. |
| [verify._main](../src/rss/audit/verify.py#L653), [_format_human_report](../src/rss/audit/verify.py#L588) | operator | database-read, console | Unassessed. | CLI/report presentation over the reusable verifier; optional registry loading is an additional import path. Classifying the whole file as operator-only would miss its kernel caller. |
| [compare_pact_to_canon](../src/rss/audit/pact_canon_drift.py#L136), [drift._main](../src/rss/audit/pact_canon_drift.py#L194) | operator service / CLI | file-read, database-read, console for CLI | Unassessed. | Reads section files and latest sealed records; the SQLite URI uses mode=ro at line 99. An operator role does not imply writes. |
| [export_pact_canon](../src/rss/audit/pact_canon_export.py#L183), [canon_export._main](../src/rss/audit/pact_canon_export.py#L373) | operator service / CLI | file-read, database-read; conditional file-write | T-0 for write mode; separate scoped authorization for live Pact changes. Preview authority is unassessed. | write=False previews. Writing additionally checks the soft T-0 flag at line 310 and base/canon hashes, then calls _atomic_write_text at line 327. It can write Pact files when separately authorized; Crucible test fixtures do not grant live-Pact authority. |
| [cycle main guard](../src/rss/governance/seats/cycle.py#L142) | example within a kernel module | memory, console | Unassessed. | Incidental example code; preserve the Cycle runtime class and inspect entrypoint consumers before any extraction. |

### Harness and proof dependencies

**DOCS-04 S2 demo extraction (2026-09-18).** `reference_pack` lives under `src/rss_demo/`; Kernel bootstrap must not import `rss_demo`. Thin `src/main.py` demo commands import `rss_demo` explicitly. Discriminating proof runs in a fresh child process with an `rss_demo` import-refusal positive control.

**DOCS-04 S1 harness purity (2026-09-18).** `proof_support` is the Crucible runner (stdlib-only; no `rss.*`). Tooling proofs import runners from `proof_support` only. `test_support` remains the Kernel-fixture facade for Kernel-subject proofs. The two static AST boundary proofs are listed as `DOCS-04::test_proof_support.ProofSupportTests.test_proof_support_source_has_no_rss_imports` and `DOCS-04::test_proof_support.ProofSupportTests.test_docs_tooling_source_imports_runners_only_from_proof_support` in the standalone `ProofSupportTests` identity table below (role: test; subject: tooling static AST import boundary; effects: file-read, memory — not a confinement boundary). TESTING.md carries the operator-facing boundary note. Generator moves and `src/rss_demo/` remain later slices.

The harness is shared infrastructure; proof subjects belong to individual test
functions. A direct module run and the aggregate do not have identical guard
settings. Current cleanup/error suppression remains a BUILD-02 concern, not a
repair performed by this map.

| Unit / source anchor | Role / subject | Potential effects | Required authority | Observed enforcement / caller context |
| --- | --- | --- | --- | --- |
| [Windows stream setup](../tests/proof_support.py#L39) | harness | process-state | Unassessed. | proof_support configures the streams before the facade imports kernel services. This setup has one owner. |
| [facade imports](../tests/test_support.py#L39), [kernel imports](../tests/test_support.py#L50) | harness / kernel fixture facade | process-state | Unassessed. | test_support adds src to sys.path, re-exports the runner functions and imports kernel services. It no longer imports reference_pack or exports its five demo names. Ten wildcard consumers retain the kernel reach; demo proofs import reference material explicitly and tooling uses proof_support directly. |
| [_running_under_pytest](../tests/proof_support.py#L64), [check](../tests/proof_support.py#L75) | harness | memory, console; conditional exception | Unassessed. | Counter/report behavior plus pytest failure behavior. These are not proof bodies. |
| [section](../tests/proof_support.py#L87), [reset_counters](../tests/proof_support.py#L103) | harness | memory, console | Unassessed. | Formatting and aggregate counters. Resetting once per future group would change the aggregate contract. |
| [isolated_counters](../tests/proof_support.py#L53) | harness | memory | Unassessed. | Saves and restores the four owner counters around a nested proof scope; inner counts do not enter the outer aggregate. This is not thread isolation. |
| [safe_run](../tests/proof_support.py#L91) | harness | delegates proof effects, memory, console | Unassessed. | Calls the supplied proof and counts errors/functions; it is not a confinement boundary. |
| [deny_live_http](../tests/proof_support.py#L113) | harness | process-state | Unassessed. | Patches urllib.request.OpenerDirector.open and retains attempts. It does not cover every possible network API or impose OS isolation. |
| [run_tests](../tests/proof_support.py#L128) | harness | delegates proof effects, memory, console | Unassessed. | Resets counters, runs proofs, prints aggregate verdict and raises SystemExit on recorded failures/errors. forbid_http defaults false. |
| [module_tests](../tests/proof_support.py#L156), [run_module](../tests/proof_support.py#L164) | harness | reflection; delegates proof effects | Unassessed. | Collects test_-named callables and runs a direct module; no forbid_http=True is supplied here. |
| [_cleanup_db](../tests/test_support.py#L88) | harness / fixture lifecycle | file-write (deletion), process-state | Unassessed. | Deletes the supplied DB and sidecars with retries; final errors are swallowed. Ownership and refusal guarantees are not established by this helper. |
| [TESTS](../tests/test_all.py#L253), [run_all](../tests/test_all.py#L441) | harness | delegates all registered proof effects | Unassessed. | One aggregate registry; run_all supplies forbid_http=True. Membership is reconciled by qualified name below. |
| [explicit tooling imports](../tests/test_docs_tooling.py#L36) | test; subject tooling | process-state, temporary file-write through fixtures | Unassessed. | The proof bodies use check/section from proof_support and explicit standard-library imports. This module no longer imports test_support or kernel services. Aggregate acceptance still loads its other, kernel-dependent proof modules. |
| [_load_main_module](../tests/test_cli.py#L36), [demo/main loaders](../tests/test_demo_reference_pack.py#L54) | test helper | process-state; later fixture effects | Unassessed. | Loads source by filename with importlib. Static import edges alone would miss these paths. |

<details>
<summary>Retained original per-module overlap with test_support exports</summary>

This is a retained static overlap list from the original map, not executed wildcard resolution. Explicit imports can shadow these names. The tooling row points to its explicit imports; overlapping names do not establish a dependency on test_support. After the DOCS-04 import slice, the demo row's `DEMO_CONTAINERS`, `REFERENCE_PACK`, `load_demo_containers`, `load_reference_pack` and `seed_demo_world` are historical overlaps only: they are no longer facade exports and now come from the [explicit demo import block](../tests/test_demo_reference_pack.py#L40).

| Proof module | Referenced overlapping names |
| --- | --- |
| [tests/test_action_plane.py](../tests/test_action_plane.py#L29) | `AuditLogError`, `EVENT_CODES`, `RSSConfig`, `UTC`, `_cleanup_db`, `bootstrap`, `check`, `contextmanager`, `datetime`, `nullcontext`, `os`, `run_module`, `section`, `tempfile`, `timedelta` |
| [tests/test_adversarial_scenarios.py](../tests/test_adversarial_scenarios.py#L32) | `AuditLogError`, `CONTENT_ONLY`, `HubError`, `HubTopology`, `LLMAdapter`, `MeaningLaw`, `PAVBuilder`, `RSSConfig`, `SafeStopRecovery`, `Scope`, `_cleanup_db`, `bootstrap`, `check`, `json`, `os`, `run_module`, `section`, `sqlite3`, `tempfile` |
| [tests/test_audit_pact_canon_export.py](../tests/test_audit_pact_canon_export.py#L33) | `check`, `compute_hash`, `section`, `sqlite3`, `tempfile` |
| [tests/test_audit_trace.py](../tests/test_audit_trace.py#L37) | `AuditLog`, `AuditLogError`, `EVENT_CODES`, `HubTopology`, `Persistence`, `REDLINE_REDACTED`, `RSSConfig`, `SafeStopRecovery`, `TraceEvent`, `TraceExportSanitizationError`, `UTC`, `_cleanup_db`, `_sanitize_artifact_id`, `bootstrap`, `build_event_summary`, `categorize_event`, `check`, `compute_hash`, `datetime`, `describe_migration_path`, `export_from_db`, `export_trace_json`, `export_trace_text`, `json`, `migration_required`, `os`, `run_module`, `section`, `sqlite3`, `tempfile` |
| [tests/test_cli.py](../tests/test_cli.py#L33) | `RSSConfig`, `bootstrap`, `check`, `os`, `section`, `tempfile` |
| [tests/test_core_runtime.py](../tests/test_core_runtime.py#L32) | `AuditLogError`, `CanonArtifact`, `ConstitutionConfig`, `ConstitutionError`, `ExecutionIntent`, `ExecutionStateMachine`, `LLMAdapter`, `Oath`, `Persistence`, `RSSConfig`, `Runtime`, `SafeStopRecovery`, `SafeStopTriggered`, `Seal`, `SealPacket`, `Term`, `UTC`, `Ward`, `WardError`, `_cleanup_db`, `bootstrap`, `check`, `compute_hash`, `datetime`, `deny_live_http`, `json`, `load_constitution`, `os`, `run_module`, `safe_stop`, `section`, `sqlite3`, `tempfile`, `timedelta`, `verify_integrity` |
| [tests/test_demo_reference_pack.py](../tests/test_demo_reference_pack.py#L38) | `DEMO_CONTAINERS`, `REFERENCE_PACK`, `RSSConfig`, `_cleanup_db`, `bootstrap`, `check`, `compute_hash`, `json`, `load_demo_containers`, `load_reference_pack`, `os`, `run_module`, `section`, `seed_demo_world`, `tempfile` |
| [tests/test_docs_tooling.py](../tests/test_docs_tooling.py#L36) | `check`, `os`, `section`, `sys`, `tempfile` |
| [tests/test_governance_seats.py](../tests/test_governance_seats.py#L32) | `CONTENT_ONLY`, `CanonArtifact`, `Cycle`, `ExecutionStateMachine`, `MeaningError`, `MeaningLaw`, `Oath`, `PAVBuilder`, `RSSConfig`, `Scope`, `Scribe`, `ScribeError`, `Seal`, `SealError`, `SealPacket`, `Term`, `UTC`, `Ward`, `WardError`, `_cleanup_db`, `bootstrap`, `check`, `datetime`, `os`, `run_module`, `section`, `tempfile`, `timedelta` |
| [tests/test_hubs_persistence.py](../tests/test_hubs_persistence.py#L32) | `CONTENT_ONLY`, `FULL_CONTEXT`, `HubEntry`, `HubError`, `HubTopology`, `PAVBuilder`, `PURGE_SENTINEL`, `Persistence`, `RSSConfig`, `SafeStopRecovery`, `Scope`, `ScopeError`, `Tecton`, `Term`, `TraceEvent`, `UTC`, `_cleanup_db`, `bootstrap`, `check`, `datetime`, `json`, `os`, `run_module`, `section`, `sqlite3`, `tempfile` |
| [tests/test_tenant_containers.py](../tests/test_tenant_containers.py#L32) | `ContainerPermissions`, `ContainerProfile`, `ContainerRequest`, `RSSConfig`, `SEAT_SIGILS`, `Tecton`, `TectonError`, `VALID_TRANSITIONS`, `_cleanup_db`, `bootstrap`, `check`, `os`, `run_module`, `section`, `sqlite3`, `tempfile` |

The core-runtime row above also retains its original `deny_live_http` overlap.
The current adapter/guard composition is now in the explicit integration module;
`test_llm` no longer contains that nested guard/runner block. Earlier separation
and accounting records describe their then-current mixed subject. Current
subjects and source bindings follow in the integration implementation section.

</details>

### Reference and demonstration functions

The current tracked import scan finds reference_pack imports in the operator
entrypoint, demo suite and demo proofs, but no longer in the shared facade.
No direct import was found in another `src/rss` module. Aggregate acceptance
still imports the demo proofs; CLI proof execution can load the operator module.
This does not exclude dynamic or external consumers.

| Unit / source anchor | Role | Potential effects | Callers / interpretation |
| --- | --- | --- | --- |
| [ReferencePackError](../src/rss_demo/reference_pack.py#L40); [_reference_row](../src/rss_demo/reference_pack.py#L234), _require_text, _require_list, _validate_hub, _validate_redline | example support / validation | memory; raises errors | Internal schema helpers used by the validators. The class names an error, not authority. |
| [validate_reference_pack](../src/rss_demo/reference_pack.py#L266), [validate_demo_containers](../src/rss_demo/reference_pack.py#L295) | example support / validation | memory | Called by their loaders and seed_demo_world, and explicitly by test_demo_reference_pack. Validation is not permission to write. |
| [iter_container_entries](../src/rss_demo/reference_pack.py#L350) | example support / normalization | memory | Called by load_demo_containers and demo proof checks; supports current and legacy data shapes. |
| [load_reference_pack](../src/rss_demo/reference_pack.py#L372) | example loader | database-read, database-write | Called by main.run_demo, seed_demo_world and demo proofs. Writes through rss.save_hub_entry, rather than a development-only store. |
| [_find_container_by_label](../src/rss_demo/reference_pack.py#L386) | example lookup | memory / database-read through supplied runtime | Internal caller: load_demo_containers. |
| [load_demo_containers](../src/rss_demo/reference_pack.py#L393) | example loader | database-read, database-write | Creates/activates/populates containers through rss.tecton. Called by seed_demo_world and demo proofs; do not claim every loader operation passes a common authenticated T-0 gate. |
| [seed_demo_world](../src/rss_demo/reference_pack.py#L441) | example orchestration | database-read, database-write | Calls both validators and loaders. Demo caller: examples.demo_suite.build_demo_report at line 310; main imports the name but uses load_reference_pack in run_demo. |
| [build_demo_report](../examples/demo_suite.py#L239) | example + embedded verification | database-write, file-write; conditional network | Helper defaults offline and creates a temporary DB unless supplied one. Calls seed_demo_world, runtime operations, recovery and the cold verifier; optional artifacts write files. CLI _main instead defaults live_llm=True. |
| [write_demo_artifacts](../examples/demo_suite.py#L219) | example output | database-read, file-write | Writes report, summary and TRACE output. Intended artifact ownership is not host confinement. |
| [demo _cleanup_db](../examples/demo_suite.py#L133), [report finalization](../examples/demo_suite.py#L500) | example lifecycle | file-write (deletion) | Finalization closes the runtime and conditionally cleans an owned temporary DB. Existing suppressed errors and demo exit-status issues are retained, not repaired here. |

### Measurement boundaries

- [Coverage orchestration](../run_coverage.py#L66) runs the combined canonical
  suite with `--source=rss`. That is package line coverage under combined
  acceptance, not proof that only kernel-subject tests contributed.
- [Module counting](../tools/crucible/sync_baseline.py#L1152) counts tracked non-marker Python
  modules below `src/rss`. The static inventory matches the inherited 26-module
  scope; the baseline tool was not executed.
- `reference_pack.py`, the audit CLI portions and the incidental Cycle example
  are within that package scope. The reusable audit verifier is also called by
  the runtime, so it must not be treated as wholly non-kernel merely because its
  file includes a CLI.
- [Coverage display labels](../tools/crucible/sync_baseline.py#L142) include reference_pack, drift
  and verify. Keep counting rules and public numbers unchanged pending an
  explicit reporting decision.
- [Verdict parsing](../tools/crucible/sync_baseline.py#L115) consumes the canonical final line.
  Standalone `docs/test_*.py` suites use different reporting units; do not add
  their unittest counts to the custom runner's assertion total.

The inherited acceptance/assertion/coverage figures remain inherited. Static
membership and package-file counts above do not remeasure execution or coverage.

### Dependency and path consumers

| Consumer / anchor | Dependency | Implication before a move |
| --- | --- | --- |
| [operator demo command](../src/main.py#L144) | examples.demo_suite | Operator-to-demo integration; no defect or move is selected solely from this edge. |
| [Runtime.verify_pre_emission_boot_chain](../src/rss/core/runtime.py#L618) | rss.audit.verify.verify_trace_file | Runtime-to-shared-verifier dependency. It refines the baseline whole-file operator label. |
| [canonical registry imports](../tests/test_all.py#L66) | test_docs_tooling | Four tooling proofs participate in aggregate acceptance. |
| [tooling proof module](../tests/test_docs_tooling.py#L36) | proof_support plus explicit standard-library imports | The direct tooling-to-test_support import and its kernel/reference import reach have been removed. The shared aggregate still runs both tooling and kernel proofs. |
| [adapter/guard integration proof](../tests/integration/test_llm_guard.py#L48) | Explicit proof_support, RSSConfig and LLMAdapter imports | Real Kernel/Crucible composition has its own registration; the Pact adapter proof retains only controlled adapter cases. |
| [claim selector](../tools/crucible/build_claim_matrix.py#L212) | Explicit canonical registry and reviewed requirement catalog | Recursive tracked proof discovery reconciles registered identities and separately inventories standalone methods; a nested path needs an explicit import and catalog identity. |
| [demo source-reading proof](../tests/test_adversarial_scenarios.py#L1118) | three fixed demo_llm.py candidates | Move planning must preserve or deliberately reconcile this source-text check. |
| [pytest path shim](../tests/conftest.py#L41), [direct-run path shim](../tests/test_support.py#L47) | sibling src directory | Pytest and direct invocation have distinct setup paths. Keep both in any future import migration. |
| [CLI source loader](../tests/test_cli.py#L38), [tool source loaders](../tests/test_docs_tooling.py#L39) | src/main.py and named tools/crucible/*.py paths | importlib loads by filesystem path; module import searches alone are incomplete. |
| [coverage launcher](../run_coverage.py#L66), [baseline orchestration](../tools/crucible/sync_baseline.py#L1522) | tests/test_all.py / run_coverage.py | Both command paths and final-line semantics are compatibility surfaces. |
| [combined hygiene children](../tools/crucible/check_public_hygiene.py#L273) | baseline, contact surface, claim, reverse map, status, resolver | A helper classification does not make the combined wrapper a read-only fixture check. |
| [reverse-map scope](../tools/crucible/build_pact_code_map.py#L131), [module scope](../tools/crucible/sync_baseline.py#L1152) | src/rss and Pact/source patterns | A move can change both traceability and reported scope without changing behavior. |
| [TESTING](TESTING.md), [BUILD_DISCIPLINE](BUILD_DISCIPLINE.md), [receipts](roadmap/ACCEPTANCE_HISTORY.md) | documented commands, links and historical paths | Current routes need reconciliation; historical receipt bytes remain preserved, not mass-renamed. |

The edges above justify targeted decisions, not a full reorganization. No
selected package/command rename follows from this map. No distribution manifest
was found among tracked paths; that fact alone does not establish that external
consumers are absent.

## Registration reconciliation

Static import-binding and definition reconciliation found **181 entries resolving
to 181 distinct top-level functions across 11 proof modules**, with no unresolved
bindings, duplicate registrations, duplicate definitions, omitted definitions or
registrations lacking a definition. Both sets were compared by qualified name,
not count alone. Registry order and source bytes remain unchanged.

The appendix records each name and both source anchors. Subject labels use
inspected APIs, function intent and selected bodies; they remain provisional.
A kernel fixture does not automatically make an operator/tooling test a kernel
proof. Conversely, a cold verifier used as an assertion helper does not
automatically change the test's primary subject. Mixed subjects remain visible.

<details>
<summary>Complete registration and provisional proof-subject map</summary>

| Order / registry anchor | Qualified definition | Provisional subject |
| --- | --- | --- |
| [1](../tests/test_all.py#L256) | [test_core_runtime.py:test_constitution](../tests/test_core_runtime.py#L35) | kernel |
| [2](../tests/test_all.py#L257) | [test_core_runtime.py:test_constitution_load_constitution](../tests/test_core_runtime.py#L59) | kernel |
| [3](../tests/test_all.py#L258) | [test_audit_trace.py:test_audit_log](../tests/test_audit_trace.py#L52) | kernel |
| [4](../tests/test_all.py#L259) | [test_audit_trace.py:test_pact_canon_drift_detector_no_canon](../tests/test_audit_trace.py#L142) | operator |
| [5](../tests/test_all.py#L260) | [test_audit_trace.py:test_pact_canon_drift_detector_compares_latest_records](../tests/test_audit_trace.py#L163) | operator |
| [6](../tests/test_all.py#L261) | [test_audit_trace.py:test_pact_canon_drift_detector_helpers_and_db_edges](../tests/test_audit_trace.py#L221) | operator |
| [7](../tests/test_all.py#L262) | [test_audit_trace.py:test_pact_canon_drift_detector_cli_outputs](../tests/test_audit_trace.py#L297) | operator |
| [8](../tests/test_all.py#L263) | [test_governance_seats.py:test_ward](../tests/test_governance_seats.py#L35) | kernel |
| [9](../tests/test_all.py#L264) | [test_governance_seats.py:test_scope](../tests/test_governance_seats.py#L166) | kernel |
| [10](../tests/test_all.py#L265) | [test_hubs_persistence.py:test_hubs](../tests/test_hubs_persistence.py#L35) | kernel |
| [11](../tests/test_all.py#L266) | [test_hubs_persistence.py:test_pav](../tests/test_hubs_persistence.py#L62) | kernel |
| [12](../tests/test_all.py#L267) | [test_hubs_persistence.py:test_pav_skipped_source_visibility](../tests/test_hubs_persistence.py#L85) | kernel |
| [13](../tests/test_all.py#L268) | [test_governance_seats.py:test_meaning_law](../tests/test_governance_seats.py#L193) | kernel |
| [14](../tests/test_all.py#L269) | [test_core_runtime.py:test_state_machine](../tests/test_core_runtime.py#L145) | kernel |
| [15](../tests/test_all.py#L270) | [test_governance_seats.py:test_execution_word_boundary_hardening](../tests/test_governance_seats.py#L241) | kernel |
| [16](../tests/test_all.py#L271) | [test_governance_seats.py:test_scribe](../tests/test_governance_seats.py#L267) | kernel |
| [17](../tests/test_all.py#L272) | [test_governance_seats.py:test_scribe_extended_edges](../tests/test_governance_seats.py#L289) | kernel |
| [18](../tests/test_all.py#L273) | [test_governance_seats.py:test_seal](../tests/test_governance_seats.py#L373) | kernel |
| [19](../tests/test_all.py#L274) | [test_governance_seats.py:test_oath](../tests/test_governance_seats.py#L398) | kernel |
| [20](../tests/test_all.py#L275) | [test_governance_seats.py:test_oath_denied_consent_survives_restart](../tests/test_governance_seats.py#L542) | kernel |
| [21](../tests/test_all.py#L276) | [test_governance_seats.py:test_cycle](../tests/test_governance_seats.py#L612) | kernel |
| [22](../tests/test_all.py#L277) | [test_governance_seats.py:test_cycle_extended_edges](../tests/test_governance_seats.py#L626) | kernel |
| [23](../tests/test_all.py#L278) | [test_governance_seats.py:test_cycle_per_domain_load_metrics](../tests/test_governance_seats.py#L660) | kernel |
| [24](../tests/test_all.py#L279) | [test_hubs_persistence.py:test_persistence](../tests/test_hubs_persistence.py#L152) | kernel |
| [25](../tests/test_all.py#L280) | [test_hubs_persistence.py:test_persistence_roundtrip](../tests/test_hubs_persistence.py#L184) | kernel |
| [26](../tests/test_all.py#L281) | [test_hubs_persistence.py:test_restore_skipped_records_are_visible](../tests/test_hubs_persistence.py#L246) | kernel |
| [27](../tests/test_all.py#L282) | [test_hubs_persistence.py:test_s0_8_4_governed_state_bootstrap_roundtrip](../tests/test_hubs_persistence.py#L324) | kernel |
| [28](../tests/test_all.py#L283) | [test_governance_seats.py:test_vocabulary_management](../tests/test_governance_seats.py#L680) | kernel |
| [29](../tests/test_all.py#L284) | [test_audit_trace.py:test_trace_export](../tests/test_audit_trace.py#L91) | kernel |
| [30](../tests/test_all.py#L285) | [test_audit_trace.py:test_safe_stop_persistent](../tests/test_audit_trace.py#L323) | kernel |
| [31](../tests/test_all.py#L286) | [test_core_runtime.py:test_genesis_blocking](../tests/test_core_runtime.py#L189) | kernel |
| [32](../tests/test_all.py#L287) | [test_core_runtime.py:test_bootstrap_requires_genesis_before_authority](../tests/test_core_runtime.py#L253) | kernel |
| [33](../tests/test_all.py#L288) | [test_core_runtime.py:test_bootstrap_refuses_invalid_critical_consent](../tests/test_core_runtime.py#L409) | kernel |
| [34](../tests/test_all.py#L289) | [test_core_runtime.py:test_default_genesis_binding_live_verify_and_recovery](../tests/test_core_runtime.py#L752) | kernel |
| [35](../tests/test_all.py#L290) | [test_core_runtime.py:test_llm](../tests/test_core_runtime.py#L828) | kernel |
| [36](../tests/test_all.py#L292) | [test_core_runtime.py:test_runtime](../tests/test_core_runtime.py#L949) | kernel |
| [37](../tests/test_all.py#L293) | [test_tenant_containers.py:test_tecton](../tests/test_tenant_containers.py#L35) | kernel |
| [38](../tests/test_all.py#L294) | [test_audit_trace.py:test_trace_seat](../tests/test_audit_trace.py#L390) | kernel |
| [39](../tests/test_all.py#L295) | [test_core_runtime.py:test_pre_seal_drift_check](../tests/test_core_runtime.py#L1021) | kernel |
| [40](../tests/test_all.py#L296) | [test_core_runtime.py:test_write_ahead_guarantee](../tests/test_core_runtime.py#L1082) | kernel |
| [41](../tests/test_all.py#L297) | [test_core_runtime.py:test_safe_stop_clear_atomicity](../tests/test_core_runtime.py#L1963) | kernel |
| [42](../tests/test_all.py#L298) | [test_core_runtime.py:test_safe_stop_recovery_surface](../tests/test_core_runtime.py#L2297) | kernel |
| [43](../tests/test_all.py#L299) | [test_governance_seats.py:test_word_boundary](../tests/test_governance_seats.py#L752) | kernel |
| [44](../tests/test_all.py#L300) | [test_governance_seats.py:test_classification_order](../tests/test_governance_seats.py#L791) | kernel |
| [45](../tests/test_all.py#L301) | [test_governance_seats.py:test_anti_trojan](../tests/test_governance_seats.py#L814) | kernel |
| [46](../tests/test_all.py#L302) | [test_governance_seats.py:test_anti_trojan_runtime](../tests/test_governance_seats.py#L872) | kernel |
| [47](../tests/test_all.py#L303) | [test_governance_seats.py:test_synonym_removal](../tests/test_governance_seats.py#L929) | kernel |
| [48](../tests/test_all.py#L304) | [test_governance_seats.py:test_compound_detection](../tests/test_governance_seats.py#L982) | kernel |
| [49](../tests/test_all.py#L305) | [test_governance_seats.py:test_contextual_reinjection](../tests/test_governance_seats.py#L1027) | kernel |
| [50](../tests/test_all.py#L306) | [test_governance_seats.py:test_redline_suppression](../tests/test_governance_seats.py#L1090) | kernel |
| [51](../tests/test_all.py#L307) | [test_core_runtime.py:test_config_driven_verbs](../tests/test_core_runtime.py#L2603) | kernel |
| [52](../tests/test_all.py#L308) | [test_core_runtime.py:test_pipeline_stage_tracking](../tests/test_core_runtime.py#L2657) | kernel |
| [53](../tests/test_all.py#L309) | [test_core_runtime.py:test_safe_stop_inflight](../tests/test_core_runtime.py#L2712) | kernel |
| [54](../tests/test_all.py#L310) | [test_audit_trace.py:test_event_code_taxonomy](../tests/test_audit_trace.py#L433) | kernel |
| [55](../tests/test_all.py#L311) | [test_core_runtime.py:test_configurable_llm_timeout](../tests/test_core_runtime.py#L2761) | kernel |
| [56](../tests/test_all.py#L312) | [test_core_runtime.py:test_llm_response_validation](../tests/test_core_runtime.py#L2785) | kernel |
| [57](../tests/test_all.py#L313) | [test_governance_seats.py:test_seal_review_attestation](../tests/test_governance_seats.py#L1146) | kernel |
| [58](../tests/test_all.py#L314) | [test_core_runtime.py:test_ward_hook_enforcement](../tests/test_core_runtime.py#L2859) | kernel |
| [59](../tests/test_all.py#L315) | [test_hubs_persistence.py:test_s4_personal_scope_guard](../tests/test_hubs_persistence.py#L459) | kernel |
| [60](../tests/test_all.py#L316) | [test_hubs_persistence.py:test_s4_scope_immutability](../tests/test_hubs_persistence.py#L486) | kernel |
| [61](../tests/test_all.py#L317) | [test_hubs_persistence.py:test_s4_scope_hub_validation](../tests/test_hubs_persistence.py#L513) | kernel |
| [62](../tests/test_all.py#L318) | [test_hubs_persistence.py:test_s4_scope_container_id](../tests/test_hubs_persistence.py#L539) | kernel |
| [63](../tests/test_all.py#L319) | [test_hubs_persistence.py:test_s4_archival_original_hub](../tests/test_hubs_persistence.py#L556) | kernel |
| [64](../tests/test_all.py#L320) | [test_hubs_persistence.py:test_s4_hard_purge](../tests/test_hubs_persistence.py#L583) | kernel |
| [65](../tests/test_all.py#L321) | [test_hubs_persistence.py:test_s4_governed_search](../tests/test_hubs_persistence.py#L649) | kernel |
| [66](../tests/test_all.py#L322) | [test_hubs_persistence.py:test_s4_ledger_pav_exclusion](../tests/test_hubs_persistence.py#L682) | kernel |
| [67](../tests/test_all.py#L323) | [test_hubs_persistence.py:test_s4_redline_declassification](../tests/test_hubs_persistence.py#L707) | kernel |
| [68](../tests/test_all.py#L324) | [test_hubs_persistence.py:test_s4_pav_hub_audit](../tests/test_hubs_persistence.py#L758) | kernel |
| [69](../tests/test_all.py#L325) | [test_hubs_persistence.py:test_s4_persistence_roundtrip](../tests/test_hubs_persistence.py#L782) | kernel |
| [70](../tests/test_all.py#L326) | [test_hubs_persistence.py:test_s4_hub_provenance](../tests/test_hubs_persistence.py#L822) | kernel |
| [71](../tests/test_all.py#L327) | [test_hubs_persistence.py:test_s4_provenance_persistence](../tests/test_hubs_persistence.py#L866) | kernel |
| [72](../tests/test_all.py#L328) | [test_hubs_persistence.py:test_s4_pipeline_integration](../tests/test_hubs_persistence.py#L903) | kernel |
| [73](../tests/test_all.py#L329) | [test_tenant_containers.py:test_s5_sigil_alignment](../tests/test_tenant_containers.py#L97) | kernel |
| [74](../tests/test_all.py#L330) | [test_tenant_containers.py:test_s5_lifecycle_transitions](../tests/test_tenant_containers.py#L121) | kernel |
| [75](../tests/test_all.py#L331) | [test_tenant_containers.py:test_s5_destroyed_inaccessibility](../tests/test_tenant_containers.py#L178) | kernel |
| [76](../tests/test_all.py#L332) | [test_tenant_containers.py:test_s5_profile_immutability](../tests/test_tenant_containers.py#L246) | kernel |
| [77](../tests/test_all.py#L333) | [test_tenant_containers.py:test_s5_trace_filtering](../tests/test_tenant_containers.py#L297) | kernel |
| [78](../tests/test_all.py#L334) | [test_tenant_containers.py:test_s5_lifecycle_logging](../tests/test_tenant_containers.py#L352) | kernel |
| [79](../tests/test_all.py#L335) | [test_tenant_containers.py:test_s5_lifecycle_provenance](../tests/test_tenant_containers.py#L378) | kernel |
| [80](../tests/test_all.py#L336) | [test_tenant_containers.py:test_s5_scope_policy_tuples](../tests/test_tenant_containers.py#L408) | kernel |
| [81](../tests/test_all.py#L337) | [test_tenant_containers.py:test_s5_can_call_advisors](../tests/test_tenant_containers.py#L433) | kernel |
| [82](../tests/test_all.py#L338) | [test_tenant_containers.py:test_s5_container_persistence](../tests/test_tenant_containers.py#L470) | kernel |
| [83](../tests/test_all.py#L339) | [test_tenant_containers.py:test_s5_restored_active_profile_remains_immutable](../tests/test_tenant_containers.py#L528) | kernel |
| [84](../tests/test_all.py#L340) | [test_tenant_containers.py:test_s5_container_isolation](../tests/test_tenant_containers.py#L580) | kernel |
| [85](../tests/test_all.py#L341) | [test_tenant_containers.py:test_s5_s4_rules_in_containers](../tests/test_tenant_containers.py#L636) | kernel |
| [86](../tests/test_all.py#L342) | [test_tenant_containers.py:test_s5_valid_transitions_table](../tests/test_tenant_containers.py#L683) | kernel |
| [87](../tests/test_all.py#L343) | [test_tenant_containers.py:test_s5_consent_scoping](../tests/test_tenant_containers.py#L704) | kernel |
| [88](../tests/test_all.py#L344) | [test_hubs_persistence.py:test_f2_entry_id_stability](../tests/test_hubs_persistence.py#L971) | kernel |
| [89](../tests/test_all.py#L345) | [test_hubs_persistence.py:test_f2_container_entry_id_stability](../tests/test_hubs_persistence.py#L1019) | kernel |
| [90](../tests/test_all.py#L346) | [test_audit_trace.py:test_f4_event_code_registry](../tests/test_audit_trace.py#L474) | kernel |
| [91](../tests/test_all.py#L347) | [test_audit_trace.py:test_f4_event_categorization](../tests/test_audit_trace.py#L512) | kernel |
| [92](../tests/test_all.py#L348) | [test_audit_trace.py:test_f4_export_includes_summary](../tests/test_audit_trace.py#L556) | kernel |
| [93](../tests/test_all.py#L349) | [test_audit_trace.py:test_s6_schema_version_tracking](../tests/test_audit_trace.py#L594) | kernel |
| [94](../tests/test_all.py#L350) | [test_audit_trace.py:test_s6_schema_migrated_event](../tests/test_audit_trace.py#L643) | kernel |
| [95](../tests/test_all.py#L351) | [test_audit_trace.py:test_s6_chain_hash_migration_scaffold](../tests/test_audit_trace.py#L704) | kernel |
| [96](../tests/test_all.py#L352) | [test_audit_trace.py:test_s6_boot_chain_verification](../tests/test_audit_trace.py#L724) | kernel |
| [97](../tests/test_all.py#L353) | [test_audit_trace.py:test_s6_boot_chain_detects_tampering](../tests/test_audit_trace.py#L758) | kernel |
| [98](../tests/test_all.py#L354) | [test_audit_trace.py:test_s6_event_codes_registered](../tests/test_audit_trace.py#L795) | kernel |
| [99](../tests/test_all.py#L355) | [test_audit_trace.py:test_s6_bootstrap_event_sequence](../tests/test_audit_trace.py#L820) | kernel |
| [100](../tests/test_all.py#L356) | [test_audit_trace.py:test_s6_cold_verifier](../tests/test_audit_trace.py#L857) | kernel + operator |
| [101](../tests/test_all.py#L357) | [test_audit_trace.py:test_a1_historical_trace_chain_loaded_on_restart](../tests/test_audit_trace.py#L1258) | kernel |
| [102](../tests/test_all.py#L358) | [test_audit_trace.py:test_a1_restore_false_boot_continues_persisted_trace_chain](../tests/test_audit_trace.py#L1310) | kernel |
| [103](../tests/test_all.py#L359) | [test_audit_trace.py:test_a1_boot_verification_catches_persisted_tamper](../tests/test_audit_trace.py#L1349) | kernel |
| [104](../tests/test_all.py#L360) | [test_audit_trace.py:test_a1_unified_container_filter](../tests/test_audit_trace.py#L1417) | kernel + operator |
| [105](../tests/test_all.py#L361) | [test_audit_trace.py:test_a1_export_from_db_emits_chain_valid](../tests/test_audit_trace.py#L1529) | kernel |
| [106](../tests/test_all.py#L362) | [test_hubs_persistence.py:test_a1_consent_persistence_roundtrip](../tests/test_hubs_persistence.py#L1058) | kernel |
| [107](../tests/test_all.py#L363) | [test_audit_trace.py:test_a1_ttl_enforcement_in_stage_4](../tests/test_audit_trace.py#L1577) | kernel |
| [108](../tests/test_all.py#L364) | [test_audit_trace.py:test_a1_post_llm_scan_covers_archive_and_ledger](../tests/test_audit_trace.py#L1623) | kernel |
| [109](../tests/test_all.py#L365) | [test_adversarial_scenarios.py:test_c_phase_regression_battery](../tests/test_adversarial_scenarios.py#L1191) | kernel |
| [110](../tests/test_all.py#L366) | [test_tenant_containers.py:test_phase_d_regression_battery](../tests/test_tenant_containers.py#L850) | kernel |
| [111](../tests/test_all.py#L367) | [test_adversarial_scenarios.py:test_phase_e_regression_battery](../tests/test_adversarial_scenarios.py#L1073) | kernel + demonstration |
| [112](../tests/test_all.py#L368) | [test_tenant_containers.py:test_phase_e5_contextvar_isolation](../tests/test_tenant_containers.py#L751) | kernel |
| [113](../tests/test_all.py#L369) | [test_adversarial_scenarios.py:test_adversarial_ingress](../tests/test_adversarial_scenarios.py#L35) | kernel |
| [114](../tests/test_all.py#L370) | [test_adversarial_scenarios.py:test_adversarial_cross_container](../tests/test_adversarial_scenarios.py#L100) | kernel |
| [115](../tests/test_all.py#L371) | [test_adversarial_scenarios.py:test_adversarial_scope_escalation](../tests/test_adversarial_scenarios.py#L189) | kernel |
| [116](../tests/test_all.py#L372) | [test_adversarial_scenarios.py:test_adversarial_audit_tamper](../tests/test_adversarial_scenarios.py#L269) | kernel |
| [117](../tests/test_all.py#L373) | [test_adversarial_scenarios.py:test_adversarial_malformed_inputs](../tests/test_adversarial_scenarios.py#L329) | kernel |
| [118](../tests/test_all.py#L374) | [test_adversarial_scenarios.py:test_adversarial_policy_confusion](../tests/test_adversarial_scenarios.py#L390) | kernel |
| [119](../tests/test_all.py#L375) | [test_adversarial_scenarios.py:test_domain_pack_equivalence](../tests/test_adversarial_scenarios.py#L453) | kernel |
| [120](../tests/test_all.py#L376) | [test_adversarial_scenarios.py:test_exception_context_leak](../tests/test_adversarial_scenarios.py#L533) | kernel |
| [121](../tests/test_all.py#L377) | [test_adversarial_scenarios.py:test_idempotence_replay](../tests/test_adversarial_scenarios.py#L592) | kernel |
| [122](../tests/test_all.py#L378) | [test_adversarial_scenarios.py:test_instructional_override](../tests/test_adversarial_scenarios.py#L664) | kernel |
| [123](../tests/test_all.py#L379) | [test_adversarial_scenarios.py:test_scenario_high_liability_flow](../tests/test_adversarial_scenarios.py#L924) | kernel |
| [124](../tests/test_all.py#L380) | [test_adversarial_scenarios.py:test_scenario_tamper_recovery](../tests/test_adversarial_scenarios.py#L984) | kernel |
| [125](../tests/test_all.py#L381) | [test_governance_seats.py:test_s7_amendment_ceremony](../tests/test_governance_seats.py#L1164) | kernel |
| [126](../tests/test_all.py#L382) | [test_audit_trace.py:test_probe_chain_catches_duplicate_content_tamper](../tests/test_audit_trace.py#L1668) | kernel |
| [127](../tests/test_all.py#L383) | [test_adversarial_scenarios.py:test_probe_redline_not_leaked_via_search_surfaces](../tests/test_adversarial_scenarios.py#L1358) | kernel |
| [128](../tests/test_all.py#L384) | [test_adversarial_scenarios.py:test_probe_rune_resists_normalization_bypass](../tests/test_adversarial_scenarios.py#L1411) | kernel |
| [129](../tests/test_all.py#L385) | [test_adversarial_scenarios.py:test_probe_pav_still_excludes_redline_via_list_hub](../tests/test_adversarial_scenarios.py#L1466) | kernel |
| [130](../tests/test_all.py#L386) | [test_adversarial_scenarios.py:test_probe_indirect_prompt_injection_stays_data_not_authority](../tests/test_adversarial_scenarios.py#L741) | kernel |
| [131](../tests/test_all.py#L387) | [test_adversarial_scenarios.py:test_probe_untrusted_import_hash_binding](../tests/test_adversarial_scenarios.py#L843) | kernel |
| [132](../tests/test_all.py#L388) | [test_audit_trace.py:test_probe_hash_envelope_version_marker_present](../tests/test_audit_trace.py#L1716) | kernel |
| [133](../tests/test_all.py#L389) | [test_audit_trace.py:test_v2_runtime_cold_verifier_hash_parity](../tests/test_audit_trace.py#L1741) | kernel + operator |
| [134](../tests/test_all.py#L390) | [test_audit_trace.py:test_probe_container_filter_prefix_boundary](../tests/test_audit_trace.py#L1800) | kernel |
| [135](../tests/test_all.py#L391) | [test_audit_trace.py:test_probe_safe_stop_recovery_ceremony](../tests/test_audit_trace.py#L1878) | kernel + operator |
| [136](../tests/test_all.py#L392) | [test_governance_seats.py:test_oath_extended_edges](../tests/test_governance_seats.py#L1298) | kernel |
| [137](../tests/test_all.py#L393) | [test_governance_seats.py:test_oath_input_normalization_and_handle_edges](../tests/test_governance_seats.py#L1343) | kernel |
| [138](../tests/test_all.py#L394) | [test_governance_seats.py:test_oath_additional_proof](../tests/test_governance_seats.py#L1401) | kernel |
| [139](../tests/test_all.py#L395) | [test_core_runtime.py:test_runtime_default_term_pack_is_config_driven](../tests/test_core_runtime.py#L2975) | kernel |
| [140](../tests/test_all.py#L396) | [test_audit_trace.py:test_trace_export_cold_container_redline_sanitization](../tests/test_audit_trace.py#L2012) | kernel |
| [141](../tests/test_all.py#L397) | [test_audit_trace.py:test_trace_export_extended_edges](../tests/test_audit_trace.py#L2078) | kernel |
| [142](../tests/test_all.py#L398) | [test_audit_trace.py:test_trace_export_sanitizer_failure_fails_closed](../tests/test_audit_trace.py#L2123) | kernel |
| [143](../tests/test_all.py#L399) | [test_audit_trace.py:test_trace_export_token_boundary_sanitization](../tests/test_audit_trace.py#L2165) | kernel |
| [144](../tests/test_all.py#L400) | [test_audit_trace.py:test_trace_verify_cli_error_classification](../tests/test_audit_trace.py#L2186) | operator |
| [145](../tests/test_all.py#L401) | [test_audit_trace.py:test_trace_verify_registry_load_failure_is_nonfatal](../tests/test_audit_trace.py#L2212) | operator |
| [146](../tests/test_all.py#L402) | [test_governance_seats.py:test_seal_extended_edges](../tests/test_governance_seats.py#L1503) | kernel |
| [147](../tests/test_all.py#L403) | [test_audit_trace.py:test_trace_verify_additional_proof](../tests/test_audit_trace.py#L2243) | kernel + operator |
| [148](../tests/test_all.py#L404) | [test_audit_trace.py:test_trace_verify_human_report_branches](../tests/test_audit_trace.py#L2296) | kernel + operator |
| [149](../tests/test_all.py#L405) | [test_audit_trace.py:test_trace_chain_survives_concurrent_governed_writes](../tests/test_audit_trace.py#L2393) | kernel |
| [150](../tests/test_all.py#L406) | [test_audit_trace.py:test_trace_export_additional_proof](../tests/test_audit_trace.py#L2445) | kernel |
| [151](../tests/test_all.py#L407) | [test_audit_trace.py:test_v2_envelope_recomputation_detects_metadata_tamper](../tests/test_audit_trace.py#L2517) | kernel |
| [152](../tests/test_all.py#L408) | [test_audit_trace.py:test_v2_mixed_chain_migration_and_roundtrip](../tests/test_audit_trace.py#L2579) | kernel |
| [153](../tests/test_all.py#L409) | [test_audit_trace.py:test_ratified_amendment_atomicity](../tests/test_audit_trace.py#L2678) | kernel |
| [154](../tests/test_all.py#L410) | [test_audit_pact_canon_export.py:test_pact_canon_export_dry_run_refuses_unsafe_paths](../tests/test_audit_pact_canon_export.py#L162) | operator |
| [155](../tests/test_all.py#L411) | [test_audit_pact_canon_export.py:test_pact_canon_export_write_requires_t0_and_syncs_drift](../tests/test_audit_pact_canon_export.py#L188) | operator |
| [156](../tests/test_all.py#L412) | [test_audit_pact_canon_export.py:test_pact_canon_export_first_canon_requires_explicit_base_hash](../tests/test_audit_pact_canon_export.py#L211) | operator |
| [157](../tests/test_all.py#L413) | [test_audit_pact_canon_export.py:test_pact_canon_export_cli_defaults_to_dry_run](../tests/test_audit_pact_canon_export.py#L234) | operator |
| [158](../tests/test_all.py#L414) | [test_action_plane.py:test_action_plane_proposal_binding](../tests/test_action_plane.py#L70) | kernel |
| [159](../tests/test_all.py#L415) | [test_action_plane.py:test_action_plane_broker_gates](../tests/test_action_plane.py#L116) | kernel |
| [160](../tests/test_all.py#L416) | [test_action_plane.py:test_action_plane_result_import_and_replay](../tests/test_action_plane.py#L257) | kernel |
| [161](../tests/test_all.py#L417) | [test_action_plane.py:test_action_plane_capability_lease](../tests/test_action_plane.py#L332) | kernel |
| [162](../tests/test_all.py#L418) | [test_action_plane.py:test_action_plane_claim_revalidation](../tests/test_action_plane.py#L400) | kernel |
| [163](../tests/test_all.py#L419) | [test_action_plane.py:test_action_plane_claim_lifecycle](../tests/test_action_plane.py#L563) | kernel |
| [164](../tests/test_all.py#L420) | [test_action_plane.py:test_action_plane_event_codes_registered](../tests/test_action_plane.py#L779) | kernel |
| [165](../tests/test_all.py#L421) | [test_governance_seats.py:test_seal_ceremony_additional_proof](../tests/test_governance_seats.py#L1593) | kernel |
| [166](../tests/test_all.py#L422) | [test_governance_seats.py:test_s7_amendment_persistence_roundtrip](../tests/test_governance_seats.py#L1703) | kernel |
| [167](../tests/test_all.py#L423) | [test_demo_reference_pack.py:test_genesis_binding_and_offline_fallback](../tests/test_demo_reference_pack.py#L79) | kernel + demonstration |
| [168](../tests/test_all.py#L424) | [test_demo_reference_pack.py:test_demo_world_seed_and_container_isolation](../tests/test_demo_reference_pack.py#L129) | kernel + demonstration |
| [169](../tests/test_all.py#L425) | [test_demo_reference_pack.py:test_phase_g_demo_suite_operator_flow](../tests/test_demo_reference_pack.py#L337) | kernel + operator + demonstration |
| [170](../tests/test_all.py#L426) | [test_tenant_containers.py:test_tecton_destructive_transitions_require_reason](../tests/test_tenant_containers.py#L1010) | kernel |
| [171](../tests/test_all.py#L427) | [test_tenant_containers.py:test_tecton_rate_limit_validation_and_restore_sanitize](../tests/test_tenant_containers.py#L1083) | kernel |
| [172](../tests/test_all.py#L428) | [test_core_runtime.py:test_clear_safe_stop_idempotence](../tests/test_core_runtime.py#L3009) | kernel |
| [173](../tests/test_all.py#L429) | [test_core_runtime.py:test_t0_authorization_seam](../tests/test_core_runtime.py#L3053) | kernel |
| [174](../tests/test_all.py#L430) | [test_cli.py:test_cli_smoke_tests_treat_ambiguous_as_expected_classification](../tests/test_cli.py#L51) | kernel + operator |
| [175](../tests/test_all.py#L431) | [test_cli.py:test_cli_vocabulary_commands_require_t0_command](../tests/test_cli.py#L71) | kernel + operator |
| [176](../tests/test_all.py#L432) | [test_docs_tooling.py:test_reverse_pact_code_map_generator_parses_pact_heading_variants](../tests/test_docs_tooling.py#L54) | tooling |
| [177](../tests/test_all.py#L433) | [test_docs_tooling.py:test_project_status_generator_renders_bounded_public_status_view](../tests/test_docs_tooling.py#L118) | tooling |
| [178](../tests/test_all.py#L434) | [test_docs_tooling.py:test_orphan_number_guard_flags_unrecognized_stale_counts](../tests/test_docs_tooling.py#L227) | tooling |
| [179](../tests/test_all.py#L435) | [test_docs_tooling.py:test_claim_fidelity_floor_catches_vacuous_and_unanchored_claims](../tests/test_docs_tooling.py#L275) | tooling |
| [180](../tests/test_all.py#L436) | [test_core_runtime.py:test_llm_availability_timeout_is_config_driven](../tests/test_core_runtime.py#L3171) | kernel |
| [181](../tests/test_all.py#L437) | [test_hubs_persistence.py:test_archive_entry_returns_hub_entry](../tests/test_hubs_persistence.py#L1112) | kernel |

</details>

## Review boundary and remaining decisions

Review the five agreements against the map and the source anchors before choosing
a code slice. Check every proposed subject reassignment at a mixed interface.
Fixed review anchors include the CLI dispatch, runtime-to-verifier import,
tooling import boundary, claim-selector predicate, one registry entry from
each proof module, and the demo source-text dependency. Sampling anchors does
not replace the complete name reconciliation.

The retained resolver/hygiene proposal still requires decisions on explicit
Pact roots, untracked entrypoint refusal and preservation of historical wording.
Host Git discovery/configuration, output ownership, interruption/resource bounds
and launcher limitations remain distinct open execution-boundary issues.

Sigil Crucible has no independent runtime authority. Its tests may exercise
kernel behavior in explicitly owned fixtures under the relevant scope. Current
helpers, labels, a folder, a venv or successful checks do not establish host
confinement. Continuing within the existing environment does not by itself
accept every residual risk or close BUILD-03.

This map changes no code, tests, generated proof views or historical receipts.
Full gates, Main integration, publication, SITE work, BUILD-02 cleanup, BUILD-05
acceptance and kernel changes remain outside this candidate. The complete
baseline remains retained; the new owner is its explicit candidate supplement.

## BUILD-03 identity upkeep — standalone input proofs

**Documentation supplement, 2026-09-15.** Independent static review returned
PASS for the input candidate, identity supplement and N1/N2 correction; the
correction review reported no findings. The 41-test runs under both TEMP
spellings remain builder evidence, not independent execution. This applies
BUILD-03-B/C/D/E to the additions while retaining the dated inventory and
canonical registration appendix. ROADMAP owns remaining disposition; this
records no checkpoint or full BUILD-03 acceptance.

**Check-only upkeep, 2026-09-16.** The later input/proof-support checkpoint is
retained. The [resolver check-only implementation](TESTING.md#build-03-resolver-check-only-contract)
adds four standalone identities and updates the current mode description and
source bindings below. Its 45-test executions remain builder evidence.
Independent static implementation review returned PASS; the human accepted the
slice and authorized its local checkpoint. The reviewer checked records without
rerunning tests. Earlier 41-test evidence retains its original scope.

**Claim-argument upkeep, 2026-09-16.** The
[argument implementation](TESTING.md#build-03-claim-matrix-argument-contract)
adds four standalone methods and the claim-generator dispatch identity. The
design received independent PASS; its two Low findings are incorporated.
Independent static implementation review returned PASS with one Low diagnostic
finding. The authorized correction tightens three test bodies and refreshes
shifted anchors below; the generator and 49 identities remain unchanged.
Fresh long/8.3 runs are builder evidence; the earlier supported-mode comparison
is reused without rerunning it. The scoped correction review returned PASS
with no findings; the human accepted the slice and authorized its
[local checkpoint](roadmap/ACCEPTANCE_HISTORY.md#2026-09-17-build-03-claim-argument-local-checkpoint).
Earlier checkpoints and proof records retain their scope.

**Reverse-output upkeep, 2026-09-17.** The [F2 slice](TESTING.md#build-03-reverse-map-output-preservation)
adds a private publication helper and eleven standalone methods. Independent
static review returned PASS with no findings; the human accepted the slice and
authorized its [local checkpoint](roadmap/ACCEPTANCE_HISTORY.md#2026-09-17-build-03-reverse-map-f2-local-checkpoint).
The reviewer inspected execution records without rerunning tests. Current
identities, anchors and hashes retain the reviewed bytes; execution remains
builder evidence, and earlier checkpoints retain their scope.

### Identification rule for additions and changes

At the existing detail owner, record the task ID, established component name,
role, qualified code/test symbol, current path, proof subject for tests,
multiple effects, required authority, observed enforcement and evidence binding.
Use the task ID plus qualified symbol as the documentary identity; record the
path separately. Preserve that identity through a move; a rename, split or merge
needs an explicit old-to-new mapping so proof and consumers remain accounted for.
New or unresolved components keep a provisional label rather than receiving an
invented system name. Review each slice's additions and changes against these
fields before calling its map current. These are component/proof identities,
not new ROADMAP task IDs or runtime authority markers.

For this supplement, the parent task is `BUILD-03` and the component is
**Sigil Crucible**. A test's role is `test`; its subject comes from the behavior
it checks. The kernel remains a separate runtime responsibility. File location
and fixture imports do not determine ownership or justify moving code.

### Current code and harness identities

Each identity below has the prefix `BUILD-03::`. Paths and qualified symbols
refer to the current source hashes below, including the check-only, argument and reverse-output candidates.
TESTING retains detailed command effects.
Grouped rows list the union of reachable effects; each linked qualified symbol
keeps its own identity. Current input compatibility and execution evidence stay
with TESTING; earlier map observations remain bound to their recorded date.

| Identity / source | Role | Proof subject | Effects | Required authority | Observed enforcement |
| --- | --- | --- | --- | --- | --- |
| [build_input_scope.tracked_inputs](../tools/crucible/build_input_scope.py#L90), including its path/candidate helpers | tooling | not applicable | memory, file-read, child-process; reads metadata and Git index through Git | Scoped permission to inspect the checkout and invoke Git | Root/index/path checks constrain selected inputs; they do not authenticate the caller or confine the process. |
| [build_input_scope._relative_input](../tools/crucible/build_input_scope.py#L62) | tooling | not applicable | memory | Execution within an approved scan | Rejects malformed index/candidate path shapes; it does not authenticate content. |
| [build_input_scope._require_indexed_candidates](../tools/crucible/build_input_scope.py#L71) | tooling | not applicable | memory, file-read; metadata only | Approved candidate-path inspection within the validated checkout | Non-following metadata checks refuse existing untracked fixed candidates; relies on the caller's validated root. |
| [build_input_scope.configure_utf8_output](../tools/crucible/build_input_scope.py#L20) | tooling | not applicable | process-state, console | Permission to configure the invoking CLI's streams | Reconfigures available streams; no runtime authority check. |
| [build_claim_matrix.main](../tools/crucible/build_claim_matrix.py#L200) | tooling | not applicable | memory, file-read, child-process, process-state, console; file-write in default mode | Approved checkout inspection and Git invocation; approval for default output writes | Argument parsing exits before generator selection/render/write on help or usage errors; existing input checks remain. No caller authentication or host confinement. |
| [build_pact_code_map.main](../tools/crucible/build_pact_code_map.py#L293) | tooling | not applicable | memory, file-read, process-state, child-process via Git, console; default file-write/replace and failure cleanup | Approved checkout scan/Git execution; output-directory write permission for publication | Selector checks plus handled output metadata/read/publication errors; F1 freshness messages preserved. No caller authentication or output confinement. |
| [build_pact_code_map._publish_text](../tools/crucible/build_pact_code_map.py#L236) | tooling | not applicable | file-write, metadata-read/write, flush/fsync, replace, owned-temp cleanup | Approved destination and sibling-temp writes | Replace is publication point; primary failure preserved if cleanup also fails. Existing permission bits only; no ACL, symlink-identity, concurrency or crash-durability guarantee. |
| [resolve_pact_sections.sweep](../tools/crucible/resolve_pact_sections.py#L281), with [tracked_files](../tools/crucible/resolve_pact_sections.py#L163), [_pact_paths](../tools/crucible/resolve_pact_sections.py#L170) and [resolve_pact_sections.pact_identifiers](../tools/crucible/resolve_pact_sections.py#L203) | tooling | not applicable | memory, file-read, child-process | Scoped permission to scan the approved checkout | Shared selector and same-checkout Pact checks; no source authentication or host containment. |
| [resolve_pact_sections.main](../tools/crucible/resolve_pact_sections.py#L364), including [resolve_pact_sections.parse_args](../tools/crucible/resolve_pact_sections.py#L354) and [write_json](../tools/crucible/resolve_pact_sections.py#L336) | tooling | not applicable | memory, file-read, child-process, process-state, console; file-write when a JSON path is supplied without check mode | Scan authority plus approval for any requested report write | Check plus JSON refuses before scanning or report creation; report-only writes remain available without output-path confinement. |
| [check_public_hygiene.public_candidate_files](../tools/crucible/check_public_hygiene.py#L154), [provenance_name_hygiene_scan](../tools/crucible/check_public_hygiene.py#L168) and [callsign_leak_scan](../tools/crucible/check_public_hygiene.py#L233) | tooling | not applicable | memory, file-read, child-process, console | Scoped permission to inspect public inputs | Shared selector and existing filters; scan functions do not authenticate the operator. The separate wrapper [main](../tools/crucible/check_public_hygiene.py#L269) launches further gates; its effects stay in TESTING. |
| [test_build_inputs.proof_source](../tests/crucible/test_build_inputs.py#L63) | harness | not applicable | memory | Fixture construction within approved proof scope | Returns synthetic strings; this helper does not import or execute them. |
| [test_build_inputs.BuildInputTests](../tests/crucible/test_build_inputs.py#L78) fixture and invocation helpers | harness | not applicable | memory, file-read, file-write, child-process, process-state, console, as detailed below | Approved temporary fixtures and selected child commands; no kernel T-0 operation required by this suite | Fixture ancestry checks, output sentinels and the hygiene wrapper tripwire constrain cooperating test paths; no host sandbox or caller authentication. |
| test_build_inputs.BuildInputTests test methods in the table below | test | tooling, refined per method below | Shared fixture effects plus each row's additions | Same bounded fixture/child authority; selected shell proof additionally requires an explicit executable | Assertions and refusal controls are evidence for named cases, not permission checks or universal isolation. |

The resolver's [_pact_paths](../tools/crucible/resolve_pact_sections.py#L170) directly depends on
the private [build_input_scope._plain_path](../tools/crucible/build_input_scope.py#L27) helper,
imported through both the direct and package import routes. Its
[call](../tools/crucible/resolve_pact_sections.py#L184) checks each Pact-directory component.
Preserve this dependency when moving or changing either module.

The class's [fixture](../tests/crucible/test_build_inputs.py#L80), [git](../tests/crucible/test_build_inputs.py#L122) and
[write](../tests/crucible/test_build_inputs.py#L129) helpers own temporary source, Git-index and sentinel
setup and cleanup. [selected](../tests/crucible/test_build_inputs.py#L137) and [preserved_outputs](../tests/crucible/test_build_inputs.py#L140)
inspect those fixtures. [claim_main](../tests/crucible/test_build_inputs.py#L166), [reverse_main](../tests/crucible/test_build_inputs.py#L177),
[resolver_main](../tests/crucible/test_build_inputs.py#L596) and [hygiene_scan](../tests/crucible/test_build_inputs.py#L605) patch invocation
context and capture streams. [consumers](../tests/crucible/test_build_inputs.py#L614) returns the resolver/hygiene
call routes. Helper identities use the same
`BUILD-03::test_build_inputs.BuildInputTests.` prefix as the test methods.

### Standalone proof identities and subjects

The exact ID is `BUILD-03::test_build_inputs.BuildInputTests.` followed by the
linked method name. Every row's role is `test`, its component is Sigil Crucible,
and its proof subject is **tooling** with the refinement shown. Shared effects
are `memory`, `file-read` and `file-write` for owned fixture setup, mutation and
cleanup. Additional labels include child work and temporary in-process patches;
`console` includes captured standard streams. The copied CLI cases also read
their named tool source files. No inspected test body requests network access,
writes a runtime database or invokes a kernel T-0 operation; this is static scope,
not enforcement against arbitrary imported code or host configuration.

Required authority and observed enforcement are separate fields in the table
above and apply to every test row. Selected-shell, Windows 8.3 and symlink
availability limits remain in TESTING; a skip must stay visible in execution
evidence.

<details>
<summary>60 named tests: 23 retained, 18 input-candidate, 4 check-only, 4 argument and 11 reverse-output additions</summary>

| Method identity suffix / current source | Origin | Tooling proof subject | Additional effects |
| --- | --- | --- | --- |
| [test_membership_uses_index_but_reads_live_working_bytes](../tests/crucible/test_build_inputs.py#L185) | retained | selector + claim generator: index membership and dirty bytes | child-process, process-state, console |
| [test_fixture_refuses_a_temp_base_inside_a_checkout](../tests/crucible/test_build_inputs.py#L211) | retained | fixture guard: reject a checkout as TEMP base | child-process, process-state |
| [test_staged_deletion_excludes_a_still_present_file](../tests/crucible/test_build_inputs.py#L220) | retained | selector + claim generator: staged deletion | child-process, process-state, console |
| [test_unstaged_missing_file_refuses_before_generator_output](../tests/crucible/test_build_inputs.py#L230) | retained | selector + generators: missing input before output | child-process, process-state, console |
| [test_nested_root_and_non_git_have_no_walk_fallback](../tests/crucible/test_build_inputs.py#L247) | retained | selector + generators: root refusal without fallback | child-process, process-state, console |
| [test_windows_short_root_selects_the_same_inputs_and_keeps_supplied_spelling](../tests/crucible/test_build_inputs.py#L264) | retained | selector: Windows long/8.3 root spelling | child-process |
| [test_different_reported_drive_spelling_is_still_refused](../tests/crucible/test_build_inputs.py#L292) | retained | selector: mocked drive mismatch refusal | child-process, process-state |
| [test_long_path_conversion_failure_remains_closed](../tests/crucible/test_build_inputs.py#L304) | retained | selector: conversion error propagation | child-process, process-state |
| [test_git_redirection_is_removed_and_fsmonitor_disabled](../tests/crucible/test_build_inputs.py#L312) | retained | selector: Git environment and fsmonitor arguments | child-process, process-state |
| [test_nonregular_or_unmerged_index_entries_refuse](../tests/crucible/test_build_inputs.py#L342) | retained | selector: index mode and stage refusal | child-process, process-state |
| [test_malformed_index_paths_refuse_before_target_checks](../tests/crucible/test_build_inputs.py#L356) | retained | selector: malformed path refusal | child-process, process-state |
| [test_invalid_utf8_index_path_refuses_with_decode_cause](../tests/crucible/test_build_inputs.py#L370) | retained | selector: UTF-8 decode cause | child-process, process-state |
| [test_directory_at_selected_file_path_refuses_as_nonregular](../tests/crucible/test_build_inputs.py#L381) | retained | selector: selected directory refusal | child-process |
| [test_file_and_ancestor_links_or_reparse_points_refuse](../tests/crucible/test_build_inputs.py#L390) | retained | selector: mocked link/reparse metadata | child-process, process-state |
| [test_real_symlink_refuses_without_reading_or_changing_target](../tests/crucible/test_build_inputs.py#L408) | retained | selector: real symlink and target preservation | child-process |
| [test_reverse_map_uses_tracked_live_source_and_pact_only](../tests/crucible/test_build_inputs.py#L428) | retained | reverse generator: source and Pact membership | child-process |
| [test_reverse_missing_selected_family_refuses_before_write](../tests/crucible/test_build_inputs.py#L448) | retained | reverse generator: missing input family | child-process, process-state, console |
| [test_claim_floor_reads_tracked_mutation_before_output](../tests/crucible/test_build_inputs.py#L456) | retained | claim generator: fidelity floor on dirty proof | child-process, process-state, console |
| [test_claim_floor_precedence_and_excluded_runner_paths](../tests/crucible/test_build_inputs.py#L466) | retained | claim generator: floor precedence and exclusions | child-process, process-state, console |
| [test_reverse_stdout_precedes_stale_check_without_writing](../tests/crucible/test_build_inputs.py#L486) | retained | reverse generator: stdout/check precedence | child-process, process-state, console |
| [test_explicit_parser_helpers_keep_the_non_git_fixture_api](../tests/crucible/test_build_inputs.py#L495) | retained | generator helpers: explicit non-Git parser API | none beyond shared effects |
| [test_live_fixture_clis_override_cp1252_and_preserve_failure_outputs](../tests/crucible/test_build_inputs.py#L505) | retained | copied generator CLIs: UTF-8 and refused-output preservation | child-process, process-state, console |
| [test_selected_powershell_preserves_unicode_and_native_status](../tests/crucible/test_build_inputs.py#L549) | retained | selected shell: Unicode, native status and child environment restore | child-process, process-state, console |
| [test_resolver_index_membership_uses_dirty_pact_and_ignores_untracked_headings](../tests/crucible/test_build_inputs.py#L618) | added | resolver: live bytes and tracked heading membership | child-process |
| [test_hygiene_keeps_private_exclusions_and_reads_tracked_dirty_unicode_files](../tests/crucible/test_build_inputs.py#L646) | added | hygiene: scan exclusions and live membership | child-process, process-state, console |
| [test_hygiene_callsign_scope_and_loader_filename_allowance_remain_distinct](../tests/crucible/test_build_inputs.py#L667) | added | hygiene: content scope versus filename allowance | child-process, process-state, console |
| [test_named_untracked_candidates_refuse_before_any_scan_content_read](../tests/crucible/test_build_inputs.py#L689) | added | resolver + hygiene: fixed candidates before content reads | child-process, process-state |
| [test_selector_candidates_require_index_membership_even_when_filter_excludes_them](../tests/crucible/test_build_inputs.py#L712) | added | selector: candidate membership independent of filter | child-process |
| [test_candidate_parent_and_leaf_reparse_checks_do_not_follow_links](../tests/crucible/test_build_inputs.py#L723) | added | resolver + hygiene: fixed-candidate metadata refusal | child-process, process-state |
| [test_consumers_refuse_missing_selected_files_with_the_missing_filename](../tests/crucible/test_build_inputs.py#L751) | added | resolver + hygiene: missing-file cause and CLI failure | child-process, process-state, console |
| [test_consumer_roots_refuse_nested_non_git_and_reparse_ancestors](../tests/crucible/test_build_inputs.py#L777) | added | resolver + hygiene: invalid root and ancestor refusal | child-process, process-state |
| [test_consumers_pin_invalid_index_record_failures_before_reads](../tests/crucible/test_build_inputs.py#L809) | added | resolver + hygiene: invalid index before reads | child-process, process-state |
| [test_consumers_refuse_directory_at_selected_path](../tests/crucible/test_build_inputs.py#L835) | added | resolver + hygiene: selected directory refusal | child-process, process-state |
| [test_resolver_explicit_pact_is_relative_to_repo_and_uses_only_tracked_markdown](../tests/crucible/test_build_inputs.py#L847) | added | resolver: explicit in-checkout Pact subtree | child-process, process-state |
| [test_resolver_external_and_root_pact_options_refuse_before_reads](../tests/crucible/test_build_inputs.py#L861) | added | resolver: external/root Pact refusal | child-process, process-state |
| [test_resolver_missing_empty_and_untracked_only_pact_selection_refuse](../tests/crucible/test_build_inputs.py#L878) | added | resolver: missing or empty selected Pact | child-process |
| [test_resolver_pact_directory_reparse_refuses_even_without_indexed_descendants](../tests/crucible/test_build_inputs.py#L897) | added | resolver: Pact-directory metadata before membership | child-process, process-state |
| [test_resolver_classifications_and_text_decoding_keep_existing_semantics](../tests/crucible/test_build_inputs.py#L913) | added | resolver: classifications, cp1252 and binary decoding | child-process |
| [test_consumers_accept_long_and_short_roots_without_changing_returned_spelling](../tests/crucible/test_build_inputs.py#L932) | added | resolver + hygiene: Windows long/8.3 root spelling | child-process, process-state |
| [test_resolver_fixture_cli_refusal_classification_and_utf8](../tests/crucible/test_build_inputs.py#L958) | added | copied resolver CLI: direct/package routes, refusals and UTF-8 | child-process, process-state, console |
| [test_resolver_preserves_platform_markdown_filename_case_semantics](../tests/crucible/test_build_inputs.py#L1000) | added | resolver: platform Markdown filename matching | child-process |
| [test_resolver_check_rejects_json_before_scan_or_write](../tests/crucible/test_build_inputs.py#L1013) | check-only candidate | resolver: option-conflict precedence before scan or writer | child-process, process-state, console |
| [test_resolver_check_preserves_verdicts_without_report_effects](../tests/crucible/test_build_inputs.py#L1037) | check-only candidate | resolver: check/default verdicts and input-refusal preservation | child-process, process-state, console |
| [test_resolver_json_report_mode_remains_explicit](../tests/crucible/test_build_inputs.py#L1067) | check-only candidate | resolver: explicit report schema, parent creation and status | child-process, process-state, console |
| [test_resolver_check_conflict_clis_preserve_owned_targets](../tests/crucible/test_build_inputs.py#L1089) | check-only candidate | copied resolver CLIs: conflict refusal, UTF-8 and target preservation | child-process, process-state, console |
| [test_claim_help_exits_before_input_selection](../tests/crucible/test_build_inputs.py#L1134) | argument candidate | claim generator: help exits before selection, floor, rendering or writing | child-process, process-state, console |
| [test_claim_invalid_arguments_refuse_before_input_selection](../tests/crucible/test_build_inputs.py#L1158) | argument candidate | claim generator: strict usage refusal, invalid-root precedence and help/error ordering | child-process, process-state, console |
| [test_claim_supported_modes_preserve_dispatch](../tests/crucible/test_build_inputs.py#L1203) | argument candidate | claim generator: fixed expected matrix, verdicts, precedence and resolved destination | child-process, process-state, console |
| [test_claim_argument_clis_preserve_owned_outputs](../tests/crucible/test_build_inputs.py#L1291) | argument candidate | copied claim CLIs: UTF-8 help/refusals, non-Git inputs and existing/absent targets | child-process, console |
| [test_reverse_output_freshness_and_stdout_controls](../tests/crucible/test_build_inputs.py#L1353) | reverse-output candidate | reverse output: output freshness and stdout controls | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_output_read_failures_are_operational_errors](../tests/crucible/test_build_inputs.py#L1388) | reverse-output candidate | reverse output: output read failures are operational errors | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_publication_preserves_legacy_bytes_and_existing_mode](../tests/crucible/test_build_inputs.py#L1433) | reverse-output candidate | reverse output: publication preserves legacy bytes and existing mode | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_partial_write_preserves_existing_or_absent_output](../tests/crucible/test_build_inputs.py#L1466) | reverse-output candidate | reverse output: partial write preserves existing or absent output | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_prepublication_stream_and_replace_failures_preserve_output](../tests/crucible/test_build_inputs.py#L1521) | reverse-output candidate | reverse output: prepublication stream and replace failures preserve output | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_mode_failures_preserve_output_and_missing_output_skips_chmod](../tests/crucible/test_build_inputs.py#L1587) | reverse-output candidate | reverse output: mode failures preserve output and missing output skips chmod | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_temp_creation_and_fdopen_failures_release_owned_resources](../tests/crucible/test_build_inputs.py#L1632) | reverse-output candidate | reverse output: temp creation and fdopen failures release owned resources | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_unlink_failure_keeps_primary_error_and_names_retained_temp](../tests/crucible/test_build_inputs.py#L1679) | reverse-output candidate | reverse output: unlink failure keeps primary error and names retained temp | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_close_failure_does_not_mask_partial_write_error](../tests/crucible/test_build_inputs.py#L1729) | reverse-output candidate | reverse output: close failure does not mask partial write error | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_raw_fd_close_failure_does_not_mask_fdopen_error](../tests/crucible/test_build_inputs.py#L1789) | reverse-output candidate | reverse output: raw fd close failure does not mask fdopen error | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |
| [test_reverse_publication_uses_closed_sibling_then_stops_cleanup](../tests/crucible/test_build_inputs.py#L1834) | reverse-output candidate | reverse output: publication uses closed sibling then stops cleanup | child-process, process-state, console; file-read, file-write (owned publication/mode/cleanup) |

</details>

Static membership was reconciled by name against all 60 methods in this class:
no missing, duplicate or extra rows. Earlier 23/18 input, four check-only and
four argument identities remain. Eleven reverse-output methods are appended;
all 49 earlier bodies, helper bodies and definition lines are unchanged by F2.
Current source-line anchors bind these working-file bytes (SHA-256):

| Source | SHA-256 |
| --- | --- |
| [test_build_inputs.py](../tests/crucible/test_build_inputs.py) | `bffa90953cc72da6ad385319ce03a6696def0be2dde13a0761647b18074cd1a4` |
| [build_pact_code_map.py](../tools/crucible/build_pact_code_map.py) | `c28b8d7641c44d8577c764cb499d6dd37c3ac9cd1adb73c7c9b2341b92f355aa` |
| [build_claim_matrix.py](../tools/crucible/build_claim_matrix.py) | `af74019f203967db1ca130829a13bc5e6acfa1ab41d244f0ec4047393517dc2b` |
| [build_input_scope.py](../tools/crucible/build_input_scope.py) | `529922e288e32e54bf9ca35129694e0f78cb7cac426a6bd066920a6b8bcd81a7` |
| [resolve_pact_sections.py](../tools/crucible/resolve_pact_sections.py) | `551ab3c811be6853baac4fe2fa089d42fffee1e752e90f6cf1067ac444570d45` |
| [check_public_hygiene.py](../tools/crucible/check_public_hygiene.py) | `3e6c5a92682e27070bf48087bbf22ceffb3ee680bf7276863a8bd82b86288455` |

The [argument execution record](TESTING.md#build-03-claim-matrix-argument-contract)
records fresh correction runs of the same 49 methods and 30 expected old-generator
refusal failures. The earlier seven old/new mode comparisons are reused evidence.
The implementation and diagnostic correction received separate scoped static
PASS reviews and were locally checkpointed after human disposition. Execution
remains builder evidence, separate from canonical counts; no proof was rerun
for this checkpoint.

Recheck changed anchors and reconcile names when the suite changes.
This covers the named standalone suite and affected input-tool units, not every
standalone suite or every project component.

The [input-candidate receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-15-build-03-same-checkout-input-candidate)
holds the earlier 41-test builder runs. The later
[check-only execution record](TESTING.md#build-03-resolver-check-only-contract)
reports the 45-test runs, the retained initial newline-assertion failure and the
old-resolver regression controls. These unittest methods remain outside the
canonical registry; repeated TEMP runs do not add distinct tests
or canonical assertions. The check-only implementation changes two tooling
Python files; registry, CLAIM tags, public counts, paths and dated inventory
remain unchanged.

## DOCS-04 kernel and Crucible separation design

**Reviewed option A design record, 2026-09-15.** Independent static review
resolved F1-F4; the subsequent N1 identity correction and two design notes were
included in the human's authorization to proceed with the bounded implementation.
The proposal wording and earlier source bindings below are retained as the
reviewed design record. Current implementation, identities and review status
are in the [proof-support candidate](#build-03-independent-proof-support-candidate).
Design PASS is not independent review of the implemented code.
The human controller agreed to the separation direction and selected **RSS Architecture**
as the name for the shared architectural view. This section supplies its
development-boundary detail under
[DOCS-04](PROJECT_CONTROL_SURFACE.md#named-architecture-map-reconciliation).
Its role is documentation; its component scope spans Sigil Kernel and Sigil
Crucible. DOCS-04 tracks reconciliation and BUILD-03 tracks the related tooling
work. These task references do not merge ownership or authorize implementation.
Use the [document ownership rule](PROJECT_CONTROL_SURFACE.md#core-rule).

The design reuses the reviewed [mixed-unit map](#build-03-static-map) and
[registration reconciliation](#registration-reconciliation). It retains
the complete dated inventory; runtime inspection remains incomplete.

### Responsibility boundary

Rose Sigil Systems remains the project. Sigil Kernel and RSS Architecture are
human-selected names, now routed through the [terminology owner](EXTERNAL_MAP.md#development-terminology).
The names describe responsibilities and views; they introduce no package layout
or additional authority tier.

| Named responsibility | Conventional meaning and boundary | Existing evidence owner |
| --- | --- | --- |
| Sigil Kernel | Runtime governance, state transitions, persistence and shared runtime services. Runtime callers determine membership; a directory name alone does not. | [Kernel findings](KERNEL_FINDINGS.md), [command/service map](#command-and-service-responsibilities) |
| Sigil Crucible | Development instructions, proof harnesses, proof registration, generators, measurements and gates. Kernel proof bodies prove the kernel but do not become runtime dependencies. | This owner; [execution detail](TESTING.md) |
| Operator interfaces | Commands over runtime or development services, with effects assessed per command. An operator-to-demo call is not automatically a runtime dependency defect. | [Command map](#command-and-service-responsibilities) |
| Demonstration/reference material | Scenario data and examples; separate from runtime necessity even when measured under the same package. No new product direction is implied. | [Reference map](#reference-and-demonstration-functions), [measurement map](#measurement-boundaries) |
| The Pact | Constitutional requirements retain their existing role and text. | [Pact alignment](PACT_ALIGNMENT.md#current-kernel-alignment) |
| Reusable operating method | Development method retains its separate owner and is not moved into the harness. | [Method ownership](PROJECT_CONTROL_SURFACE.md#supporting-evidence-and-session-state) |

One repository and the existing aggregate command remain the selected contract.
Separation must make dependencies understandable and selectively removable.
It supplies neither host confinement nor a new route to runtime authority.

### Proposed first cut: kernel-independent proof support

The demonstrated coupling is
[test_docs_tooling](../tests/test_docs_tooling.py#L34) ->
[test_support imports](../tests/test_support.py#L56) -> kernel and
[reference_pack](../tests/test_support.py#L85).
Static name analysis of the tooling module finds only `check`, `section`,
`os` and `tempfile` needed from that wildcard; it already imports `sys`.
All four proof bodies can retain their current qualified identities:
[test_docs_tooling.test_reverse_pact_code_map_generator_parses_pact_heading_variants](../tests/test_docs_tooling.py#L54),
[test_docs_tooling.test_project_status_generator_renders_bounded_public_status_view](../tests/test_docs_tooling.py#L118),
[test_docs_tooling.test_orphan_number_guard_flags_unrecognized_stale_counts](../tests/test_docs_tooling.py#L227) and
[test_docs_tooling.test_claim_fidelity_floor_catches_vacuous_and_unanchored_claims](../tests/test_docs_tooling.py#L275).

**Proposal:** add `tests/proof_support.py` as a Sigil Crucible harness module.
This is a proposed path, not an existing component. Keep `test_support` as the
compatibility interface for kernel-facing tests and have the four tooling proofs
import `check`/`section` from the independent module, with explicit standard-library
imports. Preserve those four tooling proof bodies, names, CLAIM tags,
registration order and [test_all.run_all](../tests/test_all.py#L441).
The sole proposed edit inside an existing registered proof body is the
`test_llm` context-manager expression specified below.

| Proposed path and change | Role | Proof subject | Effects | Required authority | Proposed implementation condition |
| --- | --- | --- | --- | --- | --- |
| `tests/proof_support.py` (new): runner functions, four counters, `isolated_counters` and Windows stream setup | harness | not applicable | memory, console, stream configuration and temporary urllib patching | Approved proof invocation; no runtime T-0 operation | Sole counter and stream-setup owner; standard-library imports only, no kernel/demo import or `src` path shim. The HTTP guard retains its existing urllib scope. |
| `tests/test_support.py`: re-export runner functions and `isolated_counters`; retain kernel imports and fixture utilities | harness | not applicable | existing imports, path state and fixture database cleanup; stream setup through importing the owner | Existing fixture scope | No local counter storage, copied counter aliases or write-forwarding mechanism. Preserve used helper/standard-library/kernel exports. Remove duplicate stream-setup code; use the independent owner's setup. |
| `tests/test_docs_tooling.py`: replace wildcard import with explicit harness/standard-library imports | test | tooling | existing temporary files, module loading and process state | Approved tooling-proof fixtures | Importing and exercising the proofs must not require kernel/demo imports. Existing four proof bodies stay unchanged; file effects remain. |
| `tests/test_core_runtime.py`: change only `test_llm`'s nested-probe context expression | test | kernel + tooling | existing controlled adapter calls, guard/counter state and captured console | Existing fixture scope | The new helper must restore outer counters before the existing post-probe checks. Preserve the entire remainder of this file. |
| `docs/test_proof_support.py` (new): additional harness-boundary contract tests | test | tooling | owned temporary fixtures, child processes and captured output | A separately approved bounded proof plan | Standalone suite, kept outside canonical totals. Prove the new boundaries without displacing or silently duplicating the existing adapter/guard integration proof. |


The runner transfer comprises
[_running_under_pytest](../tests/test_support.py#L101),
[check](../tests/test_support.py#L112), [section](../tests/test_support.py#L124),
[safe_run](../tests/test_support.py#L128), [reset_counters](../tests/test_support.py#L140),
[deny_live_http](../tests/test_support.py#L150), [run_tests](../tests/test_support.py#L165),
[module_tests](../tests/test_support.py#L193) and [run_module](../tests/test_support.py#L201).
`check` and the aggregate runner must share the same defining-module state.
The old claim of no external counter-writing consumer is withdrawn. The
registered [test_core_runtime.test_llm](../tests/test_core_runtime.py#L828)
imports `test_support as support` and
[patches its four counter attributes](../tests/integration/test_llm_guard.py#L79).
The earlier global-name analysis did not establish absence of module-attribute
writes passed as patch keywords. Its retained record is not a complete consumer map.

Option A transfers the existing `test_support` runner definitions above to
`proof_support` and keeps their supported `test_support` names as function
aliases. The new planned identity is `BUILD-03::proof_support.isolated_counters`,
also exposed as `test_support.isolated_counters`. The four private counter
attributes are intentionally retired from the facade as part of this proposed
internal-interface change. Do not preserve misleading scalar copies.
Reconcile [dynamic exports](../tests/test_support.py#L248), including used
`run_module`, `deny_live_http`, `traceback`, `contextmanager` and `nullcontext`.

### Option A: the single proposed proof-body edit

In [test_llm's Guard rejection probe](../tests/integration/test_llm_guard.py#L75),
replace only this context-manager expression:

```diff
-    with patch.multiple(support, _pass=0, _fail=0, _errors=0, _funcs=0):
+    with support.isolated_counters():
```

Retain the existing `import test_support as support`, captured output,
nested `run_tests` call, exception handling and both post-probe `check` calls.
Everything else in this registered proof body and file remains byte-identical.
The [CLAIM tag](../tests/test_core_runtime.py#L829), qualified identity,
[registry position](../tests/test_all.py#L290) and all assertion expressions
are preserved. This identifies a specific future exception to the earlier
blanket proof-body-preservation proposal; it is not permission to rewrite tests.
BUILD-03-A's mapping-time preservation remains in force during this document pass.

`isolated_counters()` is a proposed context manager in `proof_support`. It
saves the current `_pass`, `_fail`, `_errors` and `_funcs` values, starts
the inner scope at zero, and restores the exact saved values in `finally`.
Restoration must occur after normal completion, an ordinary exception and
`SystemExit`, including nested uses. Inner counts must not replace or add to
outer counts. The existing post-probe checks run after restoration and count
normally toward the enclosing proof. This is sequential/nested proof accounting,
not a thread-isolation or runtime-authority mechanism.

### Existing proof and compatibility consumers

For this separation, `test_core_runtime.test_llm` has mixed subjects:
kernel adapter behavior and Crucible harness behavior. Its existing
[guard-restoration checks](../tests/integration/test_llm_guard.py#L64) and
[verdict checks](../tests/integration/test_llm_guard.py#L88) already exercise swallowed
HTTP attempts, restoration, exit status and these exact output fragments:

- `live HTTP guard blocked 1 unexpected request(s)`
- `0 assertions passed, 0 failed, 1 ERRORS`

These are verdict-format consumers alongside
[sync_baseline.parse_acceptance](../tools/crucible/sync_baseline.py#L1127). Retain the dated
registration appendix and its earlier kernel-only subject label as historical
mapping; this paragraph is the explicit mixed-subject correction. The new
standalone suite must add boundary evidence for option A and leave this existing
registered integration proof accounted for in canonical acceptance.

The documented focused [adapter](TESTING.md#L48),
[broker revalidation](TESTING.md#L71) and [broker lifecycle](TESTING.md#L90)
commands import `run_tests` from `test_support`. Preserve those imports,
signatures, flags and behavior; the commands stay with TESTING and are not
rewritten by this design. The direct canonical runner and these commands must
share the intended `proof_support` module instance.

The independent harness alone owns the existing
[Windows UTF-8 setup](../tests/test_support.py#L43), retaining its encoding,
error policy and handling of streams without `reconfigure`. The facade imports
that owner before any kernel import, preserving setup order, instead of
configuring streams again. Keep
[_cleanup_db](../tests/test_support.py#L208) and its failure semantics outside
this cut; BUILD-02 owns that correction.

### Review and proof requirements before implementation

The proposed implementation footprint is exactly the five Python paths in the
table, including the one context-expression edit above. Scheduling stays with
DOCS-04; any approved implementation is a bounded BUILD-03 slice. Identify every
moved, aliased and new symbol under its task and qualified name. Alongside those
five Python paths, the implementation owes [TESTING](TESTING.md) a command/effect
inventory row for `docs/test_proof_support.py`, and this owner the corresponding
task-plus-qualified-symbol identities. These are documentation obligations,
not additional Python changes. The current follow-up changes documentation
only; its edits are outside the static PASS. Human disposition of the design
and bounded implementation/proof scope remains pending.

The future proof plan must cover:

- Nonzero, distinct outer counter values restored exactly after normal return,
  ordinary exceptions, `SystemExit` and nested helper use. Exercise the facade
  alias and the independent owner together so a second counter store or a
  reset of outer counts fails visibly.
- Failed checks under pytest, caught test exceptions, reset behavior and the
  existing swallowed-attempt verdict. Preserve the registered probe above;
  standalone tests target the added isolation and dependency contracts.
- A fresh child that refuses kernel/demo imports while importing and exercising
  the tooling proofs. Include their Unicode output under the Windows encoding
  contract. A pre-import module inventory alone is insufficient.
- The direct aggregate route, all three documented focused-command interfaces,
  and optional pytest parity with `--import-mode=prepend` explicitly selected.
  Check duplicate module instances in each route. Other pytest import modes
  remain unassessed; record runtime availability and any unperformed check.
  [conftest](../tests/conftest.py#L39) retains its current job and path.
- Name-by-name canonical registration reconciliation, unchanged CLAIM tags and
  assertion expressions, and the exact one-expression proof-body exception.
  Reproduce unchanged aggregate function/assertion totals and the final verdict
  line. The nested probe must neither reset those totals nor leave an error
  behind. A changed total is a failure to investigate, not a new baseline to sync.

A harness implementation needs aggregate acceptance as well as its standalone
contract tests. Scope those commands, fixture effects and evidence before running;
preserve retained outputs. No tests, project imports or full gates were run for
this design correction. Earlier execution figures remain inherited.
Do not add a new command or a direct-run entrypoint to the tooling proof file.

### Remaining boundaries and source binding

This first cut would remove one demonstrated dependency. It would not complete
project separation. Reuse the existing map for shared cold verification,
operator/demo calls, reference data counted in package measurements, and
[path-coupled consumers](#dependency-and-path-consumers). Do not move a shared
runtime verifier wholesale or split proof totals to make labels look cleaner.
The standalone input harness also directly calls
[build_input_scope._plain_path](../tests/crucible/test_build_inputs.py#L43), in addition to the
resolver dependency recorded above; include both callers in any later helper move.

Python source anchors in this design bind to unchanged source at revision
`b78b99dc1017a6a60bbf3e7593288fce4fc84772`, except the standalone input-harness
anchor, which binds to the public source hashes in the identity supplement.
The focused-command anchors bind to [TESTING](TESTING.md) working-file SHA-256
`e511468662662cc2c5bc553fa6f72b9b648b36138c3e4d5b0c579e10de0ae27a`.
Recheck anchors and symbol identities whenever their source changes.
Runtime invariants remain with KERNEL-05 and their existing owners. Public count
wording, wider execution limits and complete separation remain unresolved; this
design does not dispose of them.


## BUILD-03 independent proof support candidate

**Implemented candidate, 2026-09-15; scoped static PASS accepted, 2026-09-16.**
The human accepted the independent F1-F3 correction PASS, which reused the
earlier source/proof review of unchanged implementation. Current-map anchors,
tooling-import wording and replacement manifest metadata passed scoped review.
The remaining Low wording finding now uses the reviewer's exact phrase,
"tooling import boundary". This editorial change and status bookkeeping were
human-authorized after review; they are not a new independent review or proof run.
The bounded input-selection and proof-support slices are locally checkpointed
after human approval. Wider BUILD-03 obligations and complete Kernel/Crucible
separation remain open.
The human authorized the first option A separation slice after static design
PASS and the stated documentation corrections. This is part of Sigil Crucible,
with DOCS-04 coordinating RSS Architecture and BUILD-03 tracking the code slice.
One repository, existing command, registration, CLAIM tags and aggregate totals
are retained. This is the first dependency separation, not completion of the
Kernel/Crucible boundary.

### Implemented boundary and transfer identities

`tests/proof_support.py` owns the counters, runner and existing Windows stream
setup. Its imports are standard-library only. `tests/test_support.py` imports it
before any kernel import and re-exports the same function objects while retaining
kernel imports and fixture cleanup. The four tooling proofs use explicit
`proof_support` and standard-library imports; their bodies are unchanged.

Every symbol below uses the `BUILD-03::` prefix. A transferred definition keeps
its old facade identity as an alias of the new defining-module identity; no
counter values are copied. The nested `proof_support.deny_live_http.refuse`
identity belongs to the transferred guard. Module initialization, including
stream setup, is `BUILD-03::proof_support`; its four state identities are
`proof_support._pass`, `proof_support._fail`, `proof_support._errors` and
`proof_support._funcs` under the same task prefix.

| Old facade → defining symbol | Disposition |
| --- | --- |
| `test_support._running_under_pytest` → [proof_support._running_under_pytest](../tests/proof_support.py#L64) | transferred definition; facade alias retained |
| `test_support.check` → [proof_support.check](../tests/proof_support.py#L75) | transferred definition; facade alias retained |
| `test_support.section` → [proof_support.section](../tests/proof_support.py#L87) | transferred definition; facade alias retained |
| `test_support.safe_run` → [proof_support.safe_run](../tests/proof_support.py#L91) | transferred definition; facade alias retained |
| `test_support.reset_counters` → [proof_support.reset_counters](../tests/proof_support.py#L103) | transferred definition; facade alias retained |
| `test_support.deny_live_http` → [proof_support.deny_live_http](../tests/proof_support.py#L113) | transferred definition; facade alias retained |
| `test_support.run_tests` → [proof_support.run_tests](../tests/proof_support.py#L128) | transferred definition; facade alias retained |
| `test_support.module_tests` → [proof_support.module_tests](../tests/proof_support.py#L156) | transferred definition; facade alias retained |
| `test_support.run_module` → [proof_support.run_module](../tests/proof_support.py#L164) | transferred definition; facade alias retained |
| `test_support.isolated_counters` → [proof_support.isolated_counters](../tests/proof_support.py#L53) | new helper and facade alias |

Role for these definitions, aliases and state symbols is **harness**; proof
subject is not applicable. Effects are memory/counters, console, stream setup
and temporary urllib patching when the guard is invoked. Required authority is
a scoped proof invocation. Observed enforcement consists of the existing urllib
seam and sequential save/zero/finally-restore accounting, not authenticated
callers, thread isolation, network confinement or a host sandbox.

The sole existing registered proof-body edit is in
[test_core_runtime.test_llm](../tests/test_core_runtime.py#L828), identity
`BUILD-03::test_core_runtime.test_llm`. Its context expression now uses
`support.isolated_counters()`. The rest of that file is byte-identical to the
design base, including both verdict checks and its CLAIM. Its proof subject
remains the mixed kernel/tooling interpretation at that earlier slice; the dated registration
appendix is unchanged. `BUILD-03::test_docs_tooling` records the import-boundary
change; its four qualified proof identities and bodies are preserved.

### Standalone proof identities

The class, fixture setup, child launcher and local fixture-callable identities
are harness support, with no proof subject. They are:
[test_proof_support.ProofSupportTests](../tests/crucible/test_proof_support.py#L26), [test_proof_support.ProofSupportTests.setUp](../tests/crucible/test_proof_support.py#L27), [test_proof_support.ProofSupportTests.counters](../tests/crucible/test_proof_support.py#L44), [test_proof_support.ProofSupportTests.child](../tests/crucible/test_proof_support.py#L47), [test_proof_support.ProofSupportTests.test_nested_guard_probe_restores_outer_counts_and_transport.swallowed](../tests/crucible/test_proof_support.py#L106), [test_proof_support.ProofSupportTests.test_caught_test_exception_counts_error_and_continues.broken](../tests/crucible/test_proof_support.py#L142), [test_proof_support.ProofSupportTests.test_module_runner_preserves_function_order.first](../tests/crucible/test_proof_support.py#L160), [test_proof_support.ProofSupportTests.test_module_runner_preserves_function_order.second](../tests/crucible/test_proof_support.py#L163).

All following method identities use the `BUILD-03::` prefix. Component is
Sigil Crucible. Required authority is the approved standalone proof scope,
including selected child processes and disposable tooling fixtures; no runtime
T-0 operation is requested. Observed enforcement is unittest assertions,
captured output, controlled urllib patching and a fresh-child import refusal
with a positive control. This suite includes facade/kernel-import compatibility
checks; only the specifically refused-import child proves kernel-free tooling
execution. Its subprocess timeout applies to the child it starts. None of
these mechanisms confines arbitrary project or third-party code.

| Qualified identity / source | Role | Proof subject | Effects |
| --- | --- | --- | --- |
| [test_proof_support.ProofSupportTests.test_isolated_counters_restores_nonzero_outer_and_nested_state](../tests/crucible/test_proof_support.py#L61) | test | tooling: nonzero outer counts and nested restoration | memory, console, process-state |
| [test_proof_support.ProofSupportTests.test_isolated_counters_restores_after_exception_and_system_exit](../tests/crucible/test_proof_support.py#L73) | test | tooling: exception identity and SystemExit restoration | memory, console, process-state |
| [test_proof_support.ProofSupportTests.test_facade_aliases_share_one_counter_owner](../tests/crucible/test_proof_support.py#L83) | test | tooling: function identity, retired facade counters and used exports | memory, console, process-state |
| [test_proof_support.ProofSupportTests.test_nested_guard_probe_restores_outer_counts_and_transport](../tests/crucible/test_proof_support.py#L101) | test | tooling: nested guard, swallowed attempt and enclosing state | memory, console, process-state |
| [test_proof_support.ProofSupportTests.test_run_tests_resets_counts_and_preserves_verdict](../tests/crucible/test_proof_support.py#L128) | test | tooling: reset, failed check and exact verdict | memory, console, process-state |
| [test_proof_support.ProofSupportTests.test_caught_test_exception_counts_error_and_continues](../tests/crucible/test_proof_support.py#L141) | test | tooling: error accounting and continuation | memory, console, process-state |
| [test_proof_support.ProofSupportTests.test_failed_check_raises_in_pytest_context](../tests/crucible/test_proof_support.py#L152) | test | tooling: pytest environment marker; not pytest parity | memory, console, process-state |
| [test_proof_support.ProofSupportTests.test_module_runner_preserves_function_order](../tests/crucible/test_proof_support.py#L158) | test | tooling: module selection, order and counts | memory, console, process-state |
| `DOCS-04::test_proof_support.ProofSupportTests.test_proof_support_source_has_no_rss_imports` ([source](../tests/crucible/test_proof_support.py#L176)) | test | tooling: static AST import boundary — `proof_support` source has no `rss.*` | file-read, memory |
| `DOCS-04::test_proof_support.ProofSupportTests.test_docs_tooling_source_imports_runners_only_from_proof_support` ([source](../tests/crucible/test_proof_support.py#L193)) | test | tooling: static AST import boundary — tooling top-level runners from `proof_support` only (not `test_support` / `rss.*`) | file-read, memory |
| [test_proof_support.ProofSupportTests.test_fresh_child_refuses_kernel_imports_and_executes_tooling_proofs](../tests/crucible/test_proof_support.py#L217) | test | tooling: refusal positive control and four tooling proofs | memory, console, process-state, child-process, file-read, file-write (owned tooling fixtures) |
| [test_proof_support.ProofSupportTests.test_fresh_aggregate_import_has_one_harness_module](../tests/crucible/test_proof_support.py#L246) | test | tooling: aggregate import graph and one defining module | memory, console, process-state, child-process, file-read |
| [test_proof_support.ProofSupportTests.test_facade_configures_streams_once_before_kernel_imports](../tests/crucible/test_proof_support.py#L263) | test | tooling: stream setup order and no duplicate setup | memory, console, process-state, child-process, file-read |
| [test_proof_support.ProofSupportTests.test_streams_without_reconfigure_remain_supported](../tests/crucible/test_proof_support.py#L287) | test | tooling: nonstandard captured streams | memory, console, process-state, child-process, file-read |
| [test_proof_support.ProofSupportTests.test_windows_child_emits_utf8_under_cp1252](../tests/crucible/test_proof_support.py#L300) | test | tooling: Windows UTF-8 output from a cp1252 child | memory, console, process-state, child-process, file-read |

### Evidence and remaining limits

Builder execution: 13 standalone unittest cases passed, no failures/errors/skips;
DOCS-04 S1 (2026-09-18): standalone suite measured 17 unittest cases (prior 15 plus two static AST boundary proofs), no failures/errors/skips;
canonical acceptance retained **181 functions / 3013 assertions / 0 failures**
and the unchanged verdict line, with zero unexpected urllib attempts. The three
documented focused commands passed with 40, 222 and 105 assertions respectively;
they are subsets of canonical acceptance and are never added to its totals.

Fresh-child observations establish a single `proof_support` instance in the
aggregate import graph and each instrumented focused-command route. Function
object identity agrees between the facade, owner and tooling proofs. Arbitrary
additional import paths or module aliases are not prevented. The direct
aggregate process itself was not instrumented; its import graph was checked
separately by the fresh-child test.

Supplement, 2026-09-16: after authorized installation of pytest 9.1.1 in the
existing development environment, prepend parity passed all 181 collected tests.
The test-process observer matched their qualified names to the canonical registry,
found one `proof_support` instance, and confirmed shared check/runner objects.
This is builder execution evidence on unchanged project Python sources; other
pytest import modes remain unassessed. The earlier standalone marker test remains
distinct from actual pytest collection. Detailed invocation/effects and the
installation boundary stay in
[TESTING](TESTING.md#build-03-independent-proof-support-execution).

Static reconciliation matched all 181 registrations to distinct qualified
definitions, with no gaps or duplicates. Transferred runner bodies and retained
cleanup are AST-identical. The only existing proof-body change is the agreed
context expression; all other Python outside the five paths is unchanged.
Coverage, baseline sync, combined hygiene, generator equivalence and the earlier
input suite were not rerun. Coverage and module figures remain inherited.
The independent static review did not reproduce these executions. The human
accepted its scoped PASS and authorized the editorial cleanup and checkpoint
preparation and the subsequent local checkpoint. No tests were rerun for that
bookkeeping. Wider BUILD-03 acceptance and later separation work remain
outstanding.

### Candidate source binding

These historical working-file hashes bind this first proof-support supplement.
The changed current facade/demo/suite bytes now use the
[DOCS-04 implementation binding](#demo-dependency-implementation-source-binding);
unchanged harness anchors can still use the hashes below.
The reviewed design, registration appendix and unaffected map anchors retain
their dated bindings. No additional source move or module name is implied.

| Source | SHA-256 |
| --- | --- |
| `tests/proof_support.py` | `172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36` |
| `tests/test_support.py` | `5b3d4008e6ee67708b0b85235537f54d794c348196bd824fd0d9a57e2c6c3b51` |
| `tests/test_docs_tooling.py` | `88b42d8761394e2938f7dce49fb19a6ba04e749c6c8fee24f398085050de919a` |
| `tests/test_core_runtime.py` | `33e9d9157f1be6e3dd47b8900cacbc8ed89f83610e03e443853cfb34b34e26f7` |
| `docs/test_proof_support.py` | `905845245c886dbd5f1b3e9e8a351438865dc2b0c593c9fc0572f21df77402f2` |


## BUILD-03 Project Status Caller Identities

**Sigil Crucible slice, 2026-09-17; locally checkpointed after independent
static PASS with no findings and human disposition.** The review did not rerun
tests; its evidence scope and the checkpoint are recorded in the
[bounded receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-17-build-03-project-status-f1-local-checkpoint). This
supplement identifies F1's two affected caller responsibilities and its new
standalone proof. [TESTING](TESTING.md#build-03-reverse-map-status-classification)
owns the contract, commands, source hashes and execution evidence; ROADMAP owns
disposition. The dated complete inventory and earlier identity/registration
tables remain intact. No file move, new component, runtime authority or
canonical-count change is implied.

Every qualified symbol below has documentary prefix `BUILD-03::`; paths and line
anchors now follow the accounting candidate's current source bindings below;
the three earlier public hashes in the linked contract retain their dated F1
binding. Revalidate current anchors after changes. Role, proof subject, effects, required authority and
observed enforcement remain separate; production units have no proof subject.

| Identity / source | Role | Proof subject | Effects | Required authority | Observed enforcement |
| --- | --- | --- | --- | --- | --- |
| [build_project_status.collect_pact_code_map_gate](../tools/crucible/build_project_status.py#L232) | tooling | not applicable | memory, child-process, console capture; child reads source/Pact as data via Git | Permission to invoke the reverse check on the checkout | Exit 0 retained; exact complete decoded stderr plus empty stdout distinguishes known exit-1 freshness from failure. No authentication, timeout or process confinement added. |
| [build_project_status.drift_magnitude_line](../tools/crucible/build_project_status.py#L347) | tooling | not applicable | memory to string | Approved caller execution; no T-0 requirement identified | Explicit current/stale/failed wording; absent or unknown reverse gate says unavailable. No authority check; does not change overall-light policy. |
| [test_project_status.ProjectStatusTests](../tests/crucible/test_project_status.py#L135), [setUp](../tests/crucible/test_project_status.py#L136), [collect](../tests/crucible/test_project_status.py#L143) | harness | not applicable | memory, process-state (temporary mocks) | Approved standalone proof execution | Dispatch is mocked and its command asserted; Popen tripwire restored by unittest cleanup. No live child intended; no host confinement. |

The module-level `MISSING`, `STALE` and `INPUT_FAILURE` fixture strings
have identities `BUILD-03::test_project_status.MISSING`,
`BUILD-03::test_project_status.STALE` and
`BUILD-03::test_project_status.INPUT_FAILURE`. Their role is harness data;
proof subject is not applicable, effects are memory, required authority is
approved proof execution, and enforcement is only the assertions consuming them.
The module guard dispatches unittest, not the canonical runner.

Each test identity below is a Sigil Crucible `test`. Effects are memory and
temporary mock state, plus console reporting through unittest; required
authority is approved standalone execution. Observed enforcement is its
assertions and the harness tripwire above. No actual child-process effect is
attributed to a mocked child result.

| Identity / current source | Proof subject |
| --- | --- |
| [test_project_status.ProjectStatusTests.test_success_preserves_current_contract](../tests/crucible/test_project_status.py#L152) | Existing exit-zero classification and command arguments |
| [test_project_status.ProjectStatusTests.test_exact_freshness_diagnostics_are_stale](../tests/crucible/test_project_status.py#L160) | Both exact freshness messages and allowed endings |
| [test_project_status.ProjectStatusTests.test_other_exit_one_failures_are_failed](../tests/crucible/test_project_status.py#L168) | Input/operational failure and empty diagnostic classification |
| [test_project_status.ProjectStatusTests.test_noisy_freshness_diagnostics_fail_closed](../tests/crucible/test_project_status.py#L176) | Whole-stderr discrimination against noise and whitespace |
| [test_project_status.ProjectStatusTests.test_any_stdout_makes_freshness_ambiguous](../tests/crucible/test_project_status.py#L191) | Literal empty-stdout requirement and wrong-stream refusal |
| [test_project_status.ProjectStatusTests.test_other_nonzero_exits_never_mean_stale](../tests/crucible/test_project_status.py#L202) | Exit code precedence over freshness wording |
| [test_project_status.ProjectStatusTests.test_magnitude_distinguishes_all_known_states](../tests/crucible/test_project_status.py#L211) | Current/stale/failed summary with baseline count preserved |
| [test_project_status.ProjectStatusTests.test_absent_or_unknown_reverse_state_is_unavailable](../tests/crucible/test_project_status.py#L223) | Unavailable summary for missing or unknown reverse status |
| [test_project_status.ProjectStatusTests.test_collected_gate_agrees_with_page_status_table_and_magnitude](../tests/crucible/test_project_status.py#L233) | Collector-to-page agreement: light, table and magnitude |


**RSS Architecture edge clarification.** The reverse generator remains Crucible
tooling reading Sigil Kernel files and Pact text as data, not importing or
invoking kernel services. Project Status launches that generator's check;
`collect_pact_code_map_gate` classifies its result, while
`drift_magnitude_line` separately renders the summary. Both feed the existing
page renderer. The standalone suite mocks dispatch and exercises those caller
edges, including page rendering. Its tooling imports transitively load
`sync_baseline` and `run_coverage`, without calling their entrypoints.
This labels responsibilities for later separation; it does not perform
reorganization or complete DOCS-04. The existing canonical rendering proof
remains registered. It was byte-unchanged at the F1 checkpoint; the accounting
candidate later adapts its reporting fixtures and expands this standalone suite.
These standalone methods add no canonical functions or assertion totals.


## DOCS-04 Demo Reference Dependency Design

**Reviewed design record, 2026-09-17; independent static PASS accepted and
bounded implementation authorized.** The design review had one Low finding
about naming implementation map spans, incorporated below. The remaining design
body and its anchors/hashes retain the pre-change `0fc6a13` binding; read its
proposed/unexecuted wording as the design-time record. Current implementation
and fresh builder evidence are in the [implementation supplement](#docs-04-demo-reference-dependency-implementation),
which awaits independent implementation review.

Document role: documentation. Component scope: Sigil Crucible proof support and
Demonstration/reference, with Sigil Kernel exercised by the existing proofs.
Canonical detail owner: this section, under the existing
[ownership rule](PROJECT_CONTROL_SURFACE.md#core-rule). Task: DOCS-04;
BUILD-03 is a related checkpoint/evidence reference, not a second work order.
The complete dated inventory, registration appendix and earlier reviewed design
records remain intact. This adds no queue, component name or authority tier.

### Proposed dependency change

Remove the five demo/reference imports from
[test_support's import block](../tests/test_support.py#L79), and add exactly those
five names to the demo proof's existing
[explicit reference-pack import block](../tests/test_demo_reference_pack.py#L40).
Keep that block after its [facade import](../tests/test_demo_reference_pack.py#L38):
the facade establishes the [direct-run source path](../tests/test_support.py#L47).
Keep the adjacent `reference_pack_module` alias and all proof/helper bodies.

| Existing defining symbol | Kind | Proposed consumer ownership |
| --- | --- | --- |
| [rss.reference_pack.load_reference_pack](../src/rss_demo/reference_pack.py#L372) | demonstration loader | explicit demo-proof import |
| [rss.reference_pack.load_demo_containers](../src/rss_demo/reference_pack.py#L393) | demonstration loader | explicit demo-proof import |
| [rss.reference_pack.seed_demo_world](../src/rss_demo/reference_pack.py#L441) | demonstration orchestration | explicit demo-proof import |
| [rss.reference_pack.REFERENCE_PACK](../src/rss_demo/reference_pack.py#L44) | reference data | explicit demo-proof import, same object |
| [rss.reference_pack.DEMO_CONTAINERS](../src/rss_demo/reference_pack.py#L104) | demonstration data | explicit demo-proof import, same object |

The facade's [dynamic export list](../tests/test_support.py#L129) will then omit
these five names. This intentionally narrows that facade interface; no alias,
copied data, lazy import or forwarding layer is proposed. External/untracked
consumers are unassessed. Reference-pack paths, defining code, runtime services
and the operator/demo callers stay unchanged.

Current edge: shared facade -> reference pack -> hub-topology definitions.
Proposed edge: demo proof -> reference pack; shared facade -> existing kernel
services and proof_support, without the eager reference-pack import. The
reference pack remains the existing Demonstration/reference responsibility;
its presence under `src/rss` does not make its loaders proof-support machinery.
No package extraction, file move or reclassification of public counts follows.

### Observed consumers and compatibility

Static AST inspection of all 67 tracked Python files found ten wildcard facade
importers. Only `test_demo_reference_pack.py` loads any of these five bare names.
Nine other wildcard importers receive the exports without using them. No tracked
attribute, reflection or namespace lookup of these five facade exports was
identified. This is bounded source inspection, not a proof about arbitrary
dynamic execution or external consumers.

| Existing proof identity | Actual uses of the five exports | Retained registration |
| --- | --- | --- |
| [test_demo_reference_pack.test_genesis_binding_and_offline_fallback](../tests/test_demo_reference_pack.py#L79) | load_reference_pack, REFERENCE_PACK | [test_all line 416](../tests/test_all.py#L423) |
| [test_demo_reference_pack.test_demo_world_seed_and_container_isolation](../tests/test_demo_reference_pack.py#L129) | all five | [test_all line 417](../tests/test_all.py#L424) |
| [test_demo_reference_pack.test_phase_g_demo_suite_operator_flow](../tests/test_demo_reference_pack.py#L337) | DEMO_CONTAINERS | [test_all line 418](../tests/test_all.py#L425) |

The [module-attribute patch/restore sequence](../tests/test_demo_reference_pack.py#L247)
deliberately rebinds `reference_pack_module.REFERENCE_PACK` and
`reference_pack_module.DEMO_CONTAINERS`. Preserve this alias and its distinction
from imported object bindings. Explicit imports obtain the same original
functions/data as the facade currently exposes; do not copy or rebuild data.
Two [adversarial source checks](../tests/test_adversarial_scenarios.py#L1134)
mention loader calls as strings, not as facade symbol uses. Their inspected
example file and all source-text expectations stay unchanged.

The aggregate [still imports the demo proofs](../tests/test_all.py#L243).
The [operator module](../src/main.py#L49) and
[demo suite](../examples/demo_suite.py#L31) import reference material directly.
The [CLI proof loader](../tests/test_cli.py#L36) can load the operator module
during proof execution. Therefore this slice must claim only removal of the
facade's eager dependency, not absence of reference material from aggregate
acceptance or all non-demo execution. No other tracked `src/rss` module was
found to import `rss.reference_pack` directly; this does not exclude indirect
loading through operator interfaces.

Name-by-name static reconciliation resolves all 181 registry entries to 181
distinct top-level definitions across 11 modules, without omissions or duplicate
bindings. It does not remeasure assertions. Keep that registry, its ordering,
all canonical proof/helper bodies and CLAIM tags byte-identical apart from the
demo module's import block. Definition-line shifts require current anchors to
be refreshed at implementation; they do not change a proof's identity.

### Responsibilities and proposed identities

Existing symbols keep their recorded qualified identities; DOCS-04 is the task
reference for this proposed dependency change. These fields describe the
affected boundary, not a replacement per-file inventory. Effects can have
multiple values. A required permission is distinct from its enforcement.

| Unit | Role | Proof subject | Effects | Required authority | Observed enforcement / caller context |
| --- | --- | --- | --- | --- | --- |
| test_support import/export surface | harness, Sigil Crucible | not applicable | file-read through imports, process-state/module bindings, stream configuration via proof_support | permission to execute the proof harness | import ordering and Python bindings; no host confinement; kernel imports remain |
| demo proof import block and its three registered proofs | test, mixed runtime/operator/demonstration subjects | existing demo/reference behavior; subject labels in the dated appendix retained | imports; existing owned-fixture database/file effects and console during proof execution | existing approved proof execution; no new authority granted | existing runtime interfaces, fixture discipline and assertions; no proof bodies or authority checks changed |
| reference-pack data and loader definitions | example / demonstration | not applicable | data binding on import; database/state mutation through runtime services when loaders are invoked | existing caller permission and runtime checks; completeness of T-0 requirements not reassessed | existing loader/service behavior; import alone does not invoke seed_demo_world |
| proposed standalone methods below | test, Sigil Crucible | eager import boundary and consumer object/registration compatibility | child-process, file-read through imports, memory, console; import-only children, no intended database/network operation | separately authorized proof execution | proposed import tripwire and identity assertions; not yet executed and not a sandbox |

Proposed new identities, not existing methods:
- `DOCS-04::test_proof_support.ProofSupportTests.test_facade_import_excludes_reference_pack`
- `DOCS-04::test_proof_support.ProofSupportTests.test_demo_reference_imports_preserve_identity_and_registration`

Add these to the existing `docs/test_proof_support.py` suite, not canonical
`tests/test_all.py`. The suite would grow from 13 to 15 unittest methods; these
counts must never be added to canonical function or assertion totals. Reuse its
[fresh-child helper](../tests/crucible/test_proof_support.py#L47), leaving all 13 existing methods
and their definition lines unchanged by appending before the module guard.

### Proposed proof and implementation boundary

Future Python footprint: **three paths only**: `tests/test_support.py`,
`tests/test_demo_reference_pack.py`, and `docs/test_proof_support.py`.
No file is added, renamed or moved. The first two change only imports; the third
adds the two standalone methods. No canonical proof body changes are proposed.

1. **Facade boundary:** in a fresh child, establish the checkout's source lookup
   path without importing the facade, assert `rss.reference_pack` is absent,
   install a narrowly targeted import finder, and demonstrate that an explicit
   attempted import is refused with its unique sentinel (not ModuleNotFoundError). Keep the finder active
   while importing the facade; that import must succeed, with all five names
   absent from both attributes and `__all__`, reference_pack still unloaded,
   and the existing shared runner aliases unchanged. Ordinary kernel imports
   remain allowed. Run this method against the retained old facade: it must fail
   at the reference import, not at setup, with the positive control passing.
2. **Consumer compatibility:** in a separate unguarded child, import the demo
   proof and aggregate through the supported test import route; compare all five
   demo bindings by object identity with `rss.reference_pack`, retain its module
   alias identity, check a single defining-module instance by resolved origin,
   and compare the ordered runtime qualified names with the bindings parsed
   from the unchanged tracked test_all.py AST, rejecting duplicates. The test
   must not read a temporary packet or Git history. Separately, the implementation
   packet must prove registry bytes/order unchanged from this baseline.
   Importing is not proof execution. A packet-only incomplete-change
   control (facade import removed, old demo imports retained) must fail the
   missing-binding assertion. The fully old sources may pass this compatibility
   control; it proves preservation, not the new boundary by itself.
3. After separately authorized implementation, run the 15-method standalone
   suite, the three existing demo proofs through their direct module route,
   and aggregate acceptance. Retain the prior focused-demo result for comparison;
   do not invent its count here. Require aggregate **181 functions / 3013
   assertions / 0 failures** with unchanged verdict format. Any changed total
   is a failure to investigate, not a baseline to sync. Source-bind each run and
   preserve owned TEMP/coverage policy. Do not run against live runtime state.
4. Check the existing documented focused-import route and pytest `prepend`
   import/collection compatibility without claiming other import modes. No
   install is proposed. Canonical registration and CLAIM selection remain
   unchanged; do not substitute collection for an executed aggregate verdict.

Current numbers are inherited execution records, not new results. This design
ran only static source/name analysis and documentation/preservation checks;
no project imports, tests, generators or full gates. Future execution requires
its own bounded plan and human disposition after design review.

At implementation, update this owner’s current facade/map edges, test identities
and source bindings: specifically the facade/reference-import row (reviewed
line 239), the five former demo exports in the retained overlap row/context
(reviewed line 265), and the direct-reference-import inventory (reviewed
lines 275-276). These line numbers identify the reviewed design snapshot.
Also update TESTING's existing proof-support command/effect row
and suite evidence. Find every affected current source anchor, including shifted
facade and demo-proof definitions; keep explicitly dated historical records
bound to their old revision. Keep the complete inventory and dated registration
appendix, with current reconciliation recorded separately. ROADMAP remains the
sole queue; append a receipt at the appropriate later disposition, not now.

Stop after scoped independent design review and return to the human controller.
No implementation, checkpoint, full-gate acceptance, BUILD-03/DOCS-04 closure,
Main integration, push or release is implied. Reverse-output F2/F3, cleanup,
physical reorganization, SITE-01 and BUILD-05 are outside this slice. This is
cooperative dependency separation, not technical host or runtime isolation.

### Design source binding

All source anchors in this section refer to unchanged working bytes at
`0fc6a13856d78a3c42686aac7e5cd866a95da775`, with the following public hashes.
Revalidate after source changes. The private static-analysis packet supplies
the 67-file consumer inventory and ordered 181-name reconciliation; no code
from that packet is needed to identify the public source anchors below.

| Source | SHA-256 |
| --- | --- |
| `tests/test_support.py` | `5b3d4008e6ee67708b0b85235537f54d794c348196bd824fd0d9a57e2c6c3b51` |
| `tests/proof_support.py` | `172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36` |
| `tests/test_demo_reference_pack.py` | `c4fd2a0e9f8d813dfcd4912105e7a56d8d6242401ab1bac6ee01ccee275e202b` |
| `tests/test_all.py` | `74dc9f79f1457c5025667c17a12d2b5f6d03ea5bcd2550f8cafae109ab4422f4` |
| `tests/test_cli.py` | `fe42c796ce150ca581b353f17a5ece22d333c0b55d7b9c0cb5d0c1a536cc9d90` |
| `tests/test_adversarial_scenarios.py` | `894955887badd150c245b34865b025ee0d278d32c51911ae75fdae6893afa741` |
| `src/rss/reference_pack.py` | `38e221c480cb9b24058666bef333ea7150234727b24b2c33817f1dd92154adf8` |
| `src/main.py` | `41e7c06b7ed1f17a211bb93e9902b037d94ddebbc9b8eca519f973c7562adfe9` |
| `examples/demo_suite.py` | `81ce3555582d4cba1436b0c612ce6c9bda4e67f63ebc673f257dfe879c40c030` |
| `docs/test_proof_support.py` | `905845245c886dbd5f1b3e9e8a351438865dc2b0c593c9fc0572f21df77402f2` |


## DOCS-04 Demo Reference Dependency Implementation

**Locally checkpointed, 2026-09-17, after independent implementation PASS
with no findings and human disposition.** The reviewer inspected source,
identities, preservation and execution records without rerunning tests.
The [bounded receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-17-docs-04-demo-reference-dependency-local-checkpoint)
records this slice; RSS Architecture separation remains open. TESTING owns the
[execution record](TESTING.md#docs-04-demo-reference-dependency-execution).

The shared facade no longer imports the five reference-pack symbols. The
[demo proof import block](../tests/test_demo_reference_pack.py#L40) imports the
same functions/data explicitly after its facade import. The existing module
alias still owns the patch/restore access. All canonical proof/helper bodies,
CLAIM tags, registry bytes and order are unchanged. The reference-pack module
and its runtime/operator callers are unchanged; the deliberate compatibility
change is that external users can no longer obtain these five names from the
facade. External consumers remain unassessed.

The current map now removes the facade-to-reference edge, shows the demo proof
edge, updates the facade and direct-import inventory, and explicitly identifies
the five historical overlap names as no longer exported. This addresses the
design review's three specific map spans. The dated inventory and registration
appendix remain intact. Current name reconciliation still resolves exactly 181
distinct functions; current locations of the three unchanged demo proof bodies
are [genesis](../tests/test_demo_reference_pack.py#L84),
[seed/isolation](../tests/test_demo_reference_pack.py#L134) and
[operator flow](../tests/test_demo_reference_pack.py#L342).

### Demo dependency identities and limits

Document role: documentation. Component scope: Sigil Crucible harness/tests and
Demonstration/reference dependencies; the existing proofs exercise Sigil Kernel
and operator services. Task reference: DOCS-04. Existing symbols retain their
qualified identities; only the two new proof identities below use `DOCS-04::`.
No new runtime component, authority tier, command, file or repository is created.

| Identity / source | Role | Proof subject | Effects | Required authority | Observed enforcement / context |
| --- | --- | --- | --- | --- | --- |
| [test_support imports](../tests/test_support.py#L39), [exports](../tests/test_support.py#L128) | harness | not applicable | import file-read, process-state; inherited stream setup | approved harness execution | one runner owner, existing kernel imports; reference-pack dependency removed; no host confinement |
| [test_demo_reference_pack imports](../tests/test_demo_reference_pack.py#L40), [module alias](../tests/test_demo_reference_pack.py#L39) | test-module support | not applicable; proof subjects stay with the three bodies | import file-read, process-state; existing proof effects when invoked | approved proof execution | explicit original object bindings; alias patch/restore preserved at [current line 252](../tests/test_demo_reference_pack.py#L252) |
| [test_proof_support.ProofSupportTests.test_facade_import_excludes_reference_pack](../tests/crucible/test_proof_support.py#L311) | test | eager facade import and five-export boundary | child-process, file-read, memory, console; child-local import finder | approved standalone proof execution | sentinel positive control, guarded facade import, absent exports/module, preserved runner identities; targeted cooperative guard only |
| [test_proof_support.ProofSupportTests.test_demo_reference_imports_preserve_identity_and_registration](../tests/crucible/test_proof_support.py#L357) | test | five original object bindings, alias identity, one defining-module instance and ordered registration | child-process, file-read, memory, console | approved standalone proof execution | compares live objects and tracked AST; rejects missing bindings/duplicates; no packet/Git-history dependency |

The first 13 standalone method bodies and definition lines are unchanged; two
methods extend the existing suite to 15. Standalone unittest totals do not add
to canonical function/assertion totals. The first new method fails against the
old facade after its refusal positive control succeeds. The second fails on a
missing binding if only the facade change is applied; fully old sources may
pass that preservation check, so it is not standalone evidence of separation.

Aggregate acceptance still imports the demo proofs. Operator/CLI execution may
load reference material. This removes the facade's eager dependency only, not
all demo loading, runtime authority, host access or package measurement overlap.
The facade still imports kernel services. Cleanup and output boundaries, F2/F3,
physical reorganization and broader separation remain outside this candidate.

### Demo dependency implementation source binding

These hashes are retained evidence of the dated demo-dependency implementation,
including its pre-S2 paths. They no longer bind current map anchors. The
[accounting candidate binding](#accounting-candidate-source-bindings) supplies
current source hashes; earlier design, inventory, registration appendix and
proof-support records keep their original bindings.

| Source | SHA-256 |
| --- | --- |
| `tests/test_support.py` | `8f6a0c0af224867c2d8c263c34eb71f0c70c79d1791aef7882e7f5315d1a3dbf` |
| `tests/test_demo_reference_pack.py` | `c7e8190dda96ae1b70e55de9d8e11ef80dc96a6e43af4873aa19b2748a592705` |
| `docs/test_proof_support.py` | `1da6f6a54bbf3c1a813adb9475bc4db67190e7318c5ea0f25a1b0fd24770cee0` |
| `tests/test_all.py` | `74dc9f79f1457c5025667c17a12d2b5f6d03ea5bcd2550f8cafae109ab4422f4` |
| `tests/proof_support.py` | `172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36` |
| `src/rss/reference_pack.py` | `38e221c480cb9b24058666bef333ea7150234727b24b2c33817f1dd92154adf8` |


## DOCS-04 Canon Export Proof Dependency Design

**Retained design option, 2026-09-17; unimplemented and not independently
reviewed.** The human's later [separation mandate](#docs-04-separation-outcomes-and-proof-migration)
supersedes this option's selection as the next required slice and its frozen
proof/layout/count assumptions. The remainder records what that narrow option
proposed; its imperatives and stop conditions apply only to that original option,
not to the broader separation now selected. Its source analysis remains useful.
The prior review relay is superseded; it must not be used to enforce those old
constraints. Earlier implementation checkpoints retain their own scope.

Document role: documentation. Component scope: Sigil Crucible proof construction
and the operator services/kernel utility those proofs exercise. Canonical owner:
this development-boundary map, under the [shared ownership rule](PROJECT_CONTROL_SURFACE.md#core-rule).
Task reference: DOCS-04; BUILD-03's [stable proof contract](#build-03-a--stable-repository-and-proof-contract)
continues to constrain registration and reporting. TESTING owns later execution
commands and evidence; ROADMAP owns scheduling and disposition.

### Selected boundary and alternatives

Remove the broad `test_support` import from the Pact-canon export proof module.
Its [wildcard import](../tests/test_audit_pact_canon_export.py#L33) supplies only
five names that its functions load: `check`, `section`, `compute_hash`, `sqlite3`
and `tempfile`. Today that import also loads the facade's
[kernel services](../tests/test_support.py#L50), including runtime services the
four export proofs do not use. The proposed boundary makes those proofs depend
explicitly on their runner, standard library and actual service/utility imports.

This is **runtime-facade-independent**, not kernel-free: the proofs still use
`rss.governance.constitution.compute_hash`, and still exercise Pact-canon export
and drift behavior with disposable SQLite and Pact-text fixtures. Their subject
does not become tooling merely because their broad harness import is removed.

| Considered edge | Decision for this candidate |
| --- | --- |
| Canon-export proofs to broad facade | Select: five used bindings, four registered proofs, no production source change required. |
| Aggregate runner alias or registry extraction | Defer: changing only its runner alias would leave eager kernel/demo proof imports; extracting the registry changes a broader compatibility surface. |
| Operator CLI to demo reference pack | Retain as a later candidate. The eager import at [main.py line 49](../src/main.py#L49) could be deferred to [run_demo](../src/main.py#L110), but that is an operator/demo boundary rather than this proof dependency. No decision is implemented here. |
| Runtime to shared cold verifier | Preserve: [boot verification](../src/rss/core/runtime.py#L618) intentionally consumes the shared service. A runtime caller is not evidence that the verifier belongs wholly to Crucible. |
| Reference-data or test directory relocation | Defer until path, import, claim-selection and measurement consumers have a separately reviewed migration plan. |

### Observed bindings and consumers

Static analysis parsed all 67 tracked Python files without importing them.
The four proofs and their three helpers are the complete top-level function set
of this module. The five facade-supplied names have these consumers:

| Binding | Current consumer | Proposed owner |
| --- | --- | --- |
| `check`, `section` | All four registered proof bodies below | Existing [proof_support.check](../tests/proof_support.py#L75) and [section](../tests/proof_support.py#L87), imported explicitly |
| `compute_hash` | [_insert_amendment](../tests/test_audit_pact_canon_export.py#L83) and [_build_export_fixture](../tests/test_audit_pact_canon_export.py#L121) | Existing [constitution.compute_hash](../src/rss/governance/constitution.py#L58), same function object |
| `sqlite3` | `_build_export_fixture` | Standard-library import |
| `tempfile` | All four proof fixture contexts | Standard-library import |

The existing [export service imports](../tests/test_audit_pact_canon_export.py#L34)
and [drift imports](../tests/test_audit_pact_canon_export.py#L46) stay unchanged.
The inspected RSS import closure is export to drift and constitution, then
standard-library dependencies. The package initializers for `rss`, `rss.audit`
and `rss.governance` add no imports. This is a static closure claim, not a
completed import/execution proof.

The only explicit tracked Python consumer found is the
[aggregate import block](../tests/test_all.py#L204). It imports these four
functions, registered at positions 154-157 in the unchanged ordered registry:

| Existing qualified identity | Current definition | Registry entry |
| --- | --- | --- |
| `test_audit_pact_canon_export.test_pact_canon_export_dry_run_refuses_unsafe_paths` | [definition](../tests/test_audit_pact_canon_export.py#L162) | [154](../tests/test_all.py#L410) |
| `test_audit_pact_canon_export.test_pact_canon_export_write_requires_t0_and_syncs_drift` | [definition](../tests/test_audit_pact_canon_export.py#L188) | [155](../tests/test_all.py#L411) |
| `test_audit_pact_canon_export.test_pact_canon_export_first_canon_requires_explicit_base_hash` | [definition](../tests/test_audit_pact_canon_export.py#L211) | [156](../tests/test_all.py#L412) |
| `test_audit_pact_canon_export.test_pact_canon_export_cli_defaults_to_dry_run` | [definition](../tests/test_audit_pact_canon_export.py#L234) | [157](../tests/test_all.py#L413) |

Fresh static reconciliation still resolves all 181 registrations to distinct
definitions, in their existing order. The target module contains no inspected
reflection/dynamic-import route for the facade bindings. This does not survey
external consumers or arbitrary computed imports. Its incidental re-exports of
the other facade names would disappear; they are not preserved by a lazy facade
or copied alias layer. The facade's own exports remain unchanged. That narrowed
module namespace is an explicit proposed compatibility change.

### Proposed implementation footprint

Only two Python files would change after design review and human disposition:

1. `tests/test_audit_pact_canon_export.py`: change module setup/imports only.
   Add explicit `sqlite3`, `tempfile` and `sys` imports alongside existing standard
   imports. Import `check` and `section` directly from `proof_support` before any
   RSS import, preserving its stream-setup ordering. Replace the wildcard with
   explicit `compute_hash` from constitution, keeping all existing service
   imports. Use a small local `_SRC` shim, following the existing
   [pytest shim](../tests/conftest.py#L41): resolve sibling `src` from `__file__`
   and insert it only if absent. This preserves focused imports that previously
   obtained path setup from the facade. Do not add a direct-run `__main__` block.
2. `docs/test_proof_support.py`: append exactly the two proposed methods below
   before its module guard. Keep the existing 15 method bodies, helper bodies
   and definition lines unchanged. The future suite would contain 17 methods;
   these standalone counts never add to canonical function/assertion totals.

All seven target function bodies, four CLAIM comments, assertion expressions,
service aliases and fixture construction/cleanup stay unchanged. Preserve the
aggregate file byte-for-byte, source paths, registration order and reporting.
No `src/` file, facade, proof-support implementation, conftest, generator,
coverage selector, dated inventory or generated artifact changes. Existing
cleanup limitations remain BUILD-02 work. There is no new executable file.

### Responsibilities and proposed proof identities

Existing functions keep their qualified identities through shifted line numbers.
The proposed identities below do not exist yet. Effects describe intended paths,
not host confinement; an execution permission does not establish authentication.

| Unit / identity | Role and component scope | Proof subject | Effects | Required authority | Observed enforcement / proposed check |
| --- | --- | --- | --- | --- | --- |
| Canon-export proof module imports and proposed `_SRC` | harness setup, Sigil Crucible | not applicable | file-read through imports, process-state; inherited stream setup | approved proof execution | currently broad facade import; proposed explicit dependencies and path lookup only |
| Three existing fixture helpers and four proofs above | test support / tests, Sigil Crucible | export/drift operator behavior using a kernel hash utility | memory, file-read/write, SQLite database-read/write in temporary fixtures; console | approved fixture execution; no permission to modify live Pact or runtime data | existing assertions, fixture contexts and the service's soft T-0 checks remain unchanged; no new caller authentication |
| `rss.audit.pact_canon_export`, `rss.audit.pact_canon_drift`, `rss.governance.constitution.compute_hash` | operator services / kernel utility | not applicable | existing service effects remain as documented; hash utility is memory-only | existing service permissions; T-0 flag for actual export writes | unchanged source; fixture calls do not authorize live Pact changes |
| `DOCS-04::test_proof_support.ProofSupportTests.test_canon_export_proofs_run_without_runtime_facade` | proposed test, Sigil Crucible | import boundary plus execution of four unchanged proofs | child-process, process-state, file-read/write, database-read/write, memory, console | separately approved bounded proof execution | proposed positive refusal controls, restricted import graph and owned fixtures; not executed |
| `DOCS-04::test_proof_support.ProofSupportTests.test_canon_export_bindings_preserve_identity_and_registration` | proposed test, Sigil Crucible | object identity, one defining instance and ordered registration | child-process, file-read through imports/AST, process-state, memory, console | separately approved import/collection proof | proposed identity and registration checks; imports aggregate in a separate unguarded child; not proof-body execution |

### Proposed acceptance proof

1. **Boundary and execution:** a fresh child starts with `tests` added by
   the existing child helper, which inherits environment/path setup. Within this
   new child only, remove pre-existing checkout-`src` entries using resolved,
   case-normalized paths (including equivalent spellings); do not pre-add `src`
   or import the facade. Assert the target and RSS modules are absent and that
   `importlib.util.find_spec("rss")` returns `None` before target import. A
   different installed/discoverable RSS copy is a setup failure, not a passing
   boundary. Bind the target's discovered source to this checkout too. Install a finder rejecting
   `test_support`, `examples` and every RSS module except the three service/
   utility modules and their package parents listed above. Use a distinctive
   exception and confirm an attempted facade import reaches that refusal before
   importing the target. The target's own path shim must make its RSS imports
   work. Require each allowed RSS module/package origin to resolve to its
   expected file under this checkout's `src`, and the target/proof_support to
   their expected `tests` files. Keep the finder active, positively check its
   runtime/reference/example refusals, and run exactly the four target proofs via the existing runner with
   `forbid_http=True`. Require success and no forbidden module loaded afterward.
   The HTTP/import guards are bounded cooperative checks, not isolation.
2. **Identity and registration:** in another fresh child, compare the five
   explicit bindings and retained service aliases with their original defining
   objects. Require the expected checkout source origins and one defining-module
   instance per origin for the proof module, proof_support and the three RSS
   modules. Import the unchanged
   aggregate, reconcile all 181 ordered qualified names with its live AST and
   confirm the four exported function objects occupy the same entries. Do not
   depend on private packets or Git history inside this permanent test. Full old
   sources may pass this preservation control; it is not separation evidence.
3. **Discriminating packet controls:** the new boundary method against the
   retained old proof module must fail at the facade refusal, after its positive
   control. A packet-only incomplete import conversion with `compute_hash`
   omitted must fail the explicit missing-binding assertion in method 2. Preserve
   the expected causes; a setup/import-path error is not the claimed result.
4. **Execution comparison:** establish a focused pre-change four-proof baseline
   on owned temporary fixtures, then run the same focused route after the change
   with matched environment keys and compare verdict/function/assertion results.
   Do not infer its assertion total from static call counts. Run the 17-method
   standalone suite and canonical acceptance, requiring the unchanged aggregate
   **181 functions / 3013 assertions / 0 failures**, verdict format and HTTP guard
   result. A changed total is a failure to investigate, not a new baseline to sync.
   Keep proof records bound to source bytes, each child's actual TEMP and the
   established protected-output policy. No live-root database or Pact changes.
5. **Compatibility and scope:** compare all seven function ASTs and four CLAIM
   comments, preserve registry bytes/order, recheck source anchors, and reconcile
   pytest collection with explicit `--import-mode=prepend`. Collection is not
   execution; other pytest modes remain unassessed. Use the existing environment,
   no install. Keep standalone, focused and aggregate totals separate.

No new command is introduced for the proof module. A future focused command may
use the existing `proof_support.run_tests` interface and its four explicit proof
imports; TESTING must name that exact command and effects at implementation.
Current canonical figures are earlier execution evidence. This design performs
no project imports, tests, generators, coverage, baseline or full hygiene runs.

### Documentation obligations and stop

Implementation must refresh these specific current surfaces, rather than merely
adding a new supplement: the facade row in
[Harness and proof dependencies](#harness-and-proof-dependencies) (ten wildcard
consumers becomes nine); the retained overlap context and canon-export row
(still overlapping names, no longer evidence of a facade dependency); the
overview/dependency map to show the explicit proof-support and service edges;
the current source bindings; and every current anchor into the shifted canon
proof module. Add the two new identities and their precise subjects here.
Update TESTING's proof-support row/evidence from 15 to the measured 17-method
candidate and record the focused route. Leave explicitly dated design records,
the registration appendix, the 123-path inventory and earlier receipts intact.

This design candidate changes only this appended section, DOCS-04's queue cells
and the private handoff. BUILD-03's F2 checkpoint row and evidence are preserved.
Stop for scoped independent design review, then human disposition before code
changes or proof execution. No checkpoint, push, Main integration, full-gate
acceptance or task closure is included. F3, production CLI/demo changes, shared
verifier extraction, physical moves, SITE-01 and BUILD-05 stay outside this slice.

### Canon proof design source binding

The anchors and source facts in this section bind to unchanged working bytes at
`33aa5db36e1aa04b050437b1634e56dd4c7e9f42`. The public hashes below include the
package initializers used in the closure analysis. Revalidate after any affected
source changes. The static scan and name reconciliation are evidence of inspected
structure, not dynamic behavior.

| Source | SHA-256 |
| --- | --- |
| `tests/test_audit_pact_canon_export.py` | `a554997a46911ff0994373c713a38423a3d454c6c71c38712241c92aca6acd46` |
| `tests/test_support.py` | `8f6a0c0af224867c2d8c263c34eb71f0c70c79d1791aef7882e7f5315d1a3dbf` |
| `tests/proof_support.py` | `172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36` |
| `tests/test_all.py` | `74dc9f79f1457c5025667c17a12d2b5f6d03ea5bcd2550f8cafae109ab4422f4` |
| `tests/conftest.py` | `015d5654f872dd25ba4275ab02220bbf3bb781e5d7abf81f54ab95ac2943332f` |
| `docs/test_proof_support.py` | `1da6f6a54bbf3c1a813adb9475bc4db67190e7318c5ea0f25a1b0fd24770cee0` |
| `src/rss/audit/pact_canon_export.py` | `73f3715f60c1c7b11da726ac05650ed3a2afb9536b6b76a7a573673fe77092c6` |
| `src/rss/audit/pact_canon_drift.py` | `2c6000ac6dc5635ad0b800187b07d00fefeb8eea82eca416058f013dea3f8963` |
| `src/rss/governance/constitution.py` | `5052420f59228182079b01a0984ac66b4f4eae49b3d7fd4c63abd7b199230a7e` |
| `src/rss/__init__.py` | `bd813748041050966a7d8b86e7b662cc75eed3303f04573f62d9c7bba17ad31f` |
| `src/rss/audit/__init__.py` | `4e209c6aab0291c43b71cc0f3bc8b7ac8c58288fd5e1f373603db5e217ca9694` |
| `src/rss/governance/__init__.py` | `1afdbe1fa9d23a57230cea337764b80bb5cb322f550f676164bf87212ee16a02` |
| `src/main.py` | `41e7c06b7ed1f17a211bb93e9902b037d94ddebbc9b8eca519f973c7562adfe9` |
| `src/rss/core/runtime.py` | `41d49eea3ee75b91d5e99393bbfcc26834a264e024794c18521a05af6d652c09` |


## DOCS-04 Separation Outcomes and Proof Migration

**Current human direction, 2026-09-17.** Separation may require changing proof
behavior, splitting or rewriting tests, moving files, restructuring runners,
changing interfaces and rebuilding supporting machinery. The human accepts
necessary breakage and changed totals in service of a coherent Kernel/Crucible
architecture. Preserving a number, proof body, path or small diff is not an
acceptance condition for that work. Changes still need an explicit purpose and
evidence that the resulting system does what its requirements say.

This section is the current owner of that migration rule. It amends BUILD-03-A
and D for future separation and supersedes the preceding canon-export option's
fixed two-file footprint, unchanged-proof requirement and fixed totals. Earlier
designs, receipts, proof logs and the dated inventory remain historical evidence;
their scope-specific preservation promises do not constrain the new migration.
This amendment itself changes documentation only and measures no new behavior.

### Separation outcomes

| Responsibility | Required result of the migration design |
| --- | --- |
| Sigil Kernel | State the runtime services, invariants and necessary shared libraries. Its runtime entrypoints must not require development runners, generators or proof modules. Prove the declared dependency boundary on the selected entrypoints. |
| Sigil Crucible | Give construction, test execution, registration, measurement and gates explicit owners. Keep reusable harness primitives separate from kernel-specific fixtures/adapters, whose dependency on the kernel is intentional and named. |
| Operator and demonstration surfaces | Identify their service interfaces, sample/reference data and deliberate runtime calls. Do not classify a whole file as Kernel or Crucible merely from its current directory. Split mixed responsibilities where their maintenance or effects differ. |
| Shared services and integration | Name each allowed shared dependency and caller contract. A verifier used during runtime boot remains a runtime dependency even if an operator also invokes it. Integration proofs must cover the edges left between separated components. |
| Documentation | Retain one canonical owner per fact, with component scope and task IDs recorded separately. Shared documentation may describe both components; link owners rather than duplicating their claims. |

The next design must select target module/package and proof layouts, map current
units to those destinations, and explain allowed import/call/data edges. Physical
moves, proof splits and runner changes are eligible choices. Evaluate complete,
coherent boundary changes; do not require every choice to fit an import-only
patch. The canon-export import option remains available if it serves that design,
but no longer determines the architecture or blocks a better cut.

### Proof migration contract

For each affected proof or requirement, record its old identity, intended
property, new component owner and new proof location/identity. Mark it retained,
moved, split, merged, rewritten, replaced or retired, with a reason. Preserve
identity continuity where useful; use explicit old-to-new mappings where names
or granularity change. Map all affected CLAIM references and execution routes.
Retiring an obsolete test is permitted; silently losing the requirement it used
to cover is not. A requirement that itself changes needs an explicit rationale
and reviewed disposition, rather than being hidden by a passing new suite.

Proof behavior may change to test the intended boundary more accurately. Keep
positive controls and failures that discriminate the property under test. When
old behavior is intentionally replaced, state the before/after behavior and why
the replacement is correct. Account for fixture effects, authority assumptions,
error/cleanup behavior and cross-component integration where the change touches
them. This is accountable reconstruction, not a promise of byte-identical tests.

The current 181-function/3013-assertion result is a historical comparison point,
neither a numerical target nor a minimum for the migrated architecture. New totals must come from
the new executed suites; report their counting units and overlap. Keep collection,
execution, assertions, standalone unittest methods and coverage distinct. A count
change needs reconciliation, not automatic rejection or automatic acceptance.
Explain both additions and removals. Coverage scope/denominators and generated
claim evidence must follow the actual selected component/source boundaries.

If commands, paths, registry representation or verdict formatting change,
reconcile all affected consumers, including tests/test_all.py, run_coverage.py,
tools/crucible/build_claim_matrix.py and tools/crucible/sync_baseline.py, plus their callers and
documentation. A compatibility shim is optional when justified; retaining one
must not recreate the dependency being removed. Continue using the existing
commands until a concrete migration replaces them and its callers together.
Do not hand-edit public totals or overwrite old receipts to manufacture agreement.

### Next design and acceptance evidence

The next reviewable design must provide:

1. A target layout and allowed-dependency map, including shared and mixed units,
   grounded in the existing inventory and current source rather than directory
   names alone.
2. A current-to-target responsibility and proof migration table with explicit
   splits, moves, interface breaks, replacements and retained integration tests.
3. A coherent implementation sequence and recoverable checkpoints. Temporary
   breakage during an owned migration is acceptable; identify it and restore the
   required behavior before claiming the slice accepted.
4. A proof plan for component boundaries, runtime requirements, integration and
   the changed tooling/measurement contracts. Select checks appropriate to the
   actual change, then publish measured results with the reviewed interpretation.
5. Exact documentation, command, generator and count-consumer updates owed by
   each step, using existing owners and the single ROADMAP queue.

Independent design/implementation review and human disposition remain distinct
from measurements and checkpoints. This direction permits the needed technical
changes; it does not bypass the existing review sequence. No code or test is
changed by this amendment. No new repository, Pact amendment, Main integration,
push or release is selected here. BUILD-03 and DOCS-04 remain open; SITE-01 and
BUILD-05 retain their holds.

## DOCS-04 S3a Proof Accounting and Evidence Ownership Design

Design candidate dated 2026-09-21, after human disposition of the S3a N2 policy
choices. The scheduling and ownership direction is approved; this technical
design awaits independent review before implementation. The uncommitted S3a
layout remains a candidate. This section records no new execution, acceptance,
checkpoint or promotion.

Role: documentation and design. Component scope: Sigil Crucible, with proof
subjects spanning Sigil Kernel, Operator/demo and their integration. Canonical
technical owner: this section; execution and documentation-ownership checks:
[Testing design](TESTING.md#docs-04-s3a-accounting-and-history-validation-design).
Task references: DOCS-04 and the still-open BUILD-03. RSS Architecture remains
the shared view; task references confer neither runtime authority nor acceptance.

### Approved policy and retained boundaries

Registered acceptance functions, Pact-tagged proofs, non-Pact architecture
proofs, standalone unittest methods, assertions and coverage are different
measurements. Reconcile identities and requirements before comparing counts.
Do not invent a Pact claim to make two totals equal. A necessary proof change
may change totals when its requirement and behavior are reviewed explicitly.

Current generated measurements may be refreshed from successful runs. Dated
execution results, reviewed source bindings and receipts retain their original
meaning and bytes unless a separately identified correction is authorized.
The approved historical attribution repairs change reviewer/controller labels
only; they do not re-date, re-measure or alter any review verdict.

The next separation design, after S3a disposition, is limited to the two
standalone suites still under `docs/`. Redesign of the mixed adapter/harness
integration proof follows separately. No such move or proof extraction is part
of this correction. Kernel, Operator/demo and Crucible separation remains the
goal; preserving an old aggregate number is not a substitute for it.

### One execution registry and an explicit expectation catalog

`tests/test_all.py::TESTS` remains the sole canonical execution registry.
Propose a non-executable `tests/proof_requirements.json` expectation catalog,
schema version 1. It does not select, order, import or execute proofs. Its
purpose is to distinguish a deliberately non-Pact proof from an accidentally
removed Pact tag; source discovery alone cannot establish that distinction.

The complete catalog would contain:

| Field | Required content |
| --- | --- |
| `schema_version` | Integer 1; unsupported versions fail |
| `requirements` | Named non-Pact requirements with kind, component scope, canonical owner link and bounded statement |
| `registered` | Every expected canonical source identity, its exact Pact tag groups and non-Pact requirement IDs |
| `standalone_suites` | Every supported standalone class identity, exact method-name set and requirement ownership |

A source identity is repository-relative POSIX path plus qualified symbol,
for example `tests/test_core_runtime.py::test_llm` or
`tests/crucible/test_project_status.py::ProjectStatusTests.test_other_exit_one_failures_are_failed`.
A move requires an explicit identity migration; a bare function name is
insufficient. Preserve ordered registry membership separately from unordered
expectation comparisons.

Each `registered` entry has `pact_claims` (a list of lists of canonical section
names, one inner list per actual CLAIM tag) and `requirements` (a list of named
non-Pact IDs). Compare exact multisets of tag groups, normalizing section order
within a tag but never dropping duplicates. Reject duplicate JSON keys,
duplicate identities, duplicate tags/sections and unknown fields rather than
silently overwriting or ignoring them. Every registered proof needs at least
one actual Pact claim or explicitly owned non-Pact requirement.

The no-demo proof receives the comment
`# REQUIREMENT: DOCS-04::kernel-without-demo-imports` and the matching catalog
entry. Its bounded requirement is that the Kernel bootstrap and the inspected
rss-module walk do not hard-import `rss_demo`, owned by the
[S2 boundary](TESTING.md#2026-09-18-docs-04-s2-demo-extraction-boundary).
Its body need not change. This ID is an architecture requirement, not a Pact
section. `test_llm` retains its real Pact tag and mixed integration subject;
nothing in this catalog redesign extracts its body.

The catalog bootstrap must bind every initial expected edge to the inspected
source and existing requirement owner. Deliberate retirement stays with the existing proof-migration
contract: record the removed identity, requirement disposition, reason and
replacement (if any) in the migration record, then review the catalog deletion.
Retired entries are not live registrations or current coverage. No bulk inference that all untagged
proofs are architecture proofs, no invented requirement owner, and no automatic
rewrite of expectations to match the code. A change to both code and catalog
can still weaken a requirement; human review of that authored change remains
necessary. Standalone suite ownership must resolve to existing documented
contracts, and unresolved ownership stops catalog completion.

Implementation-review precision: requirement owners are validated by tracked
document and heading, not by hashing the owner's prose. Whole-owner hashes
would introduce a matrix/baseline refresh cycle. Rewording an owner section
while retaining its heading therefore need not cause an accounting failure;
semantic changes require review and corresponding catalog changes where needed.

### Static discovery and exact reconciliation

Propose `tools/crucible/proof_inventory.py`, using tracked-input selection and
stdlib AST, token and JSON parsing only. No proof, Kernel or demo imports and
no proof execution. Its planned interfaces are `collect_inventory(repo_root)`,
`read_matrix_inventory(markdown)` and
`compare_matrix_inventory(record, live_inventory)`. Violations retain source
identities and diagnostic locations; callers fail before rendering or writing.

Support the actual current registry form: one literal `TESTS = [...]` whose
entries resolve through explicit imports, including aliases, from the runner's
`tests/` import root. Resolve nested module paths to tracked files. Reject
duplicate definitions, unresolved/shadowed names, multiple registry assignments,
dynamic append/extension, and unsupported expressions. Unsupported syntax is a
diagnostic, never a best-effort inventory.

Inspect tracked `test_*.py` files recursively under `tests/`, plus eligible
standalone proof files under `docs/`. Nested location does not register a
proof automatically. Top-level test functions must resolve to canonical
registration or an explicitly supported standalone classification. For this
slice, the supported standalone form is a direct `unittest.TestCase` subclass
and its direct `test_*` methods. Unsupported inheritance or dynamic discovery
is refused rather than silently counted. Inspect actual comment tokens within
the owning AST function for CLAIM/REQUIREMENT metadata; strings and comments
outside that function do not establish a proof edge.

Mandatory invariants:

- Resolved canonical identities equal the catalog's registered identities,
  with no duplicates; the registry alone determines execution order.
- Discovered standalone classes and methods equal the catalog's standalone
  inventory. No eligible proof remains unclassified.
- Each canonical proof's observed Pact tag groups and REQUIREMENT IDs equal
  its reviewed expectations, including missing or extra edges.
- Every section resolves to the Pact; every non-Pact requirement resolves to
  a definition and owner. Preserve the existing registered-proof non-vacuity
  floor; do not claim a new standalone assertion-floor policy.
- Mixed subjects may have both kinds of requirement. Count the proof once in
  registered totals and retain both edges; overlapping category counts are
  not automatically additive.

At the 2026-09-21 design snapshot, the static starting point was 182 distinct registered identities, 181
Pact-tagged registered proofs with 181 tags, and one proposed architecture-only
classification. Five standalone suites declare 99 methods: proof support 17,
coverage launcher 11, input boundaries 60, status caller 9 and baseline archive
2. These are inspected inventories, not runs. The retained 182-function,
3019-assertion record is earlier execution evidence, not a new measurement by
this design. Re-inventory and execute the relevant final sources before
publishing current values.

### One generated traceability artifact and its consumers

Keep `docs/claim_matrix.md` as the sole generated traceability artifact.
Render its human tables and one machine-readable JSON record from the same
validated inventory. Delimit exactly one record with
`<!-- BEGIN PROOF INVENTORY: 1 -->` and
`<!-- END PROOF INVENTORY: 1 -->`. Missing, duplicate, malformed or unsupported
records fail validation; legacy output without it is explicitly stale.

The record contains schema version, ordered canonical identities, per-proof
Pact/requirement edges, standalone class/method identities, source and catalog
hash bindings, and separately named counts: registered functions, Pact-tagged
registered proofs, Pact tags, non-Pact-tagged registered proofs, mixed proofs,
architecture-only proofs, standalone suites and standalone methods. Count
definitions must accompany the schema; "non-Pact-tagged" means carrying a
REQUIREMENT annotation and may overlap the Pact-tagged set.

Keep the existing sections/claims/tests summary for its Pact view, but define
"tests" there as Pact-tagged registered proofs and provide the separate
registered/standalone summary. Machine readers use the versioned record, not
three prose numbers. Help/usage parsing still precedes selection;
`--floor-only` validates complete accounting without rendering or writing;
`--stdout` renders; default mode writes only a valid result. No exit taxonomy
change is proposed for the existing generator modes.

The synchronizer compares matrix identities, requirement edges and bindings
to a fresh static inventory, then compares canonical registry size to the
freshly executed acceptance function count. It no longer requires Pact tags
to equal registered functions. Invalid inventory must fail in both write and
check modes; an old matrix or failed rebuild cannot serve as a successful
fallback. Static identity reconciliation plus an execution count does not
prove runtime qualified-name collection; report those evidence types separately.

Project Status must consume the same schema for normal and docs-only routes.
No missing or invalid record may silently become a green snapshot. Preserve
its separately reviewed reverse-map F1 classification and diagnostic strings.
Baseline, status and canonical tooling fixture consumers belong in the change,
not just the matrix generator.

### Responsibility and future change footprint

| Proposed/affected unit | Role and component | Proof subject | Effects | Required authority | Observed enforcement / design obligation |
| --- | --- | --- | --- | --- | --- |
| Expectation catalog | Authored requirement metadata; Crucible | None; specifies expected proof edges | Read as data | Repository read; reviewed write to change expectations | Proposed schema and exact-set validation; not authenticated policy |
| `proof_inventory` | Static analysis; Crucible | None | Tracked file reads, Git child selection, memory | Repository read and child execution | Existing selector plus proposed parser; no sandbox claim |
| Claim generator | Generated traceability; Crucible | None | Above reads, console, default matrix write | Operator/repository write for default | Validate before output; existing CLI boundary retained |
| Synchronizer | Measurement and document publication; Crucible | None | Child proofs, file reads/writes, console | Operator authority for the explicit execution plan | Ownership/accounting preflight and planned-publication checks |
| Status generator | Reporting; Crucible | None | Child checks or bound docs reads, generated page write | Operator authority for selected mode | Reject invalid accounting; retain F1 caller contract |
| Accounting/ownership tests | Standalone proof; Crucible | Identity loss, boundary ordering, selective publication | Owned fixtures, mocked failures, bounded child controls | Harness fixture authority | Positive controls and cause-specific assertions; no canonical count addition |

Planned implementation paths, subject to this design's review:

- New `tests/proof_requirements.json`, `tools/crucible/proof_inventory.py` and
  `tests/crucible/test_proof_inventory.py`.
- `tools/crucible/build_claim_matrix.py`, `sync_baseline.py` and
  `build_project_status.py`.
- One metadata comment in `tests/test_demo_reference_pack.py`; no behavior edit.
- Fixtures/expectations in `tests/crucible/test_build_inputs.py`,
  `test_sync_baseline.py`, `test_project_status.py` and
  `tests/test_docs_tooling.py`, as required by the changed consumers.
- The existing `docs/test_run_coverage.py` fixture expects only `--source=rss`
  while the current launcher selects `rss,rss_demo`. Correct that fixture
  expectation and prove the actual existing launcher contract; do not move the
  suite or change coverage scope in this slice. At base `0dc3970` this suite
  has a known failing assertion against the launcher, predating this design;
  this is established statically, not a newly executed failure.
- Existing documentation owners: CLAIM_DISCIPLINE, this map and TESTING, plus
  narrowly required routing/identity links and ROADMAP/handoff bookkeeping.
  Generated matrix/current-baseline/status surfaces are rewritten only in the
  later validated execution stage, never by editing numbers manually.

Input fixtures currently lack a registry/catalog and deliberately exclude
nested tests. Replace those fixture assumptions explicitly. Preserve each
existing refusal's original cause and positive control: a missing catalog
must not make an unrelated input-refusal test pass accidentally. New accounting
test methods need exact identities, ownership and catalog membership themselves.

### Review and execution sequence

The approved scheduling/attribution settlement accompanies this design.
Independent review first assesses accounting, ownership, parser refusal and
the declared consumer footprint. After that review and any required corrections,
the authorized bounded implementation can proceed to fixture proofs and
negative controls, followed by a separate implementation review.

Before baseline publication, rebind the exact final source, staged/unstaged
state and retained evidence. Validate ownership structure and inventory before
proof dispatch. Run clean acceptance, coverage and matrix regeneration only
under the approved execution plan with owned output/TEMP locations and the
protected root artifacts preserved. Require current checked documents and
zero unexplained orphan/accounting mismatches before regenerating Project
Status; a failed sync does not authorize overwriting the restored page.
Then run the full hygiene gate and bind results for independent review.

This is not authority to checkpoint, land, push, promote Main, release, begin
S3b, or change lifecycle documents. SITE-01 and BUILD-05 remain on hold.

### Design source binding

Static source inspected for this design on 2026-09-21 at committed base
`0dc3970d0bf6c0c82ba9a504f3a5ba33d04648ce` with uncommitted S3a changes.
These hashes bind this design's source facts, not a future implementation or
fresh execution. Historical tables elsewhere retain their own bindings.

| Source | SHA-256 |
| --- | --- |
| [tests/test_all.py](../tests/test_all.py) | `7dfbba67d554d3e09b969ab2101b5d15c4289994db5bd3a212dba5ed503d380a` |
| [tests/test_demo_reference_pack.py](../tests/test_demo_reference_pack.py) | `a54c92c67cc466da93f4bc45639dfa47a851c97e4c02058b2bda9bf4d553b7bc` |
| [tools/crucible/build_claim_matrix.py](../tools/crucible/build_claim_matrix.py) | `165dbd38d4ecfba5abb33a691bcded89de0b616a36892aeb81e035d4c6f1c33f` |
| [tools/crucible/sync_baseline.py](../tools/crucible/sync_baseline.py) | `58528aa625d7a19ecf35a00a447ff354d9f85398852d22e5f818781835507521` |
| [tools/crucible/build_project_status.py](../tools/crucible/build_project_status.py) | `f1b3213a3a3d3bbe033975b339d7814766c78d9bbe60905e56f6882c878ef6ab` |
| [tests/crucible/test_build_inputs.py](../tests/crucible/test_build_inputs.py) | `9a020e9a6b7e6dba4de54c54eeb95508e585c791fe6a418b1b8e5ae6ba884364` |
| [tests/crucible/test_sync_baseline.py](../tests/crucible/test_sync_baseline.py) | `3dac0739f60f9246d1611e6ad6b49e84543d311bbd941bc26c17553fb46adb63` |
| [docs/test_run_coverage.py](../tests/crucible/test_run_coverage.py) | `42fb60a8c2ac276b4874252a6c05626b0db65b040a0c976a51f01b4c6b1f892f` |
| [run_coverage.py](../run_coverage.py) | `9a98af33a4594fa0b6fdbe1041dcdadd99cc89c235c0e3b3587c5edfca24c769` |

## DOCS-04 S3a Accounting and History Implementation Candidate

Implementation candidate dated 2026-09-21, after the scoped independent PASS on
the preceding design. The design's known coverage-fixture failure is recorded;
the fixture now expects the existing Kernel-plus-demo coverage scope. The
remaining review notes are disposed by exact historical-body bindings, explicit
inherited-evidence provenance limits, retirement through the existing migration
contract, and restoration of the omitted historical attribution adverb.

The implementation received scoped independent static PASS on 2026-09-21.
The reviewer reproduced source, inventory, ownership and packet consistency;
execution outcomes remain builder records, not independently re-executed runs.
Four nonblocking documentation notes are clarified here and in the validation
record. This documentation follow-up does not change the reviewed source bytes
or establish the pending live indexed-input and full-hygiene integration gate.

The catalog at [tests/proof_requirements.json](../tests/proof_requirements.json)
records reviewed expectations. [tests/test_all.py](../tests/test_all.py) remains
the sole execution registry. The one newly annotated registered proof is the
Kernel-without-demo import requirement; its body and registry position do not
change. No Pact tag is invented for it. The catalog preserves the existing
mixed-subject adapter proof; extracting it belongs to the later integration
design, after the two-suite migration design.

The current static inventory separates registered functions, Pact-tagged
registered proofs, Pact tags, unique referenced sections, proofs with non-Pact
requirement tags, overlapping metadata categories, architecture-only proofs,
standalone classes and standalone methods. A mixed metadata category means
both kinds of tag are present; it is not a count of every semantically mixed
proof. Standalone counts describe declared methods, including standard unittest
skip-decorated methods; run outcomes and skips must be reported separately.

Actual COMMENT tokens inside the owning supported top-level function supply
metadata. Fixture strings cannot satisfy an edge. Exact normalized tag groups
are compared; repeated tags or sections are rejected rather than deduplicated.
Unsupported registry mutation, inheritance-based or dynamic standalone discovery,
unresolved identities, missing requirements and unknown fields refuse. The
static assertion-site floor does not prove an assertion is reached or meaningful.

The versioned machine record binds registry, catalog, proof and Pact source
bytes. Mutable owner documents are checked for their referenced heading but
are not whole-file hash-bound: doing so would make a baseline refresh stale
its own matrix. Owner prose can change beneath a still-valid heading without
invalidating the record; semantic changes require review and corresponding
catalog changes where needed. Requirement definitions themselves remain in the
compared record. This is a cooperative tracked-input contract, not snapshot locking,
authentication or confinement. Untracked catalog inputs are refused.

Claim generation, synchronizer write/check and both Status routes use the same
record. Counts alone cannot hide a changed identity, edge, order or source hash.
A failed regeneration cannot fall back to an old matrix or a parsed summary
line. Status refuses invalid accounting before rendering or writing a page;
the reverse-map freshness classifier and magnitude renderer remain unchanged.

TESTING has its own mixed-current ownership policy: one generated verdict,
twelve named historical regions, and scanned authored guidance outside them.
All document plans are prepared and checked for unexplained orphans before
publication. TESTING and the two existing archives use owned atomic per-file
publication; ordinary document writers retain their existing behavior. This is
not a transaction across files. See the
[implementation and validation record](TESTING.md#docs-04-s3a-accounting-and-history-implementation-validation)
for evidence scope and remaining gates.

### Current accounting responsibility identities

Source identity is path plus qualified symbol; task references and requirement
IDs remain separate fields. This table updates the affected responsibilities;
dated earlier maps and receipts remain evidence of their own revisions.

| Source identity | Task refs | Role / component | Proof subject | Effects | Required authority / observed enforcement |
| --- | --- | --- | --- | --- | --- |
| [tools/crucible/proof_inventory.py::collect_inventory](../tools/crucible/proof_inventory.py#L346) | DOCS-04 | Static inventory / Crucible | — | tracked-file reads; Git child; memory | checkout read and Git execution; validated selection, AST/comment parsing and exact catalog reconciliation |
| [tools/crucible/proof_inventory.py::read_matrix_inventory](../tools/crucible/proof_inventory.py#L490) | DOCS-04 | Generated-record parser / Crucible | — | memory | caller-supplied text; strict schema and version |
| [tools/crucible/proof_inventory.py::compare_matrix_inventory](../tools/crucible/proof_inventory.py#L509) | DOCS-04 | Record reconciliation / Crucible | — | memory | validated records; full identity/edge/binding equality |
| [tools/crucible/build_claim_matrix.py::main](../tools/crucible/build_claim_matrix.py#L200) | DOCS-04 | Generator / Crucible | — | Git child; file reads; stream setup; default-mode matrix write | operator checkout access; parser before selection, reconciled inventory before publication |
| [tools/crucible/sync_baseline.py::testing_regions](../tools/crucible/sync_baseline.py#L252) | DOCS-04 | Ownership parser / Crucible | — | memory | strict marker, fence and configured-region validation |
| [tools/crucible/sync_baseline.py::prepare_sync_one](../tools/crucible/sync_baseline.py#L1446) | DOCS-04 | Document preparation / Crucible | — | file reads; memory | operator checkout read; owned-region rewriting and original-line orphan diagnostics |
| [tools/crucible/sync_baseline.py::publish_prepared](../tools/crucible/sync_baseline.py#L1499) | DOCS-04 | Document publication / Crucible | — | file write; owned temporary/replacement for region-owned documents | operator write; validated plan, per-file atomic publication only |
| [tools/crucible/sync_baseline.py::main](../tools/crucible/sync_baseline.py#L1522) | DOCS-04 | Orchestration / Crucible | — | child processes; file reads/writes; console | operator execution/write; ownership and inventory preflight, accounting parity, prepare-all-before-publish |
| [tools/crucible/build_project_status.py::ProjectSnapshot.from_sync_payload](../tools/crucible/build_project_status.py#L104) | DOCS-04 | Status snapshot / Crucible | — | memory | validates the supplied record and measured-count agreement; the outer collector performs current inventory selection; no zero fallback |
| [tools/crucible/build_project_status.py::snapshot_from_synced_docs](../tools/crucible/build_project_status.py#L276) | DOCS-04 | Status document route / Crucible | — | file reads; current inventory selection | validated current matrix, bindings and acceptance-count agreement |
| [tests/test_docs_tooling.py::_fixture_proof_inventory](../tests/test_docs_tooling.py#L120) | DOCS-04 | Fixture helper / Crucible | report rendering | memory | explicit synthetic records; fixture hashes are not live provenance |


### Added standalone proof identities

These methods enter the standalone catalog only, with no canonical registration
or assertion-total addition. Existing source identities remain explicit in the
catalog; six input-suite method bodies and one canonical rendering proof receive
fixture adaptations for the new accounting contract. The coverage fixture's
expected source argument changes; its launcher remains untouched.

Specifically, the registered
`tests/test_docs_tooling.py::test_project_status_generator_renders_bounded_public_status_view`
now patches `tool.current_inventory` with a fixture record. Its 23 assertion
sites remain, but this path now proves rendering against supplied accounting;
live-source reconciliation is covered by standalone suites outside canonical
registration. The registry is unchanged; this registered proof body is not.

In the input suite, six test methods changed and 54 remain AST-identical.
Separately, `fixture` and `claim_main` changed, and `prepare_claim_inputs` was
added. The 54-method preservation statement does not cover helpers. The current
standalone inventory is seven classes and 130 methods; the five-suite,
99-method starting inventory above remains the dated design snapshot.

| Source identity | Task refs | Role / component | Proof subject | Effects / authority / observed enforcement |
| --- | --- | --- | --- | --- |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_categories_and_machine_record_roundtrip](../tests/crucible/test_proof_inventory.py#L95) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_removed_tag_and_section_cannot_change_expectations](../tests/crucible/test_proof_inventory.py#L107) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_registry_alias_duplicates_and_missing_members_fail](../tests/crucible/test_proof_inventory.py#L122) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_catalog_identity_omission_and_schema_duplicates_fail](../tests/crucible/test_proof_inventory.py#L140) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_requirement_owner_and_pact_resolution_fail_closed](../tests/crucible/test_proof_inventory.py#L159) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_mixed_proof_keeps_both_edges_without_double_registration](../tests/crucible/test_proof_inventory.py#L177) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_nested_unicode_source_uses_explicit_registry_import](../tests/crucible/test_proof_inventory.py#L188) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_fake_metadata_and_nested_comments_do_not_satisfy_edges](../tests/crucible/test_proof_inventory.py#L205) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_standalone_inventory_omissions_and_unsupported_bases_fail](../tests/crucible/test_proof_inventory.py#L222) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_equal_counts_do_not_hide_changed_edges_bindings_or_order](../tests/crucible/test_proof_inventory.py#L239) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_standard_unittest_skip_metadata_preserves_declared_inventory](../tests/crucible/test_proof_inventory.py#L252) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_machine_records_reject_legacy_malformed_and_forged_totals](../tests/crucible/test_proof_inventory.py#L265) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_duplicate_sections_tags_and_untracked_catalog_refuse](../tests/crucible/test_proof_inventory.py#L277) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_proof_inventory.py::ProofInventoryTests.test_inventory_import_has_no_proof_or_kernel_dependencies](../tests/crucible/test_proof_inventory.py#L293) | DOCS-04 | test / Crucible | static identities, requirements and machine records | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_mixed_current_rewrites_only_generated_and_preserves_history_bytes](../tests/crucible/test_sync_baseline.py#L463) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_guidance_orphans_keep_full_document_lines_and_block_single_write](../tests/crucible/test_sync_baseline.py#L492) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_testing_marker_grammar_and_fenced_examples](../tests/crucible/test_sync_baseline.py#L542) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_invalid_testing_preflight_blocks_all_effects](../tests/crucible/test_sync_baseline.py#L551) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_preparation_orphan_blocks_all_current_document_publication](../tests/crucible/test_sync_baseline.py#L573) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_accounting_compares_identity_and_execution_in_both_modes](../tests/crucible/test_sync_baseline.py#L595) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_static_inventory_failure_precedes_proof_dispatch](../tests/crucible/test_sync_baseline.py#L627) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_failed_matrix_rebuild_never_uses_old_file_or_stdout_summary](../tests/crucible/test_sync_baseline.py#L643) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_generated_region_orphans_are_not_exempt](../tests/crucible/test_sync_baseline.py#L677) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_sync_baseline.py::MixedCurrentBaselineTests.test_testing_owned_write_failures_preserve_original_bytes](../tests/crucible/test_sync_baseline.py#L691) | DOCS-04, BUILD-04 | test / Crucible | mixed-current ownership and accounting parity | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_project_status.py::ProjectStatusTests.test_sync_payload_requires_valid_machine_inventory](../tests/crucible/test_project_status.py#L273) | DOCS-04, BUILD-03 | test / Crucible | status accounting and refusal | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_project_status.py::ProjectStatusTests.test_sync_gate_refuses_absent_payload_and_changed_identities](../tests/crucible/test_project_status.py#L309) | DOCS-04, BUILD-03 | test / Crucible | status accounting and refusal | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_project_status.py::ProjectStatusTests.test_docs_only_route_validates_inventory_and_separate_counts](../tests/crucible/test_project_status.py#L339) | DOCS-04, BUILD-03 | test / Crucible | status accounting and refusal | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_project_status.py::ProjectStatusTests.test_docs_only_route_rejects_missing_malformed_or_stale_inventory](../tests/crucible/test_project_status.py#L358) | DOCS-04, BUILD-03 | test / Crucible | status accounting and refusal | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_project_status.py::ProjectStatusTests.test_count_disagreement_refuses_normal_and_docs_only_snapshots](../tests/crucible/test_project_status.py#L381) | DOCS-04, BUILD-03 | test / Crucible | status accounting and refusal | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_project_status.py::ProjectStatusTests.test_invalid_accounting_stops_default_and_check_before_render_or_write](../tests/crucible/test_project_status.py#L395) | DOCS-04, BUILD-03 | test / Crucible | status accounting and refusal | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |
| [tests/crucible/test_project_status.py::ProjectStatusTests.test_normal_and_docs_only_summaries_agree_without_combining_totals](../tests/crucible/test_project_status.py#L422) | DOCS-04, BUILD-03 | test / Crucible | status accounting and refusal | owned fixture reads/writes and process-local patches; inventory fixtures invoke Git and a guarded import child; sync/status children are mocked. Requires harness execution and owned TEMP access; assertions and tripwires enforce only the stated fixture contract. |


The new inventory module is Kernel-free and reads proof sources as data. Its
import-refusal child includes a positive control. The standalone classes are
counted separately even when two share one file. Deliberate retirements remain
migration decisions with reasons and requirement disposition, not unexplained
catalog deletions. Source bindings and execution records for this candidate
are supplied with the scoped review packet.

### Accounting candidate source bindings

These hashes bind the current identities and anchors in the affected tables.
Earlier explicitly dated design/run tables keep their original bindings.
The tracked Kernel module count covers src/rss only; coverage still measures
rss and rss_demo. Moving the demo module therefore changes the former without
excluding demo code from coverage.

| Source | SHA-256 |
| --- | --- |
| [tools/crucible/proof_inventory.py](../tools/crucible/proof_inventory.py) | `fd264f0628660268c61650e0b80466097370b89802cc7f67ce38a0387ad6f352` |
| [tests/proof_requirements.json](../tests/proof_requirements.json) | `9cb69085e885da2648f6b5de315dd5f9d602b919fd48b2b1f07227e3598aac04` |
| [tests/crucible/test_proof_inventory.py](../tests/crucible/test_proof_inventory.py) | `71813a062b053fa1c8a5a34b094a5411bd2f8912975682283434c6932bb9ab72` |
| [tools/crucible/build_claim_matrix.py](../tools/crucible/build_claim_matrix.py) | `af74019f203967db1ca130829a13bc5e6acfa1ab41d244f0ec4047393517dc2b` |
| [tools/crucible/sync_baseline.py](../tools/crucible/sync_baseline.py) | `1a69ee45971a873a3751ba417a6d6552c2e7ee9c007fc967d83aae3d1c4c6959` |
| [tools/crucible/build_project_status.py](../tools/crucible/build_project_status.py) | `f7117a7726521475eb78c627c51396e5c69996dd0b749f36707b9cc0257129be` |
| [tests/test_demo_reference_pack.py](../tests/test_demo_reference_pack.py) | `277ee43c5042378db7381b1ec083ac38ccdacfaf9fb6fd6301b0ced6d9281229` |
| [tests/crucible/test_build_inputs.py](../tests/crucible/test_build_inputs.py) | `bffa90953cc72da6ad385319ce03a6696def0be2dde13a0761647b18074cd1a4` |
| [tests/crucible/test_sync_baseline.py](../tests/crucible/test_sync_baseline.py) | `9e1dbb8e331acfdb0d51dfde453b5ecad4daeda5ddd5d9a1244e141beb0e2b18` |
| [tests/crucible/test_project_status.py](../tests/crucible/test_project_status.py) | `5cb921e62ad437ada815cd541140be23d67fb3dab83203e4965d2a4466b8c250` |
| [tests/test_docs_tooling.py](../tests/test_docs_tooling.py) | `ec3820c5e138b006595b28c83ff0114ed9caf3982f2c564ba1230d47ca53cf30` |
| [docs/test_run_coverage.py](../tests/crucible/test_run_coverage.py) | `f35bee303a6f3406c25dd287cf49dda67165c5786ffd3041b5104c97c6c63bc9` |
| [tests/test_all.py](../tests/test_all.py) | `7dfbba67d554d3e09b969ab2101b5d15c4289994db5bd3a212dba5ed503d380a` |
| [run_coverage.py](../run_coverage.py) | `9a98af33a4594fa0b6fdbe1041dcdadd99cc89c235c0e3b3587c5edfca24c769` |
| [tests/test_support.py](../tests/test_support.py) | `8f6a0c0af224867c2d8c263c34eb71f0c70c79d1791aef7882e7f5315d1a3dbf` |
| [tests/proof_support.py](../tests/proof_support.py) | `172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36` |
| [docs/test_proof_support.py](../tests/crucible/test_proof_support.py) | `98c63aaee5ff39b6f800f5db997b45531093f0ddbc3f89321be6638cbf07209f` |
| [src/rss_demo/reference_pack.py](../src/rss_demo/reference_pack.py) | `8c9d31188480773852af9d0d1a6495c473c71f09e4c271fc8bf1dcd569e876b7` |

## DOCS-04 S3a Live Integration Evidence

After the scoped independent static implementation PASS, the reviewed accounting
inputs were explicitly indexed and the live Roots measurement/publication route
was exercised. The [live validation record](TESTING.md#docs-04-s3a-live-indexed-integration-validation)
separates these executions from the retained owned-copy runs and standalone
inventory. Current outputs were regenerated without changing proof or tooling
source bytes. Existing staged entries and all historical bodies were preserved.

The live-input step and combined hygiene gate passed, and the integration
delta received scoped independent static PASS. The [S3a local checkpoint
receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-22-docs-04-s3a-crucible-tooling-and-accounting-local-checkpoint) records disposition.
DOCS-04 remains open; the two-suite migration design comes next, followed
separately by integration-proof redesign. The implementation's heading-only
owner limitation remains. No later implementation is implied.


## DOCS-04 S3b Two-Suite Migration Design

Status at 2026-09-23: this reviewed design is retained as the pre-implementation
record. Its proposed-language and source hashes describe that earlier state;
the implementation below supplies current routes and evidence. The only changes
inside its retained body are the approved moved-file link destinations.

Design candidate dated 2026-09-22, based on local S3a checkpoint
27b411af36845669eedf26720465bcad191eadad. Proposed only: no suite has moved,
no catalog identity has changed, and no migration proof has run.
Amended after scoped review: moved-file link resolution is an explicit
implementation obligation; this correction remains design-only.

Role: documentation. Component scope: Sigil Crucible, with explicitly retained
Kernel and operator/demo integration subjects. Canonical design owner: this
section; current invocation/effect owner: [Testing](TESTING.md#test-layout).
Task: DOCS-04 within RSS Architecture. Apply the
[proof-migration contract](#proof-migration-contract); earlier separation
outcomes remain open beyond this bounded slice.

### Proposed boundary and identity continuity

Move the two remaining tracked Python files under docs/ into tests/crucible/,
without docs/ compatibility shims. This separates executable proof location
from authored documentation; it does not prove host isolation, make all proof
subjects Kernel-free, or complete Kernel/Crucible/Operator separation.

| Disposition | Old suite identity | Proposed suite identity | Intended property / existing requirement |
| --- | --- | --- | --- |
| moved | docs/test_proof_support.py::ProofSupportTests | tests/crucible/test_proof_support.py::ProofSupportTests | Harness counters, runner guards, import boundaries and explicit demo bindings; DOCS-04::proof-support-boundaries. |
| moved | docs/test_run_coverage.py::CoverageLauncherTests | tests/crucible/test_run_coverage.py::CoverageLauncherTests | Runtime-data refusal, owned coverage output and failure propagation; BUILD-01::coverage-launcher-ownership. |

The first suite declares 17 methods and the second 11 at this bound source.
Map every old path::Class.method identity to the identical class/method under
its new path, recording all 28 mappings in the implementation evidence.
No proof or requirement is retired, replaced, added or reclassified by this
proposal. Preserve catalog method arrays and requirement definitions/edges;
change exactly the two standalone-suite keys. No CLAIM or REQUIREMENT comment
and no canonical registry entry needs modification.

This slice chooses to preserve proof/helper bodies because it changes location.
That is a scoped design decision, not a reversal of the human's permission to
redesign proofs where separation requires it.

### Necessary source and metadata changes

1. Move both files and update their docstring invocation paths.
2. In the harness suite, replace the root expression at
   [line 18](../tests/crucible/test_proof_support.py#L20) with
   Path(__file__).resolve().parents[2]. Keep TESTS = ROOT / "tests" and the
   existing top-level proof_support import.
3. In the coverage suite, change the bootstrap at
   [line 18](../tests/crucible/test_run_coverage.py#L20) from parents[1] to parents[2].
   Continue importing the root run_coverage launcher and
   tools.crucible.sync_baseline.
4. Prepend the two canonical copyright/contact comments required for tracked
   Python under tests/, exactly as defined by the
   [contact owner](../tools/crucible/check_contact_surface.py#L20) and enforced at
   [its tests-path check](../tools/crucible/check_contact_surface.py#L78).
   A plain Contact sentence in the docstring does not satisfy that literal
   header contract. Retain the existing repository-relative license reference.
5. Migrate the two catalog suite keys, preserving every other catalog value.
   Added header lines shift source anchors; derive new anchors from the
   actual definitions rather than retaining old line numbers.

Keep all method/helper ASTs, decorators, embedded child programs, patch seams,
skip metadata, fixture ownership and assertions unchanged. The already-correct
coverage expectation for rss,rss_demo remains intact.

Keep the top-level proof_support/test_support module identities; do not
introduce tests.proof_support aliases, package initializers or a second counter
owner. The harness suite intentionally tests facade, aggregate, Kernel and demo
edges as well as the Kernel-free primitive. Its children keep the existing
working-directory, environment and timeout rules. The coverage suite keeps its
intercepted child dispatches and owned temporary fixtures. Moving tests does not
change these execution effects or make a filesystem sandbox.

The existing [inventory selector](../tools/crucible/proof_inventory.py#L355)
already includes nested tracked tests/**/test_*.py. Its
[exact standalone reconciliation](../tools/crucible/proof_inventory.py#L411)
must reject an unmigrated catalog. No selector, inventory implementation,
launcher, harness, canonical registry, runtime or integration-proof edit is
needed. In particular, tests/test_core_runtime.py and run_coverage.py stay put.

### Current documentation versus retained evidence

At implementation, update current TESTING routes: Test Layout, the S1
harness-boundary note currently naming docs/test_proof_support.py outside all
historical regions, both standalone command/effect rows and the BUILD-01
standalone invocation. Append fresh execution evidence separately. Add the
explicit moved identities and new source bindings here; record the old-to-new
route for readers of earlier maps.

Freeze the TESTING headings that resolve the catalog owners for this slice:
test-layout and build-01--coverage-ownership-and-failure-propagation. The two
requirement owner values remain unchanged and must resolve after editing.

Every Markdown link whose destination is either moved file must be retargeted
to the corresponding tests/crucible/ file, including links in dated material.
Preserve historical display text and prose. Derive each line anchor from its
intended source construct in the moved file; added headers make retaining old
line numbers incorrect. Record the old/new destination and intended construct
for each edit. This is a narrow link-destination-only exception to byte
preservation in dated maps and tables, not permission to rewrite their claims,
source hashes, dates, counts, commands or measurement scope. Record before/after
body hashes and verify that only the declared destination spans changed;
elsewhere all historical bytes and region markers remain unchanged. A refreshed
link does not make a historical source hash or result current evidence.

The amendment's tracked-Markdown census finds 34 actual moved-file link
destinations: 33 here and one in BUILD_COMPONENT_INVENTORY. The wider basename
reference list also includes labels, plain-text paths, inline-code commands and
generated-record keys; those are not additional Markdown links. Repeat the
census at implementation, covering inline links (including angle-delimited
targets) and reference-style definitions. Any extra authored-document footprint
requires an explicit amendment before edits.

Preserve the twelve TESTING historical bodies and their markers byte-for-byte,
including the old proof-support command inside its historical execution region.
The two old-path references inside those regions are inline code, not link
destinations; the acceptance receipt likewise contains no moved-file Markdown
target. Its historical prose remains byte-identical. The S3a source-binding
table remains evidence of that checkpoint: preserve its values, apply only the
link-destination exception above, and add a scope note plus a new S3b binding.

The earlier Measurement boundaries subsection belongs to the retained static
map and its historical package scope. Do not convert its old docs/test_*.py
wording into a new measurement claim. The
[component inventory](BUILD_COMPONENT_INVENTORY.md) stays bound to its
2026-09-14 snapshot: retarget its one coverage-suite link destination, preserving
the displayed old path and every other body byte. Any current relocation note
must sit outside its dated body. All current commands and current identity
links must resolve to the new files; historical commands remain historical,
without executable shims.

### Expected footprint and accounting

Implementation source footprint: two moved suites (two old and two new
filesystem paths) plus tests/proof_requirements.json. Documentation footprint:
current TESTING routes and new run evidence; this owner's relocation/current
binding section and moved-file link destinations in earlier tables; the one
BUILD_COMPONENT_INVENTORY link destination; the DOCS-04 queue cells; private
handoff. A component-inventory relocation note outside the dated body is
optional. No other rewrite of dated bodies is allowed; TESTING historical
bodies and acceptance receipts remain byte-identical.

The generated claim matrix must be refreshed through its owner after explicit
index reconciliation, because identities and source hashes change even if
counts do not. Check Project Status through its normal owner and republish only
if stale. Any other generator publication must be declared and justified before
writing; do not widen this into unrelated baseline updates.

Expected static inventory remains seven classes / 130 methods. Registered
identities/order, Pact edges and the architecture-only requirement stay
unchanged. These are reconciliation expectations, not new executions; counts
are non-additive. The move cannot itself increase Kernel module count or
coverage scope. Report any measured discrepancy and investigate its cause.

### Proposed discriminating verification

| Check | Required observation |
| --- | --- |
| Scope and identities | In an indexed candidate, both new paths selected and both old paths absent; zero tracked Python anywhere under docs/. All 28 test methods and all helper bodies, decorators and child programs preserved; only declared bootstrap/docstring/header changes. |
| Catalog preservation | Exactly two suite keys migrated, same method sets and requirement edges; registered section and tests/test_all.py unchanged. |
| Moved-file links and owner headings | Resolve every Markdown destination to the two moved basenames across tracked documents: targets must be tracked at their new paths, line anchors must identify their recorded source constructs, zero unresolved and zero old-path destinations. Reconcile the complete old/new destination census; labels and historical prose unchanged, only declared historical destination spans differ. Both frozen TESTING owner headings still resolve. |
| Direct routes | Fresh processes run python -B tests/crucible/test_proof_support.py -v and the analogous coverage command. Record every method result and skips, not only an OK banner. |
| Working-directory independence | Invoke each new script by absolute path from an owned directory outside the checkout with no PYTHONPATH assistance. The intended project root and source origins must resolve from __file__. |
| Focused discovery | Separately run python -B -m unittest discover -s tests/crucible -p test_proof_support.py -v, and the analogous coverage pattern. No claim for default recursive discovery or a tests.crucible module route. |
| Boundary and resource controls | Retain the existing fresh-child refusal controls, single harness owner, alias/registration checks, intercepted launcher children and sentinel/cleanup checks. Do not sum repeated route results into new proof totals. |
| Stale catalog negative control | In an owned candidate copy with moved indexed sources but the old catalog keys, require the specific standalone-suite-set refusal. A retained pre-move source/catalog pair is the positive control. |
| Stale record negative control | A pre-move generated inventory must fail comparison with the migrated inventory despite equal summary totals. The owner-generated new record must pass against the same indexed source set. |
| Import/header mistakes | Fresh unrelated-CWD runs must expose a missed parent-depth correction. Run the contact gate on the new indexed paths so the required headers cannot escape selection. |
| Integration | Reconcile index membership, regenerate the matrix, check sync/status, and run full hygiene after the final public bytes. Compare registered acceptance results to the checkpoint, preserving distinct execution/counting units. |

Use owned TEMP and coverage destinations, -B/no bytecode, source hashes before
and after, and preserved protected-artifact hashes. Record each process's
actual temporary directory; where the existing long-Unicode/short-path route
is exercised, report its observed path rather than its configured spelling.
Run the baseline and moved suites with the same environment key set.
Timing and unittest route labels may differ; compare identities and outcomes,
not a byte-equality promise for timing-dependent output.

New runtime or canonical test bodies are not proposed. Packet-only migration
controls discriminate path/catalog/record mistakes; they do not become
additional permanent standalone methods. A mismatch that requires a wider
source fix returns for a design amendment instead of silently expanding this
move.

### Acceptance and stop boundary

Completion requires the hard-cut indexed layout, exact identity migration,
preserved requirements and suite behavior, successful supported execution
routes, deliberate negative controls and fresh generator/gate agreement.
Implementation, execution and a later local checkpoint need their own
disposition; this design authorizes none of them.

The later extraction/redesign of the mixed adapter/harness integration proof
remains separate. No Main/push/release, DOCS-05, lifecycle-document absorption,
Lab, SITE-01 or BUILD-05 action belongs to this slice. DOCS-04 stays open.

### S3b design source binding

These hashes bind the proposed move to the S3a checkpoint named above.
The design is static; the future moved files and their source hashes do not
exist yet.

| Source | SHA-256 |
| --- | --- |
| [docs/test_proof_support.py](../tests/crucible/test_proof_support.py) | 98c63aaee5ff39b6f800f5db997b45531093f0ddbc3f89321be6638cbf07209f |
| [docs/test_run_coverage.py](../tests/crucible/test_run_coverage.py) | f35bee303a6f3406c25dd287cf49dda67165c5786ffd3041b5104c97c6c63bc9 |
| [tests/proof_requirements.json](../tests/proof_requirements.json) | 9cb69085e885da2648f6b5de315dd5f9d602b919fd48b2b1f07227e3598aac04 |
| [tests/test_all.py](../tests/test_all.py) | 7dfbba67d554d3e09b969ab2101b5d15c4289994db5bd3a212dba5ed503d380a |
| [tests/test_core_runtime.py](../tests/test_core_runtime.py) | 33e9d9157f1be6e3dd47b8900cacbc8ed89f83610e03e443853cfb34b34e26f7 |
| [tests/test_support.py](../tests/test_support.py) | 8f6a0c0af224867c2d8c263c34eb71f0c70c79d1791aef7882e7f5315d1a3dbf |
| [tests/proof_support.py](../tests/proof_support.py) | 172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36 |
| [run_coverage.py](../run_coverage.py) | 9a98af33a4594fa0b6fdbe1041dcdadd99cc89c235c0e3b3587c5edfca24c769 |
| [tools/crucible/proof_inventory.py](../tools/crucible/proof_inventory.py) | fd264f0628660268c61650e0b80466097370b89802cc7f67ce38a0387ad6f352 |
| [tools/crucible/check_contact_surface.py](../tools/crucible/check_contact_surface.py) | f77d1d810c463462d063325797ba61e0f2d6fb240a55290672eea42f9e02d171 |
| [tools/crucible/build_claim_matrix.py](../tools/crucible/build_claim_matrix.py) | af74019f203967db1ca130829a13bc5e6acfa1ab41d244f0ec4047393517dc2b |
| [tools/crucible/sync_baseline.py](../tools/crucible/sync_baseline.py) | 1a69ee45971a873a3751ba417a6d6552c2e7ee9c007fc967d83aae3d1c4c6959 |


## DOCS-04 S3b Two-Suite Migration Implementation

Candidate dated 2026-09-23; based on the independently reviewed amended design.
This is a location/identity migration of existing standalone proof suites.
It does not complete Kernel/Crucible/Operator separation. The mixed
adapter/harness integration-proof redesign remains a separate next design.

The two scripts now live in tests/crucible/. Their only source changes are the
canonical copyright/contact comments, docstring invocation paths and root
bootstrap depth. Every class, helper, method, decorator and embedded child
program is AST-identical. The top-level proof_support/test_support identities,
single counter owner and root run_coverage launcher remain unchanged. No
package initializer or compatibility shim was added.

Exactly two catalog suite keys moved, preserving their method arrays and
requirement edges. Canonical registration, CLAIM/REQUIREMENT comments and all
runtime sources are unchanged. Inventory remains seven suites / 130 methods;
the registered and standalone categories remain non-additive.

### S3b moved proof identities

Each row is a move with the same method body and requirement. The harness
class retains DOCS-04::proof-support-boundaries; the coverage-launcher class
retains BUILD-01::coverage-launcher-ownership. Neither owner heading changed.

| Previous identity | Current identity / definition |
| --- | --- |
| docs/test_proof_support.py::ProofSupportTests.test_isolated_counters_restores_nonzero_outer_and_nested_state | [tests/crucible/test_proof_support.py::ProofSupportTests.test_isolated_counters_restores_nonzero_outer_and_nested_state](../tests/crucible/test_proof_support.py#L61) |
| docs/test_proof_support.py::ProofSupportTests.test_isolated_counters_restores_after_exception_and_system_exit | [tests/crucible/test_proof_support.py::ProofSupportTests.test_isolated_counters_restores_after_exception_and_system_exit](../tests/crucible/test_proof_support.py#L73) |
| docs/test_proof_support.py::ProofSupportTests.test_facade_aliases_share_one_counter_owner | [tests/crucible/test_proof_support.py::ProofSupportTests.test_facade_aliases_share_one_counter_owner](../tests/crucible/test_proof_support.py#L83) |
| docs/test_proof_support.py::ProofSupportTests.test_nested_guard_probe_restores_outer_counts_and_transport | [tests/crucible/test_proof_support.py::ProofSupportTests.test_nested_guard_probe_restores_outer_counts_and_transport](../tests/crucible/test_proof_support.py#L101) |
| docs/test_proof_support.py::ProofSupportTests.test_run_tests_resets_counts_and_preserves_verdict | [tests/crucible/test_proof_support.py::ProofSupportTests.test_run_tests_resets_counts_and_preserves_verdict](../tests/crucible/test_proof_support.py#L128) |
| docs/test_proof_support.py::ProofSupportTests.test_caught_test_exception_counts_error_and_continues | [tests/crucible/test_proof_support.py::ProofSupportTests.test_caught_test_exception_counts_error_and_continues](../tests/crucible/test_proof_support.py#L141) |
| docs/test_proof_support.py::ProofSupportTests.test_failed_check_raises_in_pytest_context | [tests/crucible/test_proof_support.py::ProofSupportTests.test_failed_check_raises_in_pytest_context](../tests/crucible/test_proof_support.py#L152) |
| docs/test_proof_support.py::ProofSupportTests.test_module_runner_preserves_function_order | [tests/crucible/test_proof_support.py::ProofSupportTests.test_module_runner_preserves_function_order](../tests/crucible/test_proof_support.py#L158) |
| docs/test_proof_support.py::ProofSupportTests.test_proof_support_source_has_no_rss_imports | [tests/crucible/test_proof_support.py::ProofSupportTests.test_proof_support_source_has_no_rss_imports](../tests/crucible/test_proof_support.py#L176) |
| docs/test_proof_support.py::ProofSupportTests.test_docs_tooling_source_imports_runners_only_from_proof_support | [tests/crucible/test_proof_support.py::ProofSupportTests.test_docs_tooling_source_imports_runners_only_from_proof_support](../tests/crucible/test_proof_support.py#L193) |
| docs/test_proof_support.py::ProofSupportTests.test_fresh_child_refuses_kernel_imports_and_executes_tooling_proofs | [tests/crucible/test_proof_support.py::ProofSupportTests.test_fresh_child_refuses_kernel_imports_and_executes_tooling_proofs](../tests/crucible/test_proof_support.py#L217) |
| docs/test_proof_support.py::ProofSupportTests.test_fresh_aggregate_import_has_one_harness_module | [tests/crucible/test_proof_support.py::ProofSupportTests.test_fresh_aggregate_import_has_one_harness_module](../tests/crucible/test_proof_support.py#L246) |
| docs/test_proof_support.py::ProofSupportTests.test_facade_configures_streams_once_before_kernel_imports | [tests/crucible/test_proof_support.py::ProofSupportTests.test_facade_configures_streams_once_before_kernel_imports](../tests/crucible/test_proof_support.py#L263) |
| docs/test_proof_support.py::ProofSupportTests.test_streams_without_reconfigure_remain_supported | [tests/crucible/test_proof_support.py::ProofSupportTests.test_streams_without_reconfigure_remain_supported](../tests/crucible/test_proof_support.py#L287) |
| docs/test_proof_support.py::ProofSupportTests.test_windows_child_emits_utf8_under_cp1252 | [tests/crucible/test_proof_support.py::ProofSupportTests.test_windows_child_emits_utf8_under_cp1252](../tests/crucible/test_proof_support.py#L300) |
| docs/test_proof_support.py::ProofSupportTests.test_facade_import_excludes_reference_pack | [tests/crucible/test_proof_support.py::ProofSupportTests.test_facade_import_excludes_reference_pack](../tests/crucible/test_proof_support.py#L311) |
| docs/test_proof_support.py::ProofSupportTests.test_demo_reference_imports_preserve_identity_and_registration | [tests/crucible/test_proof_support.py::ProofSupportTests.test_demo_reference_imports_preserve_identity_and_registration](../tests/crucible/test_proof_support.py#L357) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_runtime_files_and_directories_refuse_before_children | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_runtime_files_and_directories_refuse_before_children](../tests/crucible/test_run_coverage.py#L103) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_dangling_runtime_link_refuses_if_supported | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_dangling_runtime_link_refuses_if_supported](../tests/crucible/test_run_coverage.py#L121) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_open_runtime_database_is_preserved_byte_for_byte | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_open_runtime_database_is_preserved_byte_for_byte](../tests/crucible/test_run_coverage.py#L136) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_baseline_guard_precedes_acceptance_even_when_coverage_skipped | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_baseline_guard_precedes_acceptance_even_when_coverage_skipped](../tests/crucible/test_run_coverage.py#L155) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_success_is_owned_and_legacy_artifacts_are_untouched | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_success_is_owned_and_legacy_artifacts_are_untouched](../tests/crucible/test_run_coverage.py#L172) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_html_success_reports_and_retains_only_owned_output | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_html_success_reports_and_retains_only_owned_output](../tests/crucible/test_run_coverage.py#L181) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_child_failure_stops_pipeline_and_keeps_failure_code | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_child_failure_stops_pipeline_and_keeps_failure_code](../tests/crucible/test_run_coverage.py#L192) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_spawn_and_missing_artifact_failures_are_visible | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_spawn_and_missing_artifact_failures_are_visible](../tests/crucible/test_run_coverage.py#L208) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_setup_failure_refuses_and_cleans_only_created_directory | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_setup_failure_refuses_and_cleans_only_created_directory](../tests/crucible/test_run_coverage.py#L225) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_cleanup_failure_is_visible_without_masking_child_failure | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_cleanup_failure_is_visible_without_masking_child_failure](../tests/crucible/test_run_coverage.py#L240) |
| docs/test_run_coverage.py::CoverageLauncherTests.test_parse_coverage_rejects_nonzero_even_with_valid_total | [tests/crucible/test_run_coverage.py::CoverageLauncherTests.test_parse_coverage_rejects_nonzero_even_with_valid_total](../tests/crucible/test_run_coverage.py#L254) |

### S3b link and historical preservation

The pre-move census contains 34 moved-file Markdown destinations: 33 in this
owner and one in the dated component inventory. All now resolve to tracked
tests/crucible/ files. Anchors follow their actual source constructs after the
header insertion. The packet records every old/new destination and line text;
labels, historical prose, source hashes and measured results were not rewritten.
The component-inventory body differs only in its one link destination. No
moved-file hyperlink exists inside the twelve TESTING historical regions or
the acceptance receipt, so those bodies remain byte-identical.

The held design's raw basename census was 69 occurrences; its amendment added
one prose occurrence, making 70 before implementation. Both had the same 34
link destinations. Likewise its pre-section prefix was 219,011 bytes: 219,009
committed owner bytes plus two separator newlines. Those are different counting
bases, not lost historical content. This implementation records link edits
separately from new prose and identity links.

### S3b execution and limits

The harness suite's 17 methods and coverage launcher's 11 methods passed before
and after moving. Moved direct, unrelated-working-directory and focused
discovery routes passed with matching method identities. Supplementary runpy
entrypoints observed the actual owned TEMP and source origins for both source
versions. Stale catalog and stale generated-record controls in owned indexed
copies fail for their intended reconciliation errors; positive controls pass.
See [current command/effect evidence](TESTING.md#docs-04-s3b-two-suite-migration-execution).

Live indexed-input validation reconciles the owner-generated matrix, contact
headers, baseline sync and Project Status. It uses working-tree source bytes
with exactly the two moves staged for membership, not a clean committed
checkout. Only the two moved suites and their catalog are source changes.
Full-hygiene evidence is retained with the candidate and is separate from
independent review. No commit, promotion or remaining task closure is implied.

### S3b current source binding

These bindings supplement earlier dated tables rather than replacing their
values. A historical clickable route is navigation, not a new certification
of its old hash or result.

| Source | SHA-256 |
| --- | --- |
| [tests/crucible/test_proof_support.py](../tests/crucible/test_proof_support.py) | 287265cc980b265bb314a873fc27942b07a4599ca7fd4973fc7f657cb5f706ed |
| [tests/crucible/test_run_coverage.py](../tests/crucible/test_run_coverage.py) | 2f692f3b1a7acb08cb85e366b84850b2ceae55dbefb8256bfd2961c48371d86c |
| [tests/proof_requirements.json](../tests/proof_requirements.json) | 0a7d358567e290d4bdfddb8a710950efcbf13ce3c70f8a13cce48ee54f4f6da2 |
| [tests/test_all.py](../tests/test_all.py) | 7dfbba67d554d3e09b969ab2101b5d15c4289994db5bd3a212dba5ed503d380a |
| [tests/proof_support.py](../tests/proof_support.py) | 172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36 |
| [tests/test_support.py](../tests/test_support.py) | 8f6a0c0af224867c2d8c263c34eb71f0c70c79d1791aef7882e7f5315d1a3dbf |
| [run_coverage.py](../run_coverage.py) | 9a98af33a4594fa0b6fdbe1041dcdadd99cc89c235c0e3b3587c5edfca24c769 |


### S3b local checkpoint disposition

Independent static review returned PASS with no findings for the two-suite
migration, catalog, documentation and regenerated matrix. Human disposition
authorized a local checkpoint. The reviewed source and catalog bytes are
unchanged at landing; no optional banner or proof change was added. The final
public hygiene gate validates the checkpoint's public documentation as well
as the reviewed implementation; its outcome is bound in the landing record.

The separate documentation-index repair removes premature routes to untracked
working documents and has its own commit. S3b's receipt is
[the local checkpoint record](roadmap/ACCEPTANCE_HISTORY.md#2026-09-23-docs-04-s3b-two-suite-migration-local-checkpoint).
The next integration-proof redesign remains a separate design, with no
extraction, new proof registration, Main integration or remote publication
included in this checkpoint. DOCS-04 remains open.


## DOCS-04 Adapter Guard Integration Proof Redesign

Reviewed design record bound to the S3b local checkpoint `6b870fd`. The design
was reviewed before implementation. Its observations, projections and future
instructions below remain dated; the implemented candidate and measured
results are recorded in the following implementation section.

### Reason and observed boundary

[test_core_runtime.test_llm](../tests/test_core_runtime.py#L828) currently combines
the Pact adapter contract with a cross-component verdict contract. Its first
23 syntactic `check` sites exercise adapter requests, prompt assembly, caching,
fallback and response closure. Its final five sites require a real adapter's
swallowed transport refusal to remain visible to the guard and acceptance
runner. Loops mean syntactic sites are not executed assertion totals.

The adapter [catches availability exceptions](../src/rss/llm/adapter.py#L57)
and returns its governed-data fallback; this is compatible with the adapter
contract. The harness [records each refused urllib attempt](../tests/proof_support.py#L113)
and [turns retained attempts into an error verdict](../tests/proof_support.py#L128).
Neither component alone proves their composition. Preserve that composition
as an explicitly registered integration proof rather than deleting it or
replacing the adapter with a stub.

The existing [standalone nested-guard proof](../tests/crucible/test_proof_support.py#L101)
uses a synthetic callable and verifies counter/transport restoration. It stays
unchanged as a complementary harness control. That method imports the facade,
so its containing suite is not being described as entirely Kernel-free.
The primitive harness module remains Kernel-free; the new integration module
deliberately imports Kernel configuration and the adapter.

### Proposed source and identity changes

| Unit | Disposition and ownership | Subject and effects | Authority and enforcement |
| --- | --- | --- | --- |
| `tests/test_core_runtime.py::test_llm` | Retain its registered identity and literal `CLAIM: §3.7`; remove only the final guard/runner block | Kernel adapter proof; existing controlled response fixtures and in-process patches | Approved proof execution; mock transport and assertions, not host confinement |
| `tests/integration/test_llm_guard.py::test_llm_fallback_cannot_hide_guard_violation` | New registered integration identity; carries `REQUIREMENT: DOCS-04::adapter-guard-verdict` and no invented Pact claim | Real adapter + Crucible guard + nested runner; console capture, counters and temporary urllib patching | Approved proof execution; refusal seam, assertions and finally-restoration; no authenticated caller or network sandbox |
| `tests/integration/__init__.py` | New package marker, required contact/license comments only, no executable initialization | Import-route support, no proof subject | Normal Python import rules; origin checks in validation |
| `tests/test_all.py` | Add one explicit absolute import from `integration.test_llm_guard`; insert the new function immediately after `test_llm` in the literal list | Canonical registration; preserves relative order of every existing entry | Existing runner, inventory/catalog reconciliation and explicit registration |
| `tests/proof_requirements.json` | Add one integration requirement and one registered entry; existing entries and seven standalone suite records unchanged | Accounting metadata, not execution | Comment-token extraction and exact source/catalog equality |
| `tests/crucible/test_proof_support.py` | Update five pinned registration expectations and one child import filter in two existing methods, as bounded below; no new method | Harness/demo identity and ordered registration controls, not new adapter-composition evidence | Existing child assertions, local-origin checks and exact ordered identity comparison |

The new requirement has kind `integration`, component scope `kernel`,
`crucible`, `integration`, and owner
`docs/TESTING.md#adapter-guard-runner-integration`. Implementation must add that
exact heading and its bounded contract before inventory validation; do not
rename existing requirement-owner headings. Statement: a refused urllib
availability request swallowed by the adapter still makes the guarded runner
fail, while nested execution restores enclosing counter and transport state.

The existing inventory already accepts the proposed form:
[registry import resolution](../tools/crucible/proof_inventory.py#L283) maps
dotted absolute modules to nested paths below tests, and
[selection](../tools/crucible/proof_inventory.py#L355) includes nested test files.
[Requirement validation](../tools/crucible/proof_inventory.py#L109) accepts
integration kind and scope. No inventory parser, schema or selector change is
proposed. The package marker makes the intended import a local regular package
instead of depending on implicit namespace-package resolution.

The integration module derives ROOT from `Path(__file__).resolve().parents[2]`,
places this checkout's tests and src directories on the import path, then
imports top-level `proof_support` plus `rss.core.config.RSSConfig` and
`rss.llm.adapter.LLMAdapter` explicitly. No wildcard facade import, dependency
on `test_core_runtime`, copied production implementation, package alias or
old-path shim. Keep `proof_support` a single defining instance shared with the
facade. The direct module guard calls `proof_support.run_tests` with the one
proof and `forbid_http=True`; `run_module` has no such keyword and is not used
as if it did. Both new files receive the contact/license headers required for
tests paths, with accurate integration labels rather than a Kernel-runtime
label copied from another file.

### Registration-dependent standalone fixture amendment

The additional registered function requires a bounded fixture adaptation in
the already-moved proof-support suite. This corrects the earlier unchanged-suite
promise; the move itself is not reopened. These are proposed edits only:

| Live source site | Required implementation change |
| --- | --- |
| [fresh aggregate child, line 255](../tests/crucible/test_proof_support.py#L255) | Change its literal registry-size expectation from 182 to 183 |
| [expected identities, line 393](../tests/crucible/test_proof_support.py#L393) and [actual identities, line 394](../tests/crucible/test_proof_support.py#L394) | Change both literal count/uniqueness expectations from 182 to 183 |
| [child marker, line 396](../tests/crucible/test_proof_support.py#L396) and [parent assertion, line 398](../tests/crucible/test_proof_support.py#L398) | Change both marker literals to `reference-identities-and-183-registrations-preserved` |
| [registry import filter, line 378](../tests/crucible/test_proof_support.py#L378) | Keep the existing `test_` module branch and additionally accept the exact module `integration.test_llm_guard` |

The last site is a separate dependency in the same registration child: its
current `node.module.startswith("test_")` filter omits the proposed dotted
integration import. Updating only counts would still fail when reconstructing
the new entry. Extend that predicate to
`node.module.startswith("test_") or node.module == "integration.test_llm_guard"`,
retaining the surrounding ImportFrom/nonempty-module tests. Do not accept
arbitrary new modules, discard unknown list entries, derive the expected count
from the object being checked, or weaken exact ordered identity equality.

Only `test_fresh_aggregate_import_has_one_harness_module` and
`test_demo_reference_imports_preserve_identity_and_registration` change at these
six sites. All 17 method identities and definition lines remain; the other 15
methods, all helpers and module-level code remain AST-identical. Within the two
affected methods, both outer AST and parsed embedded child programs must be
identical after normalizing exactly the five declared literals and one predicate.
Keep alias/object identity, unique module-origin, non-wildcard import, duplicate
binding, literal-registry, uniqueness and ordered-list assertions intact.

At implementation, bind an AST-only reconstruction control to the actual
proposed registry: the old filter must omit only the new integration name;
the amended filter must resolve the complete ordered list, with all existing
entries preserved. Then run the real 17-method suite with these adaptations.
Static reconstruction is not an execution pass. No method or assertion is
added by this fixture correction, so the seven-suite/130-method inventory and
the 183/3021 canonical execution projection are unchanged.

### Assertion and state-preservation contract

Extract the current block beginning “A caught transport exception must not
fool the runner” through the final nested-runner diagnostic assertion.
Retain the five observed obligations, including the actual adapter call:

1. The real adapter returns the exact expected offline fallback when refused.
2. The inner guard records exactly the configured `/api/tags` request.
3. Leaving that guard restores the previously installed transport.
4. A guarded nested runner exits with code 1 and reports one blocked request.
5. Its verdict distinguishes the guard error from ordinary assertion failures.

Copy only the small local fixture values needed by those obligations from
`test_llm`; keep configuration, governed text, terms, question and expected
fallback explicit. Do not move adapter-response fixtures or introduce a shared
fixture dependency between the Kernel proof and integration module. Preserve
all other statements and the 23 remaining check sites in `test_llm`; every
other function in its module remains AST-identical. Its internal `io`,
`redirect_stdout` and facade-alias imports leave with the removed block.
This is a function-level boundary, not a claim that the entire core-runtime
module loses every harness import.

Use [isolated_counters](../tests/proof_support.py#L53) around the nested runner,
with assertions outside that context so they belong to the enclosing run.
Add two checks: the four counters equal their immediately pre-probe values,
and the enclosing transport is restored after the nested runner exits.
Capture the comparison state before adding the corresponding outer check.
Capture nested stdout; retain its exact error distinction while keeping the
expected nested error from becoming the outer runner's error count. Do not
change production harness behavior to make this proof pass.

The five transferred checks are removed exactly once and appear exactly once
in the integration proof. The packet must map each old obligation to its new
source span and record the two additions separately. This is extraction plus
stronger restoration evidence, not a claim that every proof body is unchanged.
No proof is retired, no existing Pact edge is removed, and no evidence loss is
hidden by keeping an old total. The dated registration appendix keeps its
historical subject labels; a current identity row records the narrowed subject.

### Measurement and evidence categories

The checkpoint has 182 registered functions and execution evidence 3019 passed
assertions / zero failures. The design projects one additional registered
function and two additional executed outer checks, hence 183 functions and
3021 assertions if execution confirms this exact extraction. These are
predictions, not a new baseline or acceptance result. Record and explain the
actual totals; do not weaken a proof or force a number to match this forecast.

Pact metadata remains 181 tagged registered proofs / 181 tags / 125 sections.
Requirement-bearing registered proofs are projected to rise from one to two;
architecture-only remains one because the new requirement is integration-kind.
Seven standalone suites / 130 declared methods remain a separate inventory.
No suite is added by this function extraction. The tracked src/rss module
count remains 25: adding test files is not adding Kernel modules. Coverage
must be measured again; the prior 92.7% is not a promised result. Keep category
counts non-additive and generated numbers owned by their existing generators.

### Required implementation verification

| Check | Required evidence and discriminator |
| --- | --- |
| Source and obligation map | Preserve every non-test_llm function AST, every existing registry entry in relative order, all existing catalog edges and standalone method bodies except the six declared fixture sites above; map all five transferred and two added checks |
| Bootstrap and identity | Direct invocation from Roots and unrelated CWD, focused imported invocation, aggregate registration and pytest prepend collection/execution targeted at tests/test_all.py resolve the actual local module origins; one proof_support instance, correct integration identity, no duplicate collected function |
| Kernel proof control | Retained test_llm passes its controlled adapter cases; no remaining nested guard/runner block. Preserve the Pact tag and the response-fixture branches |
| Real integration behavior | New registered proof passes its seven outer checks; captured child verdict fails exactly for a swallowed HTTP attempt, outer aggregate remains green with no unexpected urllib attempt |
| Complementary harness control | Run the 17-method proof-support suite with only the five pinned expectations and exact child import-filter adaptation above; retain its ordered-identity checks and the AST reconstruction control; do not present it as new adapter-composition evidence |
| Guard-recording mutation | In an owned copy, remove attempt recording while retaining immediate URLError refusal. Positive copy passes; mutated copy fails the expected attempt/verdict obligations. Never disable refusal and send real traffic |
| Runner-verdict mutation | In a separate owned copy, suppress only the attempt-triggered error increment; retain refusal and diagnostic emission. Require exit/verdict assertions to fail for that cause, not setup/import failure |
| Counter-restoration mutation | In a separate owned copy, suppress only isolated_counters restoration; preserve guard refusal. Require the new counter-restoration assertion to detect contamination; mutation never touches Roots |
| Accounting refusal controls | Migrated source with old catalog, and a pre-extraction generated record against the new validated inventory, are refused for their respective mismatches; paired positive controls pass |
| Integration gates | Explicitly reconcile/index the new paths for live selection; run acceptance, coverage, inventory and the relevant standalone suites, then owner matrix/sync/reverse/Status checks and bounded required publication. Final full hygiene on final public bytes; retain failed attempts and exact deltas |

All execution is deferred. Bind an execution plan before the implementation's
runs: source hashes before/after, commands, actual owned TEMP, stdout/stderr,
exit codes, identities, resource restoration and fixture residue. Observe
module origins in a separately labelled instrumented route rather than calling
it an uninstrumented direct run. Negative controls retain HTTP refusal and run
in owned copies with an additional terminal network tripwire; zero tripwire
hits is required. A setup error, missing dependency or accidental real-network
attempt is not a successful negative control. The old mixed proof is a
preservation baseline, not a negative control: it already proves the original
behavior. These new controls discriminate evidence coverage and restoration,
not a newly discovered runtime defect.

### Documentation, links and implementation footprint

Source footprint: `tests/test_core_runtime.py`, the new integration module and
package marker, `tests/test_all.py`, `tests/proof_requirements.json`, and
`tests/crucible/test_proof_support.py` limited to the six fixture sites above.
Keep all production src/, both harness modules, the moved coverage-launcher
suite, inventory implementation, pytest configuration and coverage launcher
unchanged. No suite is moved again.

Implementation updates this owner's current static-map/overlap and dependency
rows for `test_llm`, adds the new integration identity and bindings, and updates
TESTING's current layout, command/effect inventory and the new requirement-owner
section. Earlier proof-support and accounting records retain their dated
claims; add a current clarification where wording would otherwise present the
old mixed subject as current. Do not rewrite past measurements, receipt
commands, historical hashes or the twelve historical TESTING bodies.

Registry import/list insertion and core-body extraction shift anchors. Before
editing, inventory every Markdown destination to affected source files across
tracked documents, including angle and reference forms. Re-resolve each to
its intended construct after the edit; retarget moved guard-block destinations
to the integration proof and refresh shifted definition/registration anchors.
For dated material, change only link destinations and preserve labels, prose,
hashes, commands and results. Record before/after destinations, both constructs
and enclosing-body hashes, including every declared destination-only exception.
Zero newly broken or misdirected anchors is required; seven unrelated known
historical proof-support anchors remain a separately identified baseline.

The preliminary inline-link census finds affected references in this owner;
repeat the complete census at implementation rather than treating that search
as a complete Markdown parser. No executable source move is authorized merely
by this document. Author the implementation plan with the discovered document
spans and generator-owned outputs before editing them. Catalog/matrix changes
and measured totals may require ordinary CURRENT_DOCS refresh, reverse-map and
Status publication by their owners. Declare that footprint and preserve
generated/history ownership; do not write their records by hand. ROADMAP changes
only the DOCS-04 row. Add a history receipt only at a later disposition.

### Limits and review gate

This slice separates proof subjects and records an intentional dependency
between Kernel behavior and Crucible enforcement. It does not make acceptance
Kernel-free, remove the compatibility facade from all Kernel proofs, isolate
threads, enforce host egress, redesign the adapter, fix every mixed proof or
complete DOCS-04. The guard covers its documented urllib seam; patched state
is process-local and restoration is sequential. Main promotion, release,
unrelated lifecycle documents and later naming work are outside this design.

Independent design review should answer: is every transferred obligation
preserved without weakening the real composition; are the new identity,
requirement and nested import route supported; do the mutation controls fail
safely for their intended causes; and are the expected measurement changes,
document ownership and anchor rules explicit enough to implement without
rewriting history? Implementation remains gated on that review and human
disposition.

### Integration design source binding

Bound to checkpoint `6b870fd`; all hashes below are design inputs, not new
execution evidence. Later implementations add their own bindings.

| Source | SHA-256 |
| --- | --- |
| [tests/test_core_runtime.py](../tests/test_core_runtime.py) | 33e9d9157f1be6e3dd47b8900cacbc8ed89f83610e03e443853cfb34b34e26f7 |
| [tests/test_all.py](../tests/test_all.py) | 7dfbba67d554d3e09b969ab2101b5d15c4289994db5bd3a212dba5ed503d380a |
| [tests/proof_support.py](../tests/proof_support.py) | 172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36 |
| [tests/test_support.py](../tests/test_support.py) | 8f6a0c0af224867c2d8c263c34eb71f0c70c79d1791aef7882e7f5315d1a3dbf |
| [tests/crucible/test_proof_support.py](../tests/crucible/test_proof_support.py) | 287265cc980b265bb314a873fc27942b07a4599ca7fd4973fc7f657cb5f706ed |
| [tests/proof_requirements.json](../tests/proof_requirements.json) | 0a7d358567e290d4bdfddb8a710950efcbf13ce3c70f8a13cce48ee54f4f6da2 |
| [tools/crucible/proof_inventory.py](../tools/crucible/proof_inventory.py) | fd264f0628660268c61650e0b80466097370b89802cc7f67ce38a0387ad6f352 |
| [src/rss/llm/adapter.py](../src/rss/llm/adapter.py) | f2251d073af733308b9fe6c91f89241be3432ba093584fa671bab60c2d9b7d92 |
| [src/rss/core/config.py](../src/rss/core/config.py) | 7cd2b11477d63ea485a471066761139dc1cc6c37ca6eda183ea97a437150f1f5 |


## DOCS-04 Adapter Guard Integration Proof Implementation

Implementation record, locally checkpointed at `91e612f` after the reviewed
design and its bounded registration-fixture amendment. Current disposition
is recorded in the [checkpoint receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-24-docs-04-adapter-guard-integration-local-checkpoint). No production Kernel, harness, selector/schema
or coverage-launcher implementation changed. The canonical registry retains
every earlier entry in order and inserts the integration proof after test_llm.

| Identity | Role and scope | Proof subject | Effects and enforcement |
| --- | --- | --- | --- |
| [tests/test_core_runtime.py::test_llm](../tests/test_core_runtime.py#L828) | test / Kernel | Existing Pact adapter contract; controlled requests, prompts, cache, fallback and response closure | Existing fixtures and custom checks; 23 syntactic sites retained as the exact original AST prefix, not an executed-count claim |
| [tests/integration/test_llm_guard.py::test_llm_fallback_cannot_hide_guard_violation](../tests/integration/test_llm_guard.py#L48) | test / Kernel-Crucible integration | Real swallowed availability refusal still fails the nested runner; enclosing counters and transport restored | Seven checks; process-local imports, patches and capture. Requires approved proof execution; urllib refusal is not host confinement |
| [tests/integration/__init__.py](../tests/integration/__init__.py) | import support / integration | None | Comment-only package marker; no executable initialization |

Five checks transfer once from the adapter proof and two restoration checks are
added. Their conditions and messages are recorded in the implementation packet.
The existing Pact claim stays on test_llm. The new integration requirement owns
[the current contract](TESTING.md#adapter-guard-runner-integration); it is not a
new Pact claim and is not classified as architecture-only. The proof-support
suite changes only the five pinned count/marker sites and exact nested-import
predicate in two methods; the other methods and helpers are preserved.

Direct and unrelated-directory invocation passed, as did focused adapter plus
integration, the existing standalone modules, aggregate acceptance and explicit
pytest prepend collection/execution against tests/test_all.py. The observed
route binds actual TEMP and module origins separately from direct commands.
The observed integration module and proof_support each have one defining
instance, and the facade shares the harness function objects.

The safe mutation controls preserve transport refusal. Omitting recording
caused three failed checks; omitting the guard-error increment caused two;
omitting counter restoration caused its explicit restoration check to fail and
retained the leaked nested error. Positive control passed. All terminal socket
tripwires recorded zero hits. Old-catalog and old-record controls detect their
own identity/source mismatches; an owner-generated current record passes.

Measured aggregate: 183 functions / 3021 passed assertions / zero failures.
Pytest: 183 collected and passed. Seven standalone classes declare 130 methods
across six module files; repeated module invocations are not additional methods.
Pact metadata remains 181 tagged proofs / 181 tags / 125 sections. There are two
requirement-bearing registered proofs, one architecture-only and no mixed-tagged
proof; these categories are not additive. Coverage and publication outcomes are
bound by the subsequent live integration records, not inferred from extraction.

The new imports deliberately join Kernel behavior with Crucible enforcement.
They do not claim Kernel-free acceptance, thread isolation, complete network
confinement or completion of DOCS-04. The historical appendix keeps its dated
labels and counts; only affected link destinations follow their intended
constructs. Source snapshots, old/new destinations and body hashes accompany
the packet. The twelve TESTING historical bodies remain unchanged.

### Adapter guard implementation source binding

These are candidate source bytes, distinct from the preceding design bindings.

| Source | SHA-256 |
| --- | --- |
| [tests/test_core_runtime.py](../tests/test_core_runtime.py) | e08151e04e8394509c932110a035ba7fd8b36f42c24ebe291c225975a14750bc |
| [tests/test_all.py](../tests/test_all.py) | de9fdec81624681d0b1c43951ac98801fc37f8e5e4b12d072b49849656759233 |
| [tests/integration/test_llm_guard.py](../tests/integration/test_llm_guard.py) | c3568d63fae4acd075a569467ffbc4b4da0c5341d727577993ca6dd5cae08c4d |
| [tests/integration/__init__.py](../tests/integration/__init__.py) | eec3c43b219fd6d4902dc21631eaede3f734b2a1d9776e2c2878ba258ef4095f |
| [tests/crucible/test_proof_support.py](../tests/crucible/test_proof_support.py) | b3f4bdf9287a6ed2ae2ba8d1cdd6d1eedc756fadb287afd65c0582c7aae9f506 |
| [tests/proof_requirements.json](../tests/proof_requirements.json) | fad9763ca6cf66f1369fced1993ebce40f9fe962b260cca081469ab6c7bb1cbc |
| [tests/proof_support.py](../tests/proof_support.py) | 172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36 |
| [src/rss/llm/adapter.py](../src/rss/llm/adapter.py) | f2251d073af733308b9fe6c91f89241be3432ba093584fa671bab60c2d9b7d92 |

The live integration retry measured 92.7% coverage across rss and rss_demo and
25 tracked Kernel modules. Sync write/check, reverse-map write/check and normal
Project Status write/check passed; the reverse-map publication was byte-stable.
The first sync attempt rebuilt the matrix but refused CURRENT_DOCS publication
on three later dated TESTING result rows outside its twelve historical regions.
Their metric labels now explicitly identify historical tuples; all recorded
values are preserved. No numeric allowlist, new masked region or validator
change was introduced. Current generated counts were then published by their
owners. Publication remains per-file, not a cross-file transaction.


## DOCS-04 Closure Assessment

Assessment at checkpoint `91e612f`, 2026-09-24. **Closure recommendation:
hold pending a retained static source guard and its independent implementation
review**, followed by human disposition. The assessment review accepted this
minimum condition; runtime boot-refusal is a separate follow-on. This assessment demonstrates no runtime dependency
defect and selects no source implementation. The S1, S2, S3a, S3b and
adapter/guard checkpoints retain their accepted scope. It does not reopen them.

### Inspected scope and evidence

The static census covers all 74 tracked Python files in this Roots checkout,
including function-local imports. The rss package contains 34 Python files,
including package initializers; the existing measurement's 25 Kernel modules
excludes those initializers. No tracked Python remains under docs/. Neither
file count establishes a boundary by itself.

The packet-local census at that checkpoint found 183 import statements
(284 imported names). No import names tooling,
proof modules, examples or rss_demo. The named dynamic-import/exec/runpy call
scan also finds none there. External import roots are standard-library names.
This packet-local scan was not itself a retained regression guard. It is
source evidence, not a complete dynamic call graph: arbitrary aliasing,
reflection and code constructed as data are outside the scan. Embedded child
programs in the relevant boundary tests were inspected separately.

The literal registry resolves to 183 distinct definitions and exactly matches
the requirement catalog. All seven standalone classes and their 130 declared
methods match source. The catalog is an expectation set, not another execution
registry; its categories do not replace semantic review of proof subjects.
The preceding checkpoint binds execution, coverage and hygiene evidence. This
assessment does not claim that a static declaration count is a new test run.

### Current responsibilities and deliberate edges

| Surface | Owner and allowed dependency | Effects, authority and observed limits | Evidence and disposition |
| --- | --- | --- | --- |
| Kernel runtime and supporting services | [runtime](../src/rss/core/runtime.py#L1605), governance, hubs, persistence, adapter and action services; internal rss services plus standard library and constitutional data | Runtime may read/write SQLite, emit audit records and call the model adapter on selected routes. Soft T-0 checks and deployment limits remain with [Pact Alignment](PACT_ALIGNMENT.md#current-kernel-alignment) and [Action Plane](ACTION_PLANE.md#status). Package separation adds no host isolation or identity enforcement. | Packet-local source scan found no forbidden edge at the assessed revision; the retained static guard candidate below awaits implementation review. Seat-invariant completeness remains KERNEL-05, not this closure claim. |
| Reusable Crucible harness | [proof_support](../tests/proof_support.py#L29); standard library only | Counters, process-local stream/HTTP changes and proof invocation. Execution requires the selected test scope; the HTTP guard is not a network sandbox. | S1 and the [standalone boundary proofs](../tests/crucible/test_proof_support.py#L217) support Kernel-free tooling. No source change selected. |
| Kernel-dependent fixture facade | [test_support](../tests/test_support.py#L47) imports Kernel services and re-exports harness functions | Import-path/stream setup and fixture cleanup. Cleanup helper limits remain BUILD-02. | Intentional adapter for proofs needing Kernel objects, including operator-service proofs. A facade import alone does not make the proof's subject Kernel or require another split. |
| Construction, inventory and measurement | [tools/crucible](../tools/crucible/proof_inventory.py#L1), tests/crucible, canonical registry and root coverage launcher | Tracked-source reads, owned/generated writes and child processes; enforcement and failure limits remain with the [command inventory](TESTING.md#build-03-command-and-effect-inventory). | S3a/S3b complete their path/accounting boundaries. The root coverage command remains a deliberate compatibility entrypoint. BUILD-03/F3 and general execution hardening are separate. |
| Operator dispatch and demos | [src/main.py](../src/main.py#L43), [demo suite](../examples/demo_suite.py#L26), rss_demo | Operator calls runtime and demonstration services; demo loaders modify supplied runtime data. CLI startup bootstraps before dispatch; status/test labels do not imply read-only startup. | S2 separates reference data from runtime imports. Eager operator-to-demo imports are deliberate in this combined operator entrypoint; no operator-without-demo guarantee or split is selected. |
| Shared cold verification | [verify_trace_file](../src/rss/audit/verify.py#L457) serves [runtime boot](../src/rss/core/runtime.py#L618), the verifier's own CLI and demonstrations | Read-only SQLite URI at _open_readonly; CLI reporting is distinct from the callable service. Optional CLI registry loading imports rss.audit.export. | Retain as shared runtime/operator service. Moving the whole verifier into Crucible would recreate a forbidden runtime dependency. No new extraction is required by having two caller types. |
| Canon comparison and publication | [canon export](../src/rss/audit/pact_canon_export.py#L183) and comparison are operator services inside the rss namespace | Preview reads data; writing checks the soft T-0 flag and hashes before publication. Live Pact changes require separate authority. Tests use fixtures, not permission to edit the live Pact. | Namespace membership is not exclusively a Kernel role. The existing canon proof's facade use is intentional Kernel-dependent fixture support, not the tooling-to-Kernel defect corrected in S1. |
| Adapter/guard composition | [registered integration proof](../tests/integration/test_llm_guard.py#L48) joins real adapter, guard and runner | Owned fixture calls, process-local patches and captured nested verdict; requires test execution authority. | Latest checkpoint preserves five obligations and adds two restoration checks. Other meaningful multi-component proofs need not be split merely because they cross components. |

### Mandate reconciliation

| Separation outcome | Assessment | Remaining condition |
| --- | --- | --- |
| Runtime entrypoints do not require development infrastructure | Packet-local scan found no offending static import. Aggregate runs used the full checkout. | Retained static guard implementation review and human disposition; boot-refusal is follow-on. |
| Harness, construction, registration and measurement have owners | S1/S3a/S3b, explicit fixture facade and reconciled inventory satisfy the selected boundary. | None identified within this inspected scope. |
| Operator/demo roles and service calls are explicit | S2 plus the function-level edges above distinguish demonstrations, operator services and runtime. | Retain intentional edges; no cosmetic relocation demanded. |
| Shared services and integration are named and proved | Runtime cold-verifier call is necessary; the adapter/guard composition has a registered requirement and controls. | Retain existing proofs. Any later runtime-refusal slice must observe actual file-backed cold verification. |
| One documentation owner per fact, current/history distinction | ROADMAP owns disposition; this owner owns the development boundary, TESTING commands/evidence, and other runtime owners retain their claims. Dated records stay dated. | Review this current summary and bounded wording corrections. No new dashboard or inventory owner is introduced. |

### Minimum closure gate and deferred runtime proof

The minimum retained guard is now the static architecture requirement described
below. The accepted assessment and design do not establish a runtime dependency
defect. Implementation review and human disposition remain necessary before
claiming that this closure condition is satisfied.

The [existing no-demo proof](../tests/test_demo_reference_pack.py#L504) imports
runtime and walks rss modules under demo refusal, without bootstrap and with
swallowed optional imports explicitly outside its claim. Keep that proof.
A later boot-refusal slice may add fresh-child normal file-backed bootstrap,
real Runtime and observed verified COLD_FILE results, explicit tracked Pact
input, and an attempt ledger that catches swallowed refusals. Fixtures must
live outside the repository; the child reports markers without importing its
forbidden harness and the parent checks them. Restore/recovery and mutation
extensions are not mandatory for this minimum static closure condition.
No runtime or production-source implementation is selected here.

### Work that does not block this proposed closure boundary

General generator CLI/output hardening remains BUILD-03; temporary-file and
recovery policy remains BUILD-02; readiness, Main integration and publication
remain BUILD-05/06. Seat-invariant and security findings keep their Kernel
owners. Naming/banner normalization and lifecycle-document publication are
separate selections. Seven previously recorded historical line-anchor failures
remain historical limitations, not newly introduced missing-file links.
The two lifecycle working documents remain untracked and outside this map's
public claims. No task is closed or reprioritized by this assessment.


## DOCS-04 Retained Static Kernel Import Guard

This implementation candidate follows the accepted static-guard design and
its path-capture, root-normalization, initializer and Unicode refinements.
The requirement is `DOCS-04::kernel-source-without-dev-imports`; its command,
effects, fixture obligations and limits belong to
[Testing](TESTING.md#docs-04-kernel-source-import-boundary-static-ast).
The independent assessment accepted a retained static guard as the minimum
closure condition. This candidate is not an acceptance or closure receipt.

| Unit | Component / role | Proof subject | Effects / boundary |
| --- | --- | --- | --- |
| Registered source guard | Architecture proof in the existing demo/boundary host | Kernel tracked-source import edges toward development, Operator and demo routes | Reads live tracked bytes, uses the reviewed selector and owned Git fixtures; no production import hook |
| Selection and alias helpers | Crucible proof support local to the host | Not separately registered; exercised by the guard | Index membership plus validated working paths, deterministic path-only alias set; include captures used only after success |
| AST checker | Local static proof helper | Not a dynamic dependency graph | Reads Import/ImportFrom nodes in every scope; records offending module and source location without executing source |

The existing registered proofs and their Pact/requirement annotations are
unchanged. A single registry entry and catalog requirement are added; five
proof-support fixture pins advance with the registry. This changes counts for
a stated proof obligation; the earlier import census is not a proof total.
No standalone method is added. Generated matrix/baseline/status bytes are
published by their existing owners after validation.

### Separate Kernel-owner finding retained

The verifier module's unqualified no-other-RSS-import wording at
[its header](../src/rss/audit/verify.py#L32) and
[service comment](../src/rss/audit/verify.py#L110) conflicts with the opt-in
[registry CLI import](../src/rss/audit/verify.py#L698). The qualification belongs
to the Kernel findings owner, [Kernel Findings](KERNEL_FINDINGS.md), for a later
bounded wording correction. It is a confirmed open documentation finding;
this slice changes no production source and does not close it.

### Static guard current identities and bindings

| Symbol | Source SHA-256 |
| --- | --- |
| [test_kernel_runtime_import_does_not_load_rss_demo](../tests/test_demo_reference_pack.py#L504) | `337181fd5f67ca343e591fca3bf4697e5b512be9f49890134eeb38b1403a31fb` |
| [_kernel_alias_source](../tests/test_demo_reference_pack.py#L621) | `337181fd5f67ca343e591fca3bf4697e5b512be9f49890134eeb38b1403a31fb` |
| [_kernel_source_selection](../tests/test_demo_reference_pack.py#L630) | `337181fd5f67ca343e591fca3bf4697e5b512be9f49890134eeb38b1403a31fb` |
| [_kernel_forbidden_aliases](../tests/test_demo_reference_pack.py#L672) | `337181fd5f67ca343e591fca3bf4697e5b512be9f49890134eeb38b1403a31fb` |
| [_kernel_import_records](../tests/test_demo_reference_pack.py#L694) | `337181fd5f67ca343e591fca3bf4697e5b512be9f49890134eeb38b1403a31fb` |
| [_kernel_forbidden_edges](../tests/test_demo_reference_pack.py#L727) | `337181fd5f67ca343e591fca3bf4697e5b512be9f49890134eeb38b1403a31fb` |
| [_scan_kernel_source_boundary](../tests/test_demo_reference_pack.py#L734) | `337181fd5f67ca343e591fca3bf4697e5b512be9f49890134eeb38b1403a31fb` |
| [test_kernel_sources_have_no_dev_imports](../tests/test_demo_reference_pack.py#L746) | `337181fd5f67ca343e591fca3bf4697e5b512be9f49890134eeb38b1403a31fb` |


### Static guard import-path correction

The reviewed implementation received a scoped independent PASS. This follow-up
addresses its two low findings: the temporary selector-import path is restored
on success or import failure, and canonical commands disclose Git/external-TEMP
prerequisites. The registered proof retains three additional checks; it adds no
identity or requirement. Its live checker and existing boundary obligations are
unchanged. The old-selector substitution fails only the two restoration checks.
See [execution and effects](TESTING.md#static-guard-import-path-restoration-correction).
Independent review passed the correction, and the human approved a local
checkpoint. DOCS-04 closure remains a separate disposition. The review's remaining
low finding is retained: preserving a repository root already present in
sys.path is verified by the packet's observed child, but has no dedicated retained
regression check. Add that check in a bounded follow-up; it does not block this
checkpoint. Runtime boot-refusal remains a separate follow-on.


## DOCS-04 Closure Disposition

**2026-09-28; human-ratified disposition: CLOSED for the bounded separation mandate at `63482eaa`.**
The implementation basis is local Roots checkpoint `63482ea`, with reviewed
source and catalog unchanged since the independently passed static guard and
import-path correction. The earlier assessment at `91e612f` required a retained
static boundary guard and independent implementation review. Both now exist;
its HOLD is historical, not a newly discovered runtime defect. No unresolved
blocking finding remains within the selected DOCS-04 scope.

The human ratified this bounded closure on 2026-09-28, retaining the listed
follow-ups and limits. ROADMAP records closed/checkpointed. This disposition
records that decision; it is not a new independent review.
The accepted reviews concern their bound designs and implementations; they do
not imply that the reviewer executed the recorded suites. This disposition adds
no source, proof, catalog or generated-output changes and reuses the checkpoint's
measured baseline rather than claiming a new implementation result.

### Finite closure checklist

| Mandate outcome | Satisfied basis | Closure limit |
| --- | --- | --- |
| Kernel dependency boundary is declared and regression-guarded | The [registered static architecture proof](../tests/test_demo_reference_pack.py#L746) checks tracked Kernel source imports using hardened selection, live alias derivation and real indexed controls. The retained no-demo module-walk proof remains distinct. Static guard and path restoration passed independent review and are checkpointed at `63482ea`. | Static source imports are guarded; arbitrary dynamic imports, swallowed runtime attempts and fresh bootstrap under the full refusal set are not established. The accepted minimum closure condition is static, not a new runtime hook. |
| Crucible and fixture responsibilities are separated | S1 (`3be1f70`) separates reusable harness primitives from Kernel-dependent fixture adapters. S3a (`27b411a`) owns tools, registration/accounting and infrastructure proofs. S3b (`6b870fd`) completes the two-suite move into tests/crucible; no tracked Python remains under docs/. | A fixture facade may intentionally import Kernel services. Root run_coverage.py remains the named compatibility entrypoint. These are explicit edges, not omissions to repair before closure. |
| Operator and demonstration interfaces are explicit | S2 (`0dc3970`) moves demo/reference material to rss_demo; the component map names operator dispatch, runtime calls and sample-data effects. | The combined operator entrypoint still deliberately imports demos. No operator-without-demo installation promise or new split was selected. |
| Shared services and integration edges are justified | Cold verification stays a shared runtime/operator service. The adapter/guard integration proof at `91e612f` has its own requirement and discriminating controls, while the Kernel proof retains its Pact adapter contract. | Shared service use does not imply host isolation, whole-lifecycle atomicity or general enforcement completeness. The verifier's optional CLI import remains distinct from its verification path. |
| Proof identities, counts and documentation ownership reconcile | The catalog and single canonical registry agree; requirement proofs are separated from Pact-tagged proofs and standalone methods. Historical bodies remain dated and preserved. ROADMAP, this owner, TESTING and existing runtime owners retain their separate jobs. | Counts are evidence with defined units, not architecture correctness by themselves. Old receipts are not rewritten into current results. |
| Independent review and recoverable checkpoint exist | The supplied cross-family reviews passed the relevant designs, implementations and bounded corrections. Local checkpoint `63482ea` binds the final source, catalog and public evidence; landing hygiene passed without file changes. | Human closure was ratified on 2026-09-28. Checkpointing and task closure are not Main integration, push, release or independent re-execution. |

The [checkpoint receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-27-docs-04-static-source-boundary-local-checkpoint)
and [execution owner](TESTING.md#static-guard-import-path-restoration-correction)
hold the measured results. No arithmetic or generator update is needed for this
closure decision. No requirement was retired to manufacture completion.

### Retained follow-ups and exclusions

| Item | Owner and next bounded action | Why it does not block this disposition |
| --- | --- | --- |
| Existing-root path invariant (remaining Low) | The static-guard proof in tests/test_demo_reference_pack.py; add a retained check that a pre-existing repository-root entry survives selection. The implementation owner above keeps the finding. | Behavior is already verified by the observed packet child; the missing retained regression check was explicitly nonblocking in independent review. It remains open, not silently waived as fixed. |
| Runtime boot-refusal | A separate boundary-proof slice under this development/proof owner, using the preserved design and selected core-runtime host if authorized. Require an external file-backed fixture, observed verified COLD_FILE, attempt ledger and parent-checked child markers. | The accepted assessment selected the static guard as the minimum closure condition. No runtime defect was demonstrated, and expanding to a stronger guarantee is a separate choice. |
| Verifier no-other-import wording | Kernel owner for src/rss/audit/verify.py; qualify the claim to the verification path because the optional registry CLI imports rss.audit.export. The finding is already recorded above. | A separate source-comment accuracy issue; no production edit or shared-service relocation is needed for this component boundary. |
| General execution and cleanup hardening | BUILD-03 command/effect inventory and BUILD-02 temporary-file/recovery work. | Their broader failure, authority and recovery obligations were never accepted as this finite separation gate. |
| Naming, lifecycle publication and historical anchors | Their existing documentation owners, under a later explicit slice; preserve the untracked lifecycle drafts and seven known historical anchor limitations. | These are disclosed documentation follow-ups, not missing component or proof migration. No new files or routes are absorbed here. |
| Promotion and deployment claims | BUILD-05/06 and existing Kernel/security owners; SITE-01 keeps its current hold. | A local separation checkpoint does not satisfy promotion, release, authenticated ingress, isolation or seat-invariant work. |

### Ratified decision

DOCS-04 is closed for the selected Kernel/Crucible/Operator responsibility
separation, physical tooling/proof moves, identity/accounting reconciliation and
retained static import guard at `63482eaa`. Every limit and follow-up above is
retained. The queue records closed/checkpointed and the
[closure receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-28-docs-04-bounded-separation-closure)
records human disposition. The checkpoint baseline and historical evidence are
unchanged. Runtime boot-refusal is not a retroactive prerequisite. The standing
next workstream is BUILD-03, then BUILD-02; selecting its next bounded slice is
distinct from implementing it. This closure authorizes no commit, push,
promotion or new proof.


## BUILD-03 Reverse-map Argument Contract Design

**Design dated 2026-09-28, independently accepted; the human authorized the
2026-09-29 implementation recorded below. This dated design is not an execution
result or implementation acceptance.**
After the bounded DOCS-04 closure, the recommended next BUILD-03 slice is F3:
make the reverse-map generator's accepted long options exact, and retain proofs
of help/error ordering before its build and output paths. This is a deliberate
CLI compatibility decision, not a claim that argparse's present abbreviation
behavior is a runtime defect. The broader execution-boundary design and BUILD-02
remain separately owned; a parser correction does not establish confinement.

### Live basis and proposed behavior

At `63482eaa`, tools/crucible/build_pact_code_map.py::main creates an argparse
parser with default long-option abbreviation enabled. Parsing already occurs
before root selection, build(), check reads and publication. configure_utf8_output
runs before parsing; module imports and their path setup also occur earlier.
Thus help is not promised to have no process effects, only to avoid repository
build/selection and output publication. The claim-matrix generator already uses
allow_abbrev=False; adopting that setting here aligns the two declared command
interfaces without changing output generation or shared parser machinery.

| Invocation class | Proposed contract |
| --- | --- |
| No arguments | Existing atomic default publication and success reporting, unchanged |
| Exact --stdout | Existing stdout-only generation, unchanged |
| Exact --check | Existing missing/stale/current or operational result, unchanged |
| Exact --stdout plus --check, either order | stdout retains precedence; no destination write or check read |
| -h or --help | Parser SystemExit(0), help on stdout, empty stderr; no build/selection/publication |
| Abbreviated long flags, including --std, --che and --he | Parser SystemExit(2), empty stdout, argument diagnostic on stderr; no build/selection/publication |
| Unknown, positional, bare -- or explicit value for a boolean flag | Existing parser rejection with SystemExit(2), tested before build/selection/publication |
| Help mixed with other arguments | Preserve argparse's existing order-sensitive behavior: --unknown --help may exit with help; --stdout=value --help fails before help; --help --stdout=value exits with help. This slice does not add a stricter pre-parser. |

Parser SystemExit is distinct from main returning an operational result. No
exit-code redesign is selected. In particular, preserve the complete missing
and stale diagnostic strings and empty stdout expected by the F1 status caller.
Keep the F2 publication helper byte-identical: encoding/newlines, fsync, mode
copy, replace commit point, primary-error precedence and cleanup notes are not
part of this change. Stream-reporting failure remains outside scope.

### Footprint, identities and accounting

| Path / subject | Intended change and boundary |
| --- | --- |
| tools/crucible/build_pact_code_map.py::main | Set allow_abbrev=False on its existing ArgumentParser; no other definition or dispatch ordering changes |
| tests/crucible/test_build_inputs.py::BuildInputTests | Append the three methods below before the module guard; keep the existing sixty methods and all helpers AST-identical with their definition lines unchanged |
| tests/proof_requirements.json | Add those three method names to the existing BuildInputTests standalone entry only; preserve its requirement edges, all registered entries and other suite entries |
| docs/TESTING.md | Update the maintained reverse CLI/effect row and append measured execution/compatibility evidence; retain historical command spelling and numbers |
| docs/SIGIL_CRUCIBLE.md | Record method identities, effects, source bindings and disposition here; revalidate any source-line targets affected by insertion |
| ROADMAP.md / private handoff | Update BUILD-03's bounded selection and evidence state, preserving DOCS-04 closure and queue order |
| Generated surfaces | Refresh claim matrix through its owner after source/catalog reconciliation; run sync and Status checks and publish only owner-reported changes, recording each write |

Planned method identities (not yet present):

- BuildInputTests.test_reverse_help_exits_before_build
- BuildInputTests.test_reverse_invalid_arguments_refuse_before_build
- BuildInputTests.test_reverse_cli_argument_routes_preserve_outputs

These are standalone Crucible infrastructure proofs, not canonical registered
proofs and not new Pact claims. Projection: BuildInputTests grows sixty to
sixty-three methods; seven standalone classes grow from 130 to 133 methods.
The single registry stays 184 with unchanged order and tags; canonical assertion
and coverage values must be measured, not forced. Do not edit the numeric pins
in test_proof_support.py, whose registry-size contract does not change.

### Discriminating proof plan

| Proof | Required observation |
| --- | --- |
| Help control | -h and --help, with owned present and absent repository roots, exit through the parser before any build/selection/check-read/publication. Assert flag names, streams and exit; do not pin terminal wrapping or whole generated help text. Existing source should pass this control. |
| Refusal matrix | Exact refusal cases include --std, --che, --he, --unknown, a positional token, --stdout=value, --check=value and bare --. Also pin the three mixed-help examples above. Record calls to build/selection and publication and assert none on help/refusal. Keep output sentinel bytes and directory membership unchanged. |
| Existing-source discriminator | Run the new methods against a retained old generator in an owned copy. Abbreviation cases must fail for accepting a forbidden spelling or reaching build, not for a missing import or fixture setup error. A controlled build return can safely expose the old path; do not let a generic tripwire exception count as sufficient negative evidence. Help, exact-mode and already-invalid controls should still pass. |
| Real CLI routes | Copy the required generator/helper files into an owned external fixture using existing harness patterns. In a non-Git fixture without source families, direct help must still succeed and invalid arguments must still return 2, proving parsing precedes input discovery. Test direct invocation from unrelated CWD and the package route from the owned root. No live repository generator invocation for negative controls. |
| Full-name controls | Reuse the real indexed fixture for default success, exact --stdout, exact --check and the combined flags in both orders; compare output bytes/streams with the retained old generator and preserve existing F1/F2 checks. Default output may be published only inside the owned fixture. |
| Integration | Run the complete input suite and unchanged status suite; reconcile inventory/catalog, refresh matrix, then sync/status/reverse checks and final public hygiene. Configure the selected-shell method explicitly or report any skip rather than claiming a zero-skip run. |

Future Build evidence must identify commands, interpreter/environment, fixture
root and cleanup, source hashes before/after and actual results. Ordinary imports
must not load the Kernel; retain the harness's existing refusal pattern. Separate
new discriminating failures from preservation controls and setup failures. The
parser-analysis evidence reconstructs argparse in a standard-library process;
that reconstruction executes neither the generator nor any project proof.
Documentation hygiene is recorded separately against the unchanged implementation;
it does not demonstrate the proposed argument behavior.

### Compatibility decision and remaining gates

Recommended policy: callers must spell documented long flags in full; users of
undocumented abbreviations must update their commands. Keep both exact flags,
their combination and normal help/error ordering compatible. Do not change F1/F2,
proof subject ownership, Kernel behavior, resolver inputs, historical receipts,
host permissions, resource limits or unrelated command interfaces.

Before Build, independent design review should check the bounded compatibility
choice, catalog footprint, control discrimination and parser-versus-build effect
boundary. Implementation requires human authorization after that review;
neither this proposal nor a review alone closes BUILD-03. The adjacent unresolved
work is a separately bounded execution workflow covering effects, interruption,
output/resource ownership and recovery, followed by the already ordered BUILD-02
work. Previously reviewed resolver/input and output-preservation slices are not
reopened just because their older design sections still use pending language.


### Reverse-map F3 implementation and review obligations

The accepted design is implemented by setting allow_abbrev=False on the existing
reverse-map ArgumentParser. Every other generator statement and definition,
including F1 diagnostic literals and the F2 publisher, is unchanged. The three
appended methods retain existing line anchors and the standalone catalog grows
only by their entries. The canonical registry and proof-support pins are unchanged.

The review obligations are explicit: parser evidence binds the acceptance
executable and full version and is re-derived on that interpreter; the four
unmodified parsers (Project Status, resolver, baseline sync and root coverage)
remain a documented divergence; refusal assertions use semantic substrings as
the claim-matrix precedent does. Only abbreviation policy is aligned, not the
sets of accepted flags. The execution owner records results, effects and limits:
[reverse-map argument contract](TESTING.md#build-03-reverse-map-exact-argument-contract).

All following identities retain the BUILD-03 documentary prefix, test role and
Crucible component. They require execution authority for owned external fixtures,
Git and child processes where noted. Assertions enforce the listed boundaries;
neither mock barriers nor TEMP placement establish host sandboxing.

| Identity | Proof subject | Effects and observed enforcement |
| --- | --- | --- |
| [BuildInputTests.test_reverse_help_exits_before_build](../tests/crucible/test_build_inputs.py#L1894) | Help exits before build/selection/read/publication | Owned fixture setup/cleanup, captured streams and patched call recorders; no build-boundary calls permitted |
| [BuildInputTests.test_reverse_invalid_arguments_refuse_before_build](../tests/crucible/test_build_inputs.py#L1921) | Exact spellings and interpreter-bound help/error precedence | Owned fixture files, streams and in-process patches; safe build return exposes old abbreviation acceptance without relying on a setup exception |
| [BuildInputTests.test_reverse_cli_argument_routes_preserve_outputs](../tests/crucible/test_build_inputs.py#L1973) | Direct/module parsing in a non-Git fixture and exact-mode behavior in an indexed fixture | Owned Git membership, child processes and default publication inside TEMP; code/streams, sentinel bytes and directory membership asserted |

Current F3 source bindings (2026-09-29; earlier dated tables retain their original binding):

| Path | SHA-256 |
| --- | --- |
| `tools/crucible/build_pact_code_map.py` | `a673ed77667fee7cb2c0da6fb0d70a912d3f1182ee8154681046fe4948a66bbb` |
| `tests/crucible/test_build_inputs.py` | `44b66061da0b2fdbe336620efcf1fc0d54771da65e4525dc46a51155ba832db6` |
| `tests/proof_requirements.json` | `b95d0f7d66818eec70bd780fa0b35e2e1b2b1f9da1c49a86b8196e4806ee90aa` |

Independent implementation review returned PASS with no findings; the human
accepted the bounded F3 slice and authorized its local checkpoint. The
[checkpoint receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-29-build-03-f3-exact-argument-local-checkpoint)
records scope, evidence and exclusions. BUILD-03 stays open for its remaining
execution contract; DOCS-04 remains closed. No Main integration, push, release
or broader execution-boundary acceptance is implied.


## BUILD-03 Gate-Chain Execution Contract Design

**Design candidate, 2026-09-30; no execution controls implemented by this record.**
The human resumed Roots work before Main/Lab pushes or cleanup. DOCS-04 remains
closed. F1, F2 and F3 retain their accepted scope. The four deferred parser
policies, BUILD-05 promotion blockers and Lab/Taproot work remain separate.
This section owns the development-boundary design; TESTING remains the command
and execution-evidence owner. ROADMAP selects work and records disposition.

### Representative workflow and actual effect boundaries

The selected workflow is the public-hygiene command, its baseline child and the
coverage/acceptance descendants. Include the separate normal Project Status
route so that a caller cannot turn unavailable proof into a fresh page. This is
a source-inspected call map, not a complete dynamic process inventory.

| Edge and source | Current command / execution context | Effects and limits |
| --- | --- | --- |
| [Hygiene main](../tools/crucible/check_public_hygiene.py#L269) through [run_step](../tools/crucible/check_public_hygiene.py#L146) | Same sys.executable; repository CWD; inherited environment and standard streams; argv list, no shell | Runs baseline check/require-clean, contact, claim floor, reverse check, Status check/assume-gates-passed, resolver check, then local scans. Counts failures but continues later gates. No explicit deadline. |
| [Baseline run_command](../tools/crucible/sync_baseline.py#L1109) and [main](../tools/crucible/sync_baseline.py#L1522) | Same interpreter for Python children; repository CWD; inherited environment; captures both streams, UTF-8 with replacement | Preflights owned regions/runtime paths and inventory, runs acceptance, counts modules, optionally measures coverage, reconciles inventory/matrix, then prepares documents. Capture and waits have no explicit bounds. |
| [Acceptance parsing](../tools/crucible/sync_baseline.py#L1127) | sys.executable tests/test_all.py | Searches concatenated stdout/stderr for one matching substring; does not inspect child returncode. The [runner](../tests/proof_support.py#L128) appends an ERRORS count and exits nonzero for errors, while the parser captures only assertion failures. |
| [Module counting](../tools/crucible/sync_baseline.py#L1152) and index selection | Bare git through baseline run_command; inventory also uses [tracked_inputs](../tools/crucible/build_input_scope.py#L90) | Distinct Git routes: the shared selector strips inherited GIT variables and validates NUL-delimited index paths; module counting currently does not reuse that contract. Git can read host configuration. Selection is not a lock against later changes. |
| [Coverage launcher](../run_coverage.py#L44) | Same interpreter, -B -m coverage; repository CWD; removes inherited COVERAGE variables and supplies owned configuration/data plus src path and UTF-8 settings | Runs acceptance again, then report, optionally HTML. Stops after a failed child. Owns a unique TEMP directory; keeps successful requested HTML, otherwise attempts cleanup and reports failure. No explicit child deadline; descendants are not a proven process containment boundary. |
| [Matrix rebuild](../tools/crucible/sync_baseline.py#L1215) | Same interpreter and captured-output helper; write-mode sync only | Writes claim_matrix.md before current-document preparation/publication. Check mode validates the existing record. A later failure does not roll back a rebuilt matrix. |
| [Document publication](../tools/crucible/sync_baseline.py#L1499) | In the baseline parent after preparation | TESTING and the two archive owners use per-file replacement; other current owners use ordinary writes. No cross-file transaction, crash-durability or universal rollback claim. |
| [Normal Status collection](../tools/crucible/build_project_status.py#L192) | Captures baseline --check --require-clean --json, then reverse check; same interpreter/repository CWD | Validates a baseline payload before rendering. The hygiene-only assume-gates-passed route avoids repeated measurement. Its invocation after an earlier failed hygiene gate needs later prerequisite-aware scheduling, not a claim that those prerequisites passed. |

All processes inherit available host authority. The acceptance urllib guard is
not a host network boundary. A data-free checkout preflight, external TEMP and
argv lists are specific safeguards, not filesystem/process/network confinement.
Current commands and output ownership remain in the
[maintained inventory](TESTING.md#build-03-command-and-effect-inventory).

### Proposed order: outcome integrity before supervision

1. **E1, selected first design:** acceptance outcome validation before downstream
   work or publication. Small correction to the existing synchronizer, with
   standalone proofs and a Status-consumer refusal proof; no timeout machinery.
2. **E2, later design gate:** owned-child supervision, time/output budgets and
   interruption. Select and prove the supported platform/process-tree mechanism
   before enforcing deadlines; a direct-child timeout alone is insufficient.
3. **E3, later design gate:** dependency-aware hygiene scheduling. In particular,
   do not invoke the assumed-green Status route when its prerequisite gates failed.
   Decide which independent diagnostics may still run; preserve an overall failure.
4. **BUILD-02 boundary:** owned temporary-file cleanup, retained evidence and
   recovery after interruption. Keep primary failure and cleanup failure distinct.

These are slices within existing ownership, not new workstreams or permission
for implementation. E1 does not close BUILD-03 or supply supervision guarantees.

### E1 observed gap and selected behavior

Source reading establishes that a nonzero acceptance exit can currently yield a
Baseline when its captured text contains a matching verdict. In particular,
`0 failed, 1 ERRORS` matches the existing substring regex as zero failures.
Coverage supplies a check on a second, separate acceptance execution; it does
not validate the first run's published counts. An error in the first run followed
by a clean coverage run can therefore pass today even with coverage enabled;
--no-cov bypasses that second check entirely. A late HTTP-guard error can leave
the first run's counts looking clean while its ERRORS suffix and exit report the
failure. E1 carries that runner outcome through the baseline consumer.
This is a statically identified path; this design has not executed a fault or
observed an incorrect generated page. No existing green run is reclassified.

**Proposed barrier:** parse_acceptance must return a Baseline only for a completed
child with exit zero and exactly one complete canonical verdict line on stdout,
with zero failures and no positive ERRORS suffix. Main handles an explicit
AcceptanceEvidenceError before count_source_modules, coverage, matrix work,
document preparation or publication. Catch launch/read OSError in this stage
and report it as unavailable acceptance evidence. Do not catch KeyboardInterrupt
or BaseException and pretend the child completed; cancellation belongs to E2.

| Observed acceptance outcome | Proposed sync result, all flag combinations | Required later effects |
| --- | --- | --- |
| Exit zero, one complete clean stdout verdict | Existing valid Baseline; registry-count reconciliation still applies | Existing selected flow continues |
| Nonzero exit, even with plausible clean counts | Exit 2, acceptance evidence unavailable | No module-count child, coverage, matrix rebuild/read, current-doc preparation or publication after this barrier |
| Spawn/read OSError | Exit 2 with named cause | Same barrier; no fabricated child exit code |
| Missing, duplicate, ambiguous, partial or malformed verdict; verdict only on stderr | Exit 2 with specific reason | Same barrier |
| Exit zero but nonzero assertion failures or positive ERRORS suffix | Exit 2, contradictory/failed evidence | Same barrier, even without --require-clean |

Use the existing version/numeric grammar as the starting point, but require a
whole-line match, not substring search. Select verdict candidates from stdout
lines beginning `RSS v` and containing `test functions`; require exactly one,
then full-match the canonical numeric sentence with optional `, N ERRORS`.
Accept LF/CRLF, a final line without newline, and ordinary surrounding log lines.
Reject extra trailing text, an embedded quoted verdict, duplicate matching lines
and a valid verdict accompanied by another malformed verdict candidate. Stderr
is diagnostic only; do not obtain counts from it. A zero ERRORS suffix may be
accepted; a positive suffix never supplies a Baseline. The real runner's clean
line has no suffix. This does not authenticate child output against a malicious
child or add strict decoding to the existing shared capture helper.

Compatibility is deliberately narrowed: unsuccessful acceptance is never used
for synchronization, even in default write mode without --require-clean.
Retain --require-clean as a compatibility spelling: clean acceptance is mandatory
with or without it. In Build, update its help and the module docstring's usage/
exit descriptions to say so; remove the unreachable require-clean-only branch
and its blocked_by_require_clean payload. All rejected acceptance follows the
new acceptance-error path. Keep the argument accepted by existing callers.
Do not silently change the other parser policies or the F1 reverse-map classifier.
No stale matrix fallback, stale Baseline fallback or fabricated zero counts.

With --json, emit one final payload carrying `acceptance_error` with a reason
and `child_exit` (null for launch failure), `baseline: null`, the already validated
`proof_inventory`, `results: []`, `stale_or_changed: null`, `check`, and
`claim_matrix_skipped` reflecting the request. Use the existing return-2
unavailable-proof category, a `sync_baseline:` stderr diagnostic and no current/
synced success banner. Ordinary progress output can precede JSON as today.
Normal Status collection must refuse the real stdout/stderr pair before rendering
or publication. Its current collector appends stderr to stdout before JSON
extraction, so the required diagnostic after the JSON causes extraction to fail:
"could not parse sync_baseline JSON payload (exit 2)". The missing-baseline check
is not reached on that stream pair. Pin this actual cause in the consumer proof;
do not strip stderr or claim that structured acceptance_error was consumed.
The Status-owned stderr-plus-JSON extraction gap is a separate follow-up under
BUILD-03, also affecting current accounting/coverage diagnostics. Its repair and
end-to-end structured-error checks need their own bounded slice; E1 neither
fixes it nor makes a new Status production edit.

Preflight reads and inventory Git children already occur before acceptance;
this barrier does not claim zero prior effects. A child can itself write files:
E1 promises no downstream owner publication after rejected acceptance, not
rollback of arbitrary child writes or whole-checkout immutability.

### E1 discriminating proof plan and footprint

Append a direct unittest.TestCase class, AcceptanceOutcomeTests, in the existing
sync standalone file. Its four methods are proposed identities, not live proofs:

| Proposed method | Positive and negative obligations |
| --- | --- |
| test_acceptance_evidence_requires_successful_child_and_single_stdout_verdict | CompletedProcess fixtures: clean success, CRLF/Unicode log noise; nonzero plus valid verdict; error suffix; inconsistent zero exit; missing, stderr-only, embedded, malformed and duplicate verdicts; launch OSError. Assert named cause and status, not merely an exception. |
| test_acceptance_failure_blocks_downstream_and_publication | Drive main through parse_acceptance; matrix/current-doc sentinels and absent targets; check/write, --require-clean present/absent, --no-cov and --no-claim combinations. Record every downstream call. Preflight/inventory fixtures must succeed. Require the error payload and no later owner effects. |
| test_acceptance_success_preserves_sync_modes | Clean acceptance proceeds through count/inventory reconciliation and chosen modes; preserve missing/stale/current document behavior, skip flags and accounting mismatch refusal. Valid controls distinguish the barrier from a broken fixture. |
| test_acceptance_cli_failure_preserves_owned_outputs | Actual fresh child scripts print verdicts and exit with named statuses through the unchanged subprocess helper, then drive sync main in an owned external checkout fixture. Keep fixtures for preflight/inventory explicit; do not stub parse_acceptance or the acceptance subprocess. Compare raw streams, child status, JSON, sentinel bytes and call order. |

Append one method to ProjectStatusTests:
`test_acceptance_evidence_failure_refuses_status_publication`. Feed the actual
sync child's actual stdout and stderr produced by the fixture (not a guessed
payload or stderr-free surrogate) through normal Status collection/main, with
existing and missing page destinations. Require exit 2, the exact extraction
refusal cause above, no render/publication and preserved bytes/absence. This
proves refusal of that real stream shape, not structured-error interpretation. Keep all F1
classification methods unchanged. Do not confuse this with the hygiene-only
assumed-green route, which is expressly reserved for E3.

The fixture child must neither import Kernel/demo code nor invoke services.
Use the accepted interpreter with external Unicode TEMP; record executable,
version, command, CWD, environment overrides and source hashes. Parent observations
and fixture patches are builder evidence, not confinement. Keep a terminal test
watchdog separate from the claimed production behavior and disclose any timeout;
a timed-out or setup-failed control never counts as a negative success.

Old-source controls substitute only the old acceptance parser/main as needed,
with composition recorded. Require failure for accepting nonzero/error-bearing
or stderr/ambiguous evidence or for entering a recorded downstream call. Safe
fixture return values must make the wrongly reached path observable; do not
count a generic tripwire crash as discrimination. Include real child exit-zero
and nonzero controls under the same fixture to prove the assembled path.

Proposed Build footprint:
- tools/crucible/sync_baseline.py: dedicated error type, acceptance parser and
  main's acceptance-stage handler/documented exit behavior, compatibility help
  and removal of the unreachable require-clean-only branch. Shared run_command,
  module selection, coverage, matrix, region and publisher behavior unchanged.
- tests/crucible/test_sync_baseline.py: append the four-method class; existing
  two classes and twelve methods, helpers and definition lines preserved.
- tests/crucible/test_project_status.py: append the one consumer proof; existing
  sixteen methods and F1 cases preserved.
- tests/proof_requirements.json: add one development requirement,
  `BUILD-03::acceptance-outcome-before-publication`, scope crucible, owner the
  later TESTING execution-contract heading; add the new standalone class and
  method, attaching the requirement to the affected standalone classes. Existing
  registered identities and requirement edges are retained. Create the TESTING
  owner heading before catalog reconciliation. Document that a class-level
  requirement link means the class contains at least one proof of it, not that
  every method proves it.
- TESTING command/effect and new requirement-owned contract, this responsibility
  owner and affected anchors/bindings, ROADMAP BUILD-03 cells, private handoff.
  Matrix through its owner; Status only if owner check shows it stale. Declare
  any additional publication before running it. No production Status edit,
  harness/registry edit, coverage-launcher edit or hygiene scheduling change.

Historical E1 design projection (2026-09-30): sync standalone methods twelve to sixteen, Status sixteen to
seventeen; eight classes and 138 methods overall. Canonical registration remains
184; no registration pins change. Actual execution totals and coverage must be
measured, not forced to remain equal. Existing standalone catalog order stays.
Run both affected suites, inventory and coverage-launcher compatibility suites,
then owner checks and final public hygiene in a later authorized Build. Preserve
all twelve TESTING historical bodies and dated receipts; re-resolve affected
source anchors to their constructs, and retain the seven known historical
anchor failures as the existing baseline rather than broadening this slice.

### E2-E3 time, output and interruption decisions to settle later

| Control | Proposed requirement for the later design | Evidence needed before implementation acceptance |
| --- | --- | --- |
| Invocation profile | Exact approved argv, same bound interpreter, explicit repository CWD and recorded environment policy per edge. Preserve coverage's owned settings and selector's Git stripping. No shell command synthesis or guessing unknown help flags. | Arg/env/CWD recorder and wrong-root/hostile-environment fixtures; identify retained inherited authority. |
| Deadline | Per-stage and total monotonic budgets, including shutdown; choose concrete values from recorded runs plus owned slow-child controls. No unexplained universal timeout. | Cooperative and unresponsive child, descendant and inherited-pipe cases; prove observed exit/termination before any cleanup. |
| Output | Finite raw-byte budget for each stream and combined retention, bounded readers/drain, explicit incomplete-evidence result. Cap exhaustion must not parse a valid-looking prefix into success. | Large stdout, stderr flood, alternating streams, no-newline and partial UTF-8 cases; bounded memory/storage and no blocked pipe. |
| Cancellation | Stop dependent dispatch; preserve the primary reason, report secondary shutdown failures and return nonzero. Never kill unrelated processes by name. | Cancellation before spawn, during each child stage, after output and during cleanup; owned-child membership and liveness evidence. |
| Publication | Accept complete validated evidence before parent publication. Record per-file commit points and earlier side effects; no rollback claim for already published matrix/files. | Failure before/after each existing publication boundary and sentinel/absence comparisons. |
| Recovery / BUILD-02 | Cleanup only owned artifacts after writers are confirmed stopped; report retained paths when cleanup fails. Preserve primary failure and review evidence. | Forced cleanup failure plus original child failure, reopenability and safe retry; no repository-root data deletion. |
| Hygiene scheduling | Distinguish prerequisite failures from independent diagnostic failures; skip assumed-green Status after failed baseline/reverse prerequisites. | Explicit call-order table and fail-each-stage controls, while overall failure cannot become success. |

No numeric production budgets, termination backend, persistent execution journal
or universal runner framework is selected here. E2 must first resolve the
supported-platform child-tree and bounded-reader mechanisms; unavailable ownership
or shutdown evidence must refuse the supervised claim, not fall back silently.
This is the next design gate after E1, not unimplemented acceptance criteria for
E1. No ACL, service, shell installation, OS policy or host-isolation change.

### Design disposition and source binding

This pass changes only this appended design, BUILD-03's queue wording and the
private handoff. Source/code, catalog, generated artifacts, prior evidence and
DOCS-04 closure remain unchanged. The current finding is supported by source
reading and stdlib-only reconstruction, not a failing live gate or a demonstrated
published false page. Existing deterministic document validation can run; new
fixture execution, mutation controls and implementation require their own Build
scope after independent design review and human disposition.

Independent design review returned PASS with the consumer-mechanism amendment
required before Build. This correction records that mechanism, the compatibility
flag disposition and the distinction between the two acceptance executions;
no further design review was requested. Implementation still requires human
authorization and its own evidence/review.

Review questions: Is E1's compatibility narrowing explicit and sufficient? Does
the normal Status proof assert the actual refusal cause without a new page? Do the
controls discriminate old behavior while preserving existing proof categories?
Are the E2/E3 and BUILD-02 boundaries clear enough to avoid hidden supervision or
cleanup claims? Main/Lab pushes and cleanup remain deferred by current direction.

Source bindings at the design base (working bytes, SHA-256):

| Path | SHA-256 |
| --- | --- |
| `tools/crucible/check_public_hygiene.py` | `3e6c5a92682e27070bf48087bbf22ceffb3ee680bf7276863a8bd82b86288455` |
| `tools/crucible/sync_baseline.py` | `1a69ee45971a873a3751ba417a6d6552c2e7ee9c007fc967d83aae3d1c4c6959` |
| `tools/crucible/build_project_status.py` | `f7117a7726521475eb78c627c51396e5c69996dd0b749f36707b9cc0257129be` |
| `tools/crucible/build_input_scope.py` | `529922e288e32e54bf9ca35129694e0f78cb7cac426a6bd066920a6b8bcd81a7` |
| `tools/crucible/proof_inventory.py` | `fd264f0628660268c61650e0b80466097370b89802cc7f67ce38a0387ad6f352` |
| `run_coverage.py` | `9a98af33a4594fa0b6fdbe1041dcdadd99cc89c235c0e3b3587c5edfca24c769` |
| `tests/proof_support.py` | `172f1385976000074aeae0501d7d8c23a54290862418728cb2c4defc72f54a36` |
| `tests/test_all.py` | `bf2deadbd59004e56164ca9e8685ca2f9079772124a5fc3d4a7a35f60dc10505` |
| `tests/crucible/test_sync_baseline.py` | `9e1dbb8e331acfdb0d51dfde453b5ecad4daeda5ddd5d9a1244e141beb0e2b18` |
| `tests/crucible/test_project_status.py` | `5cb921e62ad437ada815cd541140be23d67fb3dab83203e4965d2a4466b8c250` |
| `tests/crucible/test_run_coverage.py` | `2f692f3b1a7acb08cb85e366b84850b2ceae55dbefb8256bfd2961c48371d86c` |
| `tests/proof_requirements.json` | `b95d0f7d66818eec70bd780fa0b35e2e1b2b1f9da1c49a86b8196e4806ee90aa` |


## BUILD-03 E1 Acceptance Outcome Barrier Implementation

Implemented candidate, 2026-09-30; independent implementation review pending.
This implements the reviewed execution-contract design and its consumer-stream
amendment. The preceding design's source bindings and before-state call map are
dated evidence; refreshed links locate current constructs without making earlier
hashes or behavior claims current. No E2 supervision, E3 scheduling or Status
stream-parsing repair is included. DOCS-04 remains closed.

The synchronizer now requires a successful acceptance child and one full clean
stdout verdict. AcceptanceEvidenceError carries the rejection reason and child
exit, or no exit for launch/read failure. Main catches it before module counting,
coverage, matrix work or document preparation/publication, reports unavailable
evidence at exit 2, and emits the specified error record with --json. Ordinary
preflight/inventory effects remain before the barrier. Shared run_command,
coverage and publication helpers are unchanged; capture and waits stay unbounded.
The compatibility --require-clean flag remains accepted, while its unreachable
branch is removed. Defaults can no longer publish a failed acceptance baseline.

Five appended standalone methods carry one new development requirement, with no
canonical registration change. Existing methods/helpers retain their bodies and
definition lines. The Status suite's module description now distinguishes the
new observed child route from its earlier synthetic-only methods. Requirement
links are class-level: presence means at least one method covers the requirement,
not that all methods do. At the 2026-09-30 E1 snapshot, the declaration was eight
classes / 138 methods; canonical execution counts were measured separately by
the existing owner. The later E2 declaration is nine classes / 150 methods,
with its contract and validation owned by
[Run Command Ownership](TESTING.md#build-03-run-command-ownership).

The new sync class uses real ownership/runtime preflight with explicit inventory
and downstream-owner fixtures. Failure cases assert exactly inventory then
acceptance in the call ledger, preserve existing or absent destinations and pin
the error schema. Success controls retain mode-specific publication and the
existing ordinary-owner behavior for absent files. Real observed main children
launch actual acceptance fixture scripts through the unchanged capture helper;
the fixture includes successful counterparts and refuses Kernel/demo imports.
Those owner stubs mean this is pipeline-boundary evidence, not a live full-source
sync failure or a claim of process containment. Parent observation captures child
status, both streams, interpreter and call order; the timeout is test-only.

Status consumes the actual observed sync stdout/stderr without removing the
diagnostic. The asserted refusal is JSON extraction at exit 2, not downstream
missing-baseline or structured-error validation. Existing and absent page
destinations are preserved, with no rendering or writing. Status production
source and F1 classification are unchanged. The parsing limitation remains a
separately owned BUILD-03 follow-up, including accounting/coverage diagnostics.

Against an owned copy whose Python/catalog differ only in the old synchronizer, the real-child
method produced eight expected assertion failures and the consumer method one,
with zero errors or skips. Old write paths returned success after reaching owner
work; old check paths reached stale-document status instead of refusing acceptance.
All child ledgers and recorded source composition are retained. The evidence
verifier initially expected success for the old check-mode Status fixture; its
actual stale exit was correct for the old behavior. That metadata expectation was
corrected without changing the test/generator or rerunning the negative controls.

Final source validation passed: sync standalone 16 methods, Status 17, inventory
14 and coverage-launcher compatibility 11. Entry points were observed under a
Kernel-import refusal finder with zero attempts and zero Kernel modules loaded.
Those suite units are not added to canonical acceptance totals. Owner-generated
measurement and final public gate results are recorded below after execution.

### E1 responsibility and proof identities

| Construct | Role and boundary |
| --- | --- |
| [AcceptanceEvidenceError](../tools/crucible/sync_baseline.py#L1119) | Unavailable acceptance cause and observed exit; no invented completion |
| [parse_acceptance](../tools/crucible/sync_baseline.py#L1127) | Validate child completion plus complete stdout verdict |
| [main](../tools/crucible/sync_baseline.py#L1522) | Stop downstream owners on unavailable acceptance; preflight remains earlier |
| [tests/crucible/test_sync_baseline.py::AcceptanceOutcomeTests.test_acceptance_evidence_requires_successful_child_and_single_stdout_verdict](../tests/crucible/test_sync_baseline.py#L791) | standalone development requirement; fixture and refusal contract in [TESTING](TESTING.md#build-03-acceptance-outcome-before-publication) |
| [tests/crucible/test_sync_baseline.py::AcceptanceOutcomeTests.test_acceptance_failure_blocks_downstream_and_publication](../tests/crucible/test_sync_baseline.py#L828) | standalone development requirement; fixture and refusal contract in [TESTING](TESTING.md#build-03-acceptance-outcome-before-publication) |
| [tests/crucible/test_sync_baseline.py::AcceptanceOutcomeTests.test_acceptance_success_preserves_sync_modes](../tests/crucible/test_sync_baseline.py#L867) | standalone development requirement; fixture and refusal contract in [TESTING](TESTING.md#build-03-acceptance-outcome-before-publication) |
| [tests/crucible/test_sync_baseline.py::AcceptanceOutcomeTests.test_acceptance_cli_failure_preserves_owned_outputs](../tests/crucible/test_sync_baseline.py#L909) | standalone development requirement; fixture and refusal contract in [TESTING](TESTING.md#build-03-acceptance-outcome-before-publication) |
| [tests/crucible/test_project_status.py::ProjectStatusTests.test_acceptance_evidence_failure_refuses_status_publication](../tests/crucible/test_project_status.py#L440) | standalone development requirement; fixture and refusal contract in [TESTING](TESTING.md#build-03-acceptance-outcome-before-publication) |

Source bindings for this implementation candidate (SHA-256):

| Path | SHA-256 |
| --- | --- |
| `tools/crucible/sync_baseline.py` | `77000be391784de5c0dd5a0924ff6d049b5d53e581f72ef58d89aea5416540ea` |
| `tests/crucible/test_sync_baseline.py` | `2c36372c0aa6f5905151ec25c84ba056e715342b563beaea25fcde105096695a` |
| `tests/crucible/test_project_status.py` | `6f8713d44682cfff09443b949117b5737d8d8a896534a368663a2bd101d65d0c` |
| `tests/proof_requirements.json` | `406f0eab3caf378aa6216117a24e58c6778eec40937f6bdf0123c15cbeb3eeac` |


Owner validation measured unchanged canonical totals and coverage, refreshed only
claim_matrix.md and PROJECT_STATUS.md, and checked the reverse map current. The
[execution record](TESTING.md#build-03-acceptance-outcome-before-publication) names
the passed suites, expected old-source failures and prewrite staleness. Final
public hygiene binds these bytes before the private handoff; independent
implementation acceptance and any checkpoint decision remain separate.


### E1 landing disposition and E2 design direction

On 2026-10-01 the human accepted the independently reviewed E1 implementation
and authorized its local checkpoint. The reviewed source, standalone proofs,
catalog and generated outputs are retained without further implementation edits.
BUILD-03 remains open; DOCS-04 remains closed.

Windows Job Objects are selected as the direction for the first E2 design,
with sync_baseline.run_command as the proposed initial integration boundary.
This is a design selection, not an implemented supervision guarantee. The
completed contract and independent review remain prerequisites to implementation.
There is no silent direct-child fallback when job ownership cannot be established.
POSIX process-group supervision is outside this selected Windows design slice.

The design must specify suspended creation, job assignment and thread resumption;
process, thread, job and pipe handle ownership; cleanup after assignment/resume
failure; and completion when a direct child exits but descendants or pipes remain.
It must distinguish ownership-only experiments from enforced time/output/drain
limits, make the late-assignment negative control deterministic, and define how
supervision failures reach every caller without weakening E1. Inventory discovery
has a separate Git invocation outside this helper; the helper does not supervise
the entire hygiene chain. No production budgets are selected by this disposition.

Status stream parsing and E3 prerequisite scheduling retain their separate scopes.
BUILD-02 retains cleanup/recovery ownership. The deferred parser policies and
DOCS-04 follow-ups remain recorded with their existing owners. Main/Lab promotion,
push and cleanup remain deferred.


### E2 ownership local checkpoint disposition

On 2026-10-03, following independent implementation PASS, the human authorized
a local Roots checkpoint of the Windows Job Object ownership slice. The
[execution contract](TESTING.md#build-03-run-command-ownership) remains the owner
of effects and limits. The sole post-review catalog correction changes
"inventory Git" to "module-count Git": inventory discovery through tracked_inputs
remains outside run_command. Reviewed source and proof bytes are unchanged.

This disposition accepts ownership and visible refusal, not bounded execution.
The never-associated suspended-child failure path remains explicitly unbounded:
a failed termination can block exit observation or reader joins. Replacing only
the exit wait with a non-blocking check would not close the child's pipe write
handles or make reader joins bounded. Reader cancellation and shutdown budgets
require their own contract and evidence; no such fix is claimed here.

The local checkpoint packet binds fresh acceptance, owner-generated refresh,
baseline check and public hygiene results to the landing bytes. Earlier
implementation runs and their negative controls retain their original evidence.
BUILD-03 remains open for E2 budgets, E3 prerequisite scheduling and the Status
stream-parsing follow-up. BUILD-02 retains cleanup/recovery ownership.
DOCS-04 stays closed. Main/Lab promotion, pushes and cleanup remain deferred.


### BUILD-03 E2 bounded execution design

Design candidate, 2026-10-03; not implemented or independently accepted.
Base: a5d50a01, the ownership-only local checkpoint. This proposal changes only
the sync_baseline.run_command boundary. The [L1 contract](TESTING.md#build-03-run-command-ownership)
and [checkpoint disposition](#e2-ownership-local-checkpoint-disposition) remain
the record of implemented behavior. BUILD-03 is open; DOCS-04 stays closed.

#### Claim and scope

Propose finite application-controlled waits and bounded supervisor capture/state
for each helper invocation. This is not a hard real-time guarantee: process
creation, kernel calls, scheduling, interpreter pauses and host suspension are
not preempted by a Python deadline. A termination request is not observed exit;
I/O cancellation is not completion. An unconfirmed survivor or pending operation
must cause visible refusal, never a successful result or a cleanup claim.

The four existing consumers remain acceptance, module-count Git, coverage and
matrix rebuild. Inventory-discovery Git in tracked_inputs, Status's own child
runner, hygiene scheduling, direct acceptance and standalone coverage-launcher
invocations are outside this helper. No whole-chain deadline, POSIX supervision,
disk rollback, process memory quota or host sandbox is selected.

#### Current evidence and hazards

At the base, process-exit waits and reader joins are infinite; job-idle polling
has no deadline; reader chunk lists grow without a byte cap. PID-list growth can
repeat on ERROR_MORE_DATA without reaching the existing last-branch cap.
Assignment failure can leave a never-associated suspended child holding writers:
changing only its exit wait leaves the finally reader joins able to block.
An interrupt can reach those joins before job closure.

The current helper also ignores the final GetExitCodeProcess return and treats
a successful zero-byte pipe read as EOF. The proposed implementation must use
an observed, validated exit code and distinguish zero-byte success from pipe EOF.
These are static observations, not newly executed fault results.

Retained checkpoint runs describe one local success environment, not budget
calibration: CPython 3.13.13, acceptance about 23 seconds with about 247 KB stdout,
and outer sync about 48-49 seconds. They do not measure every helper phase or a
failure distribution. Fresh Build measurements must bind command, interpreter,
Windows version, environment, phase timings and stream byte counts. Budget
defaults below are proposed operator policy, not values inferred from those runs.

#### Proposed limits and compatibility decisions

All values below require human ratification with Build authority after review.

| Policy field | Proposed default | Meaning |
| --- | --- | --- |
| execution_seconds | 600 | From helper entry, including setup, to complete exit/idle/EOF evidence |
| shutdown_seconds | 10 | One additional shared failure-observation window, never restarted |
| drain_seconds | 2 | After direct exit and confirmed job idle, wait for both EOFs, clamped to execution deadline |
| stdout_bytes / stderr_bytes | 8 MiB each | Independent raw capture caps; exact cap allowed, next observed byte refuses |
| read_chunk_bytes | 4096 | At most one pending read per stream |
| poll_seconds | 0.05 | Maximum intentional wait quantum, shortened to the nearest deadline |
| pid_slots / query_attempts | 4096 / 12 | Maximum PID-query allocation and retries per observation |

A 600-second window avoids choosing a tight runtime threshold from one machine;
8 MiB per stream is a fixed diagnostic allowance, not a promise that every future
proof fits. Ten seconds is an explicit cleanup-observation allowance, not an
assumption that Windows always terminates by then. Changing these policies needs
documented disposition and fresh validation; fixtures use deliberately small
injected limits with a separate outer watchdog.

Introduce an immutable RunCommandLimits and keep run_command(args) valid with
finite defaults; add a keyword-only limits override for owned tests/callers.
The proposed signature also accepts keyword-only cancel_event=None. Overrides
may tighten the reviewed defaults only, not expand them. Require poll_seconds
no greater than any phase duration; fixed read buffers remain at most 4096 bytes,
PID capacity at most 4096 slots and retries at most twelve. These ceilings are
validated before allocation, including native integer-range conversions.
Reject non-finite/non-positive durations, boolean or non-integer byte/query sizes,
zero byte caps and invalid relationships before native resource creation.
No CLI/env unlimited switch, automatic retry or silent limit expansion.

Propose one active call per imported helper instance, guarded by a non-blocking
entry guard. Reject reentry before allocating resources. For the initial slice,
require the Python main thread and the normal default SIGINT handler; refuse
custom/ignored SIGINT handlers and background-thread invocation before launch.
This is an explicit compatibility narrowing for the bounded helper, not an
assertion that L1 already imposed it. Existing CLI consumers fit this route;
Build must verify it. A temporary SIGINT handler only latches cancellation;
it records the first signal timestamp and never raises inside native resource
acquisition/bookkeeping. Finalize resources and release the entry guard (or latch
permanent unavailability), then restore the original handler. Raise
KeyboardInterrupt only when SIGINT selected the primary failure; otherwise
record it as secondary without replacing the original exception. Repeated
interrupts never reset timestamps or deadlines. An optional cancellation event, checked by
the same controller, raises ChildSupervisionError with CANCELLED instead.
Background-thread/custom-signal support is deferred, not silently approximated.

#### Pipe mechanism and resource lifetime

Replace synchronous anonymous read pipes and reader threads with two local
byte-mode named pipes, asynchronous on the parent read side and synchronous on
the inheritable child write side. Use FILE_FLAG_OVERLAPPED and
FILE_FLAG_FIRST_PIPE_INSTANCE, one instance per generated high-entropy name,
PIPE_REJECT_REMOTE_CLIENTS, and an explicit descriptor restricted to the current
user and LocalSystem. Refuse setup failures; do not reuse a collided name or
fall back to anonymous blocking readers. This is local handle setup, not a
claim of hostile same-user isolation.

Create and connect both endpoints in the parent. Each connect uses the same
per-stream operation context later used for reading, and must complete before
that context is reused. ERROR_PIPE_CONNECTED is a connected outcome, while
ERROR_IO_PENDING needs actual completion observation. There is at most one
pending operation per stream, including setup.

Each stream owns one manual-reset event and one fixed native allocation containing
the aligned OVERLAPPED and read buffer. Use explicit native allocation/free
(e.g. VirtualAlloc/VirtualFree), with structure size, alignment, pointer width
and lifetime checked on the bound interpreter. Python wrapper collection must
not free an allocation still referenced by a pending operation. No buffer or
OVERLAPPED reuse before observed completion.

Preserve the three-child-handle whitelist: NUL stdin plus two write handles.
Parent read/event/job handles are non-inheritable. Close parent copies of child
handles promptly. Preserve CREATE_SUSPENDED -> assign -> verify membership ->
resume, with kill-on-close on the non-inheritable job. Do not issue stream reads
before association is verified. Assignment failure never resumes the child and
requests TerminateProcess; only successful association permits TerminateJobObject.

One controller services both streams, direct-process exit and job membership.
Poll completed I/O using GetOverlappedResult with bWait=FALSE. Use only finite
waits; no reader threads, joins, blocking result retrieval or Wait(INFINITE)
remain on the helper path, including cleanup. Service at most one completed
chunk per stream per turn, rotating priority; check cancellation and deadlines
between operations so continuous output cannot starve supervision.

ReadFile immediate success and pending completion are handled separately.
ERROR_BROKEN_PIPE establishes EOF; successful zero-byte completion does not:
return to fair bounded polling/reissue. Other read errors cause failure.
A validated direct exit code is retained once observed; exit code 259 alone
cannot decide liveness. Wait/exit API failure refuses, never fabricates a code.
Success requires direct exit, complete empty job membership, both genuine EOFs
and no latched failure. A fully observed nonzero child exit remains an ordinary
CompletedProcess, preserving callers' existing nonzero-exit handling.

Before every PID-query allocation/growth branch, check the capacity and the
current deadline; count every attempt. Reject impossible returned lengths/counts.
Capacity/retry/deadline exhaustion is membership unconfirmed, not idle. Allocate
at most the stated slots plus the fixed header; every observation yields back
to stream service. No retry loop can defeat the outer deadline.

#### Deadline and failure state machine

States: SETUP -> RUNNING -> DRAIN -> COMPLETE, or any active state -> STOPPING
-> REFUSED. One entry timestamp and one absolute execution deadline; activity,
partial output, direct-child exit and retry do not extend it. DRAIN begins only
after observed direct exit plus complete job idle, with deadline the minimum of
execution expiry and drain entry plus drain_seconds. A live descendant remains
under the execution deadline, even if the direct child exited and pipes closed.

The first observed failure wins. At each turn check latched cancellation, expired
deadline, then stream/process/query outcomes in documented stable order; once
chosen, later observations are secondary. A SIGINT failure is timestamped when
the handler first observes it; an event failure is timestamped on first controller
observation. Derive shutdown expiry from that timestamp, even if controller
processing is delayed. Check cancellation/deadline before each new native
acquisition, process creation, resume or read; record any in-flight acquisition
that returns after cancellation before tearing it down. On failure:
1. Stop new reads and dependent dispatch, retain the primary cause, and establish
   exactly one shutdown deadline at first failure.
2. Request the correct termination: direct process if never associated, job
   otherwise. Record the request result separately from observed state.
3. Request CancelIoEx for every pending per-stream operation. Success and
   ERROR_NOT_FOUND are not completion; check each context afterward.
4. Poll direct exit, complete membership where available, and pending I/O only
   within the common shutdown window. Secondary failures do not replace the
   primary, restart the window or skip other owned resources.
5. Close the job with kill-on-close if associated shutdown remains unconfirmed.
   This is an additional request, not proof of exit. Close resources only when
   doing so cannot release memory/events still used by pending I/O.
6. Raise a refusal (or the original KeyboardInterrupt after signal restoration).
   Partial streams are diagnostic evidence only.

If cleanup cannot be confirmed, latch the helper permanently unavailable before
returning and transfer pending native contexts and every acquired handle whose
release is unconfirmed into ONE retained-failure record. Reserve this fixed record
before the first native acquisition. Allow at most two fixed native I/O blocks
and twelve handle slots: the two read/write pairs, two events, job/process/thread,
NUL, and bounded setup-token/spare slots. The Build acquisition ledger must fit
these slots; refuse before any additional allocation. Completed resources are
closed and native storage freed only after observed completion. Check each
CloseHandle/VirtualFree result: retain unreleased ownership, report
release_unconfirmed and poison the helper; do not retry indefinitely or silently
drop a handle. Close job/thread/parent writer/NUL handles as applicable.
No further child creation, reaper thread, atexit wait, automatic retry or in-process
reset is allowed. Retained native blocks are intentionally not freed by Python
interpreter teardown; OS process teardown releases this exceptional allocation.
This bounds retained supervisor state across calls but does not prove the
never-associated child was terminated. A fresh invocation process and separately
owned operator recovery are required. BUILD-02 owns broader recovery policy.

The entry guard is released after ordinary completion/refusal; the unavailable
latch still rejects later calls if either process shutdown or I/O is unconfirmed.
Failure paths before a child exists follow the same operation-lifetime rules.
All actual native acquisitions must be recorded immediately for finalization.
Unexpected exceptions and BaseException preserve their original identity while
passing through this bounded finalizer; exceptions raised during cleanup become
secondary observations, not a return-to-success path.

#### Capture and error contract

Store at most stdout_bytes and stderr_bytes of raw captured data, checking before
append. For each read use at most min(chunk, remaining cap plus one); a cap+1
observation suffices to latch OUTPUT_LIMIT. Counts beyond cutoff are lower bounds,
not invented total output. Exact-cap EOF is valid. After failure, issue no new
reads; dispose of already completed chunks under the same caps.

Capture limits do not bound child RSS, OS pipe buffering or total Python RSS.
Use bounded bytearrays rather than unbounded chunk lists. Success decoding and
universal-newline conversion may make a fixed number of copies proportional to
the capped bytes; Build must document that envelope, not call it a raw-byte-sized
process-memory limit. Failed results retain at most 4096 raw diagnostic bytes
per stream plus fixed-size metadata; cap secondary diagnostics and record overflow.
Keep at most sixteen secondary notes of at most 512 UTF-8 bytes each and one
overflow counter; bound primary operation/detail strings to the same note size.

Extend ChildSupervisionError(OSError), preserving primary, secondary and string
compatibility. Add structured reason/phase, limits, elapsed time, observed child
exit or unknown, association, complete idle observation, per-stream EOF and
truncation flags, captured byte counts/lower-bound flags, cancellation state and
retained-resource count. Stable reasons include INVALID_LIMITS, UNSUPPORTED_CONTEXT,
DEADLINE, DRAIN_TIMEOUT, OUTPUT_LIMIT, CANCELLED, PIPE_FAILURE, MEMBERSHIP_UNCONFIRMED
and SETUP_FAIL; preserve native code and failing operation within bounded detail.
Do not embed whole captured streams in str(exc).

No limit, cancellation, read failure or unconfirmed cleanup returns a partial
CompletedProcess. A captured clean-looking acceptance line is never eligible
for parsing after such refusal. On no failure, retain UTF-8 replacement decoding
and CRLF, carriage-return and LF universal-newline behavior, cwd, argv quoting, inherited environment
and NUL stdin of L1. No environment sandbox is implied.

#### Consumers and publication

Keep the current four consumer routes and test the actual behavior, not an
invented uniform JSON interface:

| Edge | Required caller result after ChildSupervisionError |
| --- | --- |
| Acceptance | Existing AcceptanceEvidenceError, exit 2, acceptance_error JSON when requested; baseline null, no module/coverage/matrix/docs work |
| Module count | Existing SystemExit with supervision cause and nonzero exit (1 for its string form); no structured JSON promise, no coverage/matrix/docs work |
| Coverage | Existing unavailable result and exit 2; coverage_unavailable JSON when requested, no matrix/docs work |
| Matrix rebuild | Existing accounting_error envelope and exit 1; reason explicitly names supervision cause, no document preparation/publication |

These are existing envelope labels, not a claim that supervision is an accounting
defect. A future uniform error schema remains separate from this mechanism.
Partial stdout is never parsed as successful measurement; primary and secondary
causes remain visible in the existing string-based routes. Preserve E1 JSON keys
and successful count reconciliation. Keep Status production and E3 untouched.

This is a downstream barrier, not rollback: acceptance may create fixture files,
coverage may create external data, and a matrix child may publish its own file
before a limit. Record those effects and stop later CURRENT_DOCS publication;
do not promise that a failed child wrote nothing or restore output behind its
owner. Protected root data and cleanup authority retain existing rules.

#### Proposed proof identities, footprint and accounting

Propose one development requirement, BUILD-03::run-command-budgets, Crucible
scope, owned by a new TESTING heading "BUILD-03 Run Command Budgets".
Create that heading before catalog validation. Append a new standalone
RunCommandBudgetTests class in tests/crucible/test_sync_baseline.py, before its
existing unittest entrypoint. The class-level requirement link means the class
contains proofs of the requirement, not that every subcase proves every clause.
Preserve the existing ownership requirement and canonical registrations.

| Proposed appended method | Required discriminators |
| --- | --- |
| test_budget_limits_and_deadline_tree | Invalid limits/context/reentry before native calls; sleeping child and DEVNULL descendant; absolute deadline never extended; below-budget completion |
| test_budget_output_caps_and_verdict_prefix | Each stream, exact cap/cap+1, simultaneous flood, clean verdict prefix then overflow; fairness, bounded capture and no partial result |
| test_budget_cancellation_phases | Before launch, after assignment, during output/drain, repeated SIGINT and event cancellation; restoration and same shutdown deadline |
| test_budget_drain_and_text_compatibility | Exit+idle with held writer, genuine EOF versus zero-byte success; UTF-8 split/invalid bytes, CRLF, carriage-return and LF split, nonzero exit |
| test_budget_unassociated_termination_failure | Assign refusal plus termination FALSE while suspended child remains; finite refusal, no resume, no reader join, retained recovery handle |
| test_budget_cleanup_and_query_limits | Cancel normal/aborted/error/pending races, ERROR_NOT_FOUND, native-lifetime retention, poisoned next call, growing/malformed PID responses and query exhaustion |
| test_budget_acceptance_refuses_incomplete_evidence | Real bounded helper refusal through E1; clean captured verdict not parsed, full error shape and no downstream calls |
| test_budget_module_count_refuses_incomplete_evidence | Named nonzero refusal and no coverage/matrix/docs calls; record actual no-JSON route |
| test_budget_coverage_refuses_incomplete_evidence | coverage_unavailable and no later owner calls in write/check modes |
| test_budget_matrix_refuses_incomplete_evidence | accounting_error cause names supervision, child-write side effect preserved, no later document work; check/no-claim routes do not launch it |

Projection only: ten new methods gives ten standalone classes / 160 methods;
sync module goes 28 to 38. Registry stays 184, with no registration-pin change,
new Pact tag or Kernel edit. Remeasure rather than force canonical assertions
and coverage. Existing ownership and E1 obligations remain; any necessary fixture
adaptation for removed private reader helpers must be named and assertion-level
reviewed, with no skipped obligation or weakened expected outcome.

Each grouped method must record its named subcases separately. In particular,
invalid-context/setup refusal cannot stand in for the deadline/descendant case.
Cleanup coverage includes a real pending-I/O cancellation path alongside fake
race outcomes; assert the fixed native-block/handle-slot ceiling and refusal of
the next call. SETUP_FAIL is fixture/setup failure, never a passing discriminator.

Future Build footprint: sync_baseline.py (WinAPI bindings, helper, limits/error
state and finite observation routines), test_sync_baseline.py, catalog, TESTING,
the current design/implementation owner in SIGIL and BUILD-03's ROADMAP row.
Generated matrix and Status refresh through owners when stale; baseline surfaces
only for actual measured changes declared in the implementation packet. Existing
source anchors require a pre-edit census and construct-bound retargeting, not
arithmetic line shifting alone. Historical text, commands, numbers, hashes and
TESTING region bodies are preserved; only declared link destinations may change.

#### Validation plan and completion gate

All execution below is future Build work, not performed by this design.
Bind CPython 3.13.13 and Windows build in every record, with exact argv/cwd/env,
source hashes, stdout/stderr digests, wall and phase times, outcomes and cleanup.
Use unique labels; keep setup failures and retries instead of overwriting records.

Use real children in owned external fixtures for positive completion, hung child,
descendant lifetime, flooding both streams, inherited writers and first SIGINT.
Use native-API fakes for repeatable cancellation-pending, false termination,
invalid query responses and allocation lifetime; pair them with a real-owned
fresh-child path for R2. The external fixture supervisor retains independent
process handles and cleans deliberately surviving fixtures with observed exits.
The product may report unconfirmed cleanup; the fixture must not leave a process
behind merely to obtain that result. No negative can pass on missing dependency,
unsupported setup, invalid fixture, watchdog timeout or generic exception.

Compare the old helper in an owned process against the same semantic expectations.
For old hanging behavior, an external watchdog may stop it for safety; watchdog
termination alone is not discrimination. Require markers showing entry into the
specific old wait/cap path after the candidate's deterministic deadline oracle
or observed cap+1 bytes. Retain a finite wrong-result discriminator (old helper
accepts a completed cap-exceeding stream) as well as the hang-path evidence.
No Roots source substitution. Negative controls need exact failed assertions
or a bound missing-transition observation; infrastructure errors never count.
An old-helper adapter must preserve its original signature and behavior; failure
to accept a new limits keyword is setup incompatibility, not negative evidence.

Run the new class, full sync suite, inventory and Status suites; preserve the
existing ownership descendant, K4, late-assign and newline checks. Exercise the
four real consumers and normal flags through the helper on owned copies. Finish
with canonical acceptance, owner sync write/check, normal Status and full hygiene.
Bind final public bytes to the last gate and preserve protected artifacts hash-only.
No independent PASS, checkpoint, closure or promotion follows from design support.

#### API basis and rejected shortcuts

[Anonymous pipes](https://learn.microsoft.com/en-us/windows/win32/ipc/anonymous-pipe-operations)
do not support overlapped reads; switching only a ReadFile argument is insufficient.
[Overlapped pipe I/O](https://learn.microsoft.com/en-us/windows/win32/ipc/synchronous-and-overlapped-input-and-output)
permits one controller to service separate pending operations.
[CancelIoEx](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelioex)
requires completion observation before storage reuse; its return is not completion.
[GetOverlappedResult](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-getoverlappedresult)
with a false wait parameter reports pending work without waiting for completion.
[ReadFile](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile)
distinguishes a zero-byte write from broken-pipe EOF.

[PeekNamedPipe](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-peeknamedpipe)
on synchronous handles has a documented multithreaded blocking caveat.
[CancelSynchronousIo](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelsynchronousio)
alone leaves a cancellation-versus-next-read race and still needs completion
observation. Neither is selected as a claim that arbitrary blocking reads became
bounded. Named-pipe setup and explicit native lifetime are additional complexity
selected to avoid those specific waits, not a general process framework.
[CreateNamedPipe](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-createnamedpipew)
defines the selected modes; pipe buffer requests do not establish a kernel-memory
quota. [VirtualAlloc](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtualalloc)
provides the explicit native storage lifetime; pending blocks are not ordinary
Python-owned buffers.


#### Independent design review obligations for Build

Independent design review returned PASS on the bounded execution contract on
2026-10-03. Implementation and numeric-policy ratification remain pending human
authorization. The following obligations join the Build packet without changing
the proposed production budgets or projected proof identities/counts.

**P1 - Isolate permanent refusal.** Every subcase that latches helper unavailability
or retains native state must run in a fresh child supervisor process, including
fake native-outcome cases. The two relevant methods are
 test_budget_unassociated_termination_failure and
 test_budget_cleanup_and_query_limits. Each poisoned subcase has its own process;
no test-only reset hook, module reload of poisoned production state, or shared
runner mutation is permitted. Within that child, prove the next launch refuses.
After it exits, the parent must exercise the shared module successfully and
assert its unavailability state and signal handler were not changed. This is a
retained non-contamination assertion within the proposed methods, not an extra
registered proof. The external fixture retains independent cleanup handles and
observes all deliberately surviving fixture processes exit.

**P2 - Specify supervisor-only signal delivery.** SIGINT proofs run in their own
supervisor child and call signal.raise_signal(signal.SIGINT) at a recorded
controller phase, on that child's main thread. Use controlled test instrumentation
of the existing phase boundary, not a production reset or public test-hook API.
Record actual handler entry, selected primary cause, unchanged shutdown deadline
under repeated signals and restoration of the prior handler. Do not use physical
console Ctrl+C or GenerateConsoleCtrlEvent against the shared test console.
These rows establish supervisor-local cancellation/precedence, not console-wide
broadcast behavior or child console-signal isolation; child process-group policy
is unchanged. A signal after the successful return boundary belongs to the
caller and is not retroactively classified as a supervised child failure.

**P3 - Record termination-created residue.** A deadline or cancellation can kill
run_coverage.py before its finally block removes its owned rss-coverage-* external
TEMP directory. Terminated acceptance descendants can likewise leave temporary
files. Inventory that residue in the failure evidence as expected interrupted
child output; it is not proof that supervision or rollback succeeded. Broader
recovery remains BUILD-02-owned. Test fixtures must record residue before any
explicit fixture-owned cleanup, or retain it with its exact external path; they
must not silently erase it or score expected interrupted-child output as an
unexplained leak. This grants no cleanup authority over shared or protected data.


### BUILD-03 E2 bounded execution implementation

The human ratified the policy values and authorized the L2 Build on 2026-10-03,
following independent design PASS and the P1-P3 amendment. The
[reviewed design](#build-03-e2-bounded-execution-design) remains the design of
record. Independent production-helper and bounded clone-runtime review results
are recorded by the [testing owner](TESTING.md#clone-only-m1-m4-runtime-evidence).
Whole-L2 completion, including separately authorized Roots gates and generated
refresh, still requires independent review and human disposition before a
separate local checkpoint decision.

The [testing owner](TESTING.md#build-03-run-command-budgets) carries the current
helper contract, policy table, proof subjects and limits. The implementation
replaces synchronous pipe reader threads and unbounded waits on this helper with
one finite controller and overlapped named-pipe I/O. Ownership remains the L1
suspend/assign/verify/resume sequence. A successful result additionally requires
direct exit, a complete empty membership observation and both stream EOFs.
Cancellation requests do not establish native completion.

P1 poison cases use separate supervisor processes and prove the parent remains
usable. P2 signals are supervisor-local, with handler restoration and first-cause
precedence. P3 expected interrupted-child temporary output is recorded before
fixture-owned cleanup. Retained uncertainty permanently refuses later launches;
there is no in-process recovery hook. Production deadlines are policy, not an
OS scheduling guarantee, a child-memory bound or a rollback claim.

This slice adds one development requirement and one standalone class with ten
methods. Static catalog/source reconciliation confirms ten standalone classes /
160 methods; these are declarations, not execution totals.
Canonical identities and Pact metadata remain unchanged. Existing E1 refusal
envelopes and L1 ownership obligations remain exercised. Module-count Git stays
inside the helper, inventory Git outside. E3 scheduling, Status parsing, BUILD-02
recovery, POSIX design and deferred parser policies remain separate.
DOCS-04 stays closed; Main/Lab promotion remains deferred.

## Slice A public and evidence boundary

BUILD-12's first correction addresses public/evidence admission; the shared
reader also supports BUILD-03 and BUILD-10. The human accepted its bounded
frozen implementation and follow-up on 2026-10-06; the
[disposition](roadmap/ACCEPTANCE_HISTORY.md#2026-10-06-build-12-slice-a-and-hooks-planning-disposition)
retains unreconciled R1-R10 and low advisories. This is slice acceptance only;
whole BUILD-12 remains on HOLD. ROADMAP remains the only queue.

Project and selected method readers use one bounded Git admission policy:
tracked plus nonignored untracked, minus tracked ignored files and private or
hidden path segments. Unavailable Git refuses access. At the 2026-10-06 read-only admission check,
the admitted untracked Markdown files were `docs/DATA_LIFECYCLE.md` and
`docs/DOCUMENT_LIFECYCLE.md`. No relocation was performed. Path admission does
not accept document content or authorize a move. Git filenames must decode as
strict UTF-8; any undecodable filename refuses the complete admission snapshot,
with no filesystem fallback or replacement-character repair. Windows rooted paths,
drive/UNC prefixes, traversal, reserved devices, alternate streams and trailing
dot/space aliases refuse. Admission applies before direct path/byte reads,
search, packets, candidate bindings and decision references. A captured batch
is shared across an operation and checked again at its completion; it is not
an OS sandbox or protection against hostile concurrent writers.

Optional history/source mirrors report unavailable. Required controls still
fail. Missing discovered Markdown yields a finding without a body read. Pact
filenames come from admitted names, so ignored stray files cannot alter counts.
This changes Crucible observation only, not Pact or Kernel behavior.

External receipt selection is distinct from public project admission. Explicitly
selected recovery/evidence directories remain globally searchable and labelled
external. Registrations are checked at construction, load and read against the
current project's discovered worktrees, selected/discovered Taproot worktrees,
explicit roots and notes store; equal, containing or contained roots refuse.
Discovery failure refuses access. Missing/prunable worktree entries remain
protected. An absent Taproot selection cannot protect an undiscovered unrelated
checkout. Invalid saved registrations are quarantined without content reads and
remain removable. No classifier detects arbitrary renamed personal content.

Receipt indexing reads top-level receipts and the named before/after-reconstruction
receipt directories only. Copied payload trees are not recursively indexed.
Explicit manifest verification permits copied hidden/local files for hash-only
outcomes. Structural names, canonical containment and reparse checks apply;
copied names and hashes remain visible metadata, but payload bodies are not
served through the receipt reader. Existing 4 MiB manifest, 2,000-entry and
64 MiB verification limits remain. A match establishes selected copied bytes
only, never authenticity, completeness, acceptance, restore or backup creation.

Evidence & snapshots exposes Preview removal then Apply this removal, also
listed under Tools. It removes saved selection config only and preserves notes
and files. A preview binds exact state bytes, revision, source identity and
removal count, without exposing note bodies. Launch-supplied sources cannot be
removed while the argument remains active; remove that argument during a
separately authorized relaunch. Registration changes invalidate indexed context.

All new-version annotation/config writers share the dedicated cooperative
annotations.lock. Foreign or stale locks are never automatically removed;
cleanup verifies the owner's nonce. This is separate from the document editor
lock and is not an OS compare-and-swap guarantee. Older/foreign writers may not
participate. Public responses recheck admission/protection/config before using
cached source results; failure returns no stale source fallback. Unchanged
eligible file text may remain up to 30 seconds old, with its observation hash
and timestamp. Already displayed client text cannot be recalled. Purpose-specific
private state, operator-request JSON and offline canon database reads remain
separate; this slice does not harden the offline database selection boundary.

Receipt/dependency semantics, candidate-context selection, phone polish,
test-suite separation and process activity remain separately scoped work.
Kernel runtime proof counts and held generators are unchanged by this slice.

## Slice B receipt and dependency correction design

Design candidate only, selected by the human on 2026-10-06 after bounded Slice A
disposition. None of the changes below is implemented by this documentation pass.
At the reviewed Design binding, the shared code used v1 semantics; this section
records the reviewed correction proposal. The implementation candidate below is
separate from that frozen Design review. Independent Design review and separate
human Build authorization are required before source changes or fixtures run.

### Scope and existing operations

Prospective source targets are `tools/crucible/decision_records.py`,
`tools/crucible/workflow_editor.py` and `tools/crucible/web/app.js`; proof targets
are `tests/crucible/test_crucible_decisions.py` and
`tests/crucible/test_crucible_editor.py`. Later Build may update the affected
TESTING owner and declare new Crucible-only fixtures in `tests/proof_requirements.json`,
preserving L2 entries and Kernel declarations/counts. Test-suite separation needs
its own Design; held writing generators remain unrun. This Design adds no tests.

Reuse the existing Decisions & dependencies panel and Tools operations:
`decision.prepare`, `decision.record`, `dependencies.check`, `dependencies.edit`,
`edit.apply` and `edit.receipts`. UI and CLI share validation. No new panel,
queue, database, watcher or executable dispatcher is proposed. Slice C owns
candidate context and phone/focus improvements. Kernel, Pact, L2 helper/tests,
Taproot implementation, generators and process activity are outside this slice.

### Explicit prerequisite assessment and holds

Propose dependency schema v2 with `schema_version`, `assessed_tasks`,
`no_prerequisite_reasons` (task-to-reason map) and `edges`. Store `assessed_tasks`
as a sorted, duplicate-free list derived on preview from exactly the union of
tasks owning edges and keys of `no_prerequisite_reasons`. Validate stored v2
against that equality; inconsistent membership or unknown task IDs refuses the
whole model without automatic repair. A task cannot have both edges and a reason.

The editor request retains `task` and `edges`. `assessed_no_prerequisites: {reason}`
is an optional wire-only intent field, never a stored dependency field. With an
empty edge list, preview/apply sets `no_prerequisite_reasons[request.task]` to the
validated, stripped reason and includes that task in derived `assessed_tasks`.
Reason validation follows the existing `text(..., limit=1000)` rules: a string,
nonblank after stripping, at most 1,000 characters before stripping, and no NUL,
Crucible markers or triple-backtick fences. Missing intent for an empty declaration,
including removal of the last edge, refuses writes. Nonempty edges cannot accompany
that intent; they assess the task and remove its old no-prerequisite reason in the
reviewed transition. UI/CLI show the removed reason in the semantic summary.

To remove a no-prerequisite assessment without declaring new edges, the request
uses wire-only `clear_assessment: true` with `edges: []` and no
`assessed_no_prerequisites`. Preview/apply removes that task's reason and membership;
the semantic summary explicitly says assessed to unassessed. This is an explicit
reviewed transition, not another empty declaration. Other values for this flag,
a combination with edges/intent, a task still owning edges, or attempts to remove
immutable holds refuse.
Unchanged requests remain no-ops and cannot write.

Read v1 records without rewriting them. A v1 assessed task with nonempty valid
edges retains that assessment; an empty v1 assessment reads as unassessed with a
migration warning. Today's block contains BUILD-12 in that empty state: the
proposed reader reports it unassessed, leaving its active queue row unchanged;
later selection of it refuses until edges or an explicit reason assess it.

The first v2 preview for any task carries each unresolved v1 empty assessment
forward as unassessed, excluding it from stored v2 `assessed_tasks`. Its semantic
summary must list each transition, including
`BUILD-12: v1 empty assessment -> unassessed`, even when another task is edited.
If that preview explicitly assesses
BUILD-12, show both the legacy transition and the resulting assessment. Apply
requires the reviewed preview and its base bindings; migration never writes on a
read or silently repairs inconsistent v2. Preserve unknown-task, self-edge,
duplicate, cycle and immutable-hold refusals. ROADMAP stays the sole queue.

Readiness distinguishes `unassessed`, `blocked_by_declarations`,
`eligible_by_declarations` and `eligible_with_holds`. Explicit blocked and closed
queue states remain authoritative. Any unmet nonauthorization prerequisite
blocks readiness; unmet authorization holds alone yield `eligible_with_holds`.
That status permits selection for disposition under existing queue rules, not
permission to execute. It cannot close a task or upgrade its evidence label.
Authorization edges always remain unmet; no receipt grants action permission.

Prepare BUILD-03 edges for the existing fixed holds: `backup.create`,
`roots.canonical_execution`, `generators.write`, `git.stage`, `git.checkpoint`,
`git.push` and `main_lab.cleanup`. Existing sequence edges remain. Their live
ROADMAP change requires a reviewed, separately authorized apply. The list is
not an exhaustive permission model for other actions such as hook activation.
The dependency block is unchanged in this Design pass. Hold removal is available
only through a separately human-authorized and reviewed manual ROADMAP edit;
there is no editor override or receipt that removes a hold.

### Historical scheduling and fresh technical acceptance

History parsing remains all-or-nothing: any malformed structured receipt or
invalid supersession chain refuses readiness for the history, with no skipped
records or fallback to an older decision. Normal operations remain append-only.
Recovery from malformed history requires separately human-authorized, independently
reviewed manual repair against preserved original bytes, with an appended event
recording date, reason, reference and before/after hashes. There is no automatic
repair, deletion or skip route; this Build authorizes no repair. Only after complete
validation does
`disposition_recorded` use the latest receipt in that task's supersession chain,
including accepted, changes_requested or deferred decisions at slice or task
boundary. Changed or missing candidate, review or evidence sources do not erase
the historical disposition: show `drift: true` and specific warning reasons.
This satisfies scheduling only and supplies no fresh technical proof.

`accepted_task` requires the latest receipt to be v2 and accepted at task boundary,
with no remaining in-scope obligations and all current candidate/review/evidence
bindings matching. A newer changes_requested or deferred decision cannot fall
back to an older accepted record. Slice acceptance cannot close a task. Retain
one explicit closure operation, its current-byte checks and evidence-label rule.

### Honest review binding and append-only receipts

Propose receipt schema v2 for new writes. The full candidate SHA-256 must appear
as a literal 64-hex token in a selected public Markdown heading section; a
whole-file review reference or any review reference into ACCEPTANCE_HISTORY
refuses. Bounded history sections remain permitted as evidence references.
Match case-insensitively, with neither
adjacent character hexadecimal. Bind and check the section's actual bytes;
remove the request-to-itself coverage comparison.
The review reference cannot be a file in the candidate set. Literal presence
proves a recorded digest, not semantic review completeness or reviewer identity.
Builder/reviewer families start blank and require explicit registered values;
existing declared independence rules remain. Neither field authenticates routing.

Preserve all v1 receipts and format text as historical records. Mark v1 review
coverage as legacy rather than silently promoting it to v2 proof. Valid v1
receipts may satisfy only `disposition_recorded`, never `accepted_task` or the
closure operation, even with matching bytes. After Build lands, all new receipt
writes are v2 only; retain bounded v1 parsing for pre-Build history. At the
2026-10-07 read-only check, history contains zero structured receipts. Do not add a v1 writer or auto-import prose
events. UI/CLI summaries explicitly distinguish legacy scheduling evidence from
v2 technical acceptance and closure eligibility. Review agreement on this Design
choice is not implementation acceptance or proof of authenticated human origin.

Refuse a selected history section whose line span includes the append destination,
including an open-ended level-1 section. The newest level-2 receipt section also
extends to the append destination and refuses until a later heading of the same
or higher level bounds it. Report the refusal message
`history reference includes append destination; select an earlier bounded section`.
A bounded earlier section can remain a
reference when unrelated history is appended. Candidate files still exclude
ACCEPTANCE_HISTORY. Later Build appends a dated v2 format/revision event with
reason and reference; never rewrite the old format or previous receipts.
The linked human disposition in ACCEPTANCE_HISTORY is prose, not a fabricated
structured record.

### Stable previews and stale-base refusal

Capture the ROADMAP SHA-256 when dependency edges are loaded. Require that exact
`roadmap_sha256` at preview and apply; refuse stale edge lists rather than merging
them with a newer base. This conservative whole-file binding also refuses on
unrelated ROADMAP edits; retain it for this slice. Apply rechecks inputs and
regenerates the whole preview.

Keep byte identity for a no-op and refuse its write. For a real change, preserve
BOM, newline style and text outside the owned dependency block; use deterministic
compact serialization and one edge per line. Preserve existing edge order and
authored edge key order (`task`, `kind`, `requires`, `condition`, `reason`);
append new edges in request order. Do not sort edge keys or existing edges.
Use top-level order `schema_version`, `assessed_tasks`, `no_prerequisite_reasons`,
`edges`, with sorted reason-map task keys. The first v2 preview explicitly reports
the schema-format change and every legacy assessment transition. Show assessment
transitions, added/removed edges and unchanged holds above the raw diff. The
server recomputes and validates this semantic summary on apply; client text is
not authoritative. Existing cooperative locking limits remain documented.

### Required proof and review boundary

After separate Build authorization, use owned external Crucible fixtures for:

- Empty/unassessed and last-edge removal refusals, explicit reason positive
  controls, reason text restrictions, explicit clear-assessment transitions,
  exact v2 membership/refusal, invalid edges and immutable holds. Exercise the
  first v2 edit of another task while BUILD-12's v1 empty assessment is unresolved;
  require the visible migration summary and no unrequested assessment.
- Actual source-byte changes after a recorded receipt: scheduling remains met
  with drift warnings, technical acceptance refuses; exercise slice decisions,
  changes_requested, deferred and latest supersession, including missing sources.
  A malformed newer receipt or out-of-chain record refuses all readiness rather
  than falling back to an older valid receipt.
- Blank families, missing/wrong/embedded digest, independent reference positives,
  candidate self-review and whole-file review refusal; case-insensitive token
  positives and adjacent-hex negatives. Check v1 preservation/visible legacy
  scheduling, v1 technical/closure refusal and v2-only new writes.
- Level-1 and newest level-2 history append-span refusals, exact refusal message,
  and a stable earlier-section positive control;
  verify every existing history byte remains an identical prefix after append.
- No-op byte identity, one-edge readable diff/semantic summary, BOM/CRLF positives,
  preserved edge/key order, explicit first-format-change summary, stale
  load/preview/apply refusal with zero writes and tampered summary refusal.
- `eligible_with_holds` selection for disposition without closure, evidence
  upgrade or held-action dispatch; UI and CLI exercise the same contracts.

Independent review must check these fixtures discriminate the current defects,
not merely mirror the implementation. No real decision is written by fixtures.
BUILD-12 remains on HOLD; R1-R10 remain unreconciled. This Design does not accept
Slice B, certify missing review findings closed or authorize any held action.

## Slice B receipt and dependency correction implementation

The human authorized Build on 2026-10-07 against reviewed Design digest
`e935fb4e9b3a456846d661282006fbd7eee01c06d992ea59e6e4f7a8085eb764`, including
the three low corrections and owned external fixtures. This section describes
an unaccepted implementation candidate. Independent implementation review and
human disposition remain pending; whole BUILD-12 stays on HOLD. Original Slice A
R1-R10 remain unreconciled. No task acceptance, closure or landing is recorded.

The shared reader/writer now reads dependency v1/v2, writes v2 only, and validates
exact assessment membership. Empty intent is explicit and reason-bearing;
clear-assessment is an explicit reviewed transition for an edge-free task. V1
empty assessments read as unassessed with warnings. A later authorized first v2
write reports every migration, including the unresolved BUILD-12 assessment.
The live ROADMAP block remains byte-identical v1; no migration or hold-edge apply
was performed by this Build. ROADMAP stays the sole queue.

Receipts read v1/v2 and write v2. Scheduling retains valid historical dispositions
with visible drift; technical acceptance and closure require matching v2 task
acceptance. Unresolved dependencies or authorization holds prevent closure even
when the receipt matches. Malformed history never falls back. Review requires
an independent public heading containing the literal digest and cannot reference
history. Evidence may reference bounded earlier history sections; newest sections
that span the append point refuse. Families start blank. These checks establish
recorded declarations and byte bindings, not authenticated approval or semantic
review completeness. Malformed-history repair remains separately authorized.

Dependency previews bind the whole loaded ROADMAP hash and show assessment,
reason, migration and edge changes, plus retained holds, before the compact diff.
Existing edge/key order and BOM/newlines are preserved. Apply recomputes the
summary and refuses tampering or stale inputs. UI and CLI share these operations;
Tools routes dependency editing to its existing panel. New UI controls expose
no-prerequisite reason and explicit clear intent, with per-record notes retained.
No new panel, queue, database, watcher or runtime dispatcher is added.

Twelve new Crucible-only fixture methods cover these behaviors in the existing
decision/editor suites. TESTING owns the execution record and limits; catalog
changes declare these fixtures without running any held writing generator.
Kernel/Pact, L2 helper/tests and Kernel proof declarations remain preserved.
Slice C, test-suite separation, hooks and activity display remain separate.
