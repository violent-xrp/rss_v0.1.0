# Document Lifecycle — Classes, Archive Rule, Slice Sweep

_Licensed under AGPLv3; see `../LICENSE/LICENSE_INDEX.md`._

This document owns when a tracked document is current, when it becomes
historical, where historical material goes, and what closing a slice must do to
the documentation set. It does not decide which document owns which claim —
that stays with [PROJECT_CONTROL_SURFACE.md](PROJECT_CONTROL_SURFACE.md) — and
it does not own generated surfaces, whose authority is their generator.

The problem it addresses is not file count. It is that documents with three
different lifecycles are being kept in one place, so a reader cannot tell the
live rule from the receipt that proved it.

## Four classes

| Class | Examples | Lifecycle |
| --- | --- | --- |
| **Canon** | `../pact/`, `../README.md`, `../THREAT_MODEL.md`, `../LICENSE/` | Stable. Changes only under explicit authorization for that change. |
| **Current surface** | [TESTING.md](TESTING.md), [SIGIL_CRUCIBLE.md](SIGIL_CRUCIBLE.md), [PROJECT_CONTROL_SURFACE.md](PROJECT_CONTROL_SURFACE.md), [BUILD_DISCIPLINE.md](BUILD_DISCIPLINE.md), `../ROADMAP.md` | Describes what is true now. Edited in place as behavior changes. |
| **Dated evidence** | [ACCEPTANCE_HISTORY.md](roadmap/ACCEPTANCE_HISTORY.md), [PHASE_LEDGER.md](roadmap/PHASE_LEDGER.md), dated blocks inside current surfaces | Append-only. Immutable once written. |
| **Generated** | `claim_matrix.md`, `pact_code_map.md`, `PROJECT_STATUS.md` | Rewritten only by the owning generator, never by hand. |

A current surface that accumulates dated evidence stops being a current
surface. That is the drift this document exists to stop.

## Measured baseline

Measured 2026-09-20 against the working tree, with the generator relocation
still uncommitted. These figures are an inventory, not a synced proof number:
re-measure rather than cite.

| Measure | Value |
| --- | --- |
| Tracked files | 131 |
| Tracked Markdown | 52 files, 16,226 lines |
| Tracked Python | 70 files, 32,087 lines |

The five largest documents, by line count: `SIGIL_CRUCIBLE.md` (1,831) and
`TESTING.md` (1,536), both current surfaces carrying dated evidence inline;
`ACCEPTANCE_HISTORY.md` (1,516), append-only by design; then `pact_code_map.md`
(1,092) and `claim_matrix.md` (693), both generated.

So the two largest current surfaces are large because they hold receipts, and
the largest ledger has no split rule. Both are addressed below.

## The archive rule

1. **Evidence becomes historical when the slice it records lands.** Until then
   it lives with the work.
2. **On landing, dated blocks move out of current surfaces** into the
   appropriate ledger under `roadmap/`, leaving at most a one-line pointer in
   the surface they came from.
3. **A current surface keeps the live rule, not the proof of it.** "How it
   works now" stays; "what a run produced on a date" moves.
4. **Moving never edits.** The text that moves is copied byte for byte. Fixing
   wording during a move destroys the evidence value of the record.
5. **Ledgers split on a threshold**, not on mood: at roughly 1,500 lines or at
   a phase boundary, whichever comes first. A split produces dated parts plus
   an index entry, and the split itself changes no sentence.
6. **Historical bytes are never rewritten when code moves**, including link
   targets inside the record. Routing metadata retains the original relative-link
   base; a derived view may resolve those links without changing the payload.
   For links in unmoved historical records to moved targets, retain the old
   file/heading/anchor route with a pointer. Only current, non-historical
   navigation text may be rewritten. A move must preserve both link cases.
7. **Generated files are never hand-edited**, including during an archive pass.
   If a generated file is stale, run its writer under Build authority.

## Sweep at slice close

Before a slice is considered landed, four checks:

1. **Evidence placed.** Dated blocks the slice produced are in a ledger, not in
   a current surface.
2. **Surfaces current.** Every current surface the slice touched describes
   present behavior, with no leftover future tense and no stale command.
3. **Links resolve.** Every link to a file the slice moved resolves, including
   relative links that carry no directory prefix.
4. **Routing updated.** A document that was added, moved or retired is
   reflected in [DOCS_INDEX.md](DOCS_INDEX.md) and, if it owns a claim type, in
   the control surface.

## What this does not authorize

- Deleting evidence. Archiving moves material; it never removes it.
- Rewriting a landed receipt, including to correct its wording or a path.
- Hand-editing a generated file.
- Touching another lane's uncommitted work to tidy a document.

## Known deferral

The dated evidence currently inlined in [SIGIL_CRUCIBLE.md](SIGIL_CRUCIBLE.md)
and [TESTING.md](TESTING.md) has not been extracted. That extraction is a
separate reviewed slice, and it waits until the pending generator relocation
lands, so that the relocation's own diff stays reviewable. This document
supplies the rule the extraction will follow; it does not perform it.

The lifecycle of runtime data, as opposed to documents, is owned by
[DATA_LIFECYCLE.md](DATA_LIFECYCLE.md).

## Read-only maintenance candidate

The current candidate provides audit, exact extraction planning and plan freshness
verification through the [manual tools](TESTING.md#sigil-crucible-document-maintenance).
It performs no moves, history rotation, semantic consolidation or hook activation.
Size and dated headings are review hints, not eligibility. A proposed plan is not
approval. The generator-relocation landing prerequisite above remains required.

First plans are limited to leaf prose sections in SIGIL_CRUCIBLE or TESTING.
All ACCEPTANCE_HISTORY bytes are excluded as extraction sources. Any section
referenced by any receipt, including legacy/superseded records, and whole files in
pending candidate bindings remain protected. Malformed history or an incomplete
pending-binding inventory refuses eligibility. Completeness and landed-reference
declarations are caller attestations, not authenticated or semantic verification.
The pending Slice B observation protects the main owner files; a blocked plan is
expected until its disposition and an explicitly complete inventory permit otherwise.

Destinations derive from the exact payload SHA-256, before the full plan digest.
Existing destinations refuse; recovery/apply are unavailable. Historical-text
indexing and receipt-reader rotation need their separately reviewed slices before
any archival apply. Existing threshold rules do not implement ledger splitting.
