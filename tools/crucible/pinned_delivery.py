"""Explicit, RSS-bound Codex queue cues for pending reviewer replies."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile
import uuid

from tools.crucible.decision_records import hash_text, strict
from tools.crucible.navigation import NavigationError, json_object
from tools.crucible.public_inputs import checked_path
from tools.crucible.relay_desk import ROLES
from tools.crucible.workbench import digest, read_external


PIN_FIELDS = (
    "project", "sender", "recipient", "mailbox_sha256", "thread_id",
    "thread_cwd", "executable", "executable_sha256", "synthetic",
)
ROUTE = {"project": "RSS", "sender": "CL", "recipient": "CX"}
ACK = re.compile(r"Queued message ([0-9a-f-]{36}) for thread ([0-9a-f-]{36})\.?")
PIN_LIMIT = 16 * 1024
OUTPUT_LIMIT = 32 * 1024
QUEUE_TIMEOUT = 15


class DeliveryBlocked(NavigationError):
    """A single cue cannot proceed, but the route is still usable."""

    def __init__(self, event, message):
        super().__init__(message)
        self.event = event


def relay_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"RSS-[RN]-[0-9]{4}", value):
        raise NavigationError("exact RSS relay ID required")
    return value


def _uuid(value):
    try:
        parsed = uuid.UUID(value) if isinstance(value, str) else None
    except ValueError:
        parsed = None
    if parsed is None or not parsed.int or str(parsed) != value:
        raise NavigationError("canonical nonzero UUID required for pinned delivery")
    return value


def _local_path(value):
    if not isinstance(value, (str, Path)) or "\0" in str(value):
        raise NavigationError("pinned delivery requires a local absolute path")
    path = Path(value)
    if not path.is_absolute() or str(path).startswith(("\\\\", "//")):
        raise NavigationError("pinned delivery requires a local absolute path")
    return checked_path(path)


def _queue_ack(result, thread_id):
    output = (result.stdout or b"") + b"\n" + (result.stderr or b"")
    if result.returncode != 0 or len(output) > OUTPUT_LIMIT:
        raise NavigationError("Codex queue exit or output could not confirm acceptance")
    lines = [line for line in output.decode("utf-8").splitlines() if line.startswith("Queued message")]
    match = ACK.fullmatch(lines[0]) if len(lines) == 1 else None
    if not match or match[2] != thread_id:
        raise NavigationError("Codex queue acknowledgement did not match the pinned thread")
    return _uuid(match[1])


def _encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")


def _finish(path, value):
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=".cue-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(_encoded(value))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


@dataclass(frozen=True)
class PinnedDelivery:
    desk: object
    pin_path: Path
    pin_sha256: str
    mailbox_sha256: str
    thread_id: str
    thread_cwd: Path
    executable: Path
    executable_sha256: str
    synthetic: bool
    sender: str = ROUTE["sender"]

    @property
    def route(self):
        return {**ROUTE, "sender": self.sender}

    @classmethod
    def load(cls, pin_path, pin_sha256, desk):
        path = _local_path(pin_path)
        hash_text(pin_sha256)
        raw = read_external(path, PIN_LIMIT)
        if digest(raw) != pin_sha256:
            raise NavigationError("pinned delivery file SHA-256 does not match")
        pin = json_object(raw.decode("utf-8"))
        strict(pin, PIN_FIELDS, "pinned delivery")
        sender = pin["sender"]
        if (not isinstance(sender, str) or sender not in ROLES or type(pin["synthetic"]) is not bool
                or pin["project"] != ROUTE["project"] or pin["recipient"] != ROUTE["recipient"]):
            raise NavigationError("pinned delivery requires an RSS reviewer to CX route")
        hash_text(pin["mailbox_sha256"])
        if pin["mailbox_sha256"] != desk.mailbox_sha256:
            raise NavigationError("pinned delivery mailbox does not match the RSS state")
        hash_text(pin["executable_sha256"])
        route = cls(desk, path, pin_sha256, pin["mailbox_sha256"], _uuid(pin["thread_id"]),
                    _local_path(pin["thread_cwd"]), _local_path(pin["executable"]),
                    pin["executable_sha256"], pin["synthetic"], sender=sender)
        route._verify_host()
        return route

    def _verify_host(self):
        cwd, exe = _local_path(self.thread_cwd), _local_path(self.executable)
        if not cwd.is_dir() or exe.name.casefold() != "codex.exe" or not stat.S_ISREG(exe.stat().st_mode):
            raise NavigationError("pinned delivery requires an existing cwd and a regular codex.exe")
        with exe.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != self.executable_sha256:
                raise NavigationError("pinned Codex executable SHA-256 does not match")

    def _reserve(self, identity, message_sha):
        directory = checked_path(self.desk.state.directory / "relay-thread-cues")
        directory.mkdir(exist_ok=True)
        path = checked_path(directory / f"{identity}-{message_sha}.json")
        binding = {
            **self.route, "schema_version": 1, "id": identity, "sha256": message_sha,
            "thread_id": self.thread_id, "pin_sha256": self.pin_sha256, "synthetic": self.synthetic,
        }
        reservation = {**binding, "status": "reserved", "message_id": None}
        try:
            stream = path.open("xb")
        except FileExistsError:
            previous = json_object(read_external(path, PIN_LIMIT).decode("utf-8"))
            strict(previous, reservation, "delivery receipt")
            if any(previous[key] != value for key, value in binding.items()):
                raise NavigationError("existing delivery reservation binding differs; no retry")
            status = previous["status"]
            if status in ("held", "reserved") and previous["message_id"] is None:
                raise DeliveryBlocked(f"relay_{status}", f"existing delivery reservation is {status}; no retry")
            if status != "queued":
                raise NavigationError("invalid delivery reservation; no retry")
            _uuid(previous["message_id"])
            return None, None
        with stream:
            stream.write(_encoded(reservation))
            stream.flush()
            os.fsync(stream.fileno())
        return path, reservation

    def _cue(self, identity, message_sha):
        if self.synthetic:
            return (f"[RSS Relay Desk | SYNTHETIC {self.sender} to CX] {identity} ({message_sha}). "
                    "Delivery test only. No action requested. N1 stays paused and BUILD-12 stays on HOLD.")
        if identity.startswith("RSS-N-"):
            return (f"[RSS Relay Desk | {self.sender} to CX] {identity} ({message_sha}) is pending. "
                    "Peer note with a self-declared sender. This cue grants no authority.")
        return (f"[RSS Relay Desk | {self.sender} to CX] {identity} ({message_sha}) is pending. "
                "Read it in the RSS mailbox when ready. This cue grants no authority.")

    def send(self, event, *, run=subprocess.run):
        """Queue an exact pending cue once; keep uncertain attempts held."""
        if any(event.get(key) != value for key, value in self.route.items()):
            raise NavigationError(f"pinned delivery requires an RSS {self.sender} to CX cue")
        identity, message_sha = relay_id(event.get("id")), event.get("sha256")
        hash_text(message_sha)
        if self.synthetic and identity.startswith("RSS-N-"):
            raise NavigationError("peer notes require a real route")
        if digest(read_external(self.pin_path, PIN_LIMIT)) != self.pin_sha256:
            raise NavigationError("pinned delivery file changed")
        with self.desk.state.lock, self.desk.state.writer():
            message = self.desk.next_message("CX", identity)
            expected = {"id": identity, "sender": self.sender, "recipient": "CX", "sha256": message_sha}
            if message is None:
                raise DeliveryBlocked("relay_no_longer_pending", "pinned delivery requires a pending RSS relay")
            if any(message[key] != value for key, value in expected.items()):
                raise NavigationError("pinned delivery requires the exact pending RSS relay")
            self._verify_host()
            path, receipt = self._reserve(identity, message_sha)
            if path is None:
                return None
            argv = [str(self.executable), "queue", "-C", str(self.thread_cwd), "--thread",
                    self.thread_id, "--message", self._cue(identity, message_sha)]
            try:
                result = run(argv, cwd=self.thread_cwd, stdin=subprocess.DEVNULL, capture_output=True,
                             timeout=QUEUE_TIMEOUT, check=False)
                message_id = _queue_ack(result, self.thread_id)
            except (KeyboardInterrupt, OSError, ValueError, subprocess.TimeoutExpired) as exc:
                _finish(path, {**receipt, "status": "held"})
                if isinstance(exc, KeyboardInterrupt):
                    raise NavigationError("pinned delivery interrupted and held; no retry") from exc
                raise DeliveryBlocked(
                    "relay_held", "pinned delivery held after the reserved attempt; no retry"
                ) from exc
            _finish(path, {**receipt, "status": "queued", "message_id": message_id})
        return {"event": "relay_queued", **self.route, "id": identity, "sha256": message_sha,
                "thread_id": self.thread_id, "message_id": message_id, "synthetic": self.synthetic}
