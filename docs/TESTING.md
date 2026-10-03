# Sigil Crucible — Testing Guide

_Licensed under AGPLv3; see `../LICENSE/LICENSE_INDEX.md`._

This file preserves test-layout and runner details that used to live in `ROADMAP.md`.

**Data ownership:** the reviewed BUILD-01 implementation refuses existing
repository-root `rss.db` and sidecar entries before coverage or baseline child
commands. It never removes them to run a proof. Preserve runtime data and use a
data-free checkout. This is a bounded preflight, not a filesystem sandbox;
direct acceptance and test-created temporary files still require care.

## Canonical Runner

Acceptance requires Git on PATH and a writable external TEMP directory outside
the checkout. The registered source-boundary proof reads the Git index and
creates an owned temporary Git repository; missing prerequisites fail the run.
The baseline synchronizer, full public hygiene gate and normal Project Status
generation additionally require Windows for the E2 Job Object helper. This
restriction does not make the direct canonical acceptance command Windows-only.

Use:

```bash
python tests/test_all.py
```

Current expected final line:

<!-- BEGIN GENERATED: baseline · owner sync_baseline.py · do not edit by hand -->
```text
RSS v0.1.0 - 184 test functions, 3073 assertions passed, 0 failed
```
<!-- END GENERATED -->

This custom runner is the local source of truth for the current Windows environment.

### Deterministic adapter proof

The registered `test_llm` proof supplies controlled HTTP responses at
`urllib.request.urlopen`. It exercises successful generation, cached availability,
unavailable service, timeouts, malformed JSON, and governed fallback on every run.
Prompt and request assertions inspect the serialized request, not source text.
No running model service is needed for canonical acceptance or coverage.

The canonical runner also blocks unexpected `urllib.request.OpenerDirector.open`
calls below those response fixtures. It records attempts and exits nonzero even
when adapter fallback catches the transport error. This is a bounded test guard
for the adapter's HTTP stack, not a network sandbox for arbitrary libraries or
subprocesses. A registered probe verifies both the swallowed error and the
runner's nonzero verdict. Split-module and optional `pytest` runs retain the
response fixtures but do not enable this suite-wide guard.

Focused proof with the same guard:

```bash
python -c "import sys; sys.path.insert(0, 'tests'); from test_support import run_tests; from test_core_runtime import test_llm; run_tests('Deterministic adapter proof', [test_llm], forbid_http=True)"
```

Optional live integration remains separate from repeatable proof:

```bash
python examples/demo_suite.py --live-llm
```

That command can contact the configured model service and vary with its state;
it is not the acceptance or coverage baseline. Use `--offline` for a controlled
demo, and inspect the report before interpreting fallback as live-model success.

### Broker claim-time revalidation proof

The registered `test_action_plane_claim_revalidation` changes payload, current
consent, tool policy, RUNE restrictions, and time after authorization. Controls
preserve valid tenant/global consent precedence. Retries and a failed refusal
receipt must leave the new governance-refusal paths unspent and cold-valid;
claiming must not issue another lease or charge CYCLE again. Time is controlled
without sleeps, and no external action or model service is executed.

```bash
python -c "import sys; sys.path.insert(0, 'tests'); from test_support import run_tests; from test_action_plane import test_action_plane_claim_revalidation; run_tests('Broker claim revalidation', [test_action_plane_claim_revalidation], forbid_http=True)"
```

The proof does not cover atomic concurrent mutation or claim-success persistence
coupling. The separate lifecycle proof below covers the subsequent bounded fix;
`ACTION_PLANE.md` owns the remaining limits.

### Broker claim/result lifecycle proof

The registered `test_action_plane_claim_lifecycle` distinguishes observed expiry
from a successful claim and exercises claim-receipt failure ordering. It uses
controlled time, real disposable SQLite stores, and targeted persistence faults:
before-write failure, confirmed commit-then-error, and unconfirmable outcomes.
Claims remain unpublished during receipt persistence. Known outcomes compare
ordered hot/durable TRACE hashes; unknown outcomes instead assert refusal and
the existing audit latch/recovery fence without pretending both views agree.
Fixtures own one temporary directory each and close runtimes in `finally`.

```bash
python -B -c "import sys; sys.path.insert(0, 'tests'); from test_support import run_tests; from test_action_plane import test_action_plane_claim_lifecycle; sys.exit(run_tests('Broker claim lifecycle', [test_action_plane_claim_lifecycle], forbid_http=True))"
```

The proof also checks expiry-boundary/retry behavior, refused result imports,
single-use successful imports after lease expiry, no extra lease/CYCLE charge,
and the absence of restart-restored broker authority. No model service or real
side effect is used. This is not concurrent/reentrant serialization, crash
atomicity, durable leases, or a result-storage transaction.

## Optional Checks

Public hygiene wrapper:

```bash
python tools/crucible/check_public_hygiene.py
```

This runs baseline sync in check mode, including public docs and the GitHub Pages proof block, then the contact/license-header check, claim fidelity floor, reverse Pact-code map freshness check, generated Project Status freshness check, tracked Pact-reference resolver, external provenance/name hygiene scan, and workflow-callsign leak scan with intentional fixture allowlists.

The provenance and callsign scans include the declared root agent entrypoint files
even before their first commit. Protocol-required loader filenames are checked
through an explicit path allowlist; their contents receive the same scans as
other public files.

