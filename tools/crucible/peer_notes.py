"""RSS peer notes. Same external writer lock as reviews, separate non-authoritative records."""
from datetime import datetime, timezone
import re

from tools.crucible.decision_records import digest, strict
from tools.crucible.navigation import NavigationError, json_object
from tools.crucible.relay_desk import ROLES, REPLY_LIMIT, RELAY_LIMIT, STORE_LIMIT, STAMP, _text
from tools.crucible.workbench import read_external


def validate_input(sender, body):
    strict(body, ("task", "subject", "text"), "peer note")
    if not isinstance(sender, str) or sender not in ROLES:
        raise NavigationError("registered RSS peer required")
    if not re.fullmatch(r"(?:BUILD|DOCS|KERNEL|SITE)-[0-9]{2,5}", _text(body["task"], 48, "task")):
        raise NavigationError("invalid RSS work ID")
    _text(body["subject"], 160, "subject", one_line=True)
    _text(body["text"], REPLY_LIMIT, "note")
    if re.search(r"(?im)^\s*(?:project|mailbox sha-256|request binding|from|to|verdict|relay)\s*:", body["text"]):
        raise NavigationError("notes cannot embed relay headers")


def envelope(row, binding):
    return (f"Project: RSS\nMailbox SHA-256: {binding}\nPeer note: {row['id']}\n"
            f"From: {row['sender']}\nTo: CX\nTask: {row['task']}\nSubject: {row['subject']}\n"
            f"Created: {row['updated_at']}\nAuthority: None\n\n{row['text']}")


def records(directory, binding):
    try:
        raw = read_external(directory / "peer-notes.json", STORE_LIMIT)
    except FileNotFoundError:
        return []
    saved = json_object(raw.decode("utf-8"))
    strict(saved, ("schema_version", "project", "mailbox_sha256", "notes"), "peer store")
    rows = saved["notes"]
    if (type(saved["schema_version"]) is not int or saved["schema_version"] != 1 or
            saved["project"] != "RSS" or saved["mailbox_sha256"] != binding or
            not isinstance(rows, list) or len(rows) > RELAY_LIMIT):
        raise NavigationError("foreign or invalid peer store")
    for index, row in enumerate(rows, 1):
        strict(row, ("id", "sender", "task", "subject", "text", "updated_at", "sha256", "ack"), "note")
        validate_input(row["sender"], {k: row[k] for k in ("task", "subject", "text")})
        if (row["id"] != f"RSS-N-{index:04d}" or not isinstance(row["updated_at"], str)
                or not STAMP.fullmatch(row["updated_at"])
                or digest(envelope(row, binding).encode()) != row["sha256"]
                or row["ack"] not in (None, row["sha256"])):
            raise NavigationError("invalid RSS note identity, hash or acknowledgement")
    return rows


def metadata(row):
    return {**{k: row[k] for k in ("id", "sender", "task", "subject", "sha256")},
            "recipient": "CX", "kind": "peer note", "authority": "none", "sender_verified": False,
            "status": "acknowledged" if row["ack"] else "note pending"}


class Notes:
    def __init__(self, desk):
        self.desk = desk

    def rows(self):
        return records(self.desk.state.directory, self.desk.mailbox_sha256)

    def save(self, rows):
        self.desk._save(dict(project="RSS", schema_version=1, mailbox_sha256=self.desk.mailbox_sha256,
                             notes=rows), notes=True)

    def post(self, sender, body, *, controls_dir=None):
        validate_input(sender, body)
        with self.desk.state.lock, self.desk.state.writer():
            if sender == "GM":
                from tools.crucible.lane_control import desk_pauses
                if sender in desk_pauses(controls_dir, self.desk.state.directory):
                    raise NavigationError("GM is paused. No note was saved.")
            self.desk._load()
            rows = self.rows()
            if len(rows) >= RELAY_LIMIT:
                raise NavigationError("RSS note capacity reached")
            row = dict(body, id=f"RSS-N-{len(rows)+1:04d}", sender=sender, ack=None,
                       updated_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
            row["sha256"] = digest(envelope(row, self.desk.mailbox_sha256).encode())
            self.save(rows + [row])
            return metadata(row)

    def pending(self):
        return [metadata(row) for row in self.rows() if row["ack"] is None]

    def read(self, identity):
        for row in self.rows():
            if row["id"] == identity and row["ack"] is None:
                return dict(metadata(row), body=envelope(row, self.desk.mailbox_sha256))
        return None

    def done(self, role, identity, sha):
        with self.desk.state.lock, self.desk.state.writer():
            rows = self.rows()
            for row in rows:
                if role == "CX" and row["id"] == identity and row["ack"] is None and row["sha256"] == sha:
                    row["ack"] = sha
                    self.save(rows)
                    return dict(metadata(row), acknowledged=True)
            raise NavigationError("exact pending CX peer note and hash required")
