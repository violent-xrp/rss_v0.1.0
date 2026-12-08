"""Read-only preflight for an attended RSS Grok Bot handoff. Never opens or sends."""
import hashlib
from pathlib import Path
import re
from uuid import UUID

from tools.crucible.lane_control import project_id
from tools.crucible.public_inputs import canonical, checked_path
from tools.crucible.relay_reference import _host_digest, read

ROLE = "GK RSS Team"


def destination(root, local, *, display=False):
    """Validate a proposed direct destination independently of the CX return pin."""
    config = read(local / "desk.json")
    if canonical(config["workspace"]) != canonical(root):
        raise ValueError("workspace")
    state = checked_path(Path(config["desk"]) / "state")
    box = read(state / "relay-desk.json", 16 * 1024 * 1024)
    if box["project"] != "RSS" or box["schema_version"] != 3:
        raise ValueError("mailbox")
    pin = read(local / "gk-direct.json", 4096)
    shared = pin.get("mode") == "attended-main-bot"
    target = {"mode", "heading", "evidence"} if shared else {"agent", "thread"}
    if (set(pin) != target | {"project", "workspace", "mailbox_sha256", "recipient",
                              "executable", "executable_sha256"}
            or pin["project"] != "RSS" or pin["workspace"] != project_id(root)
            or pin["recipient"] != ROLE or pin["mailbox_sha256"] != box["mailbox_sha256"]
            or not re.fullmatch("[0-9a-f]{64}", pin["mailbox_sha256"])):
        raise ValueError("binding")
    if shared:
        if pin["heading"] != "GK":
            raise ValueError("main bot")
        _verify_exchange(local, config, box, pin["evidence"])
    else:
        agent, thread = pin["agent"], pin["thread"]
        if not isinstance(agent, str) or str(UUID(agent)) != agent or not UUID(agent).int:
            raise ValueError("agent")
        if not isinstance(thread, str) or not re.fullmatch("[0-9a-f]{10}", thread):
            raise ValueError("direct thread")
    exe = Path(pin["executable"])
    if (not exe.is_absolute() or str(exe).startswith(("//", "\\\\"))
            or exe.name.casefold() != "grok bot.exe" or not checked_path(exe).is_file()):
        raise ValueError("executable")
    if display:
        info = exe.stat()
        actual = _host_digest(exe, info.st_mtime_ns, info.st_size, info.st_ino)
    else:
        with exe.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != pin["executable_sha256"]:
        raise ValueError("executable hash")
    if shared:
        return None, box  # Requires visual selection. Never invent a thread URL.
    # Navigation addresses a thread. A prompt link can target only the agent.
    return f"grokbot://app/v1/thread?agent={agent}&id={thread}", box


def _verify_exchange(local, config, box, proof):
    """Correlate operator-observed direct pickup with one exact RSS reply."""
    relay, request, reply = proof["id"], proof["request_sha256"], proof["reply_sha256"]
    if not re.fullmatch(r"RSS-R-(?!0000)[0-9]{4}", relay) or not all(
            re.fullmatch("[0-9a-f]{64}", h) for h in (request, reply)):
        raise ValueError("invalid exchange")
    row, = [r for r in box["relays"] if r["id"] == relay]
    receipt = read(local / "gk-outbound" / f"{relay}-{request}.json", 4096)
    if (receipt["project"], receipt["sender"], receipt["recipient"], receipt["mode"],
            receipt["id"], receipt["sha256"], receipt["status"]) != (
            "RSS", "CX", ROLE, "attended-main-bot", relay, request, "observed_in_direct_chat"):
        raise ValueError("direct cue not observed")
    lines = row["request"].splitlines()
    if (row["recipient"] != ROLE or row["reply_to"] != relay
            or row["verdict"] not in ("PASS", "HOLD", "CORRECTIONS")
            or row["request_ack_sha256"] != request or row["request_sha256"] != request
            or row["reply_sha256"] != reply or row["status"] not in ("corroborated", "blocked")
            or hashlib.sha256(row["request"].encode()).hexdigest() != request
            or hashlib.sha256(row["reply"].encode()).hexdigest() != reply
            or lines[:3] != ["Project: RSS", "Mailbox SHA-256: "+box["mailbox_sha256"], "Relay: "+relay]
            or lines[6:8] != ["From: CX", "To: "+ROLE]
            or row["reply"].splitlines()[:9] != lines[:6] + ["From: "+ROLE, "To: CX", "Verdict: "+row["verdict"]]):
        raise ValueError("unbound reply")
    pins = Path(config["pins"])
    gk_pin = checked_path(pins / config[ROLE])
    cl = read(pins / config["CL"])
    if (cl["project"] != "RSS" or cl["sender"] != "CL" or cl["recipient"] != "CX"
            or cl["synthetic"] is not False or cl["mailbox_sha256"] != box["mailbox_sha256"]
            or read(gk_pin) != dict(cl, sender=ROLE)
            or hashlib.sha256(gk_pin.read_bytes()).hexdigest() != proof["return_pin_sha256"]):
        raise ValueError("return pin mismatch")


def verified_main(local, project):
    try:
        root = Path(read(local / "desk.json")["workspace"])
        return project_id(root) == project and destination(root, local, display=True)[0] is None
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return False


def attended_cue(root, local, relay, digest):
    """Prepare bounded text for human inspection. No transport or delivery claim."""
    if not re.fullmatch(r"RSS-R-(?!0000)[0-9]{4}", relay):
        raise ValueError("RSS request required")
    link, box = destination(root, local)
    matches = [row for row in box["relays"] if row["id"] == relay]
    if len(matches) != 1:
        raise ValueError("Ambiguous or missing request")
    row = matches[0]
    if (row["recipient"] != ROLE or row["status"] != "waiting"
            or row["request_ack_sha256"] is not None or row["reply_sha256"] is not None
            or row["request_sha256"] != digest
            or hashlib.sha256(row["request"].encode()).hexdigest() != digest
            or row["request"].splitlines()[6:8] != ["From: CX", f"To: {ROLE}"]
            or not row["request"].startswith(
                f"Project: RSS\nMailbox SHA-256: {box['mailbox_sha256']}\nRelay: {relay}\n")):
        raise ValueError("Expected the exact unread GK request")
    return {"link": link, "status": "preview only",
            "cue": f"Project RSS | CX -> {ROLE} | {relay} ({digest}). Read the RSS Desk. No authority."}


def board_status(root, local):
    """Never expose local IDs or private message text to the board."""
    try:
        path = checked_path(local / "gk-direct.json")
        if not path.exists():
            return "Off · RSS direct thread needed"
        link, _ = destination(root, local, display=True)
        if link is None:
            from tools.crucible.lane_control import controls
            if ROLE in controls(local, project_id(root))["paused"]:
                return "Paused · GK direct chat"
            return "GK direct chat · attended Project RSS cues"
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return "Held · check RSS destination and Grok Bot executable"
    return "Off · direct target configured · attended pickup and reply required"
