"""RSS-local review handoffs with explicit human delivery and return.

AGPLv3; see LICENSE/LICENSE_INDEX.md. Relay text is data, not authority.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import re
import secrets
import tempfile

from tools.crucible.decision_records import digest, hash_text, strict
from tools.crucible.navigation import NavigationError, Project, Reader, json_object
from tools.crucible.public_inputs import canonical, checked_path, relative_path, resolve_policy
from tools.crucible.workbench import read_external


ROLES = {
    "CL": "independent review requested",
    "GK RSS Team": "same-family corroboration",
    "GM": "Gemini advisory review",
}
PASS_STATES = {"CL": "needs_cr", "GK RSS Team": "corroborated", "GM": "advisory"}
VERDICTS = {"PASS", "HOLD", "CORRECTIONS"}
RETURNED = {"blocked", *PASS_STATES.values()}
STATES = {"draft", "waiting", "superseded"} | RETURNED
V1_FIELDS = ("id", "task", "recipient", "subject", "status", "files", "task_sha256",
             "candidate_sha256", "request_binding", "ask", "evidence", "request", "reply", "verdict",
             "updated_at")
V2_FIELDS = V1_FIELDS + ("request_sha256", "reply_sha256", "reply_to", "supersedes", "superseded_by")
ACK_FIELDS = ("request_ack_sha256", "reply_ack_sha256")
FIELDS = V2_FIELDS + ACK_FIELDS
INBOX_ROLES = ("CX", *ROLES)
RELAY_LIMIT = 100
STORE_LIMIT = 4 * 1024 * 1024
FILE_LIMIT = 20
REPLY_LIMIT = 32 * 1024
STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+00:00")


def _text(value, limit, label, *, optional=False, one_line=False):
    if (not isinstance(value, str) or "\0" in value or len(value.encode("utf-8")) > limit
            or not optional and not value.strip()
            or one_line and value.splitlines() != [value]):
        raise NavigationError(f"invalid relay {label}")
    return value


def _files(names):
    if (not isinstance(names, list) or not 1 <= len(names) <= FILE_LIMIT
            or any(not isinstance(name, str) for name in names)
            or len(set(names)) != len(names)):
        raise NavigationError(f"select 1 to {FILE_LIMIT} distinct public candidate files")
    for name in names:
        _text(name, 240, "file path", one_line=True)
        relative_path(name)
    return names


def _returned_status(recipient, verdict):
    return PASS_STATES[recipient] if verdict == "PASS" else "blocked"


class RelayDesk:
    """A private mailbox per RSS root and workbench state directory."""

    def __init__(self, model):
        from tools.crucible.peer_notes import Notes
        self.notes = Notes(self)
        self.model = model
        self.state = model.state
        self.path = self.state.directory / "relay-desk.json"
        self.mailbox_sha256 = digest(["RSS", canonical(model.root), canonical(self.state.directory)])

    def _binding_lines(self, row):
        return [
            "Project: RSS",
            f"Mailbox SHA-256: {self.mailbox_sha256}",
            f"Relay: {row['id']}",
            f"Task: {row['task']}",
            f"Candidate SHA-256: {row['candidate_sha256']}",
            f"Request binding: {row['request_binding']}",
        ]

    def _reply_header(self, row):
        return [*self._binding_lines(row), f"From: {row['recipient']}", "To: CX"]

    def _reply_verdict(self, row, raw):
        _text(raw, REPLY_LIMIT, "reply")
        # Accept LF and CRLF envelopes. The submitted body is kept verbatim.
        lines = raw.replace("\r\n", "\n").split("\n", 10)
        if len(lines) != 11 or lines[:8] != self._reply_header(row) or lines[9] != "":
            raise NavigationError("reply envelope must match this RSS mailbox, relay, task, candidate and route")
        prefix, separator, verdict = lines[8].partition(": ")
        if prefix != "Verdict" or not separator or verdict not in VERDICTS or not lines[10].strip():
            raise NavigationError("reply requires PASS, HOLD or CORRECTIONS and a review body")
        return verdict

    def _request(self, row, *, legacy_route=False):
        route = "Return to CX through CR." if legacy_route else "Return to CX through the RSS mailbox."
        files = "\n".join(f"- {name} · {sha}" for name, sha in row["files"].items())
        evidence = row["evidence"] or "No extra evidence references supplied."
        reply_template = "\n".join(self._reply_header(row) + ["Verdict: <PASS|HOLD|CORRECTIONS>"])
        return "\n".join([
            *self._binding_lines(row), "From: CX", f"To: {row['recipient']}",
            f"Title: {row['subject']}",
            *([f"Supersedes: {row['supersedes']}"] if row.get("supersedes") else []),
            "", f"Review lane: {ROLES[row['recipient']]}.",
            f"{route} Review only. This handoff grants no execution or acceptance authority.",
            "", "Review question", row["ask"], "", "Candidate files (SHA-256)", files,
            "", "Evidence references (operator supplied)", evidence, "",
            "Copy the return envelope below, choose one verdict, then leave a blank line before the review body.",
            "", reply_template, "",
        ])

    def _public(self, row):
        return {**row, **{key: row.get(key) for key in ACK_FIELDS},
                "review_lane": ROLES[row["recipient"]], "provenance": "operator-recorded, unverified",
                "reply_template": "\n".join(self._reply_header(row) +
                                           ["Verdict: <PASS|HOLD|CORRECTIONS>", "", "<review body>"])}

    def _validate_row(self, row, index, version):
        strict(row, (V1_FIELDS, V2_FIELDS, FIELDS)[version - 1], "relay record")
        if (row["id"] != f"RSS-R-{index:04d}" or not isinstance(row["recipient"], str)
                or row["recipient"] not in ROLES or not isinstance(row["status"], str)
                or row["status"] not in STATES):
            raise NavigationError("invalid RSS relay ID, recipient or status")
        _text(row["task"], 80, "task", one_line=True)
        _text(row["subject"], 160, "subject", one_line=True)
        _text(row["ask"], 16000, "review question")
        _text(row["evidence"], 8000, "evidence references", optional=True)
        if not isinstance(row["updated_at"], str) or not STAMP.fullmatch(row["updated_at"]):
            raise NavigationError("invalid relay timestamp")
        if not isinstance(row["files"], dict):
            raise NavigationError("invalid candidate file binding")
        _files(list(row["files"]))
        for sha in row["files"].values():
            hash_text(sha)
        hash_text(row["task_sha256"])
        hash_text(row["request_binding"])
        request = row["request"]
        request_matches = request == self._request(row)
        if not request_matches and row["recipient"] in ("CL", "GK RSS Team"):
            # Before the shared reviewer inboxes, requests returned through CR.
            # Preserve the exact request bytes and hash for those stored rows.
            request_matches = request == self._request(row, legacy_route=True)
        if row["candidate_sha256"] != digest(row["files"]) or not request_matches:
            raise NavigationError("stored candidate or request binding differs")
        request_sha256 = digest(row["request"].encode("utf-8"))
        reply_sha256 = reply_to = None
        if row["reply"] is None:
            if row["verdict"] is not None or row["status"] in RETURNED:
                raise NavigationError("stored relay verdict lacks a reply")
        else:
            verdict = self._reply_verdict(row, row["reply"])
            if row["verdict"] != verdict or row["status"] not in {
                    "superseded", _returned_status(row["recipient"], verdict)}:
                raise NavigationError("stored relay reply and status disagree")
            reply_sha256 = digest(row["reply"].encode("utf-8"))
            reply_to = row["id"]
        if version == 1:
            row.update(request_sha256=request_sha256, reply_sha256=reply_sha256,
                       reply_to=reply_to, supersedes=None, superseded_by=None)
        elif (row["request_sha256"], row["reply_sha256"], row["reply_to"]) != (
                request_sha256, reply_sha256, reply_to):
            raise NavigationError("stored relay body hash or reply link differs")
        request_ack, reply_ack = (row.get(key) for key in ACK_FIELDS)
        if request_ack is not None and (row["status"] == "draft" or request_ack != request_sha256):
            raise NavigationError("stored request acknowledgement differs from the request")
        if reply_ack is not None and reply_ack != reply_sha256:
            raise NavigationError("stored review acknowledgement differs from the reply")

    @staticmethod
    def _validate_lineage(relays):
        by_id = {row["id"]: row for row in relays}
        for row in relays:
            before, after = row["supersedes"], row["superseded_by"]
            if before is not None:
                parent = by_id.get(before) if isinstance(before, str) else None
                if (parent is None or before >= row["id"] or parent["superseded_by"] != row["id"]
                        or (parent["task"], parent["recipient"]) != (row["task"], row["recipient"])):
                    raise NavigationError("invalid relay replacement lineage")
            if after is not None:
                replacement = by_id.get(after) if isinstance(after, str) else None
                if (replacement is None or row["status"] != "superseded"
                        or replacement["supersedes"] != row["id"]):
                    raise NavigationError("invalid relay replacement lineage")

    def _load(self):
        state = {"schema_version": 2, "project": "RSS",
                 "mailbox_sha256": self.mailbox_sha256, "relays": []}
        try:
            raw = read_external(self.path, cap=STORE_LIMIT)
        except FileNotFoundError:
            return state
        saved = json_object(raw.decode("utf-8"))
        strict(saved, state, "relay mailbox")
        if (type(saved["schema_version"]) is not int or saved["schema_version"] not in (1, 2, 3)
                or saved["project"] != "RSS" or saved["mailbox_sha256"] != self.mailbox_sha256
                or not isinstance(saved["relays"], list) or len(saved["relays"]) > RELAY_LIMIT):
            raise NavigationError("unsupported, foreign or oversized relay mailbox")
        version = saved["schema_version"]
        for index, row in enumerate(saved["relays"], start=1):
            self._validate_row(row, index, version)
        self._validate_lineage(saved["relays"])
        saved["schema_version"] = max(version, 2)
        return saved

    def _save(self, state, *, notes=False):
        encoded = (json.dumps(state, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")
        if len(encoded) > STORE_LIMIT:
            raise NavigationError("relay mailbox size cap exceeded")
        target = checked_path(self.state.directory / "peer-notes.json" if notes else self.path)
        fd, name = tempfile.mkstemp(prefix="relay-desk-", suffix=".tmp", dir=target.parent)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(name, target)
        finally:
            if os.path.exists(name):
                os.unlink(name)

    def _candidate(self, task, files):
        root = self.model.root
        reader = Reader(root, policy=resolve_policy(root, self.model.git))
        project = Project(root, reader=reader)
        row = project.get(task)
        if row["category"] != "tasks" or row["state"] == "closed":
            raise NavigationError("relay requires an existing, non-closed RSS task")
        bound = {}
        for name in sorted(files):
            reader.text(name)
            bound[name] = reader.inputs[name]
        reader.stable()
        reader.policy.stable()
        return bound, digest(row)

    def _current(self, row):
        files, task = self._candidate(row["task"], row["files"])
        if files != row["files"] or task != row["task_sha256"]:
            raise NavigationError("relay bindings changed; retire this handoff and prepare a new one")

    def list_relays(self):
        return {"project": "RSS", "relays": [self._public(row)
                                             for row in reversed(self._load()["relays"])]}

    def create(self, body, *, pending=False):
        fields = ("task", "recipient", "subject", "files", "ask", "evidence")
        if isinstance(body, dict) and "supersedes" in body:
            fields += ("supersedes",)
        strict(body, fields, "relay request")
        task = _text(body["task"], 80, "task", one_line=True)
        recipient = _text(body["recipient"], 20, "recipient", one_line=True)
        if recipient not in ROLES:
            raise NavigationError("select an RSS review recipient")
        subject = _text(body["subject"], 160, "subject", one_line=True)
        ask = _text(body["ask"], 16000, "review question")
        evidence = _text(body["evidence"], 8000, "evidence references", optional=True)
        files = _files(body["files"])
        with self.state.lock, self.state.writer():
            state = self._load()
            index = len(state["relays"]) + 1
            if index > RELAY_LIMIT:
                raise NavigationError("relay mailbox record cap reached")
            parent = None
            if "supersedes" in body:
                parent = next((row for row in state["relays"] if row["id"] == body["supersedes"]), None)
                if (parent is None or parent["status"] == "superseded"
                        or (parent["task"], parent["recipient"]) != (task, recipient)):
                    raise NavigationError("replacement requires a current relay for the same task and recipient")
            bound, task_hash = self._candidate(task, files)
            row = {"id": f"RSS-R-{index:04d}", "task": task, "recipient": recipient, "subject": subject,
                   "status": "waiting" if pending else "draft", "files": bound, "task_sha256": task_hash,
                   "candidate_sha256": digest(bound), "request_binding": secrets.token_hex(32),
                   "ask": ask, "evidence": evidence,
                   "reply": None, "verdict": None, "reply_sha256": None, "reply_to": None,
                   "supersedes": parent["id"] if parent is not None else None, "superseded_by": None,
                   "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            if state["schema_version"] == 3:
                row.update(dict.fromkeys(ACK_FIELDS))
            row["request"] = self._request(row)
            row["request_sha256"] = digest(row["request"].encode("utf-8"))
            if parent is not None:
                parent.update(status="superseded", superseded_by=row["id"], updated_at=row["updated_at"])
            state["relays"].append(row)
            self._save(state)
        return self._public(row)

    def act(self, body, *, recipient=None):
        action = body.get("action") if isinstance(body, dict) else None
        fields = ("id", "action", "reply") if action == "receive" else ("id", "action")
        if action == "sent" and "request_sha256" in body:
            fields += ("request_sha256",)
        strict(body, fields, "relay action")
        if action not in ("sent", "receive", "supersede") or not isinstance(body["id"], str):
            raise NavigationError("unknown relay action or ID")
        if recipient is not None and (
                not isinstance(recipient, str) or recipient not in ROLES or action != "receive"):
            raise NavigationError("shared mailbox replies require a reviewer to CX route")
        with self.state.lock, self.state.writer():
            state = self._load()
            row = next((item for item in state["relays"] if item["id"] == body["id"]), None)
            if row is None or row["status"] == "superseded":
                raise NavigationError("unknown or superseded RSS relay")
            if recipient is not None and row["recipient"] != recipient:
                raise NavigationError("reply requires a relay for the selected recipient")
            if action == "supersede":
                row["status"] = "superseded"
            elif action == "sent":
                if row["status"] != "draft":
                    raise NavigationError("only draft relays can be marked sent")
                if "request_sha256" in body and body["request_sha256"] != row["request_sha256"]:
                    raise NavigationError("sent acknowledgement must match the exact request SHA-256")
                self._current(row)
                row["status"] = "waiting"
            else:
                if row["status"] != "waiting":
                    raise NavigationError("only relays waiting for review can receive a reply")
                verdict = self._reply_verdict(row, body["reply"])
                self._current(row)
                row.update(reply=body["reply"], verdict=verdict, reply_to=row["id"],
                           reply_sha256=digest(body["reply"].encode("utf-8")),
                           status=_returned_status(row["recipient"], verdict))
            row["updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
            self._save(state)
        return self._public(row)

    @staticmethod
    def _pending(relays, role):
        if role not in INBOX_ROLES:
            raise NavigationError("shared RSS inbox requires a registered RSS mailbox role")
        for row in relays:
            if role == "CX":
                if row["status"] in RETURNED and row.get("reply_ack_sha256") is None:
                    yield row
            elif (row["recipient"] == role and row["status"] == "waiting"
                  and row.get("request_ack_sha256") is None):
                yield row

    @staticmethod
    def _message(row, role):
        request = role != "CX"
        return {
            "id": row["id"], "recipient": role, "sender": "CX" if request else row["recipient"],
            "task": row["task"], "subject": row["subject"], "status": row["status"],
            "sha256": row["request_sha256"] if request else row["reply_sha256"],
        }

    def inbox(self, role):
        with self.state.lock:
            messages = [self._message(row, role) for row in self._pending(self._load()["relays"], role)]
            if role == "CX":
                messages.extend(self.notes.pending())
        return {"project": "RSS", "recipient": role, "messages": messages}

    def assigned(self, role, relay_id=None):
        """Recover read-but-unanswered requests, even after a peer restart."""
        if role not in ROLES:
            raise NavigationError("assigned requires a reviewer")
        with self.state.lock:
            rows = [r for r in self._load()["relays"] if r["recipient"] == role
                    and r["status"] == "waiting" and r.get("request_ack_sha256") is not None]
            if relay_id is None:
                return {"project": "RSS", "recipient": role,
                        "messages": [self._message(r, role) for r in rows]}
            for row in rows:
                if row["id"] == relay_id:
                    self._current(row)
                    return dict(self._message(row, role), body=row["request"],
                                reply_template=self._public(row)["reply_template"])
            return None

    def next_message(self, role, relay_id=None):
        with self.state.lock:
            row = next((item for item in self._pending(self._load()["relays"], role)
                        if relay_id is None or item["id"] == relay_id), None)
            if row is None:
                if role == "CX":
                    if relay_id is None:
                        notes = self.notes.pending()
                        relay_id = notes[0]["id"] if notes else None
                    if relay_id:
                        return self.notes.read(relay_id)
                return None
            message = self._message(row, role)
            if role != "CX":
                self._current(row)
                return {**message, "body": row["request"], "reply_template": self._public(row)["reply_template"]}
            return {**message, "body": row["reply"]}

    def acknowledge(self, role, relay_id, sha256):
        hash_text(sha256)
        if isinstance(relay_id, str) and relay_id.startswith("RSS-N-"):
            return self.notes.done(role, relay_id, sha256)
        with self.state.lock, self.state.writer():
            state = self._load()
            row = next((item for item in self._pending(state["relays"], role) if item["id"] == relay_id), None)
            if row is None or self._message(row, role)["sha256"] != sha256:
                raise NavigationError("acknowledgement requires the exact pending RSS recipient, relay ID and SHA-256")
            if role != "CX":
                self._current(row)
            if state["schema_version"] == 2:
                for entry in state["relays"]:
                    entry.update(dict.fromkeys(ACK_FIELDS))
                state["schema_version"] = 3
            row["request_ack_sha256" if role != "CX" else "reply_ack_sha256"] = sha256
            self._save(state)
        return {**self._message(row, role), "acknowledged": True}

    def cue(self, body):
        """Return the exact pending message for manual delivery without acknowledging it."""
        strict(body, ("id", "recipient"), "relay cue")
        with self.state.lock:
            row = next((item for item in self._load()["relays"] if item["id"] == body["id"]), None)
            if (row is None or row["status"] != "waiting" or row["recipient"] != body["recipient"]
                    or row.get("request_ack_sha256") is not None):
                raise NavigationError("cue requires a pending RSS relay for this recipient")
            self._current(row)
        return {"project": "RSS", **{key: row[key] for key in (
            "id", "recipient", "request_sha256", "request")}}
