"""Project-local pause requests. The loopback operator controls new dispatches."""
import hashlib
import json
import os
from tempfile import NamedTemporaryFile

from tools.crucible.public_inputs import canonical, checked_path
from tools.crucible.relay_reference import read

LANES = ("CL", "CX", "OL", "GK RSS Team")


def project_id(root):
    return "RSS-" + hashlib.sha256(canonical(root).encode()).hexdigest()[:16]


def controls(directory, project):
    try:
        state = read(directory / "lanes.json", 4096)
    except FileNotFoundError:
        return dict(project=project, revision=0, paused=["GK RSS Team"])
    if (not isinstance(state, dict) or set(state) != {"project", "revision", "paused"}
            or state["project"] != project or type(state["revision"]) is not int
            or state["revision"] < 0 or not isinstance(state["paused"], list)
            or any(k not in LANES for k in state["paused"])):
        raise ValueError("Invalid lane controls")
    return state


def update(directory, project, body):
    state = controls(directory, project)
    if (set(body) != {"project", "revision", "lane", "pause"} or body["project"] != project
            or type(body["revision"]) is not int or body["revision"] != state["revision"]
            or body["lane"] not in LANES or type(body["pause"]) is not bool):
        raise ValueError("Refresh the current project controls.")
    if body["lane"] == "GK RSS Team" and not body["pause"]:
        from tools.crucible.gk_route import verified_main
        if not verified_main(directory, project):
            raise ValueError("No verified GK route.")
    paused = set(state["paused"])
    (paused.add if body["pause"] else paused.discard)(body["lane"])
    state.update(revision=state["revision"] + 1, paused=sorted(paused))
    path = checked_path(directory / "lanes.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with stream:
            stream.write(json.dumps(state).encode())
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(stream.name, path)
    finally:
        if os.path.exists(stream.name):
            os.unlink(stream.name)
    return state


def desk_pauses(directory, state_directory):
    """Bind the operator's pause settings to this mailbox on every observation."""
    from pathlib import Path
    if directory is None or not directory.is_absolute():
        raise ValueError("An absolute RSS controls directory is required.")
    cfg = read(directory / "desk.json")
    if not isinstance(cfg, dict) or not all(isinstance(cfg.get(k), str) and Path(cfg[k]).is_absolute()
                                           for k in ("desk", "workspace")):
        raise ValueError("Missing Desk or workspace binding.")
    if canonical(Path(cfg["desk"]) / "state") != canonical(state_directory):
        raise ValueError("Controls reference another Desk.")
    paused = cfg.get("paused")
    if paused not in ([], ["GM"]):
        raise ValueError("Require an explicit, valid Desk pause list.")
    lanes = controls(directory, project_id(Path(cfg["workspace"])))["paused"]
    # CL controls only incoming pickup. A CL reply still returns while pickup is off.
    return set(paused) | (set(lanes) & {"CX", "GK RSS Team"})
