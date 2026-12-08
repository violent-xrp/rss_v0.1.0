# BUILD-13 · Crucible activity ledger

CR reserved this proposal on 2026-11-30. Roots owns development. S0 and
S1 below retain their original inspection and fixture boundaries.

## S2 · Activity in the workbench

On 2026-12-07 CR requested a tabbed view. Open Activity in the sidebar.
Running shows verified active workers, active checker jobs and observed
scripts. Tests and Scripts separate current observations from the source
inventory, grouped by folder. Services includes paused or stale watchers.
History shows up to 100 ended records from the selected workbench's
external activity.jsonl and checks from this server session. Checkers
report their own findings. An exit code alone does not establish a pass.

The read-only /api/activity route shares the workbench token. It reads the
project's existing state directory and checks process start times against
PIDs. Owner, app, label and test counts supplied to the ledger are declarations.
On Windows a bounded local process query observes supported interpreters
with absolute project script or test paths. The response contains no raw
argument vectors or message bodies. Relative paths, unregistered short
runs and inaccessible processes can be missed. Record those runs with
the S1 start/end commands against the workbench's external state directory.
The panel does not launch, stop or reconfigure workers. Its coverage is
independent of the size of the script and test inventories.

Check with `python -B -m unittest discover -s tests/crucible -p test_activity_view.py`
and `node --test tests/crucible/test_activity_view.cjs`. Verify the live
server port and process IDs separately. Keep fixture checks off the live Desk.

## S0 · Finding the right copy

Roots `root-down-to-hell` was at `a5d50a0`. The operational Relay Desk uses a
separate checkout with detached HEAD `a31aea6`, a restore snapshot whose parent
is that Roots commit. At inspection the Desk also had nine modified tracked
files and six untracked files, including its mailbox modules and tests. Use
the Desk's working files and candidate manifest to reproduce its behavior.
CX inspected both checkouts. GK inspected Roots only. The private Roots handoff
records the local paths.

The Desk launcher selects its Python interpreter, checkout and external state
directory. It invokes `sigil_crucible.py mailbox --state-dir <directory>`.
The caller selects CX, CL, GM or `GK RSS Team` with `--role`. CX posts a
request. Reviewers post a bound reply for an exact pending ID. A CLI role
selects routing and carries no identity proof.

| Operation | Meaning |
| --- | --- |
| `list` | Read unread metadata. |
| `next [--id ID]` | Read a pending body and, for a reviewer, its reply template. |
| `post [--id ID]` | Read a CX request or an exact reviewer reply from stdin and update the mailbox. |
| `done --id ID --sha256 HASH` | Acknowledge that recipient's pending body by its hash. |
| `watch` | Observe pending mail. Normal checks every 600 seconds and Speed every 30. CX may select a return pin and pin digest for thread cues. |

The mailbox is a separate schema-v3 JSON object at `<desk-state>/relay-desk.json`.
It stores the project and mailbox binding, relay IDs, roles, request/reply
bodies and hashes, verdicts, status and acknowledgements. Return pins bind
sender, recipient, mailbox, destination chat and workspace, executable and
digest, and synthetic/live mode. Queued cue receipts live in
`<desk-state>/relay-thread-cues/`. The IDE destination pin is distinct from
a return pin. CL and GM had Normal return watchers at inspection. The GK
recipient exists. Its older return pin references an absent executable, and
access to the Desk from the GK runner is unverified.

## S1 · Using the fixture CLI

In these examples `activity` means `python -I -B tools/crucible/activity.py`
from a disposable **code copy**. Set STATE to an absolute, external fixture
directory and ROOT to the top of the fixture Git worktree with a commit.
Give each invocation the same STATE. The editor's `workflow-receipts/` and
the ledger are siblings. Use a disposable copy of the mailbox-enabled Desk
modules for the watch case. Do not point fixture commands at the operating Desk.

```text
activity --state-dir STATE list --json
activity --state-dir STATE record start --kind test --suite Crucible --root ROOT --callsign CX --app Codex --label "focused fixture checks" --pid PID
activity --state-dir STATE record end --id RUN_ID --exit 0 --tests-run 5
activity --state-dir STATE serve --root ROOT --callsign CX --app Codex --port 0
activity --state-dir STATE watch --root ROOT --callsign CL --app Claude --role CL --once
```

`record start` prints a run ID. It supports server, watcher, test, checker and
generator labels. It records the supplied PID's observed Windows creation time
when available. A manually supplied PID, port or result describes the caller's
claim. Callsign and app are always **self-declared**. A suite tag groups a test
run under Kernel, Crucible, Taproot or unclassified. A manual count belongs to
that run only. S1 neither runs test commands nor splits suites.

The two wrappers execute fixed operations in the recording process. Serve uses
the existing loopback workbench and records the port after bind. Watch uses
the existing local mailbox watcher with no delivery pins. Existing processes
are outside their coverage. The ledger stores a command label and never copies
the worker's arguments, mailbox bodies or environment.

Writers serialize start, bound-port and end events in `activity.jsonl` under a
Windows byte-range lock in the sibling `activity.lock`. Each append is flushed
to disk. A malformed or incomplete event reports an error. Reads leave the
ledger intact. The JSON list folds events into one row per run. A matching
live PID **and** creation time yields running. Exit, PID reuse or a recorded
end yields ended. Insufficient evidence yields unknown. After abrupt exit,
the finish time and exit result remain unknown unless separately recorded.

## Fixture proof and review

Run `tests/crucible/test_activity.py -v` with Python's `-I -B` from a disposable
code snapshot. Include sibling `test_crucible_navigation.py` for the fixture
builder. For the mailbox integration case, set `RSS_ACTIVITY_FIXTURE_CODE` to
a disposable copy of the Desk's `tools/crucible` tree with the candidate
`activity.py` alongside its existing CLI. The tests construct and commit their
own temporary Git data and use separate temporary state.

Proof covers concurrent writers, distinct declarations and suite tags, retrying
a finish, abrupt exit, port binding failure, simulated PID reuse and denied
inspection, incomplete writes, and fixed watch/serve wrappers. For read purity,
compare trees and monitor Windows filesystem notifications during reads on both
empty and populated fixture state, including the fixture Git directory.
Independent review is pending. A non-authoring family can reproduce these
cases from the same candidate before CR decides on further use.
