"""Local RSS mailbox commands shared with the Crucible Relay Desk.

AGPLv3. A CLI role selects a route. It does not authenticate the caller or
authorize an operation described in a relay.
"""
from __future__ import annotations

from contextlib import contextmanager, nullcontext
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import time
import zipfile

from tools.crucible.navigation import NavigationError, json_object
from tools.crucible.public_inputs import checked_path


WATCH_INTERVALS = {"normal": 600, "speed": 30}
POST_LIMIT = 128 * 1024

# Fixed import set. Never package the checkout, mailbox, configuration or pins.
WATCH_MODULES = (
    "__init__", "decision_records", "explorer", "lane_control", "mailbox_cli",
    "navigation", "peer_notes", "pinned_delivery", "public_inputs", "relay_desk",
    "relay_reference", "workbench", "workflow_editor",
)
WATCH_ENTRY = b"""from tools.crucible.mailbox_cli import frozen_main
raise SystemExit(frozen_main())
"""


def watcher_image():
    """Return reproducible archive bytes and the exact proposed watcher.code record."""
    root = Path(__file__).absolute().parents[2]
    names = ["tools/__init__.py", *(f"tools/crucible/{m}.py" for m in WATCH_MODULES)]
    files = {"__main__.py": WATCH_ENTRY}
    for name in names:
        files[name] = checked_path(root / name).read_bytes()
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as archive:
        for name, raw in files.items():
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 0
            archive.writestr(entry, raw)
    data = output.getvalue()
    return data, {"sha256": hashlib.sha256(data).hexdigest(),
                  "files": {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}}


def freeze_watcher(directory, reviewed):
    """Create once outside Git, only if every byte still matches the reviewed image."""
    directory = _external_state(directory)
    data, code = watcher_image()
    if reviewed != code:
        raise NavigationError("Watcher code changed since review")
    path = checked_path(directory / ("cx-" + code["sha256"] + ".pyz"))
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    return path


def frozen_main():
    import argparse
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--root", type=Path, required=True)
    add_parser(parser.add_subparsers(dest="command", required=True))
    args = parser.parse_args()
    if (args.mailbox_action != "watch" or args.role != "CX" or not args.controls
            or not args.root.is_absolute() or not sys.flags.isolated or not sys.flags.no_site):
        parser.error("Use isolated Python -I -S and a controlled CX watch with an absolute data root")
    try:
        return run(args)
    except (OSError, ValueError) as exc:
        print(f"Watcher refused: {exc}", file=sys.stderr)
        return 2


def _check_image(directory):
    from tools.crucible.relay_reference import read
    config = read(directory / "desk.json").get("watcher") or {}
    archive = getattr(__loader__, "archive", None)
    if archive is None and "code" not in config:
        return  # Legacy, unfrozen controls and disposable fixtures.
    if not archive or not isinstance(config.get("code"), dict):
        raise NavigationError("Expected the configured frozen watcher")
    path = checked_path(Path(archive))
    code = config["code"]
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != code.get("sha256") or path != directory / f"cx-{digest}.pyz":
        raise NavigationError("Frozen watcher path or hash differs")
    with zipfile.ZipFile(path) as image:
        files = {name: hashlib.sha256(image.read(name)).hexdigest() for name in image.namelist()}
    if files != code.get("files"):
        raise NavigationError("Frozen watcher module hashes differ")


