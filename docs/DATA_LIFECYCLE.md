# Data Lifecycle — Sigil Kernel Runtime State and Evidence

_Licensed under AGPLv3; see `../LICENSE/LICENSE_INDEX.md`._

This document owns the lifecycle of the data the kernel writes at runtime: what
is stored, where it lives, what the code guarantees about it today, and which
parts have no rule yet. It does not restate Pact law (`../pact/`), threat
boundaries ([THREAT_MODEL.md](../THREAT_MODEL.md)), or proof numbers
([TESTING.md](TESTING.md)). Where this document describes current behavior, the
behavior is cited to code. Where it describes an absent rule, it says so
plainly rather than implying a guarantee.

## What the kernel stores

Runtime state is a single SQLite database. The default path is `rss.db`,
relative to the working directory, from `RSSConfig.db_path`. Nothing in the
kernel chooses a directory for the operator: whoever starts the runtime decides
where that file lives.

`Persistence` configures the connection with `journal_mode=WAL` and
`foreign_keys=ON`, and creates eleven tables:

| Table | Holds |
| --- | --- |
| `trace_events` | the append-only, hash-chained audit record |
| `hub_entries` | hub content and its metadata, including purge state |
| `containers`, `container_hub_entries` | tenant containers and their entries |
| `sealed_terms`, `synonyms`, `disallowed_terms` | meaning-law vocabulary state |
| `consents` | recorded consent records |
| `system_state` | keyed runtime state, including Safe-Stop |
| `amendment_proposals`, `amendment_records` | amendment lifecycle |

Schema version is read and written through `get_schema_version` /
`set_schema_version`, and two in-place upgrades exist for existing installs
(`_migrate_hub_entries`, `_migrate_trace_events`).

Everything else the system produces — exported TRACE artifacts, demo output,
coverage data, gate logs — is derived. It can be regenerated or re-exported
from the database or from a suite run, and none of it is a source of truth.

## What is guaranteed today

These are properties the code actually enforces, not intentions.

- **The audit record is append-only.** `audit/log.py` states it in its own
  docstring: no delete method exists. Events are hash-chained.
- **History is never rewritten across a chain-hash version change.**
  `audit/migrate.py` records the v1 to v2 policy: historical v1 events are not
  recomputed or rewritten, per §6.3.6 and §6.8.1.
- **Destruction is governed, not incidental.** Sovereign Hard Purge (§4.4.5)
  destroys content while preserving metadata, logs a `HARD_PURGE` event, and
  persists the purged entry. Container Archive (§5.2.2) tombstones a container,
  keeps its data readable for audit, and performs no automatic purge.
- **Evidence can leave the database.** `audit/export.py` exports TRACE as JSON
  or text, including directly from a database file.
- **Evidence can be verified cold.** `audit/verify.py` opens a database
  read-only, asserts the TRACE schema, checks chain links, recomputes v2
  envelopes, and reports statistics — without the writing process.
- **Safe-Stop state survives a restart.** It is persisted in `system_state` and
  read back on recovery.
- **Development tooling refuses to run over live data.** The coverage launcher
  and the baseline wrapper refuse when repository-root `rss.db`, `rss.db-shm`
  or `rss.db-wal` exist. This is a guard against a developer command destroying
  operator data. It is not a concurrent-writer lock, and it does not apply to
  direct acceptance runs.

## What has no rule yet

This is the open gap. None of the following exists today, and none should be
described to a reader as if it does.

- **No retention or rotation policy.** `trace_events` grows without bound.
  Nothing ages out, caps, samples or rolls over. Growth has never been measured
  against a realistic operating period.
- **No compaction story.** WAL mode is set; nothing checkpoints deliberately,
  vacuums, or bounds file size.
- **No backup or restore procedure.** There is no documented copy cadence, no
  restore drill, and no proof that a restored database passes cold
  verification.
- **No operator answer for loss or corruption.** If the file is deleted,
  truncated, or partially written, the documented recovery path is silence.
  Cold verification can detect a broken chain; nothing says what to do next.
- **No separation between demonstration and operating data** beyond choosing a
  different path. Nothing prevents a demo run from writing into an operating
  database.
- **No archival export cadence.** Export exists as a capability, not as a
  scheduled or required act.
- **No stated readability horizon for v1 chain events.** The policy says they
  are never rewritten; it does not say how long tooling will keep reading them.

## Interim operator rules

Until a reviewed slice implements the missing policy, these rules cost nothing
and prevent the failures above from becoming permanent.

1. One database per lane. Do not point a demonstration run at an operating
   database.
2. Demonstration and test runs use a temporary path, not the repository root.
3. Never delete `rss.db`, `rss.db-shm` or `rss.db-wal` to make a gate run. The
   gate is refusing on purpose; move the data or change the working directory.
4. Before any schema-version change, take a file-level copy of the database and
   its `-shm`/`-wal` siblings while the runtime is stopped.
5. After copying, run cold verification against the copy. A copy that does not
   verify is not a backup.
6. Keep exported TRACE artifacts out of version control. They are derived
   evidence and can be re-exported.

These are operating practice, not enforced behavior. Nothing in the kernel
checks them.

## What would close the gap

Listed as future work, not as current capability. Each item is a candidate
slice, in the order that earns the most safety per unit of work.

1. **A restore drill with a proof.** Copy a database, restore it, cold-verify
   it, and register the test. This converts "we could restore" into evidence.
2. **A growth measurement.** Record database size and `trace_events` count over
   a known workload, so a retention decision has numbers behind it.
3. **A retention decision.** §6.8.1 forbids rewriting history, so the real
   choice is between keeping everything and exporting-then-detaching older
   ranges under an explicit governance act. That decision belongs to T-0, and
   it needs the measurement above first.
4. **An operator runbook** for loss, corruption and migration, owned here and
   linked from the threat boundaries.

## Ownership

- Pact law and section numbering stay in `../pact/`.
- Threat boundaries and non-goals stay in [THREAT_MODEL.md](../THREAT_MODEL.md).
- Proof commands and gate discipline stay in [TESTING.md](TESTING.md).
- The lifecycle of documents, as opposed to runtime data, is owned by
  [DOCUMENT_LIFECYCLE.md](DOCUMENT_LIFECYCLE.md).
