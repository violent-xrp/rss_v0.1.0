# RSS Testing Guide

_Licensed under AGPLv3; see `../LICENSE/LICENSE_INDEX.md`._

This file preserves test-layout and runner details that used to live in `ROADMAP.md`.

## Canonical Runner

Use:

```bash
python tests/test_all.py
```

Current expected final line:

```text
RSS v0.1.0 - 178 test functions, 1820 assertions passed, 0 failed
```

This custom runner is the local source of truth for the current Windows environment.

## Optional Checks

Public hygiene wrapper:

```bash
python docs/check_public_hygiene.py
```

This runs baseline sync in check mode, including public docs and the GitHub Pages proof block, then the contact/license-header check, reverse Pact-code map freshness check, generated Project Status freshness check, and external provenance/name hygiene scan with intentional fixture allowlists.

`docs/build_project_status.py --check` is a strict standalone clean-tree check. The hygiene wrapper calls `--assume-gates-passed` only after the baseline and reverse-map gates have already passed, avoiding a duplicate acceptance/coverage run.

Coverage:

```bash
python run_coverage.py
```

Claim matrix:

```bash
python docs/build_claim_matrix.py
```

Reverse Pact-code map:

```bash
python docs/build_pact_code_map.py
python docs/build_pact_code_map.py --check
```

Pact canon export dry-run:

```bash
PYTHONPATH=src python -m rss.audit.pact_canon_export --section 3 --db path/to/rss.db
```

Writes require `--write --t0-command`; first-canon writes without a sealed `old_hash` also require an explicit `--expected-file-hash`. Section 0 is refused by this common exporter.

Baseline sync:

```bash
python docs/sync_baseline.py
python docs/sync_baseline.py --check
python docs/sync_baseline.py --check --require-clean
```

Use a disposable checkout with no runtime database. Both commands refuse
existing rss.db, rss.db-wal or rss.db-shm entries before starting tests.
The coverage command ignores inherited and repository coverage settings.
It accepts only full options. Use --html to retain the report and data in a
new temporary directory. Each retained directory occupies space until removed.
The launcher prints its location. It leaves existing checkout reports alone.

Baseline sync now requires clean acceptance even without --require-clean.
That flag remains valid for compatibility. Exit 2 blocks writes and freshness
checks when acceptance fails or proof is unavailable. With --json, inspect
blocked_by_require_clean, acceptance_unavailable or coverage_unavailable.
Exit 1 reports stale checks or orphan claims. Exit 0 means sync succeeded.

By default, `sync_baseline.py` requires `run_coverage.py` to emit a parseable `TOTAL` line. Use `--no-cov` only for an explicit local skip, not as a release-gate substitute.

Public contact/license-header hygiene:

```bash
python docs/check_contact_surface.py
```

This verifies the public contact email, commercial-license contact file, issue security contact, and code/test license headers stay aligned.

Demo artifact proof:

```bash
python examples/demo_suite.py --offline --artifacts demo_artifacts
```

`pytest` parity:

```bash
python -m pytest -q tests/test_all.py
```

`pytest` is optional and may not be installed in the active Python environment.

## Future Cross-OS Proof

The current canonical runner is the local source of truth for the Windows development environment. RSS should remain OS-neutral as a Python governance kernel, but portability is a proof surface, not an assumption.

Future cross-OS gates should start with Linux CI before any public portability claim expands. The first Linux gate should run:

```bash
python tests/test_all.py
python docs/check_public_hygiene.py
python docs/build_pact_code_map.py --check
git diff --check
```

Cross-OS review should pay special attention to path normalization, CRLF/LF handling, Genesis/hash-sensitive newline behavior, SQLite WAL and file-locking behavior, temp-file replacement semantics, subprocess behavior, and terminal/Unicode encoding.

Android is an adapter/action-surface testbed, not a core kernel port. macOS proof can follow after Windows and Linux are stable.

## Test Layout

`tests/test_all.py` remains the single acceptance surface and gives one truthful verdict.

Proof bodies live in smaller domain modules:
- `tests/test_core_runtime.py`
- `tests/test_governance_seats.py`
- `tests/test_hubs_persistence.py`
- `tests/test_tenant_containers.py`
- `tests/test_audit_trace.py`
- `tests/test_adversarial_scenarios.py`
- `tests/test_demo_reference_pack.py`
- `tests/test_support.py`

The modular split was mechanical and conservative:
- no behavior changes
- no assertion-count drop
- no claim-tag loss
- no claim-matrix regression
- no loss of the direct-run summary line
- no removal of `tests/test_all.py` as the canonical command
- split domain files can also be executed directly for focused local checks

## Maintenance Rules

- Counts may go up freely when proof grows.
- Counts may go down only with explicit explanation.
- Any count drop must be recorded in `docs/roadmap/ACCEPTANCE_HISTORY.md`.
- Claim tags should stay beside the proof bodies.
- Regenerate `docs/claim_matrix.md` after meaningful claim/test changes.
- Run `python docs/sync_baseline.py` after changes that affect counts, coverage, claim traceability, source-module count, or the public proof block.
- Do not bury count-history logic inside the test runner itself.

## Future Cleanup

Future cleanup can happen locally inside split files:
- helper factories for temp DB/runtime setup
- fewer repeated setup/teardown blocks where `_cleanup_db` is not enough
- tighter grouping inside individual domain files as Phase G proof grows
- removal of stale rapid-iteration wording

Success condition remains: after future test maintenance, the canonical command must preserve the current counts unless new proof is intentionally added in the same pass and recorded in the acceptance history.
