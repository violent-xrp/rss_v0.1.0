"""Windows Claude background task. Exit once on real RSS mail. No dispatch or model calls."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile
import time

ROOT = Path(__file__).resolve().parents[2]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

from tools.crucible.lane_control import controls, project_id
from tools.crucible.activity import identity
from tools.crucible.public_inputs import canonical, checked_path
from tools.crucible.relay_reference import read

INTERVAL = 45


def local_dir():
    key = hashlib.sha256(str(ROOT).casefold().encode()).hexdigest()[:12]
    return checked_path(Path(os.environ["LOCALAPPDATA"]) / "RSS/SigilCrucible" / key / "rss-local")


def unread(directory, session):
    """Advisory cue only. Desk next remains the authoritative reader."""
    config = read(directory / "desk.json")
    target = config["cl_target"]
    if (not session or target["session"] != session or target["workspace"] != config["workspace"]
            or canonical(config["workspace"]) != canonical(ROOT)):
        raise ValueError("Wrong RSS workspace or Claude target")
    pin = read(Path(config["pins"]) / config["CL"])
    box = read(Path(config["desk"]) / "state/relay-desk.json", 16 * 1024 * 1024)
    if (pin["project"] != "RSS" or pin["sender"] != "CL" or pin["recipient"] != "CX"
            or pin["synthetic"] is not False or box["project"] != "RSS" or box["schema_version"] != 3
            or not pin["mailbox_sha256"] or pin["mailbox_sha256"] != box["mailbox_sha256"]):
        raise ValueError("Different Desk")
    batch = []
    for row in box["relays"]:
        if row["recipient"] != "CL" or row["status"] != "waiting" or row["request_ack_sha256"] is not None:
            continue
        digest = hashlib.sha256(row["request"].encode("utf-8")).hexdigest()
        if not re.fullmatch(r"RSS-R-[0-9]{4,}", row["id"]) or digest != row["request_sha256"]:
            raise ValueError("Invalid request")
        batch.append((row["id"], digest))
    if len(batch) > 100 or len({rid for rid, _ in batch}) != len(batch):
        raise ValueError("Invalid pickup batch")
    return batch


def pending(directory, session):
    return next(iter(unread(directory, session)), None)


@contextmanager
def exclusive(directory):
    import msvcrt
    with checked_path(directory / "cl-watch.lock").open("a+b") as handle:
        handle.seek(0)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        yield  # Closing the handle also releases the lock if the process exits.


def publish(directory, status):
    path = checked_path(directory / "cl-watch.json")
    f = NamedTemporaryFile(dir=directory, delete=False)
    tmp = Path(f.name)
    try:
        with f:
            f.write(json.dumps(status).encode())
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def observation(directory, session, pending_ids=()):
    try:
        beat = read(directory / "cl-watch.json", 8192)
        if beat["session"] != session:
            return "target changed"
        if beat["state"] == "woke":
            outstanding = [rid for rid in beat.get("ids", [beat.get("relay")]) if rid in pending_ids]
            if outstanding:
                return "woke for " + ", ".join(outstanding)
            return "awaiting rearm"
        if beat["state"] not in ("watching","paused") or not 0 <= time.time() - beat["checked"] < INTERVAL * 3:
            return "stale"
        state, created = identity(beat["pid"])
        return beat["state"] if state == "running" and created == beat["created"] else "unconfirmed"
    except FileNotFoundError:
        return "off"
    except (OSError, ValueError, TypeError, KeyError, OverflowError):
        return "unconfirmed"


def watch(directory, session, *, sleep=time.sleep):
    with exclusive(directory):
        pid = os.getpid()
        state, created = identity(pid)
        if state != "running" or not created:
            raise ValueError("Process identity unknown")
        while True:
            paused = "CL" in controls(directory, project_id(ROOT))["paused"]
            batch = [] if paused else unread(directory, session)
            item = batch[0] if batch else None
            publish(directory, dict(session=session, controls=True, pid=pid, created=created, checked=time.time(), interval=INTERVAL,
                                    state="paused" if paused else "woke" if item else "watching", relay=item[0] if item else None,
                                    ids=[rid for rid, _ in batch]))
            if item:
                return "WAKE inbox " + " ".join(" ".join(pair) for pair in batch)
            sleep(INTERVAL)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--session", required=True, help="Selected RSS Claude Code session reference")
    args = parser.parse_args()
    try:
        print(watch(local_dir(), args.session), flush=True)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        print("CL watch stopped. Check for an existing watcher or changed RSS binding.", file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
