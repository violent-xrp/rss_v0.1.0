"""The RSS work order is the ROADMAP table. Steps never enter the parent queue."""
import re

from tools.crucible.navigation import NavigationError, cells, table

START = "<!-- crucible:steps:start -->"
END = "<!-- crucible:steps:end -->"
REQUIRED = "<!-- crucible:steps-required -->"
SUMMARY_START = "<!-- crucible:queue-summary:start -->"
SUMMARY_END = "<!-- crucible:queue-summary:end -->"
HEADER = ["Step ID", "Phase", "Owner", "Requirement", "Acceptance check"]
PHASES = ("proposed", "ready", "building", "verification", "review", "corrections",
          "awaiting decision", "paused", "blocked", "retired")
PARENT = r"[A-Z][A-Z0-9]*-[0-9]{2,6}"


def summary(rows):
    current = [key for key, state in rows if state == "active"]
    if len(current) > 1:
        raise NavigationError("one active implementation slice permitted")
    pending = [key for key, state in rows if state != "closed"]
    return ("Current slice: " + (current[0] if current else "none selected") + ".\n"
            + "Pending row order: " + " → ".join(pending) + ".\n"
            + "Order schedules work; each row's dependencies and authorization limits remain binding.")


def region(text):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise NavigationError("expected one ordered ROADMAP steps block")
    return text.split(START)[1].split(END)[0]


def steps(text, parents):
    body = region(text)
    rows = table(body, HEADER)
    if len(body.strip().splitlines()) != len(rows) + 2:
        raise NavigationError("unexpected content inside steps table")
    result = {}
    for key, phase, owner, scope, check in rows:
        parent = key.partition(".")[0]
        if (not re.fullmatch(PARENT + r"\.[1-9][0-9]{0,5}", key) or parent not in parents
                or key in result or phase not in PHASES or not all((owner, scope, check))):
            raise NavigationError("invalid, orphaned or duplicate step: " + key)
        result[key] = dict(id=key, parent=parent, phase=phase, owner=owner, scope=scope, check=check)
    return result


def attach(reader, tasks):
    text = reader.text("ROADMAP.md")
    if not any(marker in text for marker in (REQUIRED, START, END, "| Step ID | Phase |")):
        return  # Historical workspaces predate structured steps.
    try:
        children = steps(text, tasks)
    except NavigationError as exc:
        raise NavigationError(f"{exc}. Restore the ROADMAP steps block from a verified copy. "
                              "Keep retired IDs. See ROADMAP.md under BUILD-12 rolling queue.") from exc
    rank = 0
    for key, row in tasks.items():
        if not re.fullmatch(PARENT, key):
            raise NavigationError("invalid parent ID: " + key)
        if row["state"] != "closed":
            rank += 1
        row.update(project_key="RSS/" + key, rank=None if row["state"] == "closed" else rank,
                   steps=[s for s in children.values() if s["parent"] == key])


def verify_summary(text, tasks):
    start, end = SUMMARY_START, SUMMARY_END
    if not any(marker in text for marker in (start, end, START, END, REQUIRED)):
        return
    expected = summary([(k, v["state"]) for k, v in tasks.items()])
    if (text.count(start) != 1 or text.count(end) != 1 or text.index(end) < text.index(start)
            or text.split(start)[1].split(end)[0].strip().replace("\r\n", "\n") != expected):
        raise NavigationError("ROADMAP summary differs from ordered queue")


def next_id(prefix, source, child=False):
    # Reserve mentions in deferred inventory, closed rows and retained decisions as well.
    base = prefix + ("." if child else "-")
    found = re.findall(r"(?<![a-zA-Z0-9-])" + re.escape(base) + r"([0-9]{1,6})(?![0-9])", source)
    number = max(map(int, found), default=0) + 1
    if number > 999999:
        raise NavigationError("ID space exhausted")
    return base + (str(number) if child else f"{number:02d}")


def outside_order(text, tasks):
    """Locate mentions, never infer status, coverage or priority from prose."""
    families = {key.partition("-")[0] for key in tasks}
    found = {}
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        for key in re.findall(r"(?<![A-Za-z0-9-])(" + PARENT + r")\b", line):
            if key in tasks or key.partition("-")[0] not in families:
                continue
            definition = line.lstrip("# -*|").startswith(key) or line.endswith("proposal: " + key)
            if key not in found or definition and not found[key][0]:
                found[key] = (definition, dict(id=key, line=number, excerpt=line[:240]))
    return [found[key][1] for key in sorted(found)]


def field(request, key, limit=600):
    value = request.get(key, "").strip()
    if (not value or len(value) > limit or len(value.splitlines()) != 1
            or any(c in value for c in "|\\<>") or chr(96) in value):
        raise NavigationError("use one plain Markdown cell for " + key)
    return value


def edit_steps(text, request, parents, history):
    parent = request["task"]
    known = steps(text, parents)
    body = region(text)
    lines = body.splitlines(keepends=True)
    nl = "\r\n" if "\r\n" in body else "\n"
    positions = {cells(line)[0]: i for i, line in enumerate(lines) if line.strip().startswith("|")}
    op = request["operation"]
    if op == "add_step":
        key = next_id(parent, text + "\n" + history, child=True)
        same = [positions[k] for k in known if known[k]["parent"] == parent]
        pos = max(same or positions.values()) + 1
        lines.insert(pos, f"| {key} | proposed | — | {field(request, 'scope')} | {field(request, 'check')} |{nl}")
    else:
        key = request.get("step")
        if key not in known or known[key]["parent"] != parent or known[key]["phase"] == "retired":
            raise NavigationError("expected a live step of this parent")
        i = positions[key]
        if op == "move_step":
            anchor = request.get("before")
            if (anchor not in known or known[anchor]["parent"] != parent
                    or known[anchor]["phase"] == "retired" or key == anchor):
                raise NavigationError("choose another live step of the same parent")
            line = lines.pop(i)
            lines.insert(positions[anchor] - int(i < positions[anchor]), line)
        else:
            phase = field(request, "phase")
            if phase not in PHASES:
                raise NavigationError("unknown step phase")
            owner = field(request, "owner", 48)
            lines[i] = f"| {key} | {phase} | {owner} | {field(request, 'scope')} | {field(request, 'check')} |{nl}"
    return text.replace(START + body + END, START + "".join(lines) + END), key
