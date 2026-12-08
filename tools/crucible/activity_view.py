"""Read-only observations for the local RSS activity view. No job dispatch."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import threading
import time

from tools.crucible import activity
from tools.crucible.cl_inbox_watch import observation
from tools.crucible.public_inputs import NavigationError, canonical, checked_path, relative_path
from tools.crucible.relay_reference import read, watcher_status

ERRORS = (OSError, TypeError, KeyError, ValueError, OverflowError, AttributeError, subprocess.SubprocessError)
SCAN_LOCK = threading.Lock()
CACHE = {}

# Only direct script invocations and explicit test paths under the permitted roots.
# Do not send raw command lines to the web server, even for a matching process.
SCAN = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
$roots = ConvertFrom-Json $env:RSS_ACTIVITY_ROOTS
$hosts = "Name='python.exe' OR Name='pythonw.exe' OR Name='node.exe' OR Name='pwsh.exe' OR Name='powershell.exe' OR Name='pytest.exe' OR Name='bash.exe' OR Name='cmd.exe'"
foreach ($proc in Get-CimInstance Win32_Process -Filter $hosts -OperationTimeoutSec 4) {
  if (!$proc.CommandLine -or $proc.ProcessId -eq $PID) { continue }
  $tokens = [regex]::Matches($proc.CommandLine, '"([^"]*)"|[^\s"]+')
  for ($i=1; $i -lt $tokens.Count; $i++) {
    $s=$tokens[$i].Value.Trim('"').Replace('/','\')
    if ($s -in '-c','-Command','-EncodedCommand','-e','--eval','-CommandWithArgs') { break }
    if ($s -match '^-[a-z]+$' -and $s -notin '-m','-File','-f') { continue }
    if ($s -notmatch '^[A-Za-z]:\\') { continue }
    foreach ($root in $roots) {
      if (!$s.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)) { continue }
      $relative = $s.Substring($root.Length+1)
      if ($relative -match '(^|\\)(\.|local[. ]*(\\|$))' -or $relative.Contains(':')) { break }
      if ($s -match '\.(py|pyw|cjs|mjs|js|ps1|cmd|bat|sh)$' -or $s -match '\\tests(\\crucible)?\\?$') {
        [ordered]@{pid=$proc.ProcessId; birth=$proc.CreationDate.ToFileTimeUtc().ToString(); path=$s; host=$proc.Name} | ConvertTo-Json -Compress
      }
    }
    break
  }
}
"""


def scan(roots):
    if os.name != "nt":
        raise OSError("Windows observer unavailable")
    key = tuple(str(p) for p in roots)
    with SCAN_LOCK:
        if key not in CACHE or time.monotonic() - CACHE[key][0] > 8:
            exe = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
            result = subprocess.run([str(exe), "-NonInteractive", "-NoProfile", "-Command", SCAN],
                                    env={**os.environ, "RSS_ACTIVITY_ROOTS": json.dumps(key)},
                                    timeout=7, capture_output=True, check=True,
                                    creationflags=subprocess.CREATE_NO_WINDOW)
            rows = [json.loads(line) for line in result.stdout.decode("utf-8-sig").splitlines() if line]
            CACHE.clear()
            CACHE[key] = (time.monotonic(), rows)
        return CACHE[key][1]


def started(birth):
    if birth:
        return datetime.fromtimestamp(int(birth)/10_000_000 - 11644473600, timezone.utc).isoformat()


def observed_scripts(roots, processes, seen):
    for item in processes:
        path = Path(item["path"])
        if not path.is_absolute() or ".." in path.parts:
            continue
        root = next((p for p in roots if path.is_relative_to(p)), None)
        if not root:
            continue
        try:
            source = relative_path(path.relative_to(root).as_posix())
            checked_path(path)
        except (NavigationError, OSError):
            continue
        pid = int(item["pid"])
        state, birth = activity.identity(pid)
        # WMI creation time has microsecond resolution, FILETIME has 100 ns.
        if state != "running" or not birth or int(birth)//10 != int(item["birth"])//10 or pid in seen:
            continue
        lower = source.lower()
        test = (lower == "tests" or lower.startswith("tests/") or path.name.lower().startswith("test_")
                or lower == "run_coverage.py" or lower.endswith((".test.js", ".test.cjs")))
        suite = None
        if test:
            suite = ("Taproot" if root.name.casefold() == "rss-taproot" else
                     "Crucible" if lower.startswith("tests/crucible") else
                     "Kernel" if lower.startswith("tests/test_") and lower != "tests/test_all.py" else
                     "unclassified")
        seen.add(pid)
        yield dict(kind="test" if test else "script", label=source, worktree=str(root),
                   pid=pid, state="running", source="Windows process", started=started(birth),
                   suite=suite, app=item["host"])


