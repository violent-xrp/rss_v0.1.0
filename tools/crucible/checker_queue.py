"""In-memory single-worker queue for one read-only Crucible checker.

AGPLv3; see LICENSE/LICENSE_INDEX.md. No command strings, shell, kernel imports,
test execution, generated output or persistent scheduler. History ends on stop.
"""
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import threading
import time
import uuid

from tools.crucible.navigation import NavigationError, Project


def now():
    return datetime.now(timezone.utc).isoformat()


def check_project(root: Path) -> dict:
    project = Project(root)
    findings = project.check()
    result = project.envelope({"findings": findings})
    return {"findings": findings, "inputs": result["inputs"],
            "summary": {level: sum(f["level"] == level for f in findings)
                        for level in ("error", "warning", "info")},
            "scope": "Public document links/IDs, queue owners and declared proof definitions. No test bodies or cataloged commands run. No acceptance decision."}


class CheckerQueue:
    """At most one running checker, three waiting jobs and ten retained jobs."""
    def __init__(self, root: Path):
        self.root = root
        self.jobs = []
        self.lock = threading.RLock()
        self.worker = None

    def submit(self, body: dict) -> dict:
        if body != {"kind": "navigation"}:
            raise NavigationError("Only the fixed navigation checker is runnable; no commands or test dispatch")
        with self.lock:
            if sum(job["status"] == "queued" for job in self.jobs) >= 3:
                raise NavigationError("Checker waiting queue is full (3 jobs)")
            job = {"id": "check:" + uuid.uuid4().hex, "kind": "navigation", "status": "queued",
                   "queued_at": now(), "title": "Public documents, queue and proof declarations"}
            self.jobs.append(job)
            if not self.worker or not self.worker.is_alive():
                self.worker = threading.Thread(target=self._run, daemon=True)
                self.worker.start()
            return deepcopy(job)

    def _run(self):
        while True:
            with self.lock:
                job = next((j for j in self.jobs if j["status"] == "queued"), None)
                if job is None:
                    self.worker = None
                    return
                job.update(status="running", started_at=now())
            started = time.monotonic()
            try:
                result = check_project(self.root)
                outcome = {"status": "completed", "result": result}
            except Exception as exc:
                # A failed observer is never a zero-finding pass.
                outcome = {"status": "failed", "error": f"{type(exc).__name__}: {exc}"}
            with self.lock:
                job.update(**outcome, finished_at=now(), elapsed_seconds=round(time.monotonic() - started, 3))
                self.jobs[:] = self.jobs[-10:]

    def snapshot(self) -> dict:
        with self.lock:
            return {"jobs": deepcopy(self.jobs), "running": any(j["status"] == "running" for j in self.jobs),
                    "scope": "Only the fixed read-only checker runs. Session history (last 10); restart clears it. Kernel gates, generators and Git changes are unavailable."}
