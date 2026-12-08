"""Optional, read-only RSS route references. Never send, acknowledge or copy relay bodies."""
from contextlib import closing
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import urlsplit, unquote
from uuid import UUID

from tools.crucible.public_inputs import checked_path, canonical


def read(path, limit=65536):
    path = checked_path(path)
    if path.stat().st_size > limit:
        raise ValueError("Reference too large")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def gm_reference(root, pin, store):
    if (pin["project"], pin["recipient"], pin["sender"], canonical(pin["workspace"])) != (
            "RSS", "GM", "CX", canonical(root)):
        raise ValueError("Different project or workspace")
    uid = str(UUID(pin["conversation_id"]))
    parent = str(UUID(pin["parent_trajectory_id"]))

    def query(path, sql, params=()):
        uri = checked_path(path).as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            return db.execute(sql, params).fetchall()

    rows = query(store/"conversation_summaries.db",
                 "SELECT title,workspace_uris FROM conversation_summaries WHERE conversation_id=?", (uid,))
    if len(rows) != 1:
        raise ValueError("Missing conversation")
    title, uris = rows[0]
    def matches(uri):
        parsed = urlsplit(uri)
        if parsed.scheme != "file" or parsed.netloc:
            return False
        local = unquote(parsed.path)
        if len(local) > 2 and local[0] == "/" and local[2] == ":":
            local = local[1:]
        return canonical(local) == canonical(root)
    if not any(matches(uri) for uri in json.loads(uris)):
        raise ValueError("Conversation workspace mismatch")
    if query(store/"conversations"/(uid+".db"), "SELECT trajectory_id,cascade_id FROM trajectory_meta") != [(parent,uid)]:
        raise ValueError("Different parent trajectory")
    return {"title": title, "id": uid, "parent": parent}


@lru_cache(maxsize=4)
def _host_digest(path, stamp, size, inode):
    # Display cache only. Delivery always uses the Desk's independent pin checks.
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def exchange(row):
    """Project only routing metadata. Review text and private evidence stay in the Desk."""
    status = row["status"]
    sender, recipient = "CX", row["recipient"]
    if status in {"blocked", "needs_cr", "advisory", "corroborated"}:
        sender, recipient = recipient, sender
        if not row.get("reply_sha256"):
            raise ValueError("Missing reply digest")
        ack = row.get("reply_ack_sha256")
        if ack is not None and ack != row["reply_sha256"]:
            raise ValueError("Reply acknowledgement mismatch")
        phase = "acknowledged" if ack else "reply pending"
    elif status == "waiting":
        ack = row.get("request_ack_sha256")
        if ack is not None and ack != row.get("request_sha256"):
            raise ValueError("Request acknowledgement mismatch")
        phase = "awaiting reply" if ack else "request pending"
    elif status in {"draft", "superseded"}:
        phase = status
    else:
        raise ValueError("Unrecognized relay state")
    return dict(id=row["id"], task=row["task"], subject=row["subject"], sender=sender,
                recipient=recipient, phase=phase, verdict=row["verdict"], updated=row["updated_at"])


def return_senders(settings):
    watch = settings.get("watcher")
    if not watch:
        return []
    roles = watch.get("senders", ["CL", "GM"])
    available = ["CL","GM"] + (["GK RSS Team"] if settings.get("GK RSS Team") else [])
    if (not isinstance(roles,list) or not roles or roles != [r for r in available if r in roles]
            or set(roles).intersection(settings.get("paused", []))):
        raise ValueError("Inconsistent return configuration")
    return roles


def watcher_status(settings, pins):
    watch = settings.get("watcher")
    if not watch:
        return "unconfirmed"
    if watch["pins"] != [hashlib.sha256(checked_path(pins/settings[r]).read_bytes()).hexdigest()
                         for r in return_senders(settings)]:
        return "pins changed"
    from tools.crucible.activity import identity
    state, created = identity(watch["pid"])
    if state == "running" and created != watch["created"]:
        return "ended"
    return state


def cue_status(desk, row, thread):
    """A queue receipt cannot establish that the destination saw the cue."""
    rid, digest = row["id"], row["reply_sha256"]
    if not re.fullmatch(r"RSS-[RN]-[0-9]{4,}", rid) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        return "unconfirmed"
    try:
        receipt = read(desk/"state"/"relay-thread-cues"/f"{rid}-{digest}.json", 4096)
        if (receipt["schema_version"] != 1 or receipt["synthetic"] is not False or
                (receipt["project"], receipt["id"], receipt["sha256"], receipt["sender"],
                 receipt["recipient"], receipt["thread_id"]) !=
                ("RSS", rid, digest, row["recipient"], "CX", thread)):
            return "unconfirmed"
        state = receipt["status"]
        if state == "queued" and UUID(str(receipt["message_id"])).int:
            return state
        return state if state in {"held", "reserved"} else "unconfirmed"
    except FileNotFoundError:
        return "no receipt"
    except (OSError, KeyError, TypeError, ValueError):
        return "unconfirmed"


