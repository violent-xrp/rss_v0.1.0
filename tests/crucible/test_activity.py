# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""BUILD-13 fixture checks. Run with -B on a Windows fixture code copy."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
from tools.crucible import activity
import test_crucible_navigation as fixtures

DESK = os.environ.get("RSS_ACTIVITY_FIXTURE_CODE")


@contextmanager
def unchanged(*directories):
    """Observe transient creates, deletes, size and write changes throughout each tree."""
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.FindFirstChangeNotificationW.argtypes = (wintypes.LPCWSTR, wintypes.BOOL, wintypes.DWORD)
    api.FindFirstChangeNotificationW.restype = wintypes.HANDLE
    api.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    api.FindCloseChangeNotification.argtypes = (wintypes.HANDLE,)
    handles = []
    def snapshot():
        return {p: hashlib.sha256(p.read_bytes()).digest() if p.is_file() else None
                for directory in directories for p in directory.rglob("*")}
    before = snapshot()
    try:
        for directory in directories:
            handle = api.FindFirstChangeNotificationW(str(directory), True, 1 | 2 | 8 | 16)
            if handle == ctypes.c_void_p(-1).value:
                raise ctypes.WinError(ctypes.get_last_error())
            handles.append(handle)
        yield
        for directory, handle in zip(directories, handles):
            if api.WaitForSingleObject(handle, 0) != 258:
                raise AssertionError(f"write notification in {directory}")
        if before != snapshot():
            raise AssertionError("fixture content changed during a read")
    finally:
        for handle in handles:
            api.FindCloseChangeNotification(handle)


