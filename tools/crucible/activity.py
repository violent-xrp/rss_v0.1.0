"""Fixture activity ledger for BUILD-13 (Windows host). AGPLv3."""
import argparse
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.crucible.public_inputs import checked_path

KINDS = ("server", "watcher", "test", "checker", "generator")
SUITES = ("Kernel", "Crucible", "Taproot", "unclassified")


def utc():
    return datetime.now(timezone.utc).isoformat()


def identity(pid):
    """Return (observation, creation FILETIME). Inspect one Windows process handle."""
    if pid is None or os.name != "nt":
        return "unknown", None
    if not 0 < pid <= 0xffffffff:
        raise ValueError("PID must be a positive DWORD")
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
    api.OpenProcess.restype = wintypes.HANDLE
    api.CloseHandle.argtypes = (wintypes.HANDLE,)
    api.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    api.WaitForSingleObject.restype = wintypes.DWORD
    api.GetProcessTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
    handle = api.OpenProcess(0x100000 | 0x1000, False, pid)  # SYNCHRONIZE | QUERY_LIMITED_INFORMATION
    if not handle:
        return ("ended" if ctypes.get_last_error() == 87 else "unknown"), None
    try:
        times = [wintypes.FILETIME() for _ in range(4)]
        if not api.GetProcessTimes(handle, *(ctypes.byref(t) for t in times)):
            return "unknown", None
        birth = (times[0].dwHighDateTime << 32) | times[0].dwLowDateTime
        wait = api.WaitForSingleObject(handle, 0)
        return {0: "ended", 258: "running"}.get(wait, "unknown"), str(birth)
    finally:
        api.CloseHandle(handle)


def status(row):
    if row["ended_at"]:
        return "ended"
    observed, birth = identity(row["pid"])
    if observed == "running":
        if not row["process_created"]:
            return "unknown"
        if birth != row["process_created"]:
            return "ended"
    return observed


def fold(path):
    runs = {}
    try:
        stream = path.open("rb")
    except FileNotFoundError:
        return runs
    with stream:
        for line_no, line in enumerate(stream, 1):
            if not line.endswith(b"\n"):
                raise ValueError(f"incomplete activity event at line {line_no}")
            event = json.loads(line)
            key = event["run_id"]
            if event["version"] != 1:
                raise ValueError("unsupported activity schema")
            if event["event"] == "start" and key not in runs:
                runs[key] = dict(event, ended_at=None, exit_result=None)
            elif event["event"] == "bound" and key in runs and not runs[key]["ended_at"]:
                runs[key]["port"] = event["port"]
            elif event["event"] == "end" and key in runs and not runs[key]["ended_at"]:
                runs[key].update(ended_at=event["ended_at"], exit_result=event["exit_result"],
                                 result_source=event["result_source"], tests_run=event.get("tests_run"))
            else:
                raise ValueError(f"conflicting activity event at line {line_no}")
    return runs


def append(directory, event):
    import msvcrt
    directory.mkdir(parents=True, exist_ok=True)
    path = checked_path(directory / "activity.jsonl")
    # Windows releases the byte-range lock when this handle closes, including on crash.
    with checked_path(directory / "activity.lock").open("a+b") as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        try:
            runs = fold(path)
            existing = runs.get(event["run_id"])
            if event["event"] == "end":
                if existing is None:
                    raise ValueError("unknown run ID")
                if event.get("tests_run") is not None and existing["kind"] != "test":
                    raise ValueError("test counts apply only to test runs")
                if existing["ended_at"]:
                    if (existing["exit_result"], existing.get("tests_run")) == (
                            event["exit_result"], event.get("tests_run")):
                        return
                    raise ValueError("conflicting exit result")
            elif event["event"] == "bound":
                if not existing or existing["ended_at"] or existing["kind"] != "server":
                    raise ValueError("port observation requires an open server run")
            elif existing:
                raise ValueError("duplicate run ID")
            with path.open("ab") as out:
                out.write(json.dumps(event, allow_nan=False).encode() + b"\n")
                out.flush()
                os.fsync(out.fileno())
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)


