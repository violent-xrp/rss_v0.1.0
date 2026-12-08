"""Supervised temporary RSS worktrees. CLI only. Never merge, force, prune or delete refs."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import uuid

from tools.crucible.public_inputs import checked_path, canonical
from tools.crucible.workbench import read_external
from tools.crucible.navigation import json_object

RETURN = "root-down-to-hell"
OWNERS = ("CX", "CL", "GM", "GK RSS Team")


def git(root, *args):
    result = subprocess.run(["git", "--no-optional-locks", "-c", "core.hooksPath=/dev/null",
                             "-c", "core.fsmonitor=false", "-C", str(root), *args],
                            capture_output=True, timeout=60)
    if result.returncode:
        raise ValueError("Git could not verify or complete " + args[0])
    return result.stdout.decode("utf8").strip()


def key_path(root, key):
    if not re.fullmatch("[a-f0-9]{32}", key):
        raise ValueError("Invalid assignment identity")
    return checked_path(root.parent / "crucible-assignments" / key)


def register(root, state, owner, task, thread, expected_base=None):
    root = checked_path(root)
    if (owner not in OWNERS or not re.fullmatch("[A-Z][A-Z0-9]*-[0-9]{2,5}", task)
            or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,128}", thread)):
        raise ValueError("Require an RSS builder, task and external thread reference")
    if git(root, "branch", "--show-current") != RETURN or canonical(Path(git(root, "rev-parse", "--show-toplevel"))) != canonical(root):
        raise ValueError("Create only from RSS Roots")
    base = git(root, "rev-parse", "HEAD")
    if expected_base is not None and expected_base != base:
        raise ValueError("Roots revision changed. Recheck the assignment base.")
    key = uuid.uuid4().hex
    path = key_path(root, key)
    row = dict(key=key, owner=owner, task=task, thread=thread, base=base, destination=RETURN,
               root=canonical(root), created=datetime.now(timezone.utc).isoformat())
    with state.lock, state.writer():
        folder = checked_path(state.directory / "assignments")
        folder.mkdir(exist_ok=True)
        if path.exists():
            raise ValueError("Assignment destination exists")
        # Preserve intent even if Git is interrupted. Never silently clean up a failed checkout.
        with checked_path(folder / (key+".json")).open("x", encoding="utf8") as f:
            json.dump(row, f)
        git(root, "worktree", "add", "--detach", str(path), base)
    return dict(row, path=str(path))


def has_files(path):
    return bool(git(path, "status", "--porcelain=v1", "--ignored", "--untracked-files=all",
                    "--ignore-submodules=none"))


def inspect(root, state, key):
    path = key_path(root, key)
    folder = checked_path(state.directory / "assignments")
    row = json_object(read_external(folder / (key+".json"), 4096).decode())
    if row.get("root") != canonical(root) or row.get("key") != key or row.get("destination") != RETURN:
        raise ValueError("Unbound assignment")
    result = dict(key=key, owner=row["owner"], task=row["task"], base=row["base"], path=str(path),
                  destination=RETURN, created=row["created"])
    if checked_path(folder / (key+".closed")).exists():
        return dict(result, status="closed" if not path.exists() else "inspect manually")
    if not path.is_dir():
        return dict(result, status="missing or creation interrupted")
    if git(root, "branch", "--show-current") != RETURN:
        raise ValueError("Return lane changed")
    head = git(path, "rev-parse", "HEAD")
    target = git(root, "rev-parse", "refs/heads/"+RETURN)
    if (git(path, "branch", "--show-current") or canonical(Path(git(path,"rev-parse","--show-toplevel"))) != canonical(path)
            or git(root,"rev-parse","--path-format=absolute","--git-common-dir") !=
               git(path,"rev-parse","--path-format=absolute","--git-common-dir")):
        raise ValueError("Expected the registered detached worktree")
    result.update(head=head, target=target)
    if has_files(path):
        return dict(result, status="preserve files")
    if git(root,"rev-list","--count",target+".."+head) != "0":
        return dict(result, status="return commits first")
    return dict(result, status="operator review")


def inventory(root, state):
    folder = checked_path(state.directory / "assignments")
    rows = []
    for path in folder.glob("*.json"):
        try:
            rows.append(inspect(root, state, path.stem))
        except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
            rows.append(dict(key=path.stem, status="inspect manually"))
    return rows


def retire(root, state, key, head, target, confirmed):
    with state.lock, state.writer():
        row = inspect(root, state, key)
        if (confirmed is not True or row["status"] != "operator review" or
                row["head"] != head or row["target"] != target):
            raise ValueError("Recheck return, preserved evidence, idle workers and both revisions")
        path = key_path(root, key)
        # A writer outside our lock could have added ignored data during ancestry checks.
        # Keep the explicit idle attestation: Git cannot make this last observation atomic.
        if has_files(path):
            raise ValueError("New files appeared during retirement. Preserve the assignment.")
        git(root, "worktree", "remove", str(path))
        with checked_path(state.directory/"assignments"/(key+".closed")).open("x", encoding="utf8") as f:
            json.dump(dict(row, closed=datetime.now(timezone.utc).isoformat()), f)
        return dict(row, status="closed")


def parser(actions):
    cmd = actions.add_parser("assignment", allow_abbrev=False)
    sub = cmd.add_subparsers(dest="operation", required=True)
    sub.add_parser("list")
    create = sub.add_parser("create", allow_abbrev=False)
    create.add_argument("--base", required=True, help="Full reviewed Roots HEAD. Uncommitted files stay behind.")
    for name in ("owner","task","thread"):
        create.add_argument("--"+name, required=True)
    remove = sub.add_parser("retire", allow_abbrev=False)
    for name in ("key","head","target"):
        remove.add_argument("--"+name, required=True)
    remove.add_argument("--confirmed-idle-and-preserved", action="store_true", required=True)


def run(model, args):
    root, state = model.root, model.state
    if args.operation == "create":
        from tools.crucible.navigation import Project
        if Project(root).get(args.task)["category"] != "tasks":
            raise ValueError("Unknown RSS work item")
        return register(root, state, args.owner, args.task, args.thread, args.base)
    if args.operation == "retire":
        return retire(root, state, args.key, args.head, args.target, args.confirmed_idle_and_preserved)
    return inventory(root, state)
