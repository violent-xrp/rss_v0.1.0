"""Local Claude Code pickup references. Never send, execute, or change CX pins."""
import hashlib
import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from tools.crucible.cl_inbox_watch import exclusive
from tools.crucible.public_inputs import checked_path, canonical
from tools.crucible.relay_reference import read, routes

UUID = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"
SESSION = re.compile("local_" + UUID)


def claude_store():
    return Path(os.environ["LOCALAPPDATA"]) / "Claude-Data/claude_pzs8sxrjxfjjc/claude-code-sessions"


def profiles(parent):
    for child in checked_path(parent).iterdir():
        if re.fullmatch(UUID, child.name) and checked_path(child).is_dir():
            yield child


def matching_sessions(root, current, store):
    """Use the current session as account anchor. No transcript or message exports."""
    if not SESSION.fullmatch(current):
        raise ValueError("Invalid selected session")
    folders = [folder for account in profiles(store) for folder in profiles(account)
               if checked_path(folder / (current + ".json")).is_file()]
    if len(folders) != 1:
        raise ValueError("Cannot uniquely identify the current Claude profile")
    # A trusted worktree can be supplied with a Windows short path.
    workspace = {canonical(root), os.path.normcase(str(checked_path(root)))}
    found = []
    for file in folders[0].glob("local_*.json"):
        if not SESSION.fullmatch(file.stem):
            continue
        try:
            record = read(file, 2 * 1024 * 1024)
            if not isinstance(record, dict) or record.get("sessionId") != file.stem:
                continue
            if record.get("isArchived") is not False:
                continue
            # Compare strings only. Never probe a path supplied by a foreign session.
            if any(not isinstance(record.get(k), str) or os.path.normcase(record[k]) not in workspace
                   for k in ("cwd", "originCwd")):
                continue
            title = record.get("title")
            if not isinstance(title, str) or not title.strip() or len(title) > 250 or not title.isprintable():
                continue
            found.append({"session": file.stem, "title": title})
        except (ValueError, TypeError, OSError, RecursionError):
            continue
    if not any(item["session"] == current for item in found):
        raise ValueError("Current Claude session is no longer verified for Roots")
    return sorted(found, key=lambda x: (x["session"] != current, x["title"].casefold(), x["session"]))


def snapshot(root, directory, store=None):
    path = checked_path(directory / "rss-local/desk.json")
    raw = path.read_bytes()
    config = json.loads(raw)
    board = routes(root, directory, board=True)
    cl = board["routes"]["CL"]
    current = cl["target"]["session"]
    if config["cl_target"]["session"] != current or path.read_bytes() != raw:
        raise ValueError("Configuration changed")
    items = matching_sessions(root, current, store or claude_store())
    blocked = ""
    if any(r["recipient"] == "CL" and r["phase"] in ("request pending", "awaiting reply")
           for r in board["exchanges"]):
        blocked = "Finish the pending CL request before switching."
    elif cl.get("pickup") in ("watching", "paused"):
        blocked = "Stop the tracked pickup task in the current Claude conversation, then refresh here."
    elif cl["status"] != "Return executable matches":
        blocked = "Check the CX return pin before switching."
    revision = hashlib.sha256(raw + b"\0" + json.dumps(items, sort_keys=True).encode()).hexdigest()
    return dict(workspace=root.name, current=current, choices=items, revision=revision,
                blocked=blocked, pickup=cl.get("pickup"), thread=board["thread"],
                watcher=board["watcher"], senders=board["senders"],
                gm_paused=bool(board["routes"]["GM"].get("paused")))


def select(root, directory, body, store=None):
    if set(body) != {"session", "revision"} or not all(isinstance(v, str) for v in body.values()):
        raise ValueError("Expected a session and preview revision")
    local = checked_path(directory / "rss-local")
    path = checked_path(local / "desk.json")
    # Same cross-process lock as the Claude worker. Never silently redirect a running task.
    with exclusive(local):
        raw = path.read_bytes()
        preview = snapshot(root, directory, store)
        if preview["blocked"] or preview["revision"] != body["revision"] or body["session"] == preview["current"]:
            raise ValueError("Stale, blocked or unchanged selection")
        choice = next((r for r in preview["choices"] if r["session"] == body["session"]), None)
        if choice is None:
            raise ValueError("Session not found in this workspace")
        config = json.loads(raw)
        config["cl_target"] = dict(choice, workspace=config["workspace"])
        data = (json.dumps(config, indent=2) + "\n").encode()
        # Retain the prior configuration outside the worktree. Do not modify any pin.
        backup = checked_path(local / ("desk-before-" + hashlib.sha256(raw).hexdigest() + ".json"))
        if not backup.exists():
            with backup.open("xb") as file:
                file.write(raw)
        if backup.read_bytes() != raw:
            raise ValueError("Previous configuration could not be preserved")
        stream = NamedTemporaryFile(dir=local, delete=False)
        try:
            with stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            if path.read_bytes() != raw:
                raise ValueError("Configuration changed")
            os.replace(stream.name, path)
        finally:
            Path(stream.name).unlink(missing_ok=True)
    return choice
