"""Structured decision receipts and declared dependencies, outside the Kernel.

AGPLv3. Caller assertions are not authenticated approval or execution authority.
ROADMAP owns edges; ACCEPTANCE_HISTORY owns append-only decision records.
"""
from __future__ import annotations

import hashlib
import json
import re

from tools.crucible.navigation import NavigationError, json_object, owner_reference

HISTORY = "docs/roadmap/ACCEPTANCE_HISTORY.md"
DEPENDENCY_START = "<!-- crucible:dependencies:start -->"
DEPENDENCY_END = "<!-- crucible:dependencies:end -->"
RECEIPT_START = "<!-- crucible:decision:start -->"
RECEIPT_END = "<!-- crucible:decision:end -->"
DECISIONS = ("accepted", "changes_requested", "deferred")
HOLDS = ("backup.create", "roots.canonical_execution", "generators.write", "git.stage", "git.checkpoint", "git.push", "main_lab.cleanup")


def digest(value):
    return hashlib.sha256(value if isinstance(value, bytes) else json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def strict(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise NavigationError("invalid " + label + " fields")


def text(value, label, limit=4000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or any(char in value for char in ("\x00", "<!-- crucible:", "```")):
        raise NavigationError("invalid " + label)
    return value.strip()


def hash_text(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
        raise NavigationError("invalid SHA256 binding")


def reference(reader, ref, *, reject_append=False, review_candidate=None):
    """Bind one public file or complete heading section, not private evidence."""
    ref = text(ref, "public reference", 300)
    name, anchor = owner_reference(ref)
    source = reader.text(name)
    if review_candidate is not None:
        if not anchor or name.casefold() == HISTORY.casefold():
            raise NavigationError("review requires a heading section outside decision history")
        if name.casefold() in {path.casefold() for path in review_candidate["files"]}:
            raise NavigationError("review cannot reference a candidate file")
    if reject_append and name.casefold() == HISTORY.casefold() and not anchor:
        raise NavigationError("history reference includes append destination; select an earlier bounded section")
    if anchor:
        if not name.endswith(".md"):
            raise NavigationError("missing public receipt section: " + ref)
        # Resolve the same duplicate-heading slug convention as navigation.
        occurrences, headings = {}, []
        offset, fence = 0, None
        for line in source.splitlines(keepends=True):
            marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
            if marker and fence is None:
                fence = marker[1]
            elif fence and re.match(r"^\s{0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*$", line):
                fence = None
            elif fence is None:
                match = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
                if match:
                    base = re.sub(r"[^\w\- ]", "", match[2].lower()).replace(" ", "-")
                    count = occurrences.get(base, 0)
                    occurrences[base] = count + 1
                    headings.append((base if not count else f"{base}-{count}", len(match[1]), offset))
            offset += len(line)
        selected = next((i for i, row in enumerate(headings) if row[0] == anchor), None)
        if selected is None:
            raise NavigationError("reference must name a Markdown heading section")
        _, level, start = headings[selected]
        end = next((row[2] for row in headings[selected + 1:] if row[1] <= level), len(source))
        if reject_append and name.casefold() == HISTORY.casefold() and end == len(source):
            raise NavigationError("history reference includes append destination; select an earlier bounded section")
        source = source[start:end].strip()
        if review_candidate is not None and not re.search(r"(?<![a-f0-9])" + re.escape(review_candidate["sha256"]) + r"(?![a-f0-9])", source, re.I):
            raise NavigationError("review section must literally contain this candidate SHA256")
        return {"reference": ref, "sha256": digest(source.encode("utf-8")), "binding": "heading section"}
    return {"reference": ref, "sha256": reader.inputs[name], "binding": "whole file"}


def dependencies(reader, tasks):
    source = reader.text("ROADMAP.md")
    starts, ends = source.count(DEPENDENCY_START), source.count(DEPENDENCY_END)
    if starts == ends == 0:
        return {"schema_version": 1, "assessed_tasks": [], "edges": []}
    if starts != 1 or ends != 1 or source.index(DEPENDENCY_START) > source.index(DEPENDENCY_END):
        raise NavigationError("expected one dependency block")
    payload = source.split(DEPENDENCY_START)[1].split(DEPENDENCY_END)[0].strip()
    match = re.fullmatch(r"```json\s*\n(.*?)\n```", payload, re.S)
    if not match:
        raise NavigationError("dependency block requires one JSON fence")
    data = json_object(match[1])
    validate_dependencies(data, tasks)
    return data


def validate_dependencies(data, tasks):
    if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] not in (1, 2):
        raise NavigationError("invalid dependency schema")
    strict(data, ("schema_version", "assessed_tasks", "edges") if data["schema_version"] == 1 else
           ("schema_version", "assessed_tasks", "no_prerequisite_reasons", "edges"), "dependency model")
    if not isinstance(data["assessed_tasks"], list) or not isinstance(data["edges"], list) or len(data["edges"]) > 200:
        raise NavigationError("invalid dependency schema or bounds")
    assessed = data["assessed_tasks"]
    if any(not isinstance(task, str) or task not in tasks for task in assessed) or len(set(assessed)) != len(assessed):
        raise NavigationError("unknown or duplicate assessed task")
    if data["schema_version"] == 2:
        reasons = data["no_prerequisite_reasons"]
        if not isinstance(reasons, dict) or any(task not in tasks for task in reasons):
            raise NavigationError("unknown or invalid no-prerequisite reason map")
        for reason in reasons.values():
            if text(reason, "no-prerequisite reason", 1000) != reason:
                raise NavigationError("stored no-prerequisite reason must be stripped")
        owners = {edge.get("task") for edge in data["edges"] if isinstance(edge, dict) and isinstance(edge.get("task"), str)}
        if owners & set(reasons) or assessed != sorted(owners | set(reasons)):
            raise NavigationError("v2 assessed_tasks must exactly equal edge owners plus reason keys")
    identities, graph = set(), {task: [] for task in tasks}
    for edge in data["edges"]:
        strict(edge, ("task", "kind", "requires", "condition", "reason"), "dependency edge")
        if any(not isinstance(value, str) for value in edge.values()):
            raise NavigationError("dependency edge fields must be strings")
        if edge["task"] not in assessed:
            raise NavigationError("edge task must be assessed")
        text(edge["reason"], "dependency reason", 1000)
        if edge["kind"] == "authorization":
            if edge["requires"] not in HOLDS or edge["condition"] != "explicit_authorization":
                raise NavigationError("unknown held action or authorization condition")
        elif edge["kind"] in ("technical", "sequence"):
            if edge["requires"] not in tasks or edge["requires"] == edge["task"] or edge["condition"] not in ("accepted_task", "disposition_recorded"):
                raise NavigationError("unknown prerequisite, self-dependency or condition")
            if edge["kind"] == "technical" and edge["condition"] != "accepted_task":
                raise NavigationError("technical prerequisite requires accepted task completion")
            graph[edge["task"]].append(edge["requires"])
        else:
            raise NavigationError("unknown dependency kind")
        key = (edge["task"], edge["kind"], edge["requires"])
        if key in identities:
            raise NavigationError("duplicate dependency edge")
        identities.add(key)
    seen, active = set(), set()
    def visit(task):
        if task in active:
            raise NavigationError("dependency cycle")
        if task in seen:
            return
        active.add(task)
        for required in graph[task]:
            visit(required)
        active.remove(task)
        seen.add(task)
    for task in graph:
        visit(task)


def assessment(model):
    """Effective membership; a legacy empty declaration supplies no intent."""
    owners = {edge["task"] for edge in model["edges"]}
    if model["schema_version"] == 2:
        return set(model["assessed_tasks"]), []
    empty = sorted(set(model["assessed_tasks"]) - owners)
    return owners, [task + ": v1 empty assessment -> unassessed" for task in empty]


def edit_dependencies(model, task, edges, tasks, *, intent=None, clear=False):
    """Pure v2 preview; migration and every assessment transition are visible."""
    validate_dependencies(model, tasks)
    if not isinstance(task, str) or task not in tasks or not isinstance(edges, list):
        raise NavigationError("existing task and complete dependency edges required")
    if any(not isinstance(edge, dict) or edge.get("task") != task for edge in edges):
        raise NavigationError("edit only the selected task's edges")
    current = [edge for edge in model["edges"] if edge["task"] == task]
    for edge in current:
        if edge["kind"] == "authorization" and edge not in edges:
            raise NavigationError("authorization holds cannot be removed or changed by this editor")
    reasons = dict(model.get("no_prerequisite_reasons", {}))
    if clear:
        if clear is not True or edges or intent is not None or current:
            raise NavigationError("clear_assessment requires an edge-free task and no intent")
        reasons.pop(task, None)
    elif edges:
        if intent is not None:
            raise NavigationError("edges cannot accompany no-prerequisite intent")
        reasons.pop(task, None)
    else:
        strict(intent, ("reason",), "explicit assessed_no_prerequisites intent")
        reasons[task] = text(intent["reason"], "no-prerequisite reason", 1000)
    # Preserve positions of existing edges. Append only genuinely new identities.
    key = lambda edge: (edge.get("task"), edge.get("kind"), edge.get("requires"))
    if any(any(not isinstance(edge.get(field), str) for field in ("task", "kind", "requires", "condition", "reason")) for edge in edges):
        raise NavigationError("dependency edge fields must be strings")
    if len({key(edge) for edge in edges}) != len(edges):
        raise NavigationError("duplicate dependency edge")
    replacements = {key(edge): edge for edge in edges}
    updated = []
    for edge in model["edges"]:
        if edge["task"] != task:
            updated.append(edge)
        elif key(edge) in replacements:
            updated.append(replacements.pop(key(edge)))
    updated.extend(edge for edge in edges if key(edge) in replacements)
    owners = {edge["task"] for edge in updated}
    result = {"schema_version": 2, "assessed_tasks": sorted(owners | set(reasons)),
              "no_prerequisite_reasons": dict(sorted(reasons.items())), "edges": updated}
    validate_dependencies(result, tasks)
    effective, migrations = assessment(model)
    transitions = [{"task": item.split(":", 1)[0], "from": "v1 empty assessment", "to": "unassessed"} for item in migrations]
    if (task in effective) != (task in result["assessed_tasks"]):
        transitions.append({"task": task, "from": "assessed" if task in effective else "unassessed",
                            "to": "assessed" if task in result["assessed_tasks"] else "unassessed"})
    summary = {"schema_transition": "v1 -> v2; compact format" if model["schema_version"] == 1 else "unchanged v2",
               "migration_warnings": migrations, "assessment_transitions": transitions,
               "reason_changes": [{"task": task, "before": model.get("no_prerequisite_reasons", {}).get(task), "after": reasons.get(task)}]
                                 if model.get("no_prerequisite_reasons", {}).get(task) != reasons.get(task) else [],
               "edges_added": [edge for edge in updated if edge not in model["edges"]],
               "edges_removed": [edge for edge in model["edges"] if edge not in updated],
               "holds_unchanged": [edge for edge in model["edges"] if edge["kind"] == "authorization"]}
    if result == model:
        raise NavigationError("operation would make no change")
    return result, summary


def serialize_dependencies(model):
    """Compact authored key order, one edge per line."""
    lines = ["```json", "{", '  "schema_version": 2,',
             '  "assessed_tasks": ' + json.dumps(model["assessed_tasks"], ensure_ascii=False) + ",",
             '  "no_prerequisite_reasons": ' + json.dumps(model["no_prerequisite_reasons"], ensure_ascii=False) + ",",
             '  "edges": [']
    for i, edge in enumerate(model["edges"]):
        ordered = {field: edge[field] for field in ("task", "kind", "requires", "condition", "reason")}
        lines.append("    " + json.dumps(ordered, ensure_ascii=False) + ("," if i + 1 < len(model["edges"]) else ""))
    return "\n".join(lines + ["  ]", "}", "```"])


def validate_receipt(row, tasks):
    strict(row, ("schema_version", "id", "task", "candidate", "scope", "completion_boundary", "decision", "review", "evidence", "human_statement", "remaining_obligations", "supersedes", "authority", "authorization"), "decision receipt")
    if type(row["schema_version"]) is not int or row["schema_version"] not in (1, 2) or not isinstance(row["id"], str) or not re.fullmatch(r"DEC-[a-f0-9]{16}", row["id"]) or not isinstance(row["task"], str) or row["task"] not in tasks:
        raise NavigationError("invalid receipt schema, ID or task")
    text(row["scope"], "accepted scope")
    text(row["human_statement"], "public human-decision summary")
    if row["completion_boundary"] not in ("slice", "task") or row["decision"] not in DECISIONS:
        raise NavigationError("invalid decision or completion boundary")
    if row["authority"] != "caller-recorded human decision; not authenticated" or row["authorization"] != "none; action permissions remain separate":
        raise NavigationError("receipt cannot grant execution authority")
    candidate = row["candidate"]
    strict(candidate, ("files", "sha256"), "candidate binding")
    if not isinstance(candidate["files"], dict) or not 1 <= len(candidate["files"]) <= 100:
        raise NavigationError("candidate requires 1 to 100 explicit public files")
    for name, sha in candidate["files"].items():
        if not isinstance(name, str):
            raise NavigationError("candidate file must be a public path")
        owner_reference(name)
        if "#" in name or name == HISTORY:
            raise NavigationError("candidate cannot bind its own append-only history")
        hash_text(sha)
    if digest(candidate["files"]) != candidate["sha256"]:
        raise NavigationError("candidate digest mismatch")
    review = row["review"]
    strict(review, ("reference", "sha256", "binding", "outcome", "builder_family", "reviewer_family", "candidate_sha256"), "review")
    if review["outcome"] not in ("pass", "changes_requested", "pending"):
        raise NavigationError("invalid review outcome")
    for name in ("builder_family", "reviewer_family"):
        if review[name] not in ("OpenAI", "Anthropic", "Google", "xAI"):
            raise NavigationError("use declared registered model family names")
    if review["candidate_sha256"] != candidate["sha256"]:
        raise NavigationError("review must bind this candidate")
    hash_text(review["sha256"])
    if review["binding"] not in ("heading section", "whole file"):
        raise NavigationError("invalid review source binding")
    review_name, review_anchor = owner_reference(text(review["reference"], "review reference", 300))
    if row["schema_version"] == 2 and (not review_anchor or review["binding"] != "heading section" or
            review_name.casefold() == HISTORY.casefold() or review_name.casefold() in {name.casefold() for name in candidate["files"]}):
        raise NavigationError("v2 review must be an independent heading section outside decision history")
    if row["decision"] == "accepted" and (review["outcome"] != "pass" or review["builder_family"].casefold() == review["reviewer_family"].casefold()):
        raise NavigationError("acceptance requires declared PASS from a different model family")
    if not isinstance(row["evidence"], list) or not 1 <= len(row["evidence"]) <= 10:
        raise NavigationError("1 to 10 explicit evidence references required")
    for entry in row["evidence"]:
        strict(entry, ("reference", "sha256", "binding"), "evidence binding")
        owner_reference(text(entry["reference"], "evidence reference", 300))
        hash_text(entry["sha256"])
        if entry["binding"] not in ("heading section", "whole file"):
            raise NavigationError("invalid evidence binding")
    if not isinstance(row["remaining_obligations"], list) or len(row["remaining_obligations"]) > 20:
        raise NavigationError("invalid remaining obligations")
    for item in row["remaining_obligations"]:
        text(item, "remaining obligation", 1000)
    if row["decision"] == "accepted" and row["completion_boundary"] == "task" and row["remaining_obligations"]:
        raise NavigationError("task completion cannot retain in-scope obligations; accept a slice")
    if not isinstance(row["supersedes"], str):
        raise NavigationError("invalid superseding reference")


def receipts(reader, tasks):
    source = reader.text(HISTORY)
    pattern = re.escape(RECEIPT_START) + r"\s*```json\s*\n(.*?)\n```\s*" + re.escape(RECEIPT_END)
    matches = list(re.finditer(pattern, source, re.S))
    if source.count(RECEIPT_START) != len(matches) or source.count(RECEIPT_END) != len(matches) or len(matches) > 200:
        raise NavigationError("malformed or oversized structured receipt history")
    result, ids, latest = [], set(), {}
    for match in matches:
        row = json_object(match[1])
        validate_receipt(row, tasks)
        if row["id"] in ids or row["supersedes"] != latest.get(row["task"], ""):
            raise NavigationError("duplicate receipt or missing latest supersedes reference")
        ids.add(row["id"])
        latest[row["task"]] = row["id"]
        result.append(row)
    return result


def receipt_status(reader, row):
    changes = []
    for name, sha in row["candidate"]["files"].items():
        try:
            reader.text(name)
            if reader.inputs[name] != sha:
                changes.append({"source": name, "reason": "candidate bytes changed"})
        except (OSError, ValueError) as exc:
            changes.append({"source": name, "reason": str(exc)})
    for entry in (row["review"], *row["evidence"]):
        try:
            current = reference(reader, entry["reference"], reject_append=True,
                                review_candidate=row["candidate"] if entry is row["review"] and row["schema_version"] == 2 else None)
            if current["sha256"] != entry["sha256"]:
                changes.append({"source": entry["reference"], "reason": "receipt/evidence source changed"})
        except (OSError, ValueError) as exc:
            changes.append({"source": entry["reference"], "reason": str(exc)})
    technical = (row["schema_version"] == 2 and not changes and row["decision"] == "accepted"
                 and row["completion_boundary"] == "task" and not row["remaining_obligations"])
    return {"id": row["id"], "schema_version": row["schema_version"], "task": row["task"], "decision": row["decision"], "completion_boundary": row["completion_boundary"],
            "drift": bool(changes), "coverage": "legacy scheduling only" if row["schema_version"] == 1 else "v2 literal review digest",
            "technical_eligible": technical,
            "current_binding": "changed" if changes else "matches", "changes": changes,
            "authority": row["authority"], "scope": row["scope"], "remaining_obligations": row["remaining_obligations"]}


def check(reader, tasks):
    model = dependencies(reader, tasks)
    history = receipts(reader, tasks)  # All-or-nothing, including supersession.
    statuses = [receipt_status(reader, row) for row in history]
    latest = {row["task"]: row for row in statuses}
    assessed, migrations = assessment(model)
    rows = []
    for task, record in tasks.items():
        reasons, warnings, holds, blocked = [], [], False, False
        if task not in assessed:
            reasons.append("Structured dependency scope is unassessed; do not infer no prerequisites.")
        warnings.extend(item for item in migrations if item.startswith(task + ":"))
        for edge in (row for row in model["edges"] if row["task"] == task):
            decision = latest.get(edge["requires"])
            if edge["kind"] == "authorization":
                holds = True
                reasons.append(edge["requires"] + ": Separate explicit authorization required; this checker cannot grant it. " + edge["reason"])
                continue
            met = bool(decision) if edge["condition"] == "disposition_recorded" else bool(decision and decision["technical_eligible"])
            if met and edge["condition"] == "disposition_recorded" and decision["drift"]:
                warnings.append(edge["requires"] + ": Historical scheduling disposition has source drift; " + json.dumps(decision["changes"], ensure_ascii=False))
            if met and decision["schema_version"] == 1:
                warnings.append(edge["requires"] + ": Legacy scheduling evidence only; no technical acceptance or closure.")
            if not met:
                blocked = True
                reasons.append(edge["requires"] + ": No qualifying structured disposition for prerequisite. " + edge["reason"])
        status = ("closed" if record["state"] == "closed" else
                  "blocked_by_declarations" if record["state"] == "blocked" else
                  "unassessed" if task not in assessed else
                  "blocked_by_declarations" if blocked else
                  "eligible_with_holds" if holds else "eligible_by_declarations")
        if record["state"] == "blocked":
            reasons.append("ROADMAP explicitly marks this task blocked.")
        rows.append({"id": task, "state": record["state"], "status": status, "reasons": reasons,
                     "warnings": warnings, "latest_decision": latest.get(task)})
    reader.stable()
    return {"schema_version": 2, "dependencies": model, "effective_assessed_tasks": sorted(assessed),
            "migration_warnings": migrations, "tasks": rows, "receipts": statuses, "inputs": dict(reader.inputs),
            "limits": "Historical dispositions satisfy scheduling despite visible drift; only matching v2 accepted-task receipts establish technical readiness. Prose is not imported; identity and execution permission remain unauthenticated.",
            "held_actions": list(HOLDS)}


def prepare(reader, tasks, request):
    strict(request, ("task", "scope", "completion_boundary", "files"), "decision preparation")
    if not isinstance(request["task"], str) or request["task"] not in tasks or request["completion_boundary"] not in ("slice", "task"):
        raise NavigationError("known task and slice/task boundary required")
    scope = text(request["scope"], "proposed scope")
    if not isinstance(request["files"], list) or not 1 <= len(request["files"]) <= 100 or any(not isinstance(name, str) for name in request["files"]) or len(set(request["files"])) != len(request["files"]):
        raise NavigationError("1 to 100 distinct explicit public source files required")
    # The supplied Reader owns the operation's Git admission policy. Every
    # selected candidate/reference path must pass it before any body is read.
    files = {}
    for name in request["files"]:
        if name == HISTORY or "#" in name:
            raise NavigationError("candidate cannot bind its own append-only history or a section")
        reader.text(name)
        files[name] = reader.inputs[name]
    status = check(reader, tasks)
    reader.policy.stable()
    return {"task": tasks[request["task"]], "scope": scope, "completion_boundary": request["completion_boundary"],
            "candidate": {"files": files, "sha256": digest(files)}, "decision": "pending human decision",
            "question": "Accept these exact bytes for this scope, request changes, or defer? Slice acceptance leaves the task open; task acceptance requires no remaining in-scope obligations.",
            "choices": list(DECISIONS), "readiness": next(row for row in status["tasks"] if row["id"] == request["task"]),
            "held_actions": list(HOLDS), "omissions": "Only explicitly selected files are bound; other source, runtime proof and private/external receipts are omitted. Review completeness remains a human/reviewer decision.",
            "inputs": dict(reader.inputs), "approval_authenticated": False}


def build_receipt(reader, tasks, request):
    strict(request, ("task", "scope", "completion_boundary", "candidate", "decision", "review_reference", "review_outcome", "builder_family", "reviewer_family", "evidence_references", "human_statement", "remaining_obligations", "human_disposition", "receipt_id", "supersedes"), "decision operation")
    if request["human_disposition"] is not True:
        raise NavigationError("record an existing human decision explicitly; preparation is not approval")
    if not isinstance(request["evidence_references"], list) or not 1 <= len(request["evidence_references"]) <= 10:
        raise NavigationError("1 to 10 evidence references required")
    candidate = request["candidate"]
    strict(candidate, ("files", "sha256"), "candidate binding")
    if (not isinstance(candidate["files"], dict) or not 1 <= len(candidate["files"]) <= 100
            or any(not isinstance(name, str) for name in candidate["files"])):
        raise NavigationError("invalid candidate files")
    if digest(candidate["files"]) != candidate["sha256"]:
        raise NavigationError("candidate digest mismatch")
    hash_text(candidate["sha256"])
    row = {"schema_version": 2, "id": request["receipt_id"], "task": request["task"], "candidate": request["candidate"],
           "scope": request["scope"], "completion_boundary": request["completion_boundary"], "decision": request["decision"],
           "review": {**reference(reader, request["review_reference"], reject_append=True, review_candidate=request["candidate"]), "outcome": request["review_outcome"],
                      "builder_family": request["builder_family"], "reviewer_family": request["reviewer_family"],
                      "candidate_sha256": request["candidate"].get("sha256") if isinstance(request["candidate"], dict) else None},
           "evidence": [reference(reader, ref, reject_append=True) for ref in request["evidence_references"]],
           "human_statement": request["human_statement"], "remaining_obligations": request["remaining_obligations"],
           "supersedes": request["supersedes"], "authority": "caller-recorded human decision; not authenticated",
           "authorization": "none; action permissions remain separate"}
    if any(entry["reference"] == HISTORY for entry in (row["review"], *row["evidence"])):
        raise NavigationError("append-only history references must name a stable heading section")
    validate_receipt(row, tasks)
    history = receipts(reader, tasks)
    latest = next((entry["id"] for entry in reversed(history) if entry["task"] == row["task"]), "")
    if any(entry["id"] == row["id"] for entry in history) or row["supersedes"] != latest:
        raise NavigationError("duplicate receipt ID or missing latest supersedes reference")
    status = receipt_status(reader, row)
    if status["current_binding"] != "matches":
        raise NavigationError("candidate source changed; prepare again")
    return row


def append_receipt(source, row):
    newline = "\r\n" if "\r\n" in source else "\n"
    title = f"## Structured decision {row['id']} for {row['task']}"
    addition = "\n\n" + title + "\n\n" + RECEIPT_START + "\n```json\n" + json.dumps(row, ensure_ascii=False, indent=2, sort_keys=True) + "\n```\n" + RECEIPT_END + "\n"
    return source + addition.replace("\n", newline)