def routes(root, directory, *, board=False):
    config = directory/"rss-local"/"desk.json"
    if not config.exists():
        return {}
    settings = read(config)
    if canonical(settings["workspace"]) != canonical(root):
        raise ValueError("Different workspace")
    desk = Path(settings["desk"])
    mailbox = read(desk/"state"/"relay-desk.json", 16*1024*1024)
    if mailbox["project"] != "RSS" or mailbox["schema_version"] != 3:
        raise ValueError("Different Desk")
    pins = Path(settings["pins"])
    paused = settings.get("paused", [])
    if paused not in ([], ["GM"]):
        raise ValueError("Unsupported pause configuration")
    result = {}
    destination = None
    for role in ["CL","GM"] + (["GK RSS Team"] if settings.get("GK RSS Team") else []):
        if role in paused:
            result[role] = dict(status="Paused", paused=True, conversation=None, last=None)
            continue
        pin = read(pins/settings[role])
        if (pin["sender"],pin["recipient"],pin["project"],pin["synthetic"],pin["mailbox_sha256"]) != (
                role,"CX","RSS",False,mailbox["mailbox_sha256"]):
            raise ValueError("Incorrect return pin")
        bound = (pin["thread_id"], canonical(pin["thread_cwd"]))
        if destination and destination != bound:
            raise ValueError("Return destinations differ")
        destination = bound
        replies = [row["id"] for row in mailbox["relays"] if row["recipient"] == role
                   and row["reply_sha256"] and row["reply_sha256"] == row["reply_ack_sha256"]]
        exe = Path(pin["executable"])
        if not exe.is_file():
            status = "Return executable missing"
        else:
            info = checked_path(exe).stat()
            digest = _host_digest(exe, info.st_mtime_ns, info.st_size, info.st_ino)
            status = "Return executable matches" if digest == pin["executable_sha256"] else "Return executable changed"
        result[role] = {"last": max(replies, default=None), "status": status}
    if "GM" not in paused:
        try:
            gm = read(pins/"gm-antigravity-ide.json")
            if gm["return_pin"] != settings["GM"]:
                raise ValueError("Return pin mismatch")
            result["GM"]["conversation"] = gm_reference(root, gm, Path.home()/".gemini"/"antigravity")
        except (ValueError, KeyError, TypeError, OSError, sqlite3.Error):
            result["GM"]["conversation"] = None
    if board:
        rows = []
        handling = set()
        for record in mailbox["relays"]:
            item = exchange(record)
            if item["recipient"] == "CX":
                item["cue"] = cue_status(desk, record, destination[0])
            elif item["recipient"] == "CL" and record["status"] == "waiting":
                handling.add(item["id"])
            rows.append(item)
        from tools.crucible.peer_notes import records
        for note in records(desk / "state", mailbox["mailbox_sha256"]):
            receipt = dict(id=note["id"], reply_sha256=note["sha256"], recipient=note["sender"])
            rows.append(dict(id=note["id"], task=note["task"], subject=note["subject"],
                             sender=note["sender"], recipient="CX", kind="peer note", authority="none", sender_verified=False,
                             phase="acknowledged" if note["ack"] else "note pending",
                             updated=note["updated_at"], verdict=None,
                             cue=cue_status(desk, receipt, destination[0])))
        # Operator-selected pickup reference. The return pin points at CX only.
        target = settings.get("cl_target")
        if isinstance(target, dict) and target.get("workspace") == settings["workspace"]:
            if all(isinstance(target.get(k), str) and target[k].strip() for k in ("title", "session")):
                result["CL"]["target"] = {k: target[k] for k in ("title", "session")}
                from tools.crucible.cl_inbox_watch import observation
                result["CL"]["pickup"] = observation(config.parent, target["session"], handling)
        rows.sort(key=lambda item: item["updated"], reverse=True)
        return dict(routes=result, watcher=watcher_status(settings, pins), senders=return_senders(settings),
                    mode=settings.get("watcher", {}).get("mode"), thread=destination[0], exchanges=rows)
    return result