@contextmanager
def _exclusive_watch(state):
    """One controlled CX watcher per mailbox, including across control profiles."""
    path = checked_path(state / "cx-watch.lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise NavigationError("CX watcher lock unavailable. Check for an existing watcher.") from exc
        yield  # Closing the handle releases the lock, including on process exit.


def add_parser(actions):
    from tools.crucible.relay_desk import INBOX_ROLES

    mailbox = actions.add_parser("mailbox", allow_abbrev=False, help="Use the private RSS Relay Desk mailbox")
    mailbox.add_argument("--state-dir", type=Path, action="append", required=True, help="Same absolute external state directory as Relay Desk")
    mailbox.add_argument("--role", choices=INBOX_ROLES, required=True, help="Local route selector (caller-recorded)")
    commands = mailbox.add_subparsers(dest="mailbox_action", required=True)
    post = commands.add_parser("post", allow_abbrev=False, help="Post a CX request or exact reviewer reply from stdin")
    post.add_argument("--id", help="Required pending request ID for reviewer replies")
    pickup_cmd = commands.add_parser("pickup", allow_abbrev=False, help="Wait locally for one unread peer batch")
    pickup_cmd.add_argument("--controls", type=Path, required=True)
    commands.add_parser("assigned", allow_abbrev=False, help="Recover picked-up requests awaiting a reply").add_argument("--id")
    note_cmd = commands.add_parser("note", allow_abbrev=False, help="Send RSS task, subject and text from JSON stdin to CX")
    note_cmd.add_argument("--controls", type=Path, help="Required for GM notes")
    commands.add_parser("list", allow_abbrev=False, help="List unacknowledged inbox metadata oldest first")
    next_item = commands.add_parser("next", allow_abbrev=False, help="Read an inbox body without marking it done")
    next_item.add_argument("--id", help="Select an exact pending ID instead of the oldest")
    done = commands.add_parser("done", allow_abbrev=False, help="Acknowledge reading a pending body by exact ID and SHA-256")
    done.add_argument("--id", required=True)
    done.add_argument("--sha256", required=True)
    watcher = commands.add_parser("watch", allow_abbrev=False, help="Watch unread relays for local or pinned-thread cues")
    watcher.add_argument("--controls", type=Path, help="External RSS workbench rss-local directory for CX pause")
    watcher.add_argument("--once", action="store_true", help="Check once and exit")
    watcher.add_argument("--mode", choices=tuple(WATCH_INTERVALS), default="normal",
                         help="Normal checks every 10 minutes, speed every 30 seconds")
    watcher.add_argument("--pin", type=Path, action="append", help="Repeat for distinct RSS reviewer pins")
    watcher.add_argument("--pin-sha256", action="append", help="Exact SHA-256 of each pin in the same order as --pin")
    watcher.add_argument("--id", help="Limit pinned delivery to an exact relay ID")


def watch(read, emit, *, once=False, mode="normal", sleep=time.sleep, relay_id=None):
    """Emit one local event per unseen pending message in this invocation."""
    interval = WATCH_INTERVALS[mode]
    seen = set()
    while True:
        inbox = read()
        for message in inbox["messages"]:
            if relay_id is not None and message["id"] != relay_id:
                continue
            key = message["id"], message["sha256"]
            if key in seen:
                continue
            event = {
                "event": "relay_pending",
                "project": inbox["project"],
                "recipient": inbox["recipient"],
                **{field: message[field] for field in ("id", "sender", "task", "subject", "sha256")},
            }
            for field in ("status", "kind", "authority", "sender_verified"):
                if field in message:
                    event[field] = message[field]
            # A pause between listing and dispatch leaves the exact item eligible on resume.
            if emit(event) is not False:
                seen.add(key)
        if once:
            return
        sleep(interval)


def _stdin(limit):
    raw = sys.stdin.buffer.read(limit + 1)
    if len(raw) > limit:
        raise NavigationError("relay stdin exceeds the byte limit")
    return raw.decode("utf-8")


def _emit(value):
    print(json.dumps(value, ensure_ascii=False, sort_keys=True), flush=True)


def _external_state(path):
    if not path.is_absolute():
        raise NavigationError("mailbox requires an absolute external state directory")
    path = checked_path(path)
    for parent in (path, *path.parents):
        try:
            (parent / ".git").lstat()
        except FileNotFoundError:
            continue
        raise NavigationError("mailbox state must be outside Git worktrees")
    return path


def run(args):
    from tools.crucible.relay_desk import REPLY_LIMIT, ROLES, RelayDesk
    from tools.crucible.workbench import Workbench

    if len(args.state_dir) != 1:
        raise NavigationError("mailbox requires exactly one --state-dir")
    state_dir = _external_state(args.state_dir[0])
    action, role = args.mailbox_action, args.role
    if action == "post":
        if role == "CX" and args.id is not None:
            raise NavigationError("CX posts a new request without --id")
        if role != "CX" and not args.id:
            raise NavigationError("reviewers post replies with the pending request --id")

    model = Workbench(args.root, state_dir=state_dir)
    desk = RelayDesk(model)
    if action == "watch":
        return _watch_mailbox(args, model, desk)

    model.ensure_admission()
    if action == "post":
        if role == "CX":
            body = json_object(_stdin(POST_LIMIT))
            recipient = body.get("recipient")
            if not isinstance(recipient, str) or recipient not in ROLES:
                raise NavigationError("CX mailbox requests must be addressed to an RSS reviewer")
            result = desk.create(body, pending=True)
        else:
            result = desk.act({"id": args.id, "action": "receive", "reply": _stdin(REPLY_LIMIT)}, recipient=role)
    elif action == "pickup":
        result = pickup(desk, role, _external_state(args.controls))
    elif action == "assigned":
        result = desk.assigned(role, args.id)
    elif action == "note":
        directory = _external_state(args.controls) if args.controls else None
        result = desk.notes.post(role, json_object(_stdin(POST_LIMIT)), controls_dir=directory)
    elif action == "list":
        result = desk.inbox(role)
    elif action == "next":
        result = desk.next_message(role, args.id)
    else:
        result = desk.acknowledge(role, args.id, args.sha256)
    _emit(result)
    return 0


def pickup(desk, role, controls_dir, *, sleep=time.sleep):
    """Tracked runner fallback. Only metadata leaves the loop. No model invocation."""
    if role != "GK RSS Team":
        raise NavigationError("pickup requires GK RSS Team. CL uses its tracked helper.")
    from tools.crucible.lane_control import desk_pauses
    while True:
        if role in desk_pauses(controls_dir, desk.state.directory):
            raise NavigationError("GK pickup is disabled in this project.")
        inbox = desk.inbox(role)
        if inbox["messages"]:
            return {"event": "wake", "project": "RSS", "recipient": role,
                    "items": [{"id": m["id"], "sha256": m["sha256"]} for m in inbox["messages"]]}
        sleep(45)


def _watch_mailbox(args, model, desk):
    from tools.crucible.lane_control import desk_pauses
    directory = _external_state(args.controls) if getattr(args, "controls", None) else None
    target = None
    deliveries = {}
    emit = _emit
    if args.pin or args.pin_sha256 or args.id is not None:
        from tools.crucible.pinned_delivery import DeliveryBlocked, PinnedDelivery, relay_id

        pins, hashes = args.pin or (), args.pin_sha256 or ()
        if args.role != "CX" or not pins or len(pins) != len(hashes):
            raise NavigationError("pinned delivery requires role CX and paired --pin and --pin-sha256")
        target = relay_id(args.id) if args.id is not None else None
        for pin, sha256 in zip(pins, hashes, strict=True):
            delivery = PinnedDelivery.load(pin, sha256, desk)
            if delivery.sender in deliveries:
                raise NavigationError("pinned delivery requires distinct reviewer senders")
            deliveries[delivery.sender] = delivery
        destinations = {(route.thread_id, route.thread_cwd) for route in deliveries.values()}
        if len(destinations) != 1:
            raise NavigationError("pinned delivery routes must share the same thread and workspace")
        if any(route.synthetic for route in deliveries.values()) and (
                len(deliveries) != 1 or not args.once or target is None):
            raise NavigationError("synthetic pinned delivery requires one pin, --once and an exact --id")

        if "GM" in deliveries and not deliveries["GM"].synthetic and directory is None:
            raise NavigationError("Live GM returns require the bound --controls directory")

        def emit(event):
            if directory is not None:
                paused = desk_pauses(directory, desk.state.directory)
                if "CX" in paused or event["sender"] in paused:
                    return False
            delivery = deliveries[event["sender"]]
            try:
                accepted = delivery.send(event)
            except DeliveryBlocked as exc:
                if args.once:
                    raise
                # Consume this exact ID/hash for this run. Never retry a reservation.
                _emit({"event": exc.event, **delivery.route, "id": event["id"],
                       "sha256": event["sha256"], "reason": str(exc)})
                return True
            if accepted is not None:
                _emit(accepted)

    def read():
        model.ensure_admission()
        paused = set()
        if directory is not None:
            paused = desk_pauses(directory, desk.state.directory)
            if "CX" in paused:
                return {"project": "RSS", "recipient": "CX", "messages":[]}
        inbox = desk.inbox(args.role)
        if not deliveries:
            return inbox
        messages = [row for row in inbox["messages"] if row["sender"] in deliveries and row["sender"] not in paused]
        if target is not None and args.once and not any(row["id"] == target for row in messages):
            raise NavigationError("pinned delivery ID is not pending for a pinned RSS reviewer")
        return {**inbox, "messages": messages}

    try:
        if directory is not None:
            if args.role != "CX" or not deliveries:
                raise NavigationError("Controls require pinned CX delivery")
            desk_pauses(directory, desk.state.directory)
            _check_image(directory)
        with _exclusive_watch(desk.state.directory) if directory is not None else nullcontext():
            watch(read, emit, once=args.once, mode=args.mode, relay_id=target)
    except KeyboardInterrupt:
        pass
    return 0