class ActivityTests(unittest.TestCase):
    write = fixtures.CrucibleNavigationTests.write
    save = fixtures.CrucibleNavigationTests.save

    def setUp(self):
        if os.name != "nt":
            self.skipTest("Windows worker identity and locking")
        fixtures.CrucibleNavigationTests.setUp(self)
        subprocess.run(["git", "-C", str(self.root), "add", "."], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(self.root), "-c", "user.name=Fixture",
                        "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgSign=false",
                        "commit", "-m", "fixture"], check=True, capture_output=True)
        self.external = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.state = self.external / "state"
        self.owner = ["--root", str(self.root), "--app", "fixture"]
        self.script = ROOT / "tools/crucible/activity.py"

    def cmd(self, *args, script=None):
        return [sys.executable, "-I", "-B", str(script or self.script),
                "--state-dir", str(self.state), *args]

    def rows(self):
        return json.loads(subprocess.check_output(self.cmd("list", "--json")))

    def manual(self, owner, suite, pid):
        return subprocess.check_output(self.cmd("record", "start", *self.owner,
            "--callsign", owner, "--kind", "test", "--label", "focused tests",
            "--pid", str(pid), "--suite", suite), text=True).strip()

    def test_concurrent_declarations_end_and_read_purity(self):
        with unchanged(self.root, self.external):
            self.assertEqual(self.rows(), [])
        with ThreadPoolExecutor() as writers:
            ids = list(writers.map(self.manual, ["CX", "GM", "CL"],
                                   ["Kernel", "Crucible", "Taproot"], [os.getpid()] * 3))
        with unchanged(self.root, self.external):
            rows = {r["run_id"]: r for r in self.rows()}
        self.assertEqual([(rows[k]["callsign"], rows[k]["suite"]) for k in ids],
                         [("CX", "Kernel"), ("GM", "Crucible"), ("CL", "Taproot")])
        for row in rows.values():
            self.assertEqual((row["status"], row["attribution"]), ("running", "self-declared"))
            self.assertTrue(self.root.samefile(row["worktree"]))
            self.assertEqual(row["head"], subprocess.check_output(
                ["git", "-C", str(self.root), "rev-parse", "HEAD"], text=True).strip())
        end = self.cmd("record", "end", "--id", ids[0], "--exit", "3", "--tests-run", "7")
        subprocess.run(end, check=True)
        subprocess.run(end, check=True)
        row = next(r for r in self.rows() if r["run_id"] == ids[0])
        self.assertEqual((row["status"], row["exit_result"], row["result_source"]),
                         ("ended", 3, "self-declared"))
        self.assertEqual((row["suite"], row["tests_run"]), ("Kernel", 7))
        self.assertEqual(len((self.state / "activity.jsonl").read_bytes().splitlines()), 4)

    def test_reuse_inaccessible_process_and_partial_append(self):
        self.manual("GM", "Crucible", os.getpid())
        row, = self.rows()
        with patch.object(activity, "identity", return_value=("running", "different birth")):
            self.assertEqual(activity.status(row), "ended")
        with patch.object(activity, "identity", return_value=("unknown", None)):
            self.assertEqual(activity.status(row), "unknown")
        path = self.state / "activity.jsonl"
        with path.open("ab") as stream:
            stream.write(b'{"version"')
        with unchanged(self.root, self.external):
            result = subprocess.run(self.cmd("list"), capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"incomplete activity event", result.stderr)

    def test_serve_worker_and_abrupt_exit(self):
        with subprocess.Popen(self.cmd("serve", *self.owner, "--callsign", "CX"),
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as worker:
            try:
                import time
                deadline = time.monotonic() + 30
                while time.monotonic() < deadline:
                    if worker.poll() is not None:
                        self.fail(worker.communicate())
                    if any(r["port"] for r in self.rows()):
                        break
                    time.sleep(0.1)
                row, = self.rows()
                self.assertEqual((row["pid"], row["status"]), (worker.pid, "running"))
                self.assertGreater(row["port"], 0)
            finally:
                worker.terminate()
                worker.wait(timeout=10)
        row, = self.rows()
        self.assertEqual((row["status"], row["ended_at"], row["exit_result"]), ("ended", None, None))

    def test_server_start_failure_is_recorded(self):
        import socket
        with socket.socket() as occupied:
            occupied.bind(("127.0.0.1", 0))
            occupied.listen()
            result = subprocess.run(self.cmd("serve", *self.owner, "--callsign", "CX",
                                    "--port", str(occupied.getsockname()[1])), capture_output=True, timeout=30)
        row, = self.rows()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((row["status"], row["port"], row["exit_result"]), ("ended", None, 1))

    @unittest.skipUnless(DESK, "supply disposable Desk code copy for integration")
    def test_two_watch_workers_share_the_ledger(self):
        import time
        workers = []
        try:
            for owner in ("CL", "GM"):
                command = self.cmd("watch", *self.owner, "--callsign", owner, "--role", owner,
                                   script=Path(DESK) / "tools/crucible/activity.py")
                workers.append(subprocess.Popen(command, stdout=subprocess.DEVNULL))
            deadline = time.monotonic() + 20
            while time.monotonic() < deadline:
                if len(self.rows()) == 2 or any(w.poll() is not None for w in workers):
                    break
                time.sleep(0.1)
            rows = {r["callsign"]: (r["pid"], r["status"], r["attribution"]) for r in self.rows()}
            self.assertEqual(rows, {owner: (worker.pid, "running", "self-declared")
                                    for owner, worker in zip(("CL", "GM"), workers)})
        finally:
            for worker in workers:
                worker.terminate()
                worker.wait(timeout=10)
        self.assertTrue(all(r["status"] == "ended" for r in self.rows()))

    @unittest.skipUnless(DESK, "supply disposable Desk code copy for integration")
    def test_reference_reads_and_watch(self):
        code = Path(DESK) / "tools/crucible"
        def desk(*args, **kwargs):
            return subprocess.check_output([sys.executable, "-I", "-B", str(code / "sigil_crucible.py"),
                                            "--root", str(self.root), *args], **kwargs)
        mail = ["mailbox", "--state-dir", str(self.state)]
        def reads():
            desk("--json", "workbench", "--state-dir", str(self.state))
            desk(*mail, "--role", "CL", "list")
            return desk(*mail, "--role", "CL", "next")
        with unchanged(self.root, self.external):
            reads()
        packet = dict(task="BUILD-03", recipient="CL", subject="Fixture", ask="Fixture review",
                      files=["tools/example.py"], evidence="")
        request = json.loads(desk(*mail, "--role", "CX", "post", input=json.dumps(packet).encode()))
        with unchanged(self.root, self.external):
            self.assertEqual(json.loads(reads())["id"], request["id"])
        result = subprocess.check_output(self.cmd("watch", *self.owner, "--callsign", "CL",
            "--role", "CL", "--once", script=code / "activity.py"))
        self.assertIn(b"relay_pending", result)
        row, = self.rows()
        self.assertEqual((row["kind"], row["status"], row["exit_result"]), ("watcher", "ended", 0))


if __name__ == "__main__":
    unittest.main()