def snapshot(model, checks, port, *, observe=scan):
    root, directory = model.root, model.state.directory
    local = directory / "rss-local"
    rows, warnings, seen = [], [], set()
    roots = [root] + ([model.taproot] if model.taproot else [])
    for tree in (getattr(model, "_last_snapshot", None) or {}).get("data", {}).get("git", {}).get("worktrees", []):
        if tree.get("path") and Path(tree["path"]).is_absolute() and Path(tree["path"]) not in roots:
            roots.append(Path(tree["path"]))

    def service(label, kind, pid, birth, state, detail="", **extra):
        rows.append(dict(label=label, kind=kind, state=state, pid=pid, worktree=str(root),
                         source="Workbench" if kind == "server" else "RSS controls",
                         started=started(birth), detail=detail, **extra))
        if state in ("running", "watching", "paused"):
            seen.add(pid)

    pid = os.getpid()
    service("Crucible workbench", "server", pid, activity.identity(pid)[1], "running", port=port)
    try:
        config = read(local / "desk.json")
        if canonical(config["workspace"]) != canonical(root):
            raise ValueError("workspace")
        watch = config["watcher"]
        service("CX return watcher", "watcher", watch["pid"], watch["created"],
                watcher_status(config, Path(config["pins"])),
                watch["mode"] + " · " + ", ".join(watch["senders"]), location=config["desk"])
        beat = read(local / "cl-watch.json", 8192)
        mailbox = read(Path(config["desk"]) / "state/relay-desk.json", 16*1024*1024)
        if mailbox["project"] != "RSS":
            raise ValueError("different mailbox")
        pending = [r["id"] for r in mailbox["relays"] if r["recipient"] == "CL" and r["status"] == "waiting"]
        state = observation(local, config["cl_target"]["session"], pending)
        service("CL inbox pickup", "watcher", beat["pid"], beat["created"], state,
                "Heartbeat · " + datetime.fromtimestamp(beat["checked"], timezone.utc).isoformat())
    except ERRORS:
        warnings.append("Some Desk workers could not be verified.")
    for job in checks["jobs"]:
        result = job.get("result", {}).get("summary", {})
        rows.append(dict(kind="checker", state=job["status"], worktree=str(root), label=job["title"],
                         run_id=job["id"], source="Checker queue", started=job.get("started_at") or job["queued_at"],
                         ended=job.get("finished_at"), detail=" · ".join(f"{v} {k}" for k,v in result.items())))
    try:
        path = checked_path(directory / "activity.jsonl")
        if path.exists() and path.stat().st_size > 8*1024*1024:
            raise ValueError("oversize")
        for log in activity.fold(path).values():
            if canonical(log["worktree"]) not in {canonical(p) for p in roots}:
                continue
            state = activity.status(log)
            if state == "running" and log["pid"] in seen:
                continue
            if state == "running":
                seen.add(log["pid"])
            rows.append(dict(kind=log["kind"], state=state, label=log["command_label"], worktree=log["worktree"],
                             pid=log["pid"], run_id=log["run_id"], port=log.get("port"), suite=log.get("suite"),
                             started=log["started_at"], ended=log.get("ended_at"), exit=log.get("exit_result"),
                             tests=log.get("tests_run"), app=log["app"], head=log["head"],
                             source="Ledger · self-declared", owner=log["callsign"]))
    except ERRORS:
        warnings.append("Activity ledger incomplete, invalid or too large. History may be missing.")
    try:
        rows.extend(observed_scripts(roots, observe(roots), seen))
    except ERRORS:
        warnings.append("Windows script scan unavailable. Only registered activity is shown.")
    rows.sort(key=lambda row: str(row.get("started") or ""), reverse=True)
    past = {"ended", "completed", "failed"}
    current = [r for r in rows if r["state"] not in past]
    history = [r for r in rows if r["state"] in past]
    return dict(observed=activity.utc(), rows=current + history[:100], warnings=warnings,
                omitted_history=max(0, len(history)-100), root=str(root))