def start(args, kind, pid, label, port=None):
    root = checked_path(args.root)
    top, head = subprocess.check_output(
        ["git", "--no-optional-locks", "-C", str(root), "rev-parse", "--show-toplevel", "HEAD"],
        text=True, encoding="utf-8").splitlines()
    if not root.samefile(top):
        raise ValueError("specify the worktree root")
    run = str(uuid.uuid4())
    suite = getattr(args, "suite", None)
    if any(not s.strip() or not s.isprintable() or len(s) > 100
           for s in (args.callsign, args.app, label)):
        raise ValueError("use short printable labels for owner, app and command")
    if port is not None and not 1 <= port <= 65535:
        raise ValueError("port must be in 1..65535")
    if suite and kind != "test":
        raise ValueError("a suite tag applies only to a test")
    append(args.state_dir, dict(version=1, event="start", run_id=run, kind=kind,
           callsign=args.callsign, app=args.app, attribution="self-declared",
           worktree=top, head=head, command_label=label, pid=pid, process_created=identity(pid)[1],
           port=port, started_at=utc(), suite=(suite or "unclassified") if kind == "test" else None))
    return run


def end(directory, run, result, source, tests_run=None):
    if tests_run is not None and tests_run < 0:
        raise ValueError("test count must be nonnegative")
    append(directory, dict(version=1, event="end", run_id=run, ended_at=utc(),
                           exit_result=result, result_source=source, tests_run=tests_run))


def run_worker(args, kind, label, work):
    run = start(args, kind, os.getpid(), label)
    result = 1
    try:
        print(json.dumps({"run_id": run}), flush=True)
        result = work(run) or 0
        return result
    except KeyboardInterrupt:
        result = 130
        return result
    finally:
        end(args.state_dir, run, result, "wrapper")


def cli(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--state-dir", required=True, type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("list")
    listing.add_argument("--json", action="store_true", help="Emit JSON (default)")
    record = commands.add_parser("record").add_subparsers(dest="event", required=True)
    begin = record.add_parser("start")
    begin.add_argument("--kind", choices=KINDS, required=True)
    begin.add_argument("--label", required=True)
    begin.add_argument("--pid", type=int)
    begin.add_argument("--port", type=int)
    begin.add_argument("--suite", choices=SUITES)
    finish = record.add_parser("end")
    finish.add_argument("--id", required=True)
    finish.add_argument("--exit", type=int)
    finish.add_argument("--tests-run", type=int, help="Self-declared count for this one suite")
    serve = commands.add_parser("serve")
    serve.add_argument("--port", type=int, default=0)
    watch = commands.add_parser("watch")
    watch.add_argument("--role", choices=("CX", "CL", "GK RSS Team", "GM"), required=True)
    watch.add_argument("--mode", choices=("normal", "speed"), default="normal")
    watch.add_argument("--once", action="store_true")
    for sub in (begin, serve, watch):
        sub.add_argument("--root", type=Path, required=True)
        sub.add_argument("--callsign", required=True)
        sub.add_argument("--app", required=True)
    args = parser.parse_args(argv)
    if not args.state_dir.is_absolute():
        raise ValueError("external state directory must be absolute")
    args.state_dir = checked_path(args.state_dir)
    if any((p / ".git").exists() for p in (args.state_dir, *args.state_dir.parents)):
        raise ValueError("state directory must be outside worktrees")
    if args.command == "list":
        rows = fold(checked_path(args.state_dir / "activity.jsonl"))
        print(json.dumps([dict(row, status=status(row)) for row in rows.values()]))
    elif args.command == "record":
        if args.event == "start":
            print(start(args, args.kind, args.pid, args.label, args.port))
        else:
            end(args.state_dir, args.id, args.exit, "self-declared", args.tests_run)
    elif args.command == "serve":
        def serve_fixture(run):
            from tools.crucible.workbench import Workbench
            from tools.crucible.workbench_server import WorkbenchServer
            model = Workbench(args.root, state_dir=args.state_dir)
            model.snapshot()
            model.seed_sources()
            with WorkbenchServer(args.port, model) as server:
                append(args.state_dir, dict(version=1, event="bound", run_id=run, port=server.server_port))
                print(f"Sigil Crucible: {server.url}", flush=True)
                server.serve_forever()
        return run_worker(args, "server", "workbench serve", serve_fixture)
    else:
        def watch_fixture(_run):
            from tools.crucible import sigil_crucible
            from importlib.util import find_spec
            if find_spec("tools.crucible.mailbox_cli") is None:
                raise ValueError("watch requires a mailbox-enabled fixture code copy")
            command = ["--root", str(args.root), "mailbox", "--state-dir", str(args.state_dir),
                       "--role", args.role, "watch", "--mode", args.mode]
            if args.once:
                command.append("--once")
            return sigil_crucible.main(command)
        return run_worker(args, "watcher", "mailbox watch", watch_fixture)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(cli())
    except (ImportError, KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"activity: {exc}")