`tools/crucible/build_project_status.py --check` reruns baseline and reverse-map checks
before comparing the generated page; it is not a Git-clean-tree check. The
hygiene wrapper uses `--check --assume-gates-passed` to avoid duplicate proof
runs. It still executes that step if an earlier step failed; only the wrapper's
final aggregate verdict accounts for those failures. Assumed-green output alone
is not fresh proof. See the [command inventory](#build-03-command-and-effect-inventory)
for mode-specific effects and exit-status limits.

Coverage:

```bash
python run_coverage.py
```

The launcher uses one unique owned system-temp directory for coverage data and
configuration. The default report is printed, then that directory is removed;
an existing repository `.coverage` is **not refreshed** and must not be read as
the latest measurement. Existing `htmlcov/` files are also untouched.
`python run_coverage.py --html` retains the successful run's owned data and HTML
directory and prints both exact paths. Retained reports are explicit output,
not automatically expired; keep or remove that exact directory deliberately.
System Temp is not a durable archive. Inherited `COVERAGE_*` destinations/config
are overridden so they cannot redirect these writes.

Claim matrix:

```bash
python tools/crucible/build_claim_matrix.py
```

Reverse Pact-code map:

```bash
python tools/crucible/build_pact_code_map.py
python tools/crucible/build_pact_code_map.py --check
```

Pact canon export dry-run:

```bash
PYTHONPATH=src python -m rss.audit.pact_canon_export --section 3 --db path/to/rss.db
```

PowerShell equivalent, using an explicitly selected existing database and the
approved interpreter (replace the example path before running):

```powershell
$previousPythonPath = $env:PYTHONPATH
try {
    $env:PYTHONPATH = 'src'
    python -B -m rss.audit.pact_canon_export --section 3 --db 'path/to/rss.db'
    $commandExit = $LASTEXITCODE
} finally {
    $env:PYTHONPATH = $previousPythonPath
}
```

This restores the session's import-path setting; inspect the captured
`$commandExit` and report, not the success of the `finally` block. It is a
documented invocation, not evidence of cross-shell or encoding parity.

Writes require `--write --t0-command`; first-canon writes without a sealed `old_hash` also require an explicit `--expected-file-hash`. Section 0 is refused by this common exporter.

Baseline sync:

```bash
python tools/crucible/sync_baseline.py
python tools/crucible/sync_baseline.py --check
python tools/crucible/sync_baseline.py --check --require-clean
```

By default, `sync_baseline.py` requires `run_coverage.py` to succeed and emit a parseable `TOTAL` line. Use `--no-cov` only for an explicit local skip, not as a release-gate substitute; it does not bypass the runtime-data preflight or acceptance outcome validation. Clean acceptance is mandatory with or without the compatibility flag `--require-clean`.

Public contact/license-header hygiene:

```bash
python tools/crucible/check_contact_surface.py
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
python tools/crucible/check_public_hygiene.py
python tools/crucible/build_pact_code_map.py --check
git diff --check
```

Cross-OS review should pay special attention to path normalization, CRLF/LF handling, Genesis/hash-sensitive newline behavior, SQLite WAL and file-locking behavior, temp-file replacement semantics, subprocess behavior, and terminal/Unicode encoding.

Android is an adapter/action-surface testbed, not a core kernel port. macOS proof can follow after Windows and Linux are stable.

## Test Layout

`tests/test_all.py` remains the single acceptance surface and gives one truthful verdict.

Proof bodies with a direct module runner live in:

- `tests/test_core_runtime.py`
- `tests/test_governance_seats.py`
- `tests/test_hubs_persistence.py`
- `tests/test_tenant_containers.py`
- `tests/test_audit_trace.py`
- `tests/test_action_plane.py`
- `tests/test_adversarial_scenarios.py`
- `tests/test_demo_reference_pack.py`
- `tests/integration/test_llm_guard.py` (explicit guarded integration runner)

Additional proof bodies are imported and registered by `tests/test_all.py`:

- `tests/test_audit_pact_canon_export.py`
- `tests/test_cli.py`
- `tests/test_docs_tooling.py`

Those three have no `__main__` runner: directly executing their files does not
run their proofs. Use canonical registration, a deliberately selected focused
import, or optional pytest collection. The independent `tests/proof_support.py`
owns counters, runner/HTTP-guard helpers and Windows stream setup.
`tests/test_support.py` re-exports those functions for kernel-facing tests and
retains kernel imports and cleanup. Neither helper is a proof-body module.

DOCS-04 S1 harness boundary (2026-09-18): `tests/proof_support.py` remains Kernel-free (no `rss.*` imports; enforced by static AST proof in `tests/crucible/test_proof_support.py`). Tooling proofs such as `tests/test_docs_tooling.py` import runners only from `proof_support`. `tests/test_support.py` stays the facade for Kernel-dependent fixtures, including proofs of operator services that need those objects; its imports do not determine a proof's subject. Discriminating proofs fail if tooling import pulls Kernel. Historical 181/3013 counts remain comparison-only; report newly measured totals with reconciliation.

`tests/conftest.py` is pytest's automatic import-path shim, not a standalone
runner and not loaded by the direct canonical command.

The standalone harness and coverage-launcher suites now live under
tests/crucible/ as test_proof_support.py and test_run_coverage.py. They remain
outside canonical registration. Run them directly, or use focused unittest
discovery with -s tests/crucible and the exact suite filename as -p. Neither
default recursive discovery nor a tests.crucible module invocation is claimed.
The former docs/ script routes have been removed without shims.

The earlier modular split was mechanical and conservative:

- no behavior changes
- no assertion-count drop
- no claim-tag loss
- no claim-matrix regression
- no loss of the direct-run summary line
- no removal of `tests/test_all.py` as the canonical command
- the eight direct-run modules listed above retain focused local checks;
  these do not enable the canonical runner's suite-wide HTTP guard

## 2026-09-18 DOCS-04 S2 Demo Extraction Boundary

**DOCS-04 S2 demo extraction (2026-09-18).** `reference_pack` moved to `src/rss_demo/reference_pack.py`. Thin `src/main.py` demo commands import `rss_demo` explicitly. Discriminating proof: a fresh child installs an `rss_demo` import-refusal positive control, imports `rss.core.runtime`, walks importable `rss.*` modules (asserting a real modules-walked count), and asserts no `rss_demo*` loaded and `rss.reference_pack` is absent.

**Claim limit (optional imports):** the Kernel-no-demo proof covers hard imports during the Kernel/`rss.*` walk. Soft/optional patterns such as `try: import rss_demo except ImportError` are outside this proof's claim and are not treated as covered by the hard-import refusal control.

## Maintenance Rules

- Counts may go up freely when proof grows.
- Counts may go down only with explicit explanation.
- Any count drop must be recorded in `docs/roadmap/ACCEPTANCE_HISTORY.md`.
- Claim tags should stay beside the proof bodies.
- Regenerate `docs/claim_matrix.md` after meaningful claim/test changes.
- Run `python tools/crucible/sync_baseline.py` after changes that affect counts, coverage, claim traceability, source-module count, or the public proof block.
- Do not bury count-history logic inside the test runner itself.

## Build-System Findings

Recorded from the 2026-09-09 read-only hygiene review; original findings remain
below, with subsequent dispositions in their named sections. [ROADMAP's Current Build Thread](../ROADMAP.md#current-build-thread)
owns scheduling and disposition; this section owns technical detail and closure proof.
The BUILD-04 implementation below follows the subsequent archive-history finding;
its focused proof is separate from kernel acceptance. Independent review passed
and the human controller authorized its bounded checkpoint.

- **BUILD-01 — data ownership and exit status (original finding):** `run_coverage.py` previously unconditionally
  unlinked `.coverage`, `rss.db`, and SQLite sidecars before testing, while
  `src/rss/core/config.py` names `rss.db` as the runtime default. A filename is
  not fixture-ownership proof. It also ignored return codes from coverage report
  and HTML generation. A non-writing mock intercepted the unlink targets and
  injected report exit code 23; the launcher returned zero. Closure must prove
  an existing runtime database is unchanged, only run-owned output is touched,
  and every failed child command propagates without false success wording.
- **BUILD-02 — cleanup lifecycle:** `_cleanup_db` in `tests/test_support.py`
  and the duplicate demo helper silently give up after retries; the OS-cleanup
  assumption is not arranged by either helper. Some JSON export deletion in
  `tests/test_adversarial_scenarios.py` sits inside the `try` body rather than
  being guaranteed in `finally`; an exception can skip it. Several directory
  fixtures use `ignore_errors=True`. Use owned, unique fixture locations, close
  handles on failure paths, and report unresolved cleanup without masking the
  original test failure. Prove success, raised-error, and cleanup-failure paths.
  Retention applies to regenerable output, not indiscriminately to recovery or
  review evidence. Atomic-replacement temporary files may need to remain beside
  their destination; shared policy does not require one universal directory.
- **BUILD-03 — shell and scan boundaries:** checked-in RSS gates are Python;
  do not rewrite them merely to select PowerShell 7 for Windows launchers.
  Bash-style `PYTHONPATH=src ...` examples need a labelled PowerShell equivalent,
  and Unicode output must be tested at the Python process boundary. The original
  claim/reverse-map discovery used live directory walks; the candidate below
  narrows those two supported generator paths. Other scanners retain distinct
  selection rules. Keep scratch outside source/Pact roots; ignored files are
  not automatically excluded from every scanner or cleaned from disk.

Helper-factory consolidation, repeated teardown, grouping, and stale test wording
from the former Future Cleanup list remain candidates under BUILD-02. Any future
test-count change needs an explicit acceptance-history explanation. The original
finding-only review changed no tests, runtime behavior, or measured proof numbers.

### BUILD-03 Execution Boundary Design

The documentation-first slice below passed independent static review and the
human controller authorized its local checkpoint; broader execution-boundary
decisions remain pending. Scheduling stays in ROADMAP.
This extends the existing entrypoint review without removing its Python,
shell/encoding, external-launcher
or scan-boundary requirements. It does not authorize changing permissions,
installing an isolation tool, creating schedules or running a new experiment.
Any OS-isolation implementation must receive separately approved scope and, if
it is distinct work, its own task row; it is not a hidden launcher correction.

The proposed design must account for supported commands, experimental examples,
library dependencies and automatic test hooks. Reconcile script paths, module
invocations and compatibility aliases before declaring documentation complete.
For each execution route, identify purpose, invoker, interpreter, working
directory, read/write/delete targets, network and child-process effects,
privilege requirements, outputs, cleanup and recovery expectations.

Separate instruction conventions, tested code safeguards, OS-enforced limits
and unverified assumptions. A project folder, worktree, virtual environment or
passing kernel test does not establish host isolation. The design should start
with one representative workflow, owned synthetic data and explicit failure
cases, including unauthorized paths, interruption and bounded resource/output
use. Building-environment proof and kernel-behavior proof are separate claims.
No isolation design is accepted or claimed implemented by this record.

Live demo modes can contact the configured model service through the adapter;
an entrypoint need not contain a network call directly to cause network effects.
Offline fixture evidence is not a general network restriction. Similarly,
`src/main.py` bootstraps before dispatch, so status/list-style commands cannot be
classified as read-only merely from their names. Its default classification
smoke test is distinct from the canonical acceptance runner.

### BUILD-03 Generator Boundary Candidate

This bounded implementation follows the documentation checkpoint. Independent
cross-family review passed the F1–F8 correction with two Low wording findings.
The human controller authorized their documentation-only correction and then a
local checkpoint of the generator slice; see the
[checkpoint disposition](roadmap/ACCEPTANCE_HISTORY.md#2026-09-14-build-03-generator-boundary-local-checkpoint).
BUILD-03 and host-isolation work remain open. No launcher, account, permission
profile, scheduler or installation is added.

Closure criteria for this slice:

- Both traceability generators select index membership, read working-file
  content, and exclude matching untracked/ignored scratch. Staged additions
  and unstaged edits remain visible; a tracked file is not dropped because an
  ignore rule later matches it. Staged deletion removes membership, while an
  unstaged missing selected file refuses the run.
- Selection refuses a wrong/non-Git root and Git failure. UTF-8 decoding and
  relative-path shape checks apply to every index record before filtering;
  stage, mode and filesystem checks apply only to selected inputs. Those checks
  refuse unresolved stages, non-file index modes, and missing/non-regular or
  linked/reparse selected inputs and ancestors. No filesystem-walk fallback.
  Reference extraction and reverse-map module totals use the same selected set.
- UTF-8 output is established inside both generator CLIs. Controlled child
  tests cover Unicode output and failed input discovery; a separately selected
  PowerShell route must preserve output and native failure status after scoped
  environment restoration. This does not establish every workflow's encoding
  parity or prove Windows PowerShell 5.1 compatibility.
- Account for known RSS launch points through read-only discovery, distinguish
  absent targets from inaccessible/indirect definitions, and migrate nothing
  merely because a newer shell exists. Record the actual shell/interpreter.
- Keep current generated output equivalent, historical receipts intact and
  canonical kernel registrations/counts unchanged. The scoped review PASS does
  not authorize checkpointing or acceptance of all BUILD-03.

`tools/crucible/build_input_scope.py` is the shared non-CLI selector. It uses NUL-delimited
Git index records, removes inherited `GIT_*` variables and disables the Git
fsmonitor setting for its discovery commands. This also removes
`GIT_CONFIG_NOSYSTEM` and `GIT_CONFIG_GLOBAL`: discovery can read host system,
global and repository configuration. Fixture setup commands separately use an
empty global configuration and disable system configuration; that setup does
not isolate selector discovery from host configuration. Bare `git` uses the
platform's process search. On Windows, the parent application's directory, its
current directory and Windows/system directories are searched before PATH; see
the [Windows search order](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw).
A recorded `shutil.which("git")` path is a lookup result, not an observation of
each selector child's executable. The selector does not authenticate source or
exclude tracked generated files by guessing from their names. Adding a new
source/test file requires deliberate index membership before it enters these two generators;
an untracked candidate needs a separately scoped review. This is not authority
to stage files automatically.

On Windows, `GetLongPathNameW` expands the supplied root's 8.3 spelling only for
the comparison with Git's reported top level. Conversion failure refuses the
run. The supplied root and ancestors are checked with `lstat` first, and returned
input paths retain that supplied spelling. The correction does not add drive
alias equivalence. Supported generator CLIs already resolve their script path
before passing a root to the selector; ancestor refusal therefore covers the
path supplied to the selector, not an earlier launcher spelling.

The reverse-map low-level directory parsers retain their non-Git fixture API;
only `build()` and the supported CLI apply the selector. No sandbox, concurrent
writer lock, hard-link isolation, output-destination containment, or protection
against arbitrary imported code is established. A file can change after the
preflight; existing default output paths and writing modes are not hardened here.

The generator checkpoint left resolver/hygiene input-selection exceptions open.
The [same-checkout input candidate](#build-03-bounded-remainder-proposal) below
now addresses those exceptions after the compatibility decision. Review and
checkpoint status are maintained in [Sigil Crucible](SIGIL_CRUCIBLE.md) and
[ROADMAP](../ROADMAP.md). Other Git consumers are not claimed to use this
selector; broader execution boundaries remain open under BUILD-03.

Bounded launcher discovery found no tracked shell/IDE launcher configuration,
no configuration at the checked local IDE locations, and only sample Git hooks.
Visible native service/task definitions had no literal current Roots/Main path
match. Indirect, relative, environment-variable and alias references, global
editor/agent settings, invisible definitions and running-process ownership were
not established. No identified migration target is not proof of no automation.
The observed proof shell is PowerShell Core 7.6.5 supplied by the current tool
environment, not a permanently installed project launcher. No account change,
Windows upgrade, 5.1 removal or new PowerShell installation is required by this
candidate. Exact local paths and query limitations belong in the ignored handoff.

Infrastructure proof (not canonical kernel acceptance):

```powershell
python -B tests/crucible/test_build_inputs.py
```

It creates only owned temporary Git/source fixtures and uses inspected child
commands. Refusal assertions identify missing-file/Git/decoding causes or the
specific path/mode refusal; the nested-root case first proves valid-root
selection. A real selected-file-as-directory case covers non-regular filesystem
input. Windows cases exercise real 8.3 spelling and simulate a different Git
drive spelling without creating a drive alias. Non-Windows platforms skip those
Windows cases; absent distinct 8.3 spelling skips its regression explicitly.
The real symlink case can skip when creation or privilege is unavailable.

The optional shell case requires `RSS_PROOF_POWERSHELL` to name the explicitly
approved existing executable; absent that selection it skips and must not be
reported as shell proof. Set it only in the test process's environment, or restore
its prior value afterward. The proof installs no executable. Record interpreter,
selected shell paths/versions, the Git path returned by `shutil.which` and the
version returned by invoking that looked-up path. Label lookup results separately
from observed selector-child executable identity. Record TEMP/TMP/TMPDIR
spellings and each skip per run.
<!-- BEGIN HISTORICAL: generator-boundary-results · owner TESTING.md · do not synchronize -->
Review's 18-test run failed under a short TEMP
spelling and passed under the same directory's long spelling; the original
builder result omitted TEMP spelling. On 2026-09-14, the corrected suite passed
23 tests with no skips under each spelling, including the selected PowerShell
case. These remain builder results; the independent reviewer reviewed their records without running
the tests. See the
[correction receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-14-build-03-f1-f8-correction-candidate)
and [review and wording disposition](roadmap/ACCEPTANCE_HISTORY.md#2026-09-14-build-03-correction-review-and-wording-disposition)
for versions, probe qualifications and scope. This is separate from canonical
acceptance.
<!-- END HISTORICAL: generator-boundary-results -->
Temporary cleanup failures remain visible; preserve unresolved residue and
report it, never terminate other processes to remove it.

### BUILD-03 Responsibility Classification

[Sigil Crucible](SIGIL_CRUCIBLE.md#build-03-agreements) now owns the five
human-selected BUILD-03 agreements, responsibility vocabulary and static map.
The complete [component inventory](BUILD_COMPONENT_INVENTORY.md) remains the
dated baseline. This heading retains the existing link target; it does not
duplicate that owner's classification rules.

This guide continues to own runnable commands, command effects, execution
evidence and the retained input-selection proposal below. The map is a design
candidate, not acceptance, checkpoint or implementation approval.

The [standalone identity supplement](SIGIL_CRUCIBLE.md#build-03-identity-upkeep--standalone-input-proofs)
accounts for the input candidate's tooling units, harness and 41 test methods.
It owns classification; this guide retains commands and execution evidence.

### BUILD-03 Bounded Remainder Proposal

**Same-checkout input candidate, built 2026-09-15.**
After the responsibility map and documentation checkpoint, the human selected
the same-checkout contract for this bounded code slice. The resolver and both
hygiene scans now use the shared Git-index selector. The generator contract and
canonical kernel registration remain unchanged.

The selected input contract below is implemented in this working candidate;
broader execution design, historical public-wording disposition and full-gate
acceptance remain open. This input contract does not establish a host sandbox or full-gate acceptance.

At the preceding `b78b99d` checkpoint, static source inspection found that the resolver enumerates reference files with
Git plus self-inclusion, obtains Pact headings through `rglob("*.md")`, resolves
caller roots before inspection, and silently skips missing reference files.
Hygiene parses line-delimited Git output and adds three fixed root entrypoint
candidates outside the index. Its `main()` launches acceptance/coverage-related
children, so it is not a suitable fixture-only proof command. Tracked Python/
shell/config caller search found only hygiene's default resolver `--check` call;
this does not establish whether a human uses the external `--pact` option.

#### Selected input contract

| Decision | Candidate contract | Compatibility consequence |
| --- | --- | --- |
| Index membership | Both scans use index membership and working-file bytes. Resolver reference coverage stays broad; hygiene keeps its existing private-prefix exclusions and Markdown scan scope. No directory-walk fallback. | Staged additions and unstaged edits participate; ordinary untracked/ignored scratch does not. Missing selected files refuse the scan instead of disappearing from the result. |
| New entrypoint candidates | Remove automatic inclusion of the resolver and the three declared root entrypoint files. If one of these exact candidate paths exists but is untracked, refuse with a named diagnostic before reading its content. Deliberate staging makes it eligible. | This preserves a visible pre-commit stop for new loaders instead of silently skipping them. No automatic staging and no general untracked-file admission. The fixed existence checks must inspect links/reparse paths without following them. |
| Pact heading inputs | Select tracked Markdown below the approved Pact directory from the same validated index input set. Refuse missing or empty selected Pact input. | An untracked heading can no longer make a tracked reference appear resolved. Heading parsing, content-decoding rules, platform Markdown filename matching and reference classifications keep their current semantics. Empty input means no selected Markdown files; heading content is not newly authenticated. |
| Explicit `--pact` | Support the default `pact/` and an explicitly named, validated subtree below the same checkout root; interpret relative values from `--repo`. Refuse external directories and the checkout root itself. Use the supplied root spelling for containment; no new alias equivalence. | This deliberately narrows today's arbitrary-directory interface and changes relative-path interpretation when launched elsewhere. Retaining external canon support would require a separate source contract; do not silently accept it through a walk. |
| Caller root handling | Validate supplied roots and ancestors before any operation that could hide a link or alias; reuse the selector's documented 8.3 comparison rule and fail-closed errors. | No new drive-alias equivalence or claim of launcher-spelling protection. Distinguish the explicit caller-root checks from any existing default script-root derivation. |

A second documentation decision is needed before public acceptance. Current
BUILD-03 wording in this owner and the review/checkpoint receipts contains
workflow callsigns, while hygiene's scoped Markdown allowlist is empty. Static
comparison predicts findings; no hygiene verdict was reproduced in this pass.
The checkpoint bookkeeping introduced some of those occurrences.

Recommended treatment: retain exact original receipt bytes in the existing
private checkpoint evidence, then obtain explicit approval for role-only wording
in the affected public prose and receipt lines. This would be a narrow exception
to the historical-text preservation rule, with exact before/after attribution
and independent review. Do not broaden the scan allowlist or alter receipt bytes
under the current proposal-only authorization. If that exception is declined,
leave the public-hygiene issue open and return a revised disposition.

#### Candidate scope and bounded proof

Code changes are limited to `tools/crucible/resolve_pact_sections.py`,
`tools/crucible/check_public_hygiene.py`, `tools/crucible/build_input_scope.py` and focused cases in
`tests/crucible/test_build_inputs.py`. The selector adds optional fixed candidates: indexed
candidates participate even if the ordinary predicate excludes them; an existing
untracked candidate is refused using non-following metadata checks. Omitted
candidate arguments preserve the generator contract.

The resolver validates the complete selected reference set and its Pact subtree
before reading scan content. Input failure returns 1; classifications retain
0/2/3/4. In that input slice, `--json` still wrote when supplied with `--check`.
The later [check-only candidate](#build-03-resolver-check-only-contract) supersedes
that flag-combination behavior.
The hygiene scan functions report selection failure as 1; the full wrapper's
child sequence, scan exclusions and allowlists are unchanged. Direct and package
imports share the same helper. Default script-root derivation still resolves
`__file__`; caller-supplied roots are checked by the selector.

Documentation changes cover this owner, BUILD-03's queue row, a new receipt and
one affected source-anchor correction in the dated Crucible map. Its other
bindings, technical tables and registration appendix remain unchanged. The
role-wording exception above still requires separate disposition. No canonical
kernel registration or reported kernel proof-count change was made.

The bounded fixture requirements for this candidate are:

- Correct membership for staged additions/deletions, tracked-but-ignored files,
  dirty working bytes, and untracked source/Pact distractors; an untracked valid
  Pact heading must not resolve an otherwise invalid reference.
- Refusal for the named untracked entrypoint candidates, wrong/nested roots,
  Git errors, malformed or undecodable index names, unresolved/non-file selected
  entries, missing selected files, and selected links/reparse ancestors.
  Positive controls and cause-specific assertions must rule out unrelated errors.
- Correct treatment of spaces/Unicode names and Windows long/8.3 spellings,
  explicit in-checkout Pact directories, empty Pact input and external Pact
  refusal. Retain the existing generator regression cases and record each skip.
- Caller-level propagation: both scans actually use the shared selection result,
  fail before consuming refused content, and report failure rather than an empty
  successful scan. Exercise hygiene scan functions without invoking its full
  wrapper; any resolver child uses only owned fixture roots and no report path.
- A bounded comparison of selected file lists and classifications on synthetic
  fixtures, with every intended difference explained. Preserve existing private,
  provenance-name and callsign scan coverage; do not relax allowlists to pass.
- Exact candidate hashes, before/after Git attribution, runtime and TEMP spellings,
  fixture ownership/retention, and preserved unrelated/protected bytes. Hand the
  candidate through the human for independent review; a PASS still needs human
  checkpoint disposition.

<!-- BEGIN HISTORICAL: input-selection-results · owner TESTING.md · do not synchronize -->
Builder results: **41 standalone infrastructure tests passed under each of the
same owned TEMP directory's long and Windows 8.3 spellings; zero failures,
errors or skips.** The 23 earlier test bodies are preserved; 18 new consumer
tests cover this slice. The actual test process recorded its own temporary
directory. The selected existing PowerShell proof ran in both passes.

The first 40-test attempt had one fixture error: Git refused removal from the
index because the synthetic file's staged and working bytes differed. Its
fixture-only `rm --cached --force` correction preserves the working file, as
asserted. Both subsequent 40-test runs passed. A later static check caught an
unintended Windows `.MD` exclusion; platform filename matching and its regression
produced the final 41-test passes. Earlier logs and tested-source snapshots are
retained. These are builder results, not independent review.
<!-- END HISTORICAL: input-selection-results -->

See the [candidate receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-15-build-03-same-checkout-input-candidate).
No combined hygiene wrapper, canonical acceptance, coverage, baseline
synchronization or generated-document refresh ran. A compatibility dispute or
unexplained preservation change requires a new disposition, not a wider slice.

#### Execution limits and later acceptance

This input-selection candidate leaves broader execution requirements open.
The [resolver check-only candidate](#build-03-resolver-check-only-contract)
addresses the selected first route and its flag conflict. Git executable and
configuration selection, child processes, interruption and output/resource
limits still require later disposition. The input-selection slice itself did
not change the report interface or establish a read-only process.

Keep the existing workstation constraint: no new account, ACL changes, WSL,
installation, interpreter relocation or host redesign. Current path guards
constrain cooperating code's selected inputs; they do not confine arbitrary
Python, imported code or child-process access. No OS-enforced design has been
selected. Human disposition must retain that limitation or select a separately
bounded design; it cannot turn fixture success into host-isolation evidence.
External-launcher discovery gaps remain as recorded in the generator section.

Full-gate acceptance needs a later, explicit run plan after the scoped candidate
is reviewed: name the acceptance, coverage, baseline, hygiene and generator
equivalence evidence required, resolve known public-wording findings, and
preserve run-owned output and existing evidence.
Historical provenance: the [input-candidate receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-15-build-03-same-checkout-input-candidate) records this inherited snapshot. The producing acceptance/coverage runs are not rebound here; their origin remains a disclosed provenance gap, not fresh proof.

<!-- BEGIN HISTORICAL: input-selection-inherited-baseline · owner TESTING.md · do not synchronize -->
The inherited
181 functions / 3013 assertions / 0 failures, 92.7% coverage and 26 modules remain
unremeasured.
<!-- END HISTORICAL: input-selection-inherited-baseline -->
 Review, local checkpoint, full-gate acceptance, Main integration
and release remain separate dispositions. SITE-01, BUILD-05 and other
workstreams retain their existing holds.

### BUILD-03 Resolver Check-Only Contract

**Reviewed check-only slice, 2026-09-16; human-authorized local checkpoint.**
The input-selection and proof-support slices remain locally checkpointed at
`93f17cf`. The human authorized this two-file implementation after independent
static design PASS. The three review findings are addressed below: omit the
non-discriminating interruption case, disclose the exit-code overlap, and extend
the existing standalone identity table. Component: **Sigil Crucible**; task:
**BUILD-03**. No Sigil Kernel code, Pact text, package layout or canonical proof
registration changes in this slice.

#### Selected route and compatibility change

At the checkpoint, `--check` did not prevent a supplied `--json PATH` from
writing a report. The candidate now refuses a syntactically valid combination
in `main`, after module initialization, stream setup and argument parsing,
but **before `sweep`, Git discovery, scan-content reads or report creation**.
It returns **1**, emits no stdout and prints this diagnostic to stderr:
`Resolver options failed: --check cannot be combined with --json`.
The guard uses `args.json is not None`, including an empty supplied value;
flag help describes the conflict.

Ordinary argparse usage errors still exit **2**, which already overlaps the
phantom-only scan result. The new conflict deliberately uses exit **1** instead
of argparse's error path. Input-selection failures also exit 1, distinguished by
`Resolver input failed:` rather than `Resolver options failed:`. Exit codes
alone therefore do not distinguish every error category.

| Invocation | Candidate behavior | Preserved contract |
| --- | --- | --- |
| `--check` without `--json` | Scan and print the existing result; never enter report creation. | Same-checkout selection, classifications, UTF-8 output and scan exit codes 0/2/3/4; input failure remains 1. |
| `--check --json PATH`, in either argument order | Refuse before the scan with exit 1 and the diagnostic above. | Existing and absent output targets remain untouched; even an invalid input root does not change option-conflict precedence. |
| `--json PATH` without `--check` | Continue the existing explicit report-writing mode. | Same report schema, path interpretation, parent creation and classification status; no new output guard is implied. |
| Neither flag | Continue the existing console scan. | No new command, alias or default-mode change. |

A caller that wants a report removes `--check`; a caller that wants check-only
behavior omits `--json`. The tracked hygiene wrapper uses only `--check` and
needs no edit. One existing infrastructure-test call is adjusted below. The
tracked caller search does not establish how external launchers or humans use
the combination.

#### Identities, effects and ownership

All symbols retain their existing `BUILD-03::` identities. The changed resolver
and test anchors, together with unchanged selector and hygiene anchors, bind to
the [current public source hashes](SIGIL_CRUCIBLE.md#standalone-proof-identities-and-subjects).
The 41 existing test definition lines did not shift. Roles, proof subjects,
effects, required authority and observed enforcement follow
[the existing classification rule](SIGIL_CRUCIBLE.md#build-03-c--role-proof-subject-effects-and-authority).

| Unit / source | Role | Proof subject | Effects and targets | Required authority | Observed enforcement |
| --- | --- | --- | --- | --- | --- |
| [resolve_pact_sections.parse_args](../tools/crucible/resolve_pact_sections.py#L354) and [main](../tools/crucible/resolve_pact_sections.py#L364) | tooling | not applicable | process-state, console; delegates scan and report-only writes | Permission for the selected invocation and any requested report write | Early option conflict supplies a program-level report-write boundary for check mode; it does not authenticate the caller. |
| [resolve_pact_sections.sweep](../tools/crucible/resolve_pact_sections.py#L281) | tooling | not applicable | memory, file-read, child-process through the selector | Approved checkout scan | Validated membership and live source reads; unchanged. |
| [build_input_scope.tracked_inputs](../tools/crucible/build_input_scope.py#L90) | tooling | not applicable | file-read, memory, child-process; root/index/path metadata and Git configuration | Approved Git invocation and checkout inspection | Path/stage/mode checks, stripped inherited Git variables, optional locks and fsmonitor disabled; unchanged. |
| [resolve_pact_sections.write_json](../tools/crucible/resolve_pact_sections.py#L336) | tooling | not applicable | file-write: parent directories and requested report | Separate approval for the report destination | Direct write without destination confinement or atomic replacement; unchanged and unreachable through check mode. |
| [test_build_inputs.BuildInputTests.resolver_main](../tests/crucible/test_build_inputs.py#L596) | harness | not applicable | process-state, console; delegates resolver effects | Owned fixture proof scope | Patches argv and captures streams; unchanged. |
| [test_build_inputs.BuildInputTests.test_consumers_refuse_missing_selected_files_with_the_missing_filename](../tests/crucible/test_build_inputs.py#L751) | test | tooling input refusal | owned fixture file-write, file-read, child-process, process-state, console | Approved temporary fixtures and proof children | Retains missing-file cause checks and the report-write tripwire; only the invocation below changes. |

The **one existing test-body edit** removes `"--check", ` from the
[resolver_main call](../tests/crucible/test_build_inputs.py#L767), leaving `--json` and its owned
report target. Every assertion, positive control, named missing-file check and
writer tripwire remains. An option-conflict refusal cannot satisfy the required
missing-file diagnostic. The other 40 existing methods are AST-identical to the
reviewed design base.

#### Footprint and bounded proof

Exactly **two Python paths** change: `tools/crucible/resolve_pact_sections.py` (flag help
and early dispatch check) and `tests/crucible/test_build_inputs.py` (one existing call and
four appended methods). The selector, hygiene wrapper, generators, `tests/` and
kernel package are unchanged. The boundary remains tooling within Sigil Crucible.

The [standalone proof identities table](SIGIL_CRUCIBLE.md#standalone-proof-identities-and-subjects)
is the canonical home for these four additions under
`BUILD-03::test_build_inputs.BuildInputTests.`. It now accounts for **45 methods:
23 retained generator/selector cases, 18 input-consumer additions and 4
check-only additions**. Existing anchors were checked; new rows and current
source hashes are recorded there. Each new role is **test**, with tooling proof
subject, owned-fixture authority and asserted behavior rather than caller
authentication.

| Method suffix | Evidence exercised |
| --- | --- |
| [test_resolver_check_rejects_json_before_scan_or_write](../tests/crucible/test_build_inputs.py#L1013) | Both flag orders, invalid-root precedence and empty JSON values give exact exit/output. Tripwires keep scan and writer uncalled; a valid check-only control succeeds. |
| [test_resolver_check_preserves_verdicts_without_report_effects](../tests/crucible/test_build_inputs.py#L1037) | Real fixture controls preserve statuses 0/2/3/4, summary meanings, default-mode parity and named input failure 1; writer remains uncalled. |
| [test_resolver_json_report_mode_remains_explicit](../tests/crucible/test_build_inputs.py#L1067) | Report-only mode creates the expected JSON schema and absent parent in an owned destination, preserves fixture sentinels and keeps the classification status. |
| [test_resolver_check_conflict_clis_preserve_owned_targets](../tests/crucible/test_build_inputs.py#L1089) | Copied direct and module CLIs agree under Unicode paths and a cp1252 environment. Strict UTF-8 decoding, exact diagnostic with native newline, existing sentinel bytes, absent parent and valid check controls are checked. |

The proposed fifth interruption case was dropped: it would already pass against
the old resolver and did not prove this new boundary. No new interruption,
cancellation or process-tree control is claimed.

<!-- BEGIN HISTORICAL: resolver-check-results · owner TESTING.md · do not synchronize -->
**Builder results:** all **45 methods passed**, with **zero failures, errors or
skips**, under each spelling of the same owned TEMP directory: long and Windows
8.3. These are two runs of one suite, not 90 distinct tests. Each actual test
process recorded its own temporary directory, interpreter and source hashes.
The selected existing PowerShell proof ran in both passes. No installation or
host configuration change was made.

The two refusal regression methods were also run against a retained copy of
the old resolver with the new tests. Both rejected the old behavior: two methods,
14 failing subcases, exit 1, no errors or skips. The first new-suite attempt had
44 successful methods and eight failing subcases in the CLI case because its
expected newline was LF while Windows emitted CRLF. Only that new expectation
changed to the platform newline; all earlier logs and tested bytes are retained.

Proof effects are owned fixture reads/writes, captured console, process-state
patches and copied Python/Git children. The run plan used the existing
interpreter and shell, bound both TEMP spellings and source hashes before each
attempt, and introduced no timeout or process termination. Only the suite's
newly owned temporary fixtures were cleaned; packet evidence remains retained.
These executions remain builder evidence. Independent static implementation
review returned PASS after checking source, records and preservation, without
rerunning the tests; the human accepted the slice and authorized its local
checkpoint.

Documentation changes cover this owner, affected Crucible identities/source
bindings, BUILD-03's queue cells and the private handoff. The
[local checkpoint receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-16-build-03-resolver-check-only-local-checkpoint)
records disposition and the Low disclosure finding: two passages in the earlier
bounded remainder section were also qualified and linked to this contract.
Earlier receipt bytes and the dated inventory remain preserved.
No canonical acceptance, coverage, baseline, combined hygiene, live-checkout
generator equivalence or pytest run occurred. The canonical
181 functions / 3013 assertions / 0 failures, 92.7% coverage and 26 modules
remain inherited; unittest methods are not added to those figures.
<!-- END HISTORICAL: resolver-check-results -->

#### Remaining execution limits and review decision

The guarantee is **no resolver-created report in check mode**. Imports and
stream setup still precede the check; the process is not confined by the host.
Git remains a bare executable selected by platform process search and may read
host configuration; the child has no timeout or captured-output cap. Scan input,
accumulated occurrences and console output are also unbounded. Path validation
does not lock subsequent reads against concurrent replacement. Neither helper
confines arbitrary Python or child-process authority; shell redirection remains
an outer operation with its own approved destination.

Report mode retains unrestricted destination selection, direct-write failure
and partial-output risks. This slice introduces no runtime database, kernel
authority route, account/ACL/WSL change, interpreter relocation or process
management scheme.

Scoped independent implementation review passed; the human accepted the slice
and authorized a local checkpoint with the disclosure finding recorded above.
No further implementation is selected. Historical public wording, broader
execution/resource controls and full-gate acceptance remain open; this checkpoint
closes neither BUILD-03 nor DOCS-04.

### BUILD-03 Claim-Matrix Argument Contract

**Implementation and diagnostic correction independently reviewed PASS; locally checkpointed after human disposition, 2026-09-17.**
The preceding design received independent PASS with two Low findings; the human
authorized this two-file implementation and bounded fixture proofs. The
[resolver check-only checkpoint](roadmap/ACCEPTANCE_HISTORY.md#2026-09-16-build-03-resolver-check-only-local-checkpoint)
remains separate. [ROADMAP](../ROADMAP.md#current-build-thread) owns disposition.

The independent static implementation review found one Low proof-precision
issue: usage-banner tokens could satisfy some refusal diagnostic checks.
The authorized correction compares the final argparse error line exactly and
binds the help test to its owned fixture. Only three argument-test bodies change;
the generator, 49-method inventory, other 46 bodies and all helpers are unchanged.
The reviewer inspected earlier execution records without rerunning tests.
The scoped correction review returned PASS with no findings. The human accepted
both reviewed slices and authorized their
[local checkpoint](roadmap/ACCEPTANCE_HISTORY.md#2026-09-17-build-03-claim-argument-local-checkpoint).

#### Argument boundary and preserved modes

Previously, raw argument membership ignored unsupported options; with valid
inputs, `--help` or `--check` could reach default writing. The
[main entrypoint](../tools/crucible/build_claim_matrix.py#L200) now parses immediately
after UTF-8 stream setup and before its repository-root derivation, selection,
floor checking, selected-source reads, rendering or writing. The parser disables
long-option abbreviation. `RawDescriptionHelpFormatter` preserves the docstring's
indented Usage block. `main()` keeps its no-argument interface.

| Arguments | Result | Generator work after parsing |
| --- | --- | --- |
| No flags | Existing write mode, operational exit 0/1 | Select/check inputs; write the existing matrix destination on success. |
| `--stdout` | Existing Markdown stdout, exit 0/1 | Same selection/floor behavior; no matrix write. |
| `--floor-only` | Existing floor verdict, exit 0/1 | Select/check the floor; no rendering or matrix write. |
| Both supported flags, either order | Floor-only wins, exit 0/1 | Same floor behavior; repeating either boolean remains benign. |
| `-h` or `--help` alone | Help on stdout, empty stderr, `SystemExit(0)` | None. |
| Unsupported option, positional or attached boolean value, without help | Diagnostic/usage on stderr, empty stdout, `SystemExit(2)` | None. |

The existing [floor-first](../tools/crucible/build_claim_matrix.py#L226) and
[stdout](../tools/crucible/build_claim_matrix.py#L247) dispatch order is retained.
Default output still uses the same [direct write](../tools/crucible/build_claim_matrix.py#L252).
Reject `--check`, `--std`, `--flo`, `--stdout=value` and
`--floor-only=value`, including invalid arguments mixed with a supported mode.

**Design finding L1:** on the recorded Python 3.13.13 interpreter, bare `--`,
`-- tailtoken` and `-- --stdout` are usage errors, exit 2 before generator work.
They do not select default write mode. Standard help precedence remains:
`--unknown --help` exits 0, but `--stdout=value --help` exits 2.
Existing operational 0/1 results keep their meaning; usage errors add exit 2.

Imports, module-level path resolution, import-path adjustment, regex setup and
UTF-8 stream configuration precede parsing. This is an argument-dispatch
boundary, not a process without filesystem effects, caller authentication or
host confinement. No `--check` freshness mode is introduced.

#### Compatibility and identified proof

The hygiene wrapper's [floor call](../tools/crucible/check_public_hygiene.py#L281), baseline's
[no-flag writer](../tools/crucible/sync_baseline.py#L1215) and canonical
[direct floor proof](../tests/test_docs_tooling.py#L308) retain their interfaces.
Unsupported arguments becoming errors is intentional. Untracked/external
callers were not inventoried. Matrix rebuild failure now refuses without an old-file or stdout-summary fallback; the fixture-level floor API remains available.

The original argument slice changed only `tools/crucible/build_claim_matrix.py`
and `tests/crucible/test_build_inputs.py` in Python: parser/main dispatch and four
appended standalone methods. Its 45 earlier methods and helpers were retained.
Those preservation claims describe that slice; the later accounting candidate
changes generator metadata handling and fixture preparation as recorded below.
Canonical registration remains unchanged.

The component is **Sigil Crucible**. Code identity
`BUILD-03::build_claim_matrix.main` and the four test identities are recorded
with role, proof subject, multiple effects, required authority and observed
enforcement at the existing
[identity owner](SIGIL_CRUCIBLE.md#current-code-and-harness-identities).
The [standalone table](SIGIL_CRUCIBLE.md#standalone-proof-identities-and-subjects)
reconciled 49 methods at the argument slice and now identifies 60 input methods.
Existing identities and historical inventories
are retained; affected current source anchors and hash bindings are refreshed.

The four methods use the prefix `BUILD-03::test_build_inputs.BuildInputTests.`:

1. [test_claim_help_exits_before_input_selection](../tests/crucible/test_build_inputs.py#L1134):
   a valid stdout control precedes both help spellings; exact exit 0, empty
   stderr, advertised modes/readable help and untouched output sentinels.
   The module path is bound to the owned fixture before calling the entrypoint.
   Selection, floor, render and writer tripwires remain uncalled.
2. [test_claim_invalid_arguments_refuse_before_input_selection](../tests/crucible/test_build_inputs.py#L1158):
   14 argument cases on valid and absent fixture roots. Usage cases pin exit 2,
   empty stdout and the exact final error line, including its program prefix;
   banner text cannot satisfy the comparison. Expectations distinguish unknown
   arguments from ignored explicit boolean values on Python 3.13.13. The two
   help/error combinations pin standard precedence; tripwires and sentinels remain.
3. [test_claim_supported_modes_preserve_dispatch](../tests/crucible/test_build_inputs.py#L1203):
   seven supported-mode combinations assert exact fixed matrix content,
   stdout's extra print newline, each verdict/exit and native file newlines.
   Only default mode changes its owned matrix; the reverse-map sentinel stays.
   The printed destination expectation uses its resolved path under short TEMP.
4. [test_claim_argument_clis_preserve_owned_outputs](../tests/crucible/test_build_inputs.py#L1291):
   copied direct/module CLIs under cp1252, Unicode help/diagnostics, indexed
   stdout controls, indexed/non-Git roots and existing/absent matrix targets.
   Both routes agree; parser exits preserve the target state. Usage failures
   compare the exact final error line, including the bare-terminator diagnostic.

**Design finding L2:** method 3 has self-contained expected fixture text. It
does not read Git history or a private packet. Its frozen clock accounts for
the [UTC-minute timestamp](../tools/crucible/build_claim_matrix.py#L155).
The separate packet-level compatibility run binds exact old/new generator
hashes and compares seven supported modes on the same owned fixture.
The [claim_main helper](../tests/crucible/test_build_inputs.py#L166) now prepares explicit
registry, catalog and Pact fixtures for accounting. Parser-exit and default-write
tests retain independently specified expected effects.

#### Bounded execution evidence and limits

<!-- BEGIN HISTORICAL: claim-argument-results · owner TESTING.md · do not synchronize -->
Fresh correction execution with the existing Python 3.13.13 and selected
PowerShell 7.6.5 recorded 49/49 passes under long and 8.3 TEMP spellings, with
zero failures, errors or skips in each final run. These are two runs of one
49-method suite, not 98 distinct tests or additions to canonical assertions.
Each test process recorded its own TEMP, source hashes, names and outcomes;
no `rss` module loaded.

The retained old generator also failed the corrected help and invalid-argument
methods with 30 expected subcase failures, zero errors and zero skips.
Every failure reached the selection tripwire; no fixture/setup failure supplied
the negative result. This checks the original argument boundary; it does not
independently discriminate the corrected diagnostic assertions, which run only
after parser refusal. The CLI method was not run against the old generator.

The earlier seven old/new supported-mode comparisons remain reused evidence,
not a fresh run of this correction. They were identical for exit, stdout, stderr
and matrix bytes with the clock fixed. Both generator hashes and the supported-mode
test body remain unchanged.

In the original implementation, the first long run passed all 49. Its first
short run passed 48 and failed one
new expected-path assertion: the generator prints the resolved long destination,
while the assertion expected its short spelling. Only that assertion changed;
the generator stayed byte-identical. Both final TEMP runs use the corrected
test hash. Initial sources, logs and records remain retained. The outer proof
wrapper also hit a cp1252 display error after saving the first short result;
its UTF-8 stream correction affects reporting only, and both versions are kept.

These are builder proofs on the working sources and owned copied fixtures.
The implementation and correction received separate scoped static PASS reviews;
neither review included test execution. No proof was rerun for this checkpoint.
No canonical acceptance, coverage,
baseline, combined hygiene, live-root generator equivalence or pytest run was
performed. Canonical 181 functions / 3013 assertions / 0 failures, 92.7% coverage
and 26 modules remain inherited.
<!-- END HISTORICAL: claim-argument-results -->

Historical public wording, subprocess/resource bounds, concurrent replacement,
output confinement/direct-write failure behavior, BUILD-02 cleanup and broader
RSS Architecture work remain open. This local checkpoint does not establish
full-gate acceptance or BUILD-03/DOCS-04 closure. Main integration, another
push and release require separate disposition.
SITE-01 and BUILD-05 retain their holds.

#### Candidate source binding

<!-- BEGIN HISTORICAL: claim-argument-binding · owner TESTING.md · do not synchronize -->
The current anchors above bind to the reviewed working-source bytes preserved
by this local checkpoint, whose parent is `5a401a2`. Unchanged caller anchors
retain their matching source hashes.
Revalidate affected anchors after source changes.

| Source | SHA-256 |
| --- | --- |
| `tools/crucible/build_claim_matrix.py` | `b435b6c56176599b8b06ce25970f10ada5a1418f5bfc99ede36b908b3c8c0ae5` |
| `tests/crucible/test_build_inputs.py` | `c7e026920fd8303f30e7b22ebe9ec29009933885652a508f687cfe9c00f08b8c` |
| `tools/crucible/check_public_hygiene.py` | `891fcf9af53f303c1b3a0741f94bdc8e82f31aadfc96f719303d746a6cdc2427` |
| `tools/crucible/sync_baseline.py` | `4542598cc297d2a3ca89fc79f2a8c52fdbaf459d844f38d9a46677d9228f9f91` |
| `tests/test_docs_tooling.py` | `88b42d8761394e2938f7dce49fb19a6ba04e749c6c8fee24f398085050de919a` |
<!-- END HISTORICAL: claim-argument-binding -->

### BUILD-03 Reverse-map Status Classification

**Locally checkpointed after independent static PASS and human disposition,
2026-09-17.** The reviewer reported no findings and checked source, identities,
preservation and execution records without rerunning tests. See the
[bounded receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-17-build-03-project-status-f1-local-checkpoint).
This is the F1 caller correction: reverse-map failure classification and the
separate drift-summary wording. Execution detail stays here; component identities
and the development/proof edges stay in
[Sigil Crucible](SIGIL_CRUCIBLE.md#build-03-project-status-caller-identities).
It changes no generator exit codes, kernel behavior, canonical registration,
source paths or reported aggregate totals.

The [collector](../tools/crucible/build_project_status.py#L232) previously treated every reverse
exit 1 as freshness drift, although the generator also returns 1 for input/build
failures. The [summary](../tools/crucible/build_project_status.py#L347) separately called every
non-current or absent reverse result "stale", including a RED gate.

| Child result | Candidate classification |
| --- | --- |
| Exit 0 | GREEN/current, preserving existing success handling even if a stream contains output |
| Exit 1, empty stdout, and exactly one known freshness diagnostic on stderr | YELLOW/stale, stale count 1 |
| Any other exit 1, or another nonzero exit | RED/failed, stale count 0 |

The two accepted complete diagnostics from the unchanged
[reverse-map CLI](../tools/crucible/build_pact_code_map.py#L234) are:

```text
build_pact_code_map: docs/pact_code_map.md is missing
build_pact_code_map: docs/pact_code_map.md is stale; run python tools/crucible/build_pact_code_map.py
```

Matching applies to the decoded strings supplied to the collector, not raw
child bytes. The unchanged `run_command(text=True)` decodes and normalizes
newlines before classification. In those strings, each message may be
unterminated or end with one LF or one CRLF; the collector applies no further
normalization. Extra lines (including blank lines), surrounding spaces, other
line separators, or any stdout content make exit 1 a failure. The tests supply
newline variants synthetically; they do not prove raw child-byte rejection.
Matching the last line alone would incorrectly accept preceding error output.
The displayed detail still uses the existing combined-output last line, or
`exit N` when empty; that presentation does not determine classification.

The magnitude line now renders GREEN as `current`, YELLOW as `stale`, RED as
`failed`, and an absent/unknown reverse status as `unavailable`. Baseline
stale counts are unchanged. The overall drift-light algorithm, duplicate-gate
handling, child invocation, generator writes and Project Status CLI exit behavior
are unchanged; unavailable wording does not add a new overall-light policy.

**Standalone proof.** Run `python -B tests/crucible/test_project_status.py -v` from the
repository root with the approved interpreter. Its nine unittest methods use
synthetic child results and memory-only rendering, patch dispatch and put a
tripwire at `subprocess.Popen`. They do not run a live gate or CLI, create
filesystem fixtures, or register with `tests/test_all.py`. Importing the status
tool also loads `sync_baseline` and `run_coverage` and adjusts the import path;
their main functions are not invoked. This is cooperative fixture discipline,
not filesystem/network confinement or a subprocess-resource-bound fix.

<!-- BEGIN HISTORICAL: status-classification-results · owner TESTING.md · do not synchronize -->
Builder execution on Python 3.13.13: **9 passed, 0 failures/errors/skips**.
The same suite against the retained pre-change caller produced **46 expected
assertion failures across six methods**, with three methods passing and no
errors/skips. These are subcase failures, not 46 separate tests. The controls
preserve current/freshness/other-nonzero handling. Failure cases discriminate
input errors, noisy or stdout-contaminated freshness, RED summary wording and
missing/unknown status. An integration case checks collected status against the
rendered page's light, table and magnitude, using a synthetic snapshot.

Both recorded children used the existing interpreter with `-I -S -B` and an
explicit docs import path. Their observer recorded source hashes before/after,
test identities and outcomes, no loaded `rss` modules, an import-refusal positive
control and zero outer child-dispatch calls. The nine-method suite is one suite
tested against two source versions. Independent static review inspected these
records without reproducing the runs; no tests were rerun for the checkpoint.
<!-- END HISTORICAL: status-classification-results -->

Known limits remain: exact diagnostic text is a temporary compatibility rule,
not a structured child protocol. Producer wording changes must update this
contract and its proof together; unexpected exit-1 output fails closed to RED.
This does not authenticate child output, repair output read/write exceptions or
partial writes (F2), or change reverse help/abbreviation behavior (F3).
Historical provenance: the [status-caller checkpoint receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-17-build-03-project-status-f1-local-checkpoint) records this inherited snapshot. The producing acceptance/coverage runs are not rebound here; their origin remains a disclosed provenance gap, not fresh proof.

<!-- BEGIN HISTORICAL: status-classification-inherited-binding · owner TESTING.md · do not synchronize -->
No live generator, canonical acceptance, input suite, coverage, baseline, pytest
or full hygiene run occurred. Generated output was not refreshed. The inherited
181 functions / 3013 assertions / 0 failures, 92.7% coverage and 26 modules were
not remeasured. BUILD-03 and DOCS-04 remain open.

Source binding for this contract and the linked identity supplement:

| Source | SHA-256 |
| --- | --- |
| `tools/crucible/build_project_status.py` | `f978f18a5fef0603e09e2e52dd92cd482b8828dfc3a03627b48f8da59c14ce64` |
| `tests/crucible/test_project_status.py` | `fbea25f4996223a23262398b15f9d08c5e1139ec4918ff43bf20b19f1d314877` |
| `tools/crucible/build_pact_code_map.py` (unchanged producer) | `e0eabb2586ec669cc9a9accde92154e776f0ff9aa6012f8ddad6d7317961ec92` |
<!-- END HISTORICAL: status-classification-inherited-binding -->

### BUILD-03 Reverse-map Output Preservation

**Locally checkpointed, 2026-09-17, after independent static PASS with no
findings and human disposition.** The reviewer checked source, proof records,
identities and preservation without rerunning tests. See the
[bounded receipt](roadmap/ACCEPTANCE_HISTORY.md#2026-09-17-build-03-reverse-map-f2-local-checkpoint). This F2
slice handles check-output reads and default publication. It follows the local
DOCS-04 checkpoint without changing that boundary or the F1 caller. The F1
record above retains its checkpoint-time producer hash and line anchor; current
producer locations and bytes are bound below. F3 argument behavior is unchanged.

[main](../tools/crucible/build_pact_code_map.py#L293) still builds the map before dispatch and
keeps stdout precedence over check. Check-mode output existence/content reads
now handle `OSError` and `UnicodeError` with `build_pact_code_map: {exc}` on
stderr, empty stdout and return 1. Exact missing/stale messages, current output
and their return codes are preserved. Source/Pact files are read as data;
no kernel service is invoked by this generator.

Default mode calls [_publish_text](../tools/crucible/build_pact_code_map.py#L236). It creates a
unique sibling using prefix `.pact_code_map.md.pact-code-map-`, writes UTF-8
with the old platform newline translation, flushes and fsyncs, closes the stream,
copies existing permission bits when a destination exists, then calls
`os.replace`. Successful return from replacement is the publication point.
Before that point, failure leaves the destination's bytes or absence unchanged;
partial output belongs only to the temporary file. The helper attempts cleanup
on failure. If close/cleanup also fails, the original exception stays primary;
its diagnostic is printed first and secondary notes identify the cleanup problem
and temporary path. A cleanup failure may leave owned residue for inspection.

The raw descriptor remains owned until `fdopen` succeeds. There is no second
unlink after successful replacement. A new destination keeps the temporary
file's restrictive permissions; existing permission bits are copied, not ACLs.
No preservation of symlink identity, concurrent-writer behavior, crash durability,
directory fsync, universal interruption recovery or output confinement is claimed.
The helper does not import the baseline module or change other writers.

Publication and command success are distinct. The success print remains outside
the publication handler; a post-publication console error can leave the new map
published. Stdout-mode stream errors are likewise unchanged and outside this
slice. The handler does not force exit 0 or promise rollback after replacement.

| Path | Result / preservation |
| --- | --- |
| Check missing / stale | Exact existing F1 stderr, empty stdout, return 1; no output write |
| Check current | Existing current banner, return 0; no output write |
| Check metadata/read/decode failure | Operational prefix, return 1; prior bytes untouched |
| Default complete publication | Old successful text bytes, wrote banner and return 0 |
| Temp create/open/write/flush/fsync/close, mode-copy or replace failure | Operational prefix, return 1; destination unchanged; cleanup attempted |
| Primary failure plus close/cleanup failure | Primary diagnostic first, secondary notes; retained temp is disclosed |
| Console failure after replacement | New bytes may already be published; unchanged exception behavior |

**Proof interpretation.** Missing/current checks and successful creation or
replacement are compatibility controls (P1/P3/P5/P6); stale comparison is also
a control. Read/decode errors, partial publication and replace/cleanup failures
are discriminating cases (P4/P7/P8/P9). Partial-write injection writes and flushes
a prefix before raising; a pre-write mock alone is not preservation evidence.
The identity table records every method separately, without adding unittest
counts or repeated executions to canonical totals.

<!-- BEGIN HISTORICAL: reverse-output-results · owner TESTING.md · do not synchronize -->
Builder evidence on Python 3.13.13: the same 60-method suite passed
with zero failures, errors or skips under both long and Windows 8.3 TEMP
spellings. All 49 earlier bodies, helpers and definition lines are unchanged.
All 11 new methods also ran against the retained old generator:
2 methods passed and 28 expected assertion failures were recorded,
with no errors or skips. Per-method causes and source bindings are retained
in the packet. These are runs of one suite, not added canonical totals.
The observer recorded each process's actual TEMP, six source hashes before/after,
test names and no loaded kernel modules. Owned fixtures were empty afterward.
No live checkout output was written.
<!-- END HISTORICAL: reverse-output-results -->

The new proof rows and shared effects/authority fields stay in
[Sigil Crucible](SIGIL_CRUCIBLE.md#standalone-proof-identities-and-subjects).
The old generator is a packet-only control; committed tests depend on fixture
expectations and a legacy Path.write_text reference, not Git history or packets.

F2 failure cases call main in-process with build mocked; existing suite CLI
cases do not establish fresh-process F2 output-failure behavior. Simulated close
failures close the real resource before raising, so they establish diagnostic
precedence rather than recovery from a still-open handle. Publication faults
inject OSError; UnicodeError proof covers check reads, not publication. Mode
observations are specific to the tested platform. The cleanup-failure case
inspects the retained temporary file before its owned fixture teardown.


The unchanged F1 caller accepts only its exact freshness messages with empty
stdout and exit 1; new operational diagnostics remain failures. F1 strings and
producer/caller literals were compared statically. F1 source and its nine-method
Dated F2 evidence follows; its wording and source hashes describe that earlier candidate.

<!-- BEGIN HISTORICAL: reverse-output-inherited-binding · owner TESTING.md · do not synchronize -->
suite were unchanged. The recorded F2 proof runs included no full gates, kernel
acceptance, coverage, baseline, pytest, live-root generated-output refresh, push
or checkpoint. The later local checkpoint reran no tests or generators.
Canonical 181/3013/0 comes from the earlier DOCS-04 execution; 92.7% and 26 modules
remain inherited. BUILD-03 and DOCS-04 stay open; F3 is deferred and SITE-01 and
BUILD-05 keep their holds.

#### Reverse-output source binding

Current F2 anchors and identities bind these working-file SHA-256 values:

| Source | SHA-256 |
| --- | --- |
| `tools/crucible/build_pact_code_map.py` | `98555876be8c5360839500fea62e3bc484e746677282d0ed6edda4d31221a375` |
| `tests/crucible/test_build_inputs.py` | `900bd7f81e6d6f244bde3ac939c820ba1ee1b151d69de4c68689ec1c4cda18cc` |
<!-- END HISTORICAL: reverse-output-inherited-binding -->


### BUILD-03 Command and Effect Inventory

Original documentation-only slice, source-inspected on 2026-09-12; independent static
review passed and the human controller authorized a local checkpoint on
2026-09-13. See the [bounded disposition](roadmap/ACCEPTANCE_HISTORY.md#2026-09-13-build-03-documentation-only-review-disposition).
The two generator rows and new infrastructure route below describe the subsequent
candidate, whose F1–F8 correction received a separate scoped review PASS.
This is the maintained invocation/effect table, not another queue or permission
grant. ROADMAP owns next actions.
No command below is authorization to run it, install a dependency, contact a
service, write Pact text or change the host. Do not execute an unknown command
to identify it, including guessed `--help` or `--check` flags.

Reconciliation uses `git ls-files -z -- '*.py'`, parses source without importing
it to find `if __name__ == '__main__'` guards, then inspects each dispatch and its
called helpers. At the documentation checkpoint: 62 tracked Python files,
26 guarded entrypoints and 36 without such a guard. The generator checkpoint
adds the unguarded `tools/crucible/build_input_scope.py` helper and guarded
`tests/crucible/test_build_inputs.py` proof: 64 tracked Python files, 27 guarded entrypoints
and 37 without such a guard. Before a new candidate is tracked, account for it
as an explicit supplement to index discovery. Compare the table's source-path set
against discovery, not just the count. Credit module-form aliases and focused
imports against their source files; do not count aliases as new scripts.
This does not inventory running processes, external launchers or scripts in
other projects, nor prove that unguarded imports have no effects.

Documentation levels remain distinct: **invocation** gives a concrete command;
**class-level route** names the shared direct-test runner behavior; **mention
only** gives no supported invocation. The eight split-test rows now provide
explicit invocations in addition to their class-level Test Layout route.
The incidental seat example remains mention only. A route is not a statement
that its current behavior is suitable for unattended use or was executed here.

Invocation convention: repository-root CWD, `python -B` means the approved
existing interpreter, whose actual path/version must be recorded per run.
Module forms require `src` on the process import path (see the labelled
PowerShell example above). No row requires elevation; all inherit the caller's
available filesystem/process/network authority. None confines that authority
to RSS. `-B` suppresses bytecode in that interpreter, not other writes or
automatically in its children. Some wrappers launch Python children without
`-B`; bytecode/cache writes remain possible unless propagation is established.
Console-only output
can still be written by an outer shell redirect, which needs its own approved
destination. A `--json` flag is not uniformly a file-output option.

| Entrypoint | Invocation and modes | Effects, outputs and exit/cleanup limits |
| --- | --- | --- |
| `tools/crucible/build_claim_matrix.py` | `python -B tools/crucible/build_claim_matrix.py`; `--stdout`; `--floor-only`; `-h/--help` | Strict parser precedes generator work: help 0, usage 2; imports/stream setup still occur. Valid modes reconcile the indexed canonical registry, reviewed requirement catalog, actual comment metadata, owner/Pact edges and standalone identities. Default writes human Pact mapping plus the versioned machine inventory to docs/claim_matrix.md. Floor-only precedes stdout; both avoid that write. Input/accounting/floor failure 1; success 0. No proof execution, semantic-fidelity guarantee or confinement. |
| `tools/crucible/build_pact_code_map.py` | `python -B tools/crucible/build_pact_code_map.py`; exact `--check`; exact `--stdout`; `-h`/`--help` | Abbreviated long flags are refused. Help exits 0; argument errors exit 2 before build/selection/publication; ordinary argparse help ordering is retained. UTF-8 stream configuration precedes parsing. Git index selects source/Pact data; live reads and UTF-8 streams. Default publishes `docs/pact_code_map.md` through a sibling temp, flush/fsync, close, existing permission-bit copy and replacement. Check compares only; stdout precedes check. Current 0; handled input/output I/O or missing/stale check 1, with freshness strings unchanged. Cleanup may leave a reported temp; post-publication print failures do not roll back. Git children, no proof children; no output confinement or crash-durability claim. See [argument contract](#build-03-reverse-map-exact-argument-contract) and [F2 contract](#build-03-reverse-map-output-preservation). Lower-level parsers retain their fixture-only API. |
| `tools/crucible/build_project_status.py` | `python -B tools/crucible/build_project_status.py`; `--check`; `--stdout`; internal `--assume-gates-passed` | Default runs baseline/map children and writes docs/PROJECT_STATUS.md; check/stdout suppress that write, not children. Both normal and assumed-green documentation routes validate machine accounting against current source bindings and registered-count agreement; missing, stale, malformed or explicitly failed accounting refuses before rendering/write with caught exit 2. Assumed-green remains an internal post-gate shortcut, not fresh execution. Other child failures can render RED/YELLOW. Reverse freshness classification and magnitude wording are unchanged; see the [caller contract](#build-03-reverse-map-status-classification). Own freshness failure 1; no Git-cleanliness guarantee. |
| `tools/crucible/check_contact_surface.py` | `python -B tools/crucible/check_contact_surface.py` | Read-only Git enumeration and tracked-content checks; console output. Pass 0, findings 1; no proof children or intended file writes. |
| `tools/crucible/check_public_hygiene.py` | `python -B tools/crucible/check_public_hygiene.py` | Runs baseline `--check --require-clean`, contact, claim floor, map check, assumed-green status check and resolver check, then name/callsign scans. Acceptance/coverage children create fixtures and owned coverage data. All steps run despite earlier failures; final aggregate 0/1. Own scans use the shared index selector and report input refusal. This wrapper is not read-only or a sandbox. |
| `tools/crucible/resolve_pact_sections.py` | `python -B tools/crucible/resolve_pact_sections.py --check`; optional `--repo PATH`, `--pact PATH`, `--json PATH` | Reference and Pact inputs use validated Git-index membership with live working bytes; named untracked resolver candidates refuse. `--pact` selects a same-checkout subtree relative to `--repo`. `--check` plus `--json` refuses before scanning or report creation, exit 1; report-only mode creates parent directories and writes the requested report. Exit 1 also denotes input failure, with a distinct stderr prefix. Scan results: 0 clean, 2 phantom-only, 3 structure-only, 4 both; argparse usage also exits 2. No report-mode output-path confinement. |
| `tools/crucible/sync_baseline.py` | `python -B tools/crucible/sync_baseline.py`; `--check`, `--no-cov`, `--no-claim`, `--require-clean`, `--json` | Ownership, runtime-path and static-inventory preflight precede acceptance, module discovery, coverage and matrix handling. Both modes reconcile identities, edges, source stability and measured registration count; no stale-matrix or stdout-summary fallback. Default regenerates matrix, then prepares all CURRENT_DOCS and refuses any orphan before their publication; check suppresses these writes, not proof execution. No-cov skips only coverage; no-claim skips matrix regeneration/comparison but still validates inventory and acceptance (Status refuses skipped reconciliation). TESTING and archives use owned atomic per-file writes; ordinary documents retain direct writes, with no cross-file transaction. Clean acceptance now requires exit zero and exactly one complete clean stdout verdict before downstream owner work in every mode; require-clean is compatibility syntax, not a Git-state check. Rejected acceptance returns 2 before module counting, coverage, matrix handling or publication. Accounting/stale/orphan failure 1; specified ownership/runtime/proof failures 2; JSON includes the validated record. |
| `tests/crucible/test_run_coverage.py` | `python -B tests/crucible/test_run_coverage.py` | Separate unittest infrastructure proof; real owned temporary files/SQLite/link fixtures with mocked child dispatch. No live coverage/baseline pipeline. Unittest verdict; context-managed cleanup, with deliberate failure injection. Not canonical registration. |
| `tests/crucible/test_sync_baseline.py` | `python -B tests/crucible/test_sync_baseline.py` | Standalone infrastructure suites: two archive, ten mixed-current/accounting and four acceptance-outcome methods. Ownership/history/publication checks retain explicit fixtures. E1 adds real acceptance child processes through observed sync main with explicit inventory/downstream-owner stubs, stream/cause checks and raw byte preservation; no live whole-repository pipeline. Unittest verdict, owned cleanup, no canonical registration. |
| `tests/crucible/test_proof_inventory.py` | `python -B tests/crucible/test_proof_inventory.py -v` | Fourteen standalone methods on owned synthetic Git fixtures; exact identity/requirement loss detection, schema and source binding, supported discovery refusal, metadata-token distinctions, and a guarded import child with positive control. No proof-source or Kernel imports by the collector; no live registry execution. |
| `tests/crucible/test_build_inputs.py` | `python -B tests/crucible/test_build_inputs.py`; optional explicitly selected `RSS_PROOF_POWERSHELL` environment variable | Candidate unittest infrastructure proof. Owns temporary source/Git fixtures, runs Git init/add/index commands there, invokes generator/resolver CLIs in copied fixtures and hygiene scan functions without the wrapper, and optionally a chosen PowerShell with synthetic Python children. Fixture base refuses Git-checkout ancestry and linked/reparse ancestry. Filesystem fixtures, output sentinels and failure injection; visible cleanup errors. No kernel registration or host configuration change. Selector Git discovery retains host configuration dependence. Shell selection, Windows platform/8.3 availability and symlink privileges can cause explicit skips; record each skip and TEMP spelling. |
| `tests/crucible/test_proof_support.py` | `python -B tests/crucible/test_proof_support.py -v` | Standalone Crucible harness contract suite, separate from canonical counts. Captures console and patches counter/environment/urllib state; launches fresh Python children from the current checkout, including facade/kernel import checks and a child that refuses kernel imports while exercising the four tooling proofs. The two DOCS-04 cases additionally refuse the facade's reference-pack import and verify explicit demo object/alias identity plus ordered registration. Tooling proofs create/remove owned temporary files. Children have a 90-second timeout; timeout can terminate that owned child. This is not host or output confinement. Windows UTF-8 case skips off Windows; record skips. No live model service or host configuration change is required. |
| `tests/crucible/test_project_status.py` | `python -B tests/crucible/test_project_status.py -v` | Standalone caller/accounting proof: seventeen methods. Earlier methods retain synthetic child results and subprocess tripwires. E1 obtains actual observed sync stdout/stderr with an owned acceptance child, then pins normal Status JSON-extraction refusal before rendering or publication for existing/absent pages. Imports tooling, not Kernel; no live gate or canonical registration. Unittest verdict; no host confinement. |
| `examples/demo_suite.py` | `python -B examples/demo_suite.py --offline`; alternate `--live-llm`, `--db PATH`, `--keep-db`, `--artifacts DIR`, `--artifact-prefix NAME` | CLI defaults **live** if neither mode is supplied; report helper defaults offline. Creates/updates SQLite and TRACE; artifact options write JSON/Markdown/TRACE outputs. Cleans only its own auto-created DB unless retained, never caller-supplied DB; close/cleanup errors can be swallowed. Live contacts configured model endpoint. Normal CLI exit is currently 0 for PASS **or ATTENTION**; inspect report predicates, not exit alone. |
| `examples/demo_llm.py` | `python -B examples/demo_llm.py`; compatibility entrypoint, no supported flags | Calls demo `run(live_llm=True)` unconditionally; `--offline` is not parsed or forwarded. Same live network, DB and cleanup effects; no verdict-to-exit mapping. Prefer the canonical demo CLI for explicit mode selection. |
| `run_coverage.py` | `python -B run_coverage.py`; `--html` | Runtime-path refusal precedes children/temp creation. Runs canonical coverage and report using the same interpreter/CWD; strips inherited `COVERAGE_*` redirection. Owns a unique temporary config/data/report directory. Default/failure cleans it; successful HTML retains it and prints paths. Preserves child failure; output/cleanup failures surface nonzero. Root `.coverage` is not refreshed. No filesystem/network sandbox for tests. |
| `src/main.py` | `python -B src/main.py COMMAND [args]`; commands below; default `test` | **Every dispatch bootstraps first**, including unknown commands/`--help`: default CWD `rss.db` may acquire schema, consent and TRACE. Status can probe the model endpoint. Export writes a selected/default trace file; mutations/recovery alter runtime state. Normal unknown command or printed refusal need not exit nonzero; smoke verdict does. Normal paths close runtime, but no encompassing `finally`. Not a read-only query interface. |
| `src/rss/audit/pact_canon_drift.py` | `python -B -m rss.audit.pact_canon_drift`; `--pact-dir PATH`, `--db PATH`, `--json` | Reads Pact and optional SQLite using `mode=ro`, closes connection; report/stdout only. No DB means no sealed-canon comparison. Completed report returns 0 **even with drift**; inspect reported statuses. |
| `src/rss/audit/pact_canon_export.py` | `python -B -m rss.audit.pact_canon_export`; `--pact-dir PATH`, `--db PATH`, `--section ID`, `--json`; separate write mode `--write --t0-command`, optionally `--expected-file-hash HASH` | Default preview reads Pact/optional read-only DB. Authorized write mode can replace eligible Section 1-7 files through sibling temp/replace; Section 0 refused. Own temporary cleanup may raise. Refused/missing result 2, otherwise 0, which can mean no canon/no write. Soft command flag is not authenticated authority; Pact writes require separate approval. |
| `src/rss/audit/verify.py` | `python -B src/rss/audit/verify.py DB`; `--container ID`, `--json`, `--stats`, `--use-registry`, `--safe-stop`; module alias `python -B -m rss.audit.verify` with the same arguments | Cold SQLite `mode=ro`, no runtime bootstrap; closes connections, reports to stdout. Exit 0 verified, 2 broken chain, 3 invalid schema, 4 file/open failure. Safe-Stop status alone does not change exit; a failed optional registry import warns and disables that supplement. No blanket promise about OS metadata/sidecars. |
| `src/rss/governance/seats/cycle.py` | Mention only: incidental `__main__` example, **no supported CLI invocation** | Constructs an in-memory seat and prints example responses; no DB/network/file/child effects found in that block. Not a supported acceptance route. |
| `tests/test_all.py` | `python -B tests/test_all.py` | Canonical runner imports registered proof bodies; uses proof_support's counters and enables the bounded urllib guard. Fixtures may write/delete files and start threads; direct runner lacks coverage launcher's runtime-path preflight. Failure/error exits 1, success 0. Imperfect fixture cleanup remains BUILD-02. |
| `tests/integration/test_llm_guard.py` | `python -B tests/integration/test_llm_guard.py` | Direct guarded real adapter/guard/runner composition; process-local imports, counters, stdout capture and urllib patching; no intended output file or external request. Nonzero on failed checks/errors. [Owned contract](#adapter-guard-runner-integration); registered once in canonical acceptance, separate from standalone unittest inventory. |
| `tests/test_action_plane.py` | `python -B tests/test_action_plane.py` | Direct-test class: shared effects and limits below; broker proofs, not canonical totals. |
| `tests/test_adversarial_scenarios.py` | `python -B tests/test_adversarial_scenarios.py` | Direct-test class: shared effects and limits below; adversarial proofs. |
| `tests/test_audit_trace.py` | `python -B tests/test_audit_trace.py` | Direct-test class: shared effects and limits below; audit proofs. |
| `tests/test_core_runtime.py` | `python -B tests/test_core_runtime.py` | Direct-test class: shared effects and limits below; runtime/adapter proofs. |
| `tests/test_demo_reference_pack.py` | `python -B tests/test_demo_reference_pack.py` | Direct-test class: shared effects and limits below; demo/reference-pack proofs. |
| `tests/test_governance_seats.py` | `python -B tests/test_governance_seats.py` | Direct-test class: shared effects and limits below; seat proofs. |
| `tests/test_hubs_persistence.py` | `python -B tests/test_hubs_persistence.py` | Direct-test class: shared effects and limits below; Hub/persistence proofs. |
| `tests/test_tenant_containers.py` | `python -B tests/test_tenant_containers.py` | Direct-test class: shared effects and limits below; tenant proofs. |

Direct-test class: the eight split entrypoints call `run_module(globals())`,
with shared file/SQLite/temporary-fixture effects and possible cleanup residue.
Local mocks remain, but these entrypoints do not enable `forbid_http=True`.
Failure/error raises exit 1; successful completion exits 0. No CLI selection
flags are implemented there. Optional `python -B -m pytest -q tests/test_all.py`
uses an installed third-party runner and its hooks/cache behavior; it is not a
new project script, and it does not acquire the canonical suite-wide guard.
Focused `-c` commands above import selected proof functions; `run_tests` itself
raises `SystemExit(1)` on failure, including when its caller omits `sys.exit`.

Runtime commands are `test`, `demo`, `demo-suite`, `status`, `add-term`,
`add-synonym`, `remove-synonym`, `disallow`, `add-entry`, `list-terms`, `list-hub`,
`export-trace` and `clear-safe-stop`. The default `test` is ten classification
smoke cases, not canonical acceptance. `demo` is interactive/model-backed;
`demo-suite` builds a separate offline report after bootstrapping the primary
DB. `export-trace [filename] [--text]` writes the selected file (default
`rss_trace_export.json` or `.txt`). Status probes availability in normal mode;
restricted recovery instead permits status/clear only. The adapter's URL is
configurable: default loopback is not proof of absent network access.

The non-entrypoint files, including the candidate input-selector helper, are
accounted for through callers and the
[Test Layout](#test-layout), not labelled inert. Library/package imports,
runtime/persistence, adapter and seeding helpers inherit callers' effects;
pytest loads `conftest.py` automatically. This table does not authorize unknown
hooks or external automation. Reconcile those separately before running them.
For all routes: uncertain ownership means preserve and report. A locked file
authorizes neither a wider deletion nor a process action. This is an operating
rule, not enforced host isolation; BUILD-02 owns cleanup implementation.

### BUILD-03 Review Execution Evidence

Attach command evidence to the existing review/handoff, not a second tracker.
Prefer available platform-captured records; label reconstruction explicitly.
No new recorder, daemon, permission mechanism or host profile is implemented.
For a read-only review, use its existing authorized output surface rather than
creating scratch files in the candidate tree. This format improves reviewability;
it cannot prevent execution or prove a self-reported log is complete.

```text
Review/run identity and approved scope:
Candidate revision + permitted paths + before/after status and hashes:
Evidence source: platform-captured / reconstructed / mixed
Coverage gaps, omitted output and explicit redactions:

For EVERY command/tool action, including failures and corrected probes:
  Start/end time and timezone (or unavailable); actor/run identity
  Exact invocation/tool arguments; CWD; scoped environment overrides
  Actual shell/interpreter path and version used (or not observed)
  Observed exit status/tool result, or unavailable/interrupted/still running
  Output reference; complete/truncated; captured size and omitted portion
  Requested effects; observed files/processes/results; denied attempts if known
  Executed script revision/hash; child visibility and unobserved descendants

Scope reconciliation: claims supported, contradicted or unverified
Owned/retained artifacts and unresolved cleanup; no inferred ownership
Follow-up disposition required; commands not run
```

Include helper shells, inline probes, redirects and non-shell tool actions, not
only successful proof commands. A pipeline's last exit code is not every stage's
status; record each captured status or the gap. One launcher record plus a script
hash is not a complete child-process trace. Do not retrospectively claim an
interpreter was used merely because it was prescribed in the relay.

Do not collect secrets or dump the environment for this attachment. Redact
sensitive arguments/paths explicitly, preserve only appropriately authorized
restricted evidence, and never copy private incident material into public docs.
Bound displayed output and identify truncation without calling a partial capture
complete. Output limits do not impose CPU, memory, disk or process-count limits.
A same-actor log/hash pair is not authenticated or tamper-evident; that would
require independently controlled capture, which this format does not provide.

Correct an inaccurate attestation with a dated, scoped superseding note and a
pointer at the original claim where authorized; retain the original record.
Name precisely what is withdrawn and which findings remain independently
supported. Recheck dependent dispositions rather than silently treating the
correction as acceptance. Do not rewrite historical interpreter paths or proof
numbers to match a later environment. This documentation slice changes no
measured baseline and closes no incident-impact or promotion question.

### BUILD-03 Independent Proof Support Execution

<!-- BEGIN HISTORICAL: proof-support-execution · owner TESTING.md · do not synchronize -->
Builder evidence from 2026-09-15, supplemented by pytest parity on 2026-09-16;
the execution records remain builder evidence. Current review and checkpoint
status are recorded with the [candidate and identities](SIGIL_CRUCIBLE.md#build-03-independent-proof-support-candidate);
that owner holds the boundary details. The code footprint is five Python files; the two added
files postdate the preserved inventory and are included in this local checkpoint.
`tests/proof_support.py` has no CLI guard; `docs/test_proof_support.py` adds one.
The dated inventory is not rewritten.

| Invocation / evidence | Result |
| --- | --- |
| `python -B docs/test_proof_support.py -v` | 13 unittest cases passed, 0 failures/errors/skips. These are standalone cases, not canonical functions or `check()` assertions. |
| `python -B tests/test_all.py` | 181 functions, 3013 assertions, 0 failures; exit 0 and unchanged verdict line; zero unexpected urllib attempts. |
| Three focused `-c` command bodies above, each run with `-B` and a `finally` observer | Adapter 40, broker revalidation 222, lifecycle 105 assertions; each one function, exit 0. The observer checks one defining module and shared function objects, including after `sys.exit`. These assertions are already part of canonical acceptance. |
| Optional pytest with explicit `--import-mode=prepend` | Supplemental run, 2026-09-16: pytest 9.1.1, 181 passed, exit 0. Collected qualified names match the canonical registry without duplicates; one `proof_support` instance and shared check/runner function objects. The environment-marker unit case is separate. |

The selected interpreter reports Python 3.13.13. Proof children inherit
`PYTHONDONTWRITEBYTECODE=1`; TEMP/TMP/TMPDIR point at a new owned fixture directory
outside the checkout, and no fixture residue remained at verification. The
standalone Windows encoding child overrides `PYTHONIOENCODING` to cp1252 and
checks actual UTF-8 output after harness import. Exact runtime paths, commands,
source hashes, logs and environment overrides are retained in the private
candidate packet routed by the current handoff. The recorded `gettempdir()`
value for the 2026-09-15 runs comes from a separately labeled runtime probe,
not from each test process. The 2026-09-16 pytest observer records the pytest
process's own `tempfile.gettempdir()`, matching its owned fixture directory.

Pytest is optional development tooling, not a kernel runtime dependency. The
human authorized installing it to complete this compatibility check. The existing
development environment gained pytest 9.1.1 and its resolved dependencies:
colorama 0.4.6, iniconfig 2.3.0, packaging 26.3, pluggy 1.6.0 and Pygments 2.21.0.
Installation used the existing package manager and explicit interpreter with
binary wheels from the public package index. All pre-existing environment files,
including coverage 7.13.5, were preserved. No project requirements or Python
source file changed.

The supplemental command was `python -B -m pytest -q tests/test_all.py
--import-mode=prepend`, with explicit checkout root/conftest boundary, an empty
packet-local configuration, cache disabled, third-party plugin autoload disabled,
and a selected observation plugin. That plugin records collection, module
identity, versions and TEMP from the test process; it does not change the tests
or enable the canonical runner's suite-wide HTTP guard. Existing proof-local
HTTP controls remain. Exact arguments and dependency/environment snapshots
are retained with the supplemental packet. Only this pytest check was rerun;
the aggregate and standalone results above remain the 2026-09-15 records.

These runs exercise temporary files and fixture databases; the direct runner
has no OS confinement or protection against arbitrary imports. The pre-run
check found no root runtime database/sidecars. Protected root outputs were
verified unchanged afterward. Legacy cleanup behavior was preserved, not fixed.
No live-service integration, coverage, baseline, full hygiene, generator
equivalence or input-suite rerun occurred. Existing coverage/module figures
remain inherited. This is builder execution evidence, not independent acceptance
or BUILD-03 closure.
<!-- END HISTORICAL: proof-support-execution -->

### BUILD-05 Script-Evidence Findings

These findings were checked by source reading after the promotion-readiness
reviews returned. No corrective code or full gate was run for this record.

- **Demo verdict propagation remains open:** `examples/demo_suite.py` computes
  PASS/ATTENTION and prints it, but `run()` returns no verdict and `_main()`
  returns zero unconditionally on normal completion. The prior offline demo
  evidence examined the machine-readable predicates and is not based on exit
  status alone. Closure must propagate the same verdict to the CLI, prove both
  PASS and ATTENTION exit outcomes, preserve raised failures, and explicitly
  address the `examples/demo_llm.py` compatibility entrypoint as well.
- **Original test-layout routing finding:** the Test Layout list omitted
  `tests/test_action_plane.py`, `tests/test_audit_pact_canon_export.py`,
  `tests/test_cli.py`, `tests/test_docs_tooling.py` and `tests/conftest.py`.
  The last is a pytest path shim, not a proof-body module. Broker focused
  commands are already documented above; this is not absence of their proofs.
  The BUILD-03 documentation slice restores these routes and distinguishes
  imported-only proof bodies; bounded static review passed and its local
  checkpoint was authorized, with no tests added or run for this slice.
- **Original command/mode reconciliation finding:** one maintained table here
  is needed, not another tracker. Count existing module-form documentation
  (including `rss.audit.pact_canon_export`) rather than requiring literal script
  filenames. Retain known commands and describe side effects and proof limits;
  do not execute newly discovered commands merely to identify them.
  The reviewed inventory above reconciles the tracked entrypoints by source;
  it does not certify all host scripts, running processes or execution safety.

Promotion remains blocked pending reviewed closures, review-provenance
reconciliation and human disposition of the
[unchanged module-coverage target](roadmap/COVERAGE_TRACKER.md#current-targets).
An honest shortfall report is not a target waiver. Any coverage improvement
must prove meaningful behavior; changing production semantics merely to raise
a percentage is not authorized. Temporary-file lifecycle and bounded recovery
remain BUILD-02; no legacy cleanup or whole-computer recovery is implied.

### BUILD-01 — Coverage Ownership and Failure Propagation

The reviewed implementation refuses any existing default database or sidecar path, including
directories and dangling links, before dispatch. The baseline wrapper uses the
same guard before acceptance, including check and no-coverage modes. No runtime
data is opened, deleted, moved, or repaired to obtain a clean start.

The coverage launcher retains repository CWD for current Genesis-path semantics,
but writes coverage data/config/HTML only inside a unique owned directory. Each
child return code is checked, later stages stop on failure, and a failed HTML
stage cannot print a successful report path. Cleanup removes only that run's
directory; a cleanup failure is visible and nonzero, retaining an earlier child
failure code if there was one. Caught `OSError` launch/setup failures return 2;
unexpected exception classes may exit nonzero with a traceback. Successful HTML
output is deliberately retained; default text-only runs clean up their data.

`parse_coverage()` refuses nonzero launcher status even with a plausible TOTAL
line. It no longer removes a repository `.coverage` based on an existence guess.
These are infrastructure changes, not kernel assertions or new Pact claims.
Run their isolated fixture proof with `python -B tests/crucible/test_run_coverage.py`;
it mocks child dispatch rather than running acceptance or touching live data.

Limits: no lock against a writer arriving after preflight, no protection from
arbitrary test code writing other paths, no global Temp cleanup, and no general
BUILD-02 closure. Direct `tests/test_all.py` does not use this launcher preflight.
Other baseline-child handling, including acceptance-result exit-status checks
and claim-generator fallback, is not fixed by the coverage-specific correction.
Independent bounded review passed and the human controller authorized a local
BUILD-01 checkpoint. This does not accept KERNEL-01's full gates or authorize
a push or promotion. HTML execution remains fixture-verified, not live-verified.

### BUILD-04 — Archive History and Generated Ownership

The former synchronizer excluded `CHANGELOG.md` and
`docs/roadmap/ACCEPTANCE_HISTORY.md` from orphan checking but still rewrote their
entire contents. A dated receipt using a recognized current-baseline phrase
could therefore acquire today's numbers. This establishes the failure mechanism,
not that a particular historical receipt was already corrupted.

The reviewed implementation requires one generated baseline region in the
changelog and two in acceptance history. Only those bodies are rewritten and
orphan-checked; authored text and marker lines are preserved byte-for-byte.
The exact delimiters are:

```text
<!-- BEGIN GENERATED: baseline · owner sync_baseline.py · do not edit by hand -->
<!-- END GENERATED -->
```

Both archives are mandatory and their
complete marker layout is validated before acceptance, coverage, or generated
document orchestration. Missing, undecodable, malformed, nested, unmatched,
wrong-count, unknown-owner, and empty regions refuse with exit 2.

Archive reads use strict UTF-8 with untranslated line endings. Rewrites retain
each line's existing terminator, including mixed LF/CRLF, and use a fully written
owned sibling temporary before replacing one archive. Pre-replacement write
failures preserve the original; cleanup failures are visible. Orphan diagnostics
retain full-document line numbers while ignoring authored historical numbers.

Focused infrastructure proof (temporary fixture files; child commands mocked):

```bash
python -B tests/crucible/test_sync_baseline.py
```

This standalone regression suite exercises two archives, newline/BOM/final-newline
variants, idempotence, check/write behavior, historical isolation, malformed
preflight in both modes, ordinary-handler compatibility, and injected flush and
replacement failures. It does not add a kernel test function, Pact claim, or
new proof baseline. The synchronizer's existing call path reaches the preflight;
the combined public-hygiene wrapper was not run for the BUILD-04 candidate
because BUILD-01 was unresolved at that time. The later BUILD-01 candidate and
its distinct review boundary are described above.

Scope: only these two mixed-ownership archives receive marker enforcement;
other current-facing documents retain whole-file handlers. Markers declare
editor-reviewed ownership, not authenticated authorship or protection from
deliberate marker relocation. This is not a multi-file transaction, concurrent
writer lock, arbitrary cleanup framework, or proof against every process crash.
The existing historical traceability word order remains unchanged; do not
normalize it as part of this pass.

## DOCS-04 Demo Reference Dependency Execution

<!-- BEGIN HISTORICAL: demo-reference-execution · owner TESTING.md · do not synchronize -->
**Builder evidence, 2026-09-17; independently reviewed and locally checkpointed.**
Independent static review returned PASS with no findings, inspecting these
records without reproducing execution. No proofs were rerun for the
[local checkpoint](roadmap/ACCEPTANCE_HISTORY.md#2026-09-17-docs-04-demo-reference-dependency-local-checkpoint).
The [implementation and source binding](SIGIL_CRUCIBLE.md#docs-04-demo-reference-dependency-implementation)
owns this boundary and its identities. The independent design PASS preceded
implementation; it did not observe these executions. The earlier 13-case
proof-support record above remains dated evidence, not a current suite count.

| Executed route | Result |
| --- | --- |
| Standalone suite's `__main__` route, verbose | 15 unittest methods passed, 0 failures/errors/skips, exit 0. Existing 13 method bodies/definition lines retained. |
| Copied old facade plus final new boundary method | One expected assertion failure, 0 errors/skips, exit 1. The child printed its positive-control marker, then the retained facade's reference import triggered the unique refusal sentinel. |
| Copied new facade plus old demo imports and final compatibility method | One expected assertion failure, 0 errors/skips, exit 1: missing `load_reference_pack` binding. No import/setup failure substituted for the asserted missing binding. |
| Direct demo-module `__main__` route | 3 functions, 105 assertions, 0 failures/errors, exit 0. A retained pre-change source fixture reproduced the same counters and byte-identical stdout/stderr. |
| Focused facade-import route for the same three demo proofs, `forbid_http=True` | 3 functions, 105 assertions, 0 failures/errors, exit 0; zero unexpected urllib transport attempts. These are the same proofs, not additional canonical totals. |
| Aggregate `test_all.py` `__main__` route | 181 functions, 3013 assertions, 0 failures/errors, exit 0; exact existing verdict line and zero unexpected urllib transport attempts. |
| Pytest `--collect-only --import-mode=prepend` | 181 distinct qualified functions collected, identical multiset to the registry; one proof_support and one reference_pack defining-module instance, shared runner/check aliases, exit 0. Collection order is not claimed identical. No pytest proof bodies were executed. |

The existing Python 3.13.13 environment and pytest 9.1.1 were used; nothing was
installed. A packet observer ran script entrypoints with `runpy.run_path` as
`__main__`, setting their script directory and arguments; these are observed
entrypoint-route executions, not uninstrumented direct subprocess claims.
The focused route uses the documented `from test_support import run_tests`
pattern with explicit demo-proof imports. The observer records each executing
process's own TEMP, runtime, counters and all 67 Python source hashes before and
after; the standalone suite's nested child streams retain their existing
cp1252-to-UTF-8 checks. Hashes were stable across every run.

Each run had its own owned TEMP/TMP/TMPDIR directory outside the checkout,
`PYTHONDONTWRITEBYTECODE=1`, and a coverage path inside that directory; no coverage
command ran. All eight run directories were empty afterward. Retained source
fixtures and logs remain evidence, not cleanup targets. No root runtime database
or sidecars existed before or after; protected root outputs remained hash-equal.
The initial source-edit helper stopped at a line-ending assertion before adding
tests; preserving the suite's LF endings resolved it before any proof run.
There were no candidate test failures. Aggregate stderr includes expected
negative-fixture diagnostics; verdict/counter errors remain zero.

Pytest used packet-local empty configuration, explicit checkout/conftest bounds,
disabled plugin autoload/cache and an observation plugin. Only `prepend`
collection/import compatibility was checked here; the older full pytest run
remains separate. Direct module execution does not add the aggregate HTTP guard;
the focused and aggregate routes enable it. These guards and owned fixtures are
cooperative safeguards, not host or arbitrary-network confinement.

The design review's documentation finding is addressed in the current map: the facade import
row, retained-overlap context and direct-reference-import inventory were updated
explicitly. The existing test-layout description and dated complete component
inventory needed no edit. The historical design anchors retain their original
bindings; changed current anchors and all 181 names were revalidated separately.

Coverage 92.7% and 26 modules remain inherited. No coverage, baseline, combined
hygiene, input/status standalone suite, live-root generator, live service,
checkpoint, push or full-gate acceptance occurred. F1 stays checkpointed; F2/F3
and BUILD-03/DOCS-04 closure remain separate decisions.
<!-- END HISTORICAL: demo-reference-execution -->

## DOCS-04 S3a Accounting and History Validation Design

Design candidate dated 2026-09-21; not implemented or executed. Human policy
disposition selects separate proof categories and explicit current/history
ownership. The detailed [accounting contract](SIGIL_CRUCIBLE.md#docs-04-s3a-proof-accounting-and-evidence-ownership-design)
owns identities, catalog, schema, consumer changes and boundaries. This section
owns the proposed validation and TESTING ownership behavior.

### Mixed current guidance and historical evidence

Do not treat this guide as an archive whose entire outside-marker text is
ignored. Keep the existing two archive policies unchanged. Add a separate
mixed-current policy for TESTING with these classes:

| Content class | Rewrite | Current-baseline comparison |
| --- | --- | --- |
| Generated current verdict | Only the declared generated body | Scan the prepared result |
| Explicit historical evidence | Never | Exclude only the declared historical body |
| Authored operational guidance outside regions | Never automatically | Scan; an unexplained stale measurement blocks |
| Unknown/unclassified measurement | Never silently exempt | Report original file/line and require disposition |

Reuse the existing exact marker pair for the generated verdict:

```text
<!-- BEGIN GENERATED: baseline · owner sync_baseline.py · do not edit by hand -->
...
<!-- END GENERATED -->
```

The marker strings above are documentation examples, not active ownership
regions. Future active markers must be standalone HTML-comment lines outside
Markdown code fences. Wrap only the fenced current-verdict example under
"Current expected final line"; keep the runner instructions outside it.
The parser must ignore marker examples inside fenced code and reject malformed
active marker-like lines, including indented/inline forms.

Propose the following historical grammar, with a reviewed, explicit ID set:

```text
<!-- BEGIN HISTORICAL: <region-id> · owner TESTING.md · do not synchronize -->
...
<!-- END HISTORICAL: <region-id> -->
```

Exactly one generated region and one of each configured historical region are
required in TESTING. Reject missing, duplicate, unknown, crossed, nested,
overlapping or empty regions, wrong owners, mismatched IDs, malformed active
markers, absent files and invalid UTF-8 before proof commands, generators or
document writes. Marker examples must not create regions or provide a way to
hide active markers inside a newly opened unterminated fence: reject unterminated
fences when validating this owned document.

Historical IDs describe the evidence, not the number being exempted. The
planned enclosure map below refers to the current pre-implementation sections;
the edit plan must bind exact begin/end bytes and preserve each enclosed body.
Markers and visible dated-record labels are inserted outside those bytes.
The implementation packet records each region's exact original byte span and
SHA-256 body hash. Inherited figures carry a traceable source-run or historical
receipt pointer; if the producing run cannot be established, disclose that
provenance gap explicitly rather than presenting a guessed pointer.

| Historical ID | Evidence to enclose |
| --- | --- |
| `generator-boundary-results` | From "Review's 18-test run" through the recorded generator-boundary results; leave the preceding per-run recording instruction outside |
| `input-selection-results` | Builder results and retained earlier attempts in the bounded remainder |
| `input-selection-inherited-baseline` | Only the inherited, unremeasured baseline sentence; leave execution instructions outside |
| `resolver-check-results` | Recorded candidate/control runs, checkpoint and inherited figures in the check-only contract |
| `claim-argument-results` | Recorded runs and inherited aggregate figures; leave current execution limitations outside |
| `claim-argument-binding` | The source table explicitly bound to parent `5a401a2` |
| `status-classification-results` | Recorded candidate/old-source outcomes and review record |
| `status-classification-inherited-binding` | Not-run/inherited statements and source table; leave the active classification limits outside |
| `reverse-output-results` | F2 recorded candidate/old-source executions |
| `reverse-output-inherited-binding` | Earlier-run limits, inherited baseline and F2 hash table; label it visibly as dated evidence |
| `proof-support-execution` | The dated independent proof-support execution section body |
| `demo-reference-execution` | The dated demo-reference execution section body |

These are proposed placements, not active exemptions installed by this design.
The ownership explanation in "Archive History and Generated Ownership" must
then distinguish the archive rule from TESTING's outside-region scan rule.
No numeric allowlist and no broad exemption for the entire guide.

Use strict UTF-8 and untranslated-newline reads. Mask only historical bodies
for orphan detection, preserving every line separator so diagnostics retain
full-document line numbers. Rewrite only the generated body; scan that prepared
body and every authored outside-region line. A matching stale phrase inside
a historical record stays preserved; the same phrase in current guidance still
blocks. Markers identify reviewed ownership, not authenticated historical truth.
The existing numeric orphan detector remains a heuristic, not a complete
understanding of every claim.

### Prepare before publishing

Validate mandatory ownership structures before acceptance, coverage or matrix
commands. Acquire valid measured/accounting evidence, prepare all proposed
CURRENT_DOCS bytes in memory, and reject ownership, accounting or orphan failures
before publishing any of those document updates. Keep existing ordinary-document
handlers and archive behavior except for this ordering improvement.

After validation, publish TESTING and the two archives through the existing
per-file owned writer; ordinary documents retain their current direct-write
mechanism. The preparation barrier applies to both kinds of document. It is
not a transaction across files: a later filesystem failure can leave earlier
files published, and this slice does not add atomic writes to ordinary owners. Matrix regeneration and
proof evidence have their own declared outputs; the document-planning guarantee
must not be described as zero side effects for the whole process.

The implementation must deliberately update minimal synchronizer fixtures to
include valid TESTING regions. Keep the existing archive-policy assertions;
do not accidentally turn all guides into archives. The affected fixture path
is `tests/crucible/test_sync_baseline.py`. The existing coverage test's
validation mock and its separate launcher expectation need explicit review,
as declared in the accounting design.

### Discriminating proof plan

All new tests use owned synthetic inputs and named source identities. Keep
canonical execution, static inventory, standalone methods and assertion totals
separate in records.

| Accounting case | Required evidence |
| --- | --- |
| Pact plus architecture fixture | Distinct valid counts and exact identity/requirement sets; mixed proof counted once in registration |
| Removed tag or section | Passing original fixture, then one removal; expectation mismatch before rendering/writing |
| Missing/extra/duplicate registry identity | Exact-set failure, including two aliases for the same function |
| Unknown/unowned non-Pact requirement | Cause-specific refusal; no automatic architecture classification |
| Nested proof and standalone method | Resolve registered nested imports; reject unclassified or missing/extra standalone members |
| Fake source text and dynamic registry | Strings/out-of-function comments cannot satisfy edges; unsupported syntax is refused |
| Equal counts with changed matrix identities/edges | Fail despite count equality; legacy/malformed machine record cannot become green |
| Write/check parity and CLI boundary | Invalid accounting rejected in both modes; help/usage exits precede discovery and work |
| Import independence | Fresh child forbids proof/Kernel/demo imports with a positive control proving the blocker is active |

The expectation catalog must include the new inventory suite itself. Test
metadata is reviewed data, not executable registration. Old CLI negative controls
remain separate from new fixture mutations; old code lacking the new API is not
a discriminating proof of every new accounting rule.

| Ownership case | Required evidence |
| --- | --- |
| Identical recognizable phrase in generated/history bodies | Only current body changes; exact historical bytes survive |
| Stale authored guidance outside markers | Fails at original line; no publication and no silent rewrite |
| Same phrase across all three classes | Generated/current scanned; historical preserved and excluded only there |
| Invalid structure or encoding | Each malformed case fails before all proof/generator/writer tripwires in both modes |
| Marker examples / fences | Fenced examples do not count; malformed active markers and unterminated fences fail |
| Orphan/accounting failure during preparation | No prepared CURRENT_DOCS file is published |
| Byte preservation | LF, CRLF, mixed endings, BOM policy, absent final newline and Unicode are explicit and tested |
| Idempotence and old owners | Write then check agrees; existing archive and ordinary handlers keep their specified behavior |
| Owned publication failure | Inject pre-replace failure for TESTING/archive publication; original destination and unrelated sentinels survive; no such atomicity claim for ordinary direct-write owners |

Accept and preserve an existing UTF-8 BOM exactly; do not add one to a file
that lacks it. Reject invalid UTF-8 without repair. Run both positive controls
and targeted mutation controls; record which failures are observed versus
inferred. Do not relabel a setup error as the intended refusal.

### Later validation and scope

After independent design review, implement only the declared accounting,
ownership and consumer changes. Bind the final tree, then run the selected
standalone proofs and required integration checks. Preserve historical bodies
and demonstrate that the current guide's unexplained claims still fail.

Current public figures are not manually changed in this design. Before accepting
a refreshed current baseline, run successful acceptance, coverage and matrix
rebuild, then the authorized synchronizer write, followed by a clean synchronizer
check. A stale pre-write document is not itself a reason to skip that write;
invalid ownership, accounting or unexplained orphan findings still block it. Kernel module count covers the selected
`src/rss` modules; existing coverage selects `rss` and `rss_demo`. Neither
metric becomes a whole-project measure merely because tests move directories.

Regenerate Project Status only after sync succeeds and bind the result to those
measurements. The retained earlier status write/check logs do not describe the
restored working-tree page. Full hygiene and independent review remain later
gates; this design executes none. No lifecycle document, S3b move, integration
proof extraction, checkpoint, push or Main operation is included.

## DOCS-04 S3a Accounting and History Implementation Validation

Candidate dated 2026-09-21, following the scoped independent design PASS.
The [implementation owner](SIGIL_CRUCIBLE.md#docs-04-s3a-accounting-and-history-implementation-candidate)
records identities, boundaries and the catalog. The preceding design is retained
as its reviewed proposal; the mixed-current markers are now implemented.

Current TESTING ownership differs from archive ownership. Only its generated
verdict is automatically rewritten. Its twelve explicit historical bodies are
preserved; authored guidance outside them remains visible to orphan checking.
Fenced marker examples are inert, and unterminated fences or malformed active
markers refuse. Strict UTF-8, BOM preservation and untranslated newlines apply.
The packet binds exact historical byte spans and body hashes, including the
single inserted separator newline outside the original historical bytes.

The coverage fixture was already inconsistent with the launcher at base
0dc3970: it expected Kernel-only scope while the launcher selected Kernel and
demo. The retained before-source run reproduces that failure. The correction
changes the fixture expectation; it does not alter the coverage launcher or
infer fresh coverage from a fixture test.

Proof accounting now distinguishes the canonical registry from Pact tags and
standalone methods. The machine record in the claim matrix is required by
synchronizer write/check and both Status routes. Legacy matrices without that
record must be regenerated after the new catalog inputs are legitimately
indexed. An untracked catalog is deliberately refused; this implementation
does not stage it automatically. Earlier human-readable summaries are not a
fallback. Metadata inventory is not execution or semantic acceptance.

Bounded validation uses an owned copy with an independent Git index because
the original checkout's pre-existing staged migration is preserved. Candidate
source bytes are bound before and after each run. Generated files and coverage
artifacts from that copy are evidence only: they do not refresh the public
Roots outputs or establish a clean-checkout landing. The final packet records
the actual run results and source hashes. Scoped independent static review
subsequently returned PASS; it inspected those execution records without
re-running them. Live indexed-input validation, regeneration and full hygiene
remain the separate integration gate.

The remaining two executable suites stay under docs in this slice. Their
migration is the next design after S3a disposition; extracting the mixed
adapter/harness proof follows separately. No integration-proof body is extracted,
no runtime module moves, and no checkpoint or promotion is implied.

### Candidate execution record

Builder execution on the bound candidate recorded the following. Standalone
methods remain separate from canonical registration and assertion totals.
All aggregate, coverage, generator and synchronizer results below belong to
the owned integration copy with its own index. They do not establish freshness
of live Roots outputs or substitute for its live validation gate. Standalone
fixture runs remain separate from that integration-copy execution.

| Route | Recorded result |
| --- | --- |
| Inventory standalone | 14 methods passed |
| Baseline standalone classes | 12 methods passed |
| Status standalone | 16 methods passed after the explicit accounting-error refusal |
| Input standalone | 60 methods passed; observed long Unicode and actual 8.3 TEMP routes each passed with no skips |
| Coverage-launcher standalone | 11 methods passed after the fixture correction |
| Proof-support standalone | 17 methods passed |
| Owned-copy canonical aggregate | Historical result (functions / assertions / failures): **182 / 3019 / 0** |
| Owned-copy coverage | 92.7%; tracked src/rss module count 25, with coverage scope rss plus rss_demo |
| Owned-copy claim matrix | 182 registered, 181 Pact-tagged proofs and tags, 125 Pact sections, one architecture-only registered proof; seven standalone classes / 130 methods |
| Owned-copy sync write then check | exit 0 on both; zero orphans and no stale targets after the write |
| Owned-copy reverse-map write/check | exit 0 on both |
| Owned-copy normal Status and post-gate documentation route | exit 0; equivalent page text; documentation-route write/check passed |

The 60-method long/short pair uses observed runpy entrypoint children; each records
its own TEMP value, method names and source hashes. Other direct/observed route
details are retained separately in the packet. Repeated runs do not add methods.

The before-source coverage suite failed nine subcases at the old scope
expectation; the corrected suite passes. An early input run exposed a missing
function name in a refusal diagnostic and a later passing attempt had source
drift; both are retained and superseded by stable runs. Consumer preflight added
explicit refusal of a non-null sync accounting_error. The actual producer's
stderr already triggered incidental JSON-parse refusal; the correction enforces
the payload field directly, including a fixture without that stderr. This was
not a reproduced harmful publication by the actual producer.

The initial catalog bootstrap and earlier copy records retain their own source
hashes. The final integration binding and final observed runs identify the
candidate bytes. Full hygiene was not run, and no live Roots matrix, baseline,
coverage artifact or Project Status page was published. Historical-body hashes,
protected artifacts, existing index state and unrelated work remain separate
preservation checks. Independent static implementation review returned scoped
PASS with four nonblocking documentation notes. The registered Status-rendering
proof now uses a patched inventory fixture; its static assertion-site count
remains 23. Live-source reconciliation for that path rests on the standalone suites.
The input-suite preservation count covers test methods only: `fixture` and
`claim_main` also changed, and `prepare_claim_inputs` was added. Requirement
owners resolve by document and heading, so owner-prose changes alone need not
invalidate accounting; the implementation owner records that limitation.
These clarifications change no proof source or recorded execution result.

## DOCS-04 S3a Live Indexed Integration Validation

Live validation dated 2026-09-21 follows scoped independent static review of
this accounting/history implementation. The earlier owned-copy results retain
their original scope. These runs instead used index membership and live
working-tree bytes in Roots, whose staged migration remains uncommitted.
Only the three reviewed accounting inputs were added to the index; every
pre-existing index entry was preserved. This does not establish a clean
checkout or validate older staged blobs as the executed source.

| Evidence | Live Roots observation |
| --- | --- |
| Canonical acceptance through sync | Historical result (functions / assertions / failures): **182 / 3019 / 0** |
| Coverage through sync | 92.7%; coverage scope rss plus rss_demo; tracked src/rss module count 25 |
| Validated inventory | 182 registered; 181 Pact-tagged proofs and tags; 125 Pact sections; one architecture-only proof |
| Standalone inventory | Seven classes / 130 declared methods; not a new standalone execution or an addition to canonical totals |
| Sync write and subsequent check | Both exit 0; zero orphans; check reports no stale targets |
| Reverse-map write and check | Both exit 0; publication reproduces the existing reverse-map bytes |
| Normal Project Status publication | Exit 0 after independently repeating sync and reverse checks; current page regenerated |

The first live sync attempt measured clean acceptance and coverage and rebuilt
the matrix, then refused current-document publication on an authored static
assertion-site count phrased like a suite-total claim. The wording now names
that static count explicitly. The failed record is retained; the successful
retry and check supersede it. This observed ordering demonstrates the stated
per-file publication boundary, not a transaction across matrix and documents.
No validator, proof source or historical body was changed to obtain the pass.

The live run records bind commands, source hashes before/after, output hashes,
index state and protected-file hashes. All twelve TESTING historical bodies
and archive marker bytes survived regeneration; archive receipts remain dated.
The current Acceptance History command now uses the relocated generator path.
Root coverage and retained claim-output artifacts remained unchanged.

Full public hygiene is the final combined integration gate and its result is
bound separately in the integration packet. Review of the resulting delta and
human landing disposition remain separate from command success. The two-suite
migration and later integration-proof redesign are outside this run.


## DOCS-04 S3b Two-Suite Migration Execution

The 2026-09-23 candidate moves the two standalone suites to
tests/crucible/test_proof_support.py and tests/crucible/test_run_coverage.py.
Their catalog suite keys move with them; requirement definitions, method arrays,
the registered proof order, and all proof/helper bodies remain unchanged.
The root bootstrap now uses parents[2], and both files carry the required
tests/ copyright/contact comments. No docs/ Python shim remains.

| Route or control | Observed result |
| --- | --- |
| Pre-move direct baseline | Harness: 17 methods OK; coverage launcher: 11 methods OK. |
| New direct commands | Both suites OK with the same method names and outcomes. |
| Absolute script paths from an unrelated working directory | Both suites OK without PYTHONPATH assistance. |
| Focused unittest discovery | Both suites OK using their exact filename patterns under tests/crucible. |
| Additional observed entrypoints | Old and moved copies ran as __main__ through runpy; each child recorded its actual temporary directory and intended source origins. These are additional observed routes, separate from the uninstrumented direct runs. |
| Stale catalog in an owned indexed copy | Refused specifically because the standalone suite set differs from discovered sources; restored catalog passes. |
| Pre-move generated record against migrated inventory | Refused for standalone identities and source hashes despite equal summary totals; the old record passes against pre-move indexed sources, and the new owner-generated record matches migrated sources. |
| Contact header check | Passed with both moved paths selected by the live index. |
| Live baseline sync check | Historical result (functions / assertions / failures): **182 / 3019 / 0**; 92.7% coverage; 25 tracked Kernel modules; no stale current documents. |

These are repeated routes through the same standalone methods, not additional
proofs. The static inventory stays seven suites / 130 methods, separate from
registered acceptance. Baseline and moved suite runs use the same environment
key set and an owned long-Unicode TEMP path; no short-path parity run is claimed
for this slice. Existing suite children retain their original timeouts and
effects; the observed runner is supplementary evidence, not a sandbox.

The matrix was refreshed by its owner after the exact two-path index migration.
Project Status was checked through its normal owner and is published only if
stale. The implementation packet binds the final hygiene outcome separately.
Generated-record keys are current; the twelve historical TESTING bodies remain
byte-identical, including commands describing their earlier revisions. Catalog
owner headings are unchanged. A fresh current mapping and source binding live
in [the implementation owner](SIGIL_CRUCIBLE.md#docs-04-s3b-two-suite-migration-implementation).

No integration-proof extraction, runtime change, repository promotion or
separation-completion claim follows from these runs. The candidate still needs
scoped implementation review and a later checkpoint disposition.


## Adapter guard runner integration

The registered integration proof in
[tests/integration/test_llm_guard.py](../tests/integration/test_llm_guard.py)
owns `DOCS-04::adapter-guard-verdict`. It invokes the real Kernel adapter and
Crucible HTTP guard/runner: an availability refusal may produce the governed
fallback, but its recorded attempt must still yield the nested runner's error
verdict. Counter and transport state must be restored to the enclosing proof.
The existing Pact adapter proof keeps its response-fixture cases and claim.

```bash
python -B tests/integration/test_llm_guard.py
```

This direct route enables the urllib guard. Effects are process-local import
setup, console output/capture, counter updates and temporary urllib patches;
the fixture intends no file write or external connection. Its bootstrap adds
this checkout's tests and src paths. It is an integration proof, not a claim
that acceptance is Kernel-free or that a urllib patch confines host networking.
The package marker has no executable initialization. Canonical acceptance
registers the function once; it is not a new standalone unittest suite.

The proof-support suite's existing registration checks are adapted only at the
five pinned count/marker sites and the exact integration-module import filter.
Its ordered identity comparison and all other proof obligations remain.
Execution evidence and measured baseline are recorded separately below.


### Adapter guard implementation execution

The candidate passed direct and unrelated-directory integration commands, the
focused adapter/integration pair, the existing standalone module commands,
canonical acceptance and explicit pytest prepend collection and execution of
tests/test_all.py. Direct commands are uninstrumented; a separate observed
imported route records owned TEMP, source hashes, unique defining origins and
the shared facade/harness aliases. The observer installs a terminal socket
tripwire and records no hits.

Owned-copy mutations retain refusal while omitting guard recording, the runner's
guard-error increment, or counter restoration. Each fails its intended checks;
the counter mutation also exposes the leaked nested error. Their positive
control passes. An old catalog fails identity reconciliation; a pre-extraction
matrix record differs in registry and source fields; the current owner-generated
record matches. A first old-record control used a nonexistent parser name and
failed at import; it is retained as a setup failure, not negative evidence.

The standalone runner iterated class identities and invoked the two-class sync
module twice. Its latest record is retained; the earlier invocation was also
successful but its same-label record was overwritten. No extra method total
or separate retained evidence is claimed for that duplicate execution.
All execution records are builder evidence awaiting independent review.

Live sync write/check, reverse-map write/check and normal Status write/check
passed after the candidate's source validation. The first sync attempt rebuilt
the matrix, then blocked all CURRENT_DOCS publication on three older dated
result rows outside the twelve historical regions. Those rows now explicitly
label their historical metric tuples without changing any recorded value.
No validator exception, new masked region or numeric allowlist was added.
The tuple wording is authored historical evidence, not a newly measured
baseline; current measured totals remain in the generated region above.
Final hygiene and its public-byte binding are retained separately.


## DOCS-04 Kernel source import boundary (static AST)

`DOCS-04::kernel-source-without-dev-imports` is implemented by the registered
`test_kernel_sources_have_no_dev_imports` in
[test_demo_reference_pack.py](../tests/test_demo_reference_pack.py). Its subject
is the static Kernel source boundary, broader than the host's demo subject.
It stays beside the existing registered no-demo proof to avoid making a
standalone Crucible suite into a mixed registered/standalone host.

The proof reads every tracked Python source under `src/rss/`, including package
initializers and nested functions. It reuses `tracked_inputs` with a union
predicate for Kernel and alias-source paths; tests-to-tools selection reuse is
intentional. The Kernel is not permitted the same dependency. No path/count
allowlist freezes the current inventory. Empty selection, failed discovery,
missing/unreadable/invalid source and ambiguous relative imports fail the proof.

Forbidden routes are the declared `rss_demo`, `tools`, `examples`, `tests` and
legacy `reference_pack` roots plus aliases derived solely from tracked Python
paths under tests/tools/examples, src outside rss, and repository-root Python
launchers. Derivation includes bare stems and package/module routes, covering
`main`, `integration` and `build_claim_matrix`; bare `__init__` is excluded.
Exact or dot-prefix matching permits unrelated names such as `rss_demo2`.
An alias colliding with `rss` or a standard-library top-level name fails closed.
Documentation is explanatory only and cannot change the matching set.

Validated include-time relative paths are used only after selection succeeds;
their count and set must match the returned absolute paths rebound against the
same once-normalized root. This retains the selector's NUL/strict-UTF-8 and
index/path refusal rules. Relative resolution follows Python package semantics:
an initializer uses its containing package, while another module uses its parent
package. Relative/star forms are future-facing fixture coverage; the reviewed
Kernel census contained none. Edges retain path, line, import kind, resolved
module and imported aliases. Dynamic imports, reflection, generated/untracked
source, runtime import enforcement and host isolation remain outside this claim.

The registered proof includes positive/negative matcher cases, separate hard
failure cases and an actual temporary Git repository outside the checkout.
Real indexed sources exercise selection, reading, parsing, matching and edge
reporting together. A forbidden root-initializer import is detected; its allowed
counterpart passes. A valid Unicode filename must be selected and checked.
Newly indexed Kernel files and new tool aliases must affect the next scan.
The known-bad default Git pathspec `src/rss/**/*.py` is executed as a control:
it misses root-level sources. This is Git pathspec behavior, not Windows-only
behavior, and is distinct from `:(glob)`; the proof uses the reviewed selector.
Syntax/read/discovery failures are not counted as successful forbidden edges.
The owned fixture is closed and removed, and its absence is checked.

```bash
python -B tests/test_demo_reference_pack.py
python -B tests/crucible/test_proof_support.py
```

The host command runs all its registered proofs, including pre-existing demo
fixtures. The new proof reads tracked files, starts local Git processes, writes
and indexes only its owned temporary repository, temporarily patches a read for
a refusal case, and reports checks through the existing harness. It requires
Git and an external writable TEMP; it does not run imported source strings.
The existing no-demo import-walk requirement is unchanged. Boot-under-refusal
remains a separate follow-on, not this static claim or a current closure gate.

### Static guard implementation execution

Implementation execution and preservation are bound by the review packet.
The canonical baseline above is refreshed by its owners after measurement;
the earlier checkpoint results remain historical. One architecture proof is
added; Pact-tagged proofs, tags and sections are unchanged. Standalone method
declarations remain separate from registered execution totals. The proof-support
suite changes only its five registration-count/marker pins; no helper or other
proof body changes there. The retained static guard candidate still requires
independent implementation review and a separate closure disposition.


Reviewed 2026-09-24 candidate results (historical; live working sources, not an
owned-copy substitute). The correction below has its own measured results:

| Route | Recorded result |
| --- | --- |
| Focused static guard | One registered function; check outcomes: 49 passed, none failed; HTTP guard reported no unexpected attempts |
| Host from unrelated working directory | Five functions; check outcomes: 160 passed, none failed |
| Explicit pytest prepend route | 184 passed |
| Canonical baseline measurement | Functions / assertions / failures: **184 / 3070 / 0** |
| Coverage launcher through baseline owner | **92.7%**; Kernel module measure **25** |
| Static proof inventory | Registered **184**; Pact-tagged **181**; Pact tags **181**; sections **125**; non-Pact **3**, including architecture-only **2**; mixed **0** |
| Standalone validation | Seven classes across six modules passed; the input suite initially skipped its selected-shell method, then that method passed separately with an explicit executable |
| Root spelling observation | Long and 8.3 roots produced identical selected-source, alias-set and edge results |

The new registered proof contributes the additional checks; standalone methods
are not added to canonical totals. The first focused attempt stopped on an owned
fixture index setup error, after successful edge checks. It is retained as a
setup failure, not negative-control evidence; the corrected final run passes.
Baseline publication completed without orphans, the reverse map was already
current, and normal Project Status publication followed successful baseline
validation. The final hygiene result and public-byte binding belong to the
implementation packet. Historical bodies and prior receipts remain preserved.


### Static guard import-path restoration correction

The selector import now removes only the repository-root entry it inserted,
using a finally block around the import. An existing entry and its order are
preserved. Cleanup occurs before selection begins and also if the import fails;
normal module-cache behavior is unchanged. This bounds the proof's path effect,
not all process import state or the behavior of future proof modules.

The registered proof adds a successful-scan path comparison, a forced selector
import refusal with a named cause, and a path comparison after that refusal.
The refusal control forces the absent-root branch even when a test launcher
already exposes the root, then restores the caller's actual path object.
An observed child also verifies the already-present-root branch. Substituting
only the reviewed old selector into the new proof fails exactly the two path
restoration assertions, with no setup errors; all other checks still pass.
The canonical command section now states Git and writable external TEMP
requirements at the point of use. Registry identities and categories do not
change in this correction. Baseline and generated bindings are refreshed by
their existing owners after measurement.


Correction execution (live working sources, 2026-09-27):

| Route | Result |
| --- | --- |
| Focused proof, observed child | 52 checks passed; path restored; existing root entry preserved |
| Old-selector substitution | 50 passed, two expected restoration failures, zero errors |
| Full host, unrelated working directory | Five functions; 163 checks passed |
| Proof-support standalone suite | 17 methods passed |
| Pytest execution | 184 passed |
| Acceptance and coverage through baseline owner | 184 / 3073 / 0; 92.7% |

The remaining standalone suites retain the reviewed implementation's execution
records; their unchanged sources and the seven-suite/130-method inventory are
not a claim that every standalone suite was rerun for this correction.


### BUILD-03 Reverse-map Exact Argument Contract

Implemented 2026-09-29; scoped implementation review is pending. The reverse-map
CLI accepts complete --stdout and --check spellings, with -h/--help. Abbreviated
long flags such as --std, --che and --he are refused with parser exit 2 before
build, input selection, check reads or publication. Help exits 0 on stdout;
invalid-argument diagnostics go to stderr with empty stdout. configure_utf8_output
and module setup precede parsing, so help is not described as effect-free.

Only abbreviation policy aligns with the claim matrix; the flag sets differ:
the claim matrix rejects --check, while the reverse map accepts it. Tests mirror
the existing claim-CLI precedent by checking semantic diagnostic substrings,
not the full version-sensitive text or help wrapping. Mixed help follows the
acceptance interpreter's argparse behavior: --unknown --help exits 0,
--stdout=value --help exits 2, and --help --stdout=value exits 0. Bare -- is
also a refusal on the bound interpreter. These are measured interpreter-specific
expectations, not a promise across untested Python versions.

The acceptance executable and complete sys.version are recorded in the packet
and per-run records. This Build independently re-derived all twenty parser
cases on CPython 3.13.13 before validation rather than inheriting the design
reconstruction or the reviewer's different interpreter. Exact modes preserve
their old behavior, including stdout precedence in either combined-flag order,
missing/stale freshness messages and the F2 publication helper.

Deliberately deferred divergence: build_project_status.py, resolve_pact_sections.py,
sync_baseline.py and run_coverage.py retain default long-option abbreviation.
This slice changes no parser policy for those commands and claims no global
CLI consistency or host confinement.

Three appended BuildInputTests methods cover help, argument refusal and real CLI
routes. The existing methods/helpers and their line anchors remain unchanged.
The standalone catalog adds those methods without changing its prior ordering,
requirement edges or registered entries. Inventory now declares 63 input methods
and 133 methods across seven standalone classes. They are not added to canonical
acceptance totals; proof-support registry-count pins remain unchanged.

The candidate's three new methods passed. Against only the retained old generator,
the same methods produced twelve expected failures across the refusal and CLI
methods, zero errors and no skips; the help method passed. Six in-process failures
show four build returns and two help exits where parser refusal was required.
Six child-route failures show four input-discovery returns after accepting a
prefix and two help exits. Those non-Git fixtures are deliberately missing source
families: reaching discovery demonstrates failed parser ordering, not a fixture
setup error. The positive candidate refuses them before that boundary.

A separate owned indexed fixture compares thirty full-spelling cases across
direct/module routes and absent/stale/current output states. Old and candidate
process codes, stdout, stderr and destination bytes are identical in every case;
fixture cleanup is verified. The input suite also protects the other generated
sentinel and directory membership. No negative-control write targets Roots.

The first full input-suite pass ran 63 methods without skips, including the
explicitly selected PowerShell method. Status and inventory suites also passed.
Final runs and owner-generated accounting/publication are recorded separately
below, bound to the final source/catalog. The initial catalog serialization had
sorted the existing method list; its order was restored before final validation.
No existing method or requirement was removed to obtain a passing result.

Final validation used the final source and catalog bytes: 63 input methods and
14 inventory methods passed without errors or skips. The status suite's 16
methods also passed against the unchanged status implementation. The intentional
old-generator retry retained twelve failures, zero errors and zero skips.
Canonical acceptance measured **184 functions / 3073 assertions / 0 failures**,
with **92.7%** statement coverage and **25** tracked Kernel source modules.
The synchronizer rebuilt the matrix and found no baseline-document changes or
orphans. Other standalone suites were not separately rerun in this slice; their
methods remain declared in the catalog, not added to these execution totals.

The reverse map checked current without publication. Project Status first
reported stale accounting, then its ordinary generator republished the page.
The final public hygiene gate checks that generated page and the final authored
bytes together; per-run snapshots distinguish expected staleness from refusal
controls and retain the publication footprint.


### BUILD-03 Acceptance Outcome Before Publication

Implemented candidate, 2026-09-30; independent implementation review pending.
The synchronizer accepts evidence only from a child that exited zero and emitted
exactly one complete canonical stdout verdict with no failures or positive
ERRORS suffix. Missing, malformed, embedded, duplicate and stderr-only verdicts
are refused. Ordinary log lines, Unicode logs, LF/CRLF, a final line without a
newline and an explicit zero ERRORS suffix remain compatible. Stderr is never
the source of counts. No claim is made against a malicious child forging output.

Rejected evidence returns exit 2 with a sync_baseline diagnostic. The --json
payload includes acceptance_error reason/child_exit, baseline null, validated
proof_inventory, empty results, stale_or_changed null, check and
claim_matrix_skipped. Launch/read OSError has no invented child exit. This stops
module counting, coverage, matrix read/write and document preparation/publication;
owned-region/runtime/inventory preflight still precedes acceptance. A child's
own writes are not rolled back. Capture limits, timeouts and cancellation remain
outside this slice; KeyboardInterrupt is not converted to completed evidence.

Clean acceptance is mandatory in default write mode as well as check mode.
--require-clean stays accepted for compatibility, with revised help; the
unreachable flag-only branch and blocked_by_require_clean payload are removed.
Other parser policies are unchanged. Coverage runs acceptance a second time,
so that second run cannot establish the first run's outcome; E1 checks the first
run directly, including late guard errors that leave its counts looking clean.

Normal Status currently concatenates stdout and stderr before JSON extraction.
The required diagnostic after the JSON therefore yields exactly
"could not parse sync_baseline JSON payload (exit 2)", before the missing-baseline
or structured-error checks. The consumer proof retains both real streams and
pins that refusal plus exit 2/no rendering/no publication for existing and absent
page destinations. It does not claim successful structured-error interpretation.
The same parsing limitation for accounting/coverage diagnostics remains a separate
Status-owned BUILD-03 follow-up. No Status production function changes here.

Requirement BUILD-03::acceptance-outcome-before-publication is development-kind
and Crucible-scoped. Its catalog owner is this heading. A class-level requirement
link means the class contains at least one proof of that requirement; it does not
claim every method proves it. The four new AcceptanceOutcomeTests methods and one
new ProjectStatusTests method are standalone infrastructure proofs. At the
2026-09-30 E1 snapshot, eight standalone classes / 138 methods were declared,
separate from canonical
registered proofs; no canonical registration or registration-count pin changes.

Fixtures cover all check/require-clean/no-cov/no-claim combinations, existing and
absent output paths, named rejection causes and valid controls. Observed sync-main
children use real preflight and the unchanged acceptance subprocess helper, with
explicit inventory/downstream-owner stubs; they do not claim a live production
checkout run. Kernel/demo imports are refused in those observed children. Status's
new method temporarily releases its inherited synthetic-only child tripwire to
obtain those real streams, then guards the Status-consumption phase separately.
External owned TEMP, recorded interpreter and a test-only watchdog are fixture
requirements, not a production supervision guarantee. Setup errors/timeouts never
count as negative evidence. The ordinary document owner continues to leave missing
non-owned targets absent; E1 does not introduce document creation behavior.


E1 execution evidence (2026-09-30, CPython 3.13.13):

| Route | Recorded outcome |
| --- | --- |
| Sync standalone, observed entrypoint | 16 methods passed; zero Kernel import attempts |
| Status standalone, observed entrypoint | 17 methods passed; zero Kernel import attempts |
| Inventory standalone | 14 methods passed; zero Kernel import attempts |
| Coverage-launcher compatibility | 11 methods passed; zero Kernel import attempts |
| Old synchronizer, real-child method | Eight expected assertion failures; zero errors or skips |
| Old synchronizer, Status consumer method | One expected assertion failure; zero errors or skips |
| Baseline prewrite check | Exit 1 for the old matrix's changed requirement/suite/source/summary record; no file change |
| Baseline owner write | Exit 0; only claim_matrix.md changed |
| Reverse-map check | Exit 0; no publication |
| Status prewrite check | Expected stale exit 1 for changed standalone accounting |
| Normal Status owner write | Exit 0 after its real baseline/reverse checks; only PROJECT_STATUS.md changed |

The baseline owner measured **184 functions / 3073 assertions / 0 failures**,
**92.7%** statement coverage and **25** tracked Kernel modules. The canonical
registry and its count pins are unchanged. At that 2026-09-30 E1 snapshot,
the generated inventory declared eight standalone classes / 138 methods,
181 Pact-tagged registered proofs and
three non-Pact registered proofs; categories are not summed. No separate pytest,
input-suite or proof-support rerun is claimed for E1; their source bytes are
unchanged, and the normal acceptance/coverage path ran through the baseline owner.

The final public hygiene gate binds the final authored and generated bytes;
only the private handoff is updated afterward. Per-run records retain commands,
interpreter, environment overrides, streams, exits and before/after file manifests.
The negative-control verifier's corrected expected freshness exit is packet
tooling only; both original negative logs and their source composition remain.
No source fix, stream-stripping workaround or changed assertion was needed to
obtain the E1 pass. No staging, checkpoint, push or promotion is implied.

### BUILD-03 Run Command Ownership

Independently reviewed BUILD-03 E2 child ownership on `sync_baseline.run_command`, accepted for local checkpoint on 2026-10-03.
Windows Job Object supervision uses CREATE_SUSPENDED, AssignProcessToJobObject,
membership check, and ResumeThread. Assign-fail requests TerminateProcess and
observes exit. After association, TerminateJobObject results are checked. A
failed request uses a non-blocking direct-exit check and a complete job-membership
query; a dead direct child alone does not confirm shutdown. Query failure or
non-idle membership records shutdown_unconfirmed. Unconfirmed associated shutdown
closes hJob (KILL_ON_JOB_CLOSE) before reader joins; post-resume job-query errors
follow the same close-before-join ordering and preserve the primary diagnostic.
L1 has no production deadline, output byte cap, bounded memory or bounded-shutdown
guarantee. In particular, failed TerminateProcess on the never-associated suspended
child can leave the infinite exit wait or reader joins blocked. Kill-on-close
cannot reach that child; cancellable reader I/O and time bounds remain follow-up.
Idle is
complete F2/K1 PID-list membership, not WaitForSingleObject(hJob). Off Windows,
run_command raises ChildSupervisionError (ownership unavailable). Module-count
git ls-files stays on this helper. Standalone RunCommandOwnershipTests prove
happy-path streams, pipe concurrency, assign-fail observation, truncated-list
non-idle, K4 nested outer-job via a fresh child (not the test runner), in-job
descendant wait, late-assign escaped-grandchild cleanup (rows 2c/4), and an
old-source subprocess.run comparison. Requirement
BUILD-03::run-command-job-ownership is development-kind and Crucible-scoped; its
catalog owner is this heading. The E2 declaration is nine standalone classes /
150 methods, separate from the unchanged canonical registration. The existing
truncated-list method also covers failed termination with live/unknown membership
and post-resume query failure with job close before reader joins. K4 classifies
inner-job creation and limit-setting failures as setup; assignment and membership
failures remain red. The old-runner comparison uses marker absence rather than a
subsecond elapsed-time requirement.


E2 correction validation (2026-10-02, CPython 3.13.13): the ownership class passed
all 12 methods, the full synchronizer suite passed 28, Status passed 17 and
inventory passed 14. These overlapping executions are not added as proof totals.
The first full synchronizer run exposed two unchanged E1 assertions failing on
raw CRLF output. The helper now preserves the earlier text-mode universal-newline
behavior for both streams, pinned against subprocess.run(text=True). Restoring
only the prior Windows helper in an isolated process produces one expected
assertion failure with zero errors or skips. Existing E1 assertions are unchanged.
The earlier 3.14.3 summary remains historical evidence, not an acceptance-
interpreter run. Per-run commands, environment, source hashes, streams and exits
are retained in the correction packet. Owner-generated refresh and final hygiene
are recorded there separately. Independent implementation review subsequently returned PASS; the human authorized the local checkpoint with the catalog wording corrected and the disclosed unassociated-child shutdown limitation retained.
