"""Bounded documentation operations shared by UI and CLI. AGPLv3.

This is cooperative editing, not authenticated approval or an OS sandbox.
No runtime commands, generators, Git writes or backup operations are provided.
"""
from __future__ import annotations

from datetime import datetime, timezone
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import threading
import uuid

from tools.crucible.navigation import (NavigationError, Project, Reader, cells,
                                       heading_ids, owner_reference)
from tools.crucible.rolling_queue import SUMMARY_START, SUMMARY_END

HEADER = ["Workstream", "Task ID", "Work", "State", "Evidence", "Next action", "Detail owner"]
DOCUMENTS = ("docs/SIGIL_CRUCIBLE.md", "docs/TESTING.md")
START = "<!-- crucible:workflow-notes:start -->"
END = "<!-- crucible:workflow-notes:end -->"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def catalog():
    """Operator features, not a duplicate script/task registry."""
    entries = [
        ("lifecycle.audit", "Audit document maintenance", "empty request", "lifecycle audit", "Reads public document roles, ID/link findings, size/date hints and declared proofs. No archival eligibility or semantic consolidation is inferred."),
        ("lifecycle.plan", "Plan one historical extraction", "explicit request JSON with source/section hashes, landed references and complete pending-binding inventory", "lifecycle plan --request-file C:/operator/lifecycle-plan.json", "Returns exact source diff and payload-derived destinations; protects history, receipts and pending bindings. Writes nothing; no archive apply exists."),
        ("lifecycle.verify", "Verify a maintenance plan", "JSON object containing the complete plan", "lifecycle verify --request-file C:/operator/lifecycle-verify.json", "Rechecks plan digest, declarations and input bytes. A blocked plan remains blocked; no archived payload, completed move or permission is credited."),
        ("queue.move", "Move an existing task", "task, before OR after", "edit preview --operation move --task BUILD-09 --before BUILD-10", "Reorders one ROADMAP row; keeps its ID and evidence."),
        ("queue.steps", "Add work or manage steps", "loaded digest, parent and fields for add_task, add_step, edit_step or move_step", "edit preview --request-file C:/operator/queue.json", "Proposes a paused task, a proposed step or a scoped step edit. IDs are reserved on apply."),
        ("queue.select", "Select current work", "task", "edit preview --operation select --task BUILD-09", "Activates an existing paused task and pauses the former active row; blocked/closed selection is refused."),
        ("queue.update", "Update next action or pause/block", "task; next_action and/or state", "edit preview --operation update --task BUILD-09 --next-action 'Review bounded evidence'", "Edits these fields only; cannot close work or upgrade evidence."),
        ("document.notes", "Edit an owned documentation block", "document, text", "edit preview --operation document --document docs/SIGIL_CRUCIBLE.md --text 'Technical note'", "Replaces the marked Workflow notes block in one allowlisted owner document."),
        ("completion.prepare", "Prepare a completion review", "task", "edit completion --task BUILD-09", "Reads task, next action and declared proof links; identifies missing disposition. Does not execute proofs or close work."),
        ("completion.record", "Close from an accepted task receipt", "task, decision_id", "edit preview --operation disposition --task BUILD-09 --decision-id DEC-0123456789abcdef", "Requires the latest matching accepted task receipt and an active row. Slice acceptance cannot close work. Evidence level is preserved."),
        ("decision.prepare", "Prepare a scoped decision", "task, scope, slice/task boundary, explicit files", "edit prepare-decision --request-file C:/operator/scope.json", "Reads and hashes selected public files; shows omissions, remaining holds and the exact human question. Writes nothing."),
        ("decision.record", "Record a structured human decision", "complete decision request JSON, existing review/evidence references and human statement", "edit preview --request-file C:/operator/decision.json", "Previews one append-only receipt in ACCEPTANCE_HISTORY. Accepted decisions require declared cross-family PASS; caller identity and review meaning are not authenticated."),
        ("dependencies.check", "Check declared dependencies", "none", "edit readiness", "Read-only IDs/cycles/receipt check. Historical scheduling shows drift; v2 technical acceptance stays strict. Unassessed tasks and held actions remain visible without permission."),
        ("dependencies.edit", "Edit one task's dependencies", "task, complete edges JSON, loaded ROADMAP SHA256; explicit no-prerequisite reason or clear intent", "edit preview --request-file C:/operator/dependencies.json", "Previews the owned ROADMAP block; refuses cycles, unknown IDs and removal of authorization holds. Apply remains explicit."),
        ("edit.apply", "Apply an exact preview", "complete preview JSON", "edit apply --preview-file C:/operator/preview.json", "Revalidates bound source hashes and candidate, writes one document and an external edit receipt."),
        ("edit.receipts", "Read edit receipts", "none", "edit receipts", "Reads up to 50 recent external receipts, including exact diff and source hashes; unsigned local records."),
        ("context.pack", "Build cited context", "observed ID, character budget", "pack BUILD-09 --max-chars 16000", "Read-only bounded context; shows omitted content. No measured token savings."),
        ("source.excerpt", "Read precisely", "observed ID, section/symbol/line selector", "excerpt ROADMAP.md --section current-build-thread", "Reads a bounded source excerpt without importing it."),
        ("source.compare", "Compare packet source hashes", "ID, explicit prior packet", "pack BUILD-09 --since C:/operator/previous.json", "Reports changed/omitted hashes; no authenticated history or automatic decision."),
        ("source.search", "Search public source", "literal query", "search 'reference monitor'", "Read-only literal search across selected sources."),
        ("navigation.check", "Check IDs, links and declarations", "none", "check", "Read-only static check. UI queues this fixed checker; it does not run proof bodies."),
        ("project.observe", "Observe Git, worktrees, tools and evidence", "section", "workbench --section all", "Reads local Git and selected receipts; does not fetch, stage, checkpoint or launch scripts."),
        ("notes.save", "Write a private record note", "observed record, fingerprint, note", "serve", "UI: select a record, edit My notes and save. Writes external local annotations; never copies them into public documents."),
        ("evidence.register", "Select an existing receipt directory", "absolute directory and evidence/backup kind", "serve", "UI: Evidence & snapshots → Add directory. Writes external selection config; does not copy files or create backups."),
        ("evidence.verify", "Verify selected manifest bytes", "observed manifest record", "serve", "UI: select a supported manifest → Verify manifest file bytes. Reads receipt-bound copies; a match is not acceptance or restore proof."),
        ("evidence.unregister", "Remove a saved receipt selection", "kind, exact saved path and current revision; explicit preview then apply", "serve", "UI: Evidence & snapshots → Preview removal → Apply this removal. Token-protected preview/apply APIs remove external config only, preserving notes and files. Active launch arguments require a separately authorized relaunch."),
    ]
    return [{"id": "operator:" + key, "category": "operator tool", "title": title,
             "ui_view": {"decision.prepare": "decisions", "decision.record": "decisions", "dependencies.check": "decisions", "dependencies.edit": "decisions", "dependencies.edit": "decisions", "context.pack": "buildcontext", "source.excerpt": "docs", "source.compare": "buildcontext", "source.search": "discovery", "navigation.check": "checks", "project.observe": "overview", "notes.save": "notes", "evidence.register": "evidence", "evidence.verify": "evidence"}.get(key, "scripts" if key.startswith("lifecycle.") else "evidence" if key == "evidence.unregister" else "editor"),
             "inputs": inputs, "invocation": "python -B tools/crucible/sigil_crucible.py " + command,
             "effects": effects, "source": "docs/TESTING.md#sigil-crucible-document-maintenance" if key.startswith("lifecycle.") else "docs/TESTING.md#sigil-crucible-workflow-editor",
             "limits": "Explicit operation only. No backup, runtime, generator or Git-write dispatch."}
            for key, title, inputs, command, effects in entries]


class CandidateReader(Reader):
    def __init__(self, root, target, text, *, policy=None):
        super().__init__(root, policy=policy)
        self.target, self.candidate = target, text

    def text(self, name):
        original = super().text(name)
        return self.candidate if name == self.target else original


def block(text, start, end, replacement):
    if text.count(start) != 1 or text.count(end) != 1:
        raise NavigationError("expected exactly one owned editor block")
    first = text.index(start) + len(start)
    last = text.index(end)
    if last < first:
        raise NavigationError("reversed editor block")
    newline = "\r\n" if "\r\n" in text else "\n"
    return text[:first] + newline + replacement.replace("\r\n", "\n").replace("\n", newline).strip() + newline + text[last:]


class WorkflowEditor:
    def __init__(self, root, state):
        self.root = Path(root).absolute()
        self.state = state  # existing external LocalState provides path/worktree checks
        self.lock = threading.RLock()

    def branch(self):
        env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
        def read(*arguments):
            try:
                return subprocess.run(["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(self.root), *arguments],
                                      capture_output=True, text=True, encoding="utf-8", timeout=10,
                                      check=True, env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except (OSError, subprocess.SubprocessError) as exc:
                raise NavigationError("Git identity unavailable; editor refused") from exc
        result = read("rev-parse", "--show-toplevel")
        if Path(result.stdout.strip()).resolve() != self.root.resolve():
            raise NavigationError("editor requires the exact worktree root")
        result = read("branch", "--show-current")
        if result.stdout.strip() != "root-down-to-hell":
            raise NavigationError("documentation writes are restricted to Roots (root-down-to-hell)")

    @staticmethod
    def request(value):
        fields = {"move": {"task", "before", "after"}, "select": {"task"},
                  "add_task": {"task", "title", "next_action", "reference"},
                  "add_step": {"task", "scope", "check"},
                  "edit_step": {"task", "step", "phase", "owner", "scope", "check"},
                  "move_step": {"task", "step", "before"},
                  "update": {"task", "next_action", "state"}, "document": {"document", "text"},
                  "disposition": {"task", "decision_id"},
                  "decision": {"task", "scope", "completion_boundary", "candidate", "decision", "review_reference", "review_outcome", "builder_family", "reviewer_family", "evidence_references", "human_statement", "remaining_obligations", "human_disposition", "receipt_id", "supersedes"},
                  "dependencies": {"task", "edges", "roadmap_sha256", "assessed_no_prerequisites", "clear_assessment"}}
        if not isinstance(value, dict) or not isinstance(value.get("operation"), str) or value["operation"] not in fields:
            raise NavigationError("unknown editor operation")
        op = value["operation"]
        if op in ("move", "select", "update", "add_task", "add_step", "edit_step", "move_step", "disposition"):
            fields[op].add("roadmap_sha256")
        if op in ("add_task", "add_step", "edit_step", "move_step") and not fields[op] <= set(value):
            raise NavigationError("complete queue fields and loaded ROADMAP digest required")
        if set(value) - (fields[op] | {"operation"}):
            raise NavigationError("unexpected editor field")
        if value["operation"] in ("decision", "dependencies"):
            required = fields["decision"] if value["operation"] == "decision" else {"task", "edges", "roadmap_sha256"}
            if not required <= set(value):
                raise NavigationError("complete structured editor operation required")
            if "clear_assessment" in value and value["clear_assessment"] is not True:
                raise NavigationError("clear_assessment must be explicitly true")
            if "assessed_no_prerequisites" in value and not isinstance(value["assessed_no_prerequisites"], dict):
                raise NavigationError("explicit no-prerequisite reason required")
            return dict(value)
        for key, item in value.items():
            if key == "human_disposition":
                if item is not True:
                    raise NavigationError("explicit existing human disposition attestation required")
            elif not isinstance(item, str) or not item.strip() or len(item) > 16000 or "\x00" in item:
                raise NavigationError("invalid or oversized editor text")
        return dict(value)

    def candidate(self, request, reader):
        op = request["operation"]
        semantic_summary = {}
        if op in ("decision", "dependencies"):
            from tools.crucible import decision_records as decisions
            project = Project(self.root, reader=reader)
            tasks = project.records["tasks"]
            target = decisions.HISTORY if op == "decision" else "ROADMAP.md"
            before = reader._bytes(target)
            original = reader.text(target)
            if op == "decision":
                row = decisions.build_receipt(reader, tasks, {key: value for key, value in request.items() if key != "operation"})
                after = decisions.append_receipt(original, row)
            else:
                decisions.hash_text(request["roadmap_sha256"])
                if sha(before) != request["roadmap_sha256"]:
                    raise NavigationError("stale ROADMAP edge base; reload dependencies")
                model = decisions.dependencies(reader, tasks)
                model, semantic_summary = decisions.edit_dependencies(model, request["task"], request["edges"], tasks,
                    intent=request.get("assessed_no_prerequisites"), clear=request.get("clear_assessment", False))
                after = block(original, decisions.DEPENDENCY_START, decisions.DEPENDENCY_END,
                              decisions.serialize_dependencies(model))
            encoded = (b"\xef\xbb\xbf" if before.startswith(b"\xef\xbb\xbf") else b"") + after.encode("utf-8")
            if encoded == before:
                raise NavigationError("operation would make no change")
            return target, before, encoded, after, semantic_summary
        target = request.get("document", "ROADMAP.md") if op == "document" else "ROADMAP.md"
        if target not in DOCUMENTS and target != "ROADMAP.md":
            raise NavigationError("document is outside the owned editor scope")
        before = reader._bytes(target)
        text = before.decode("utf-8-sig")
        reader.text(target)
        if op == "document":
            if "text" not in request or "<!-- crucible:" in request["text"]:
                raise NavigationError("missing text or editor marker injection")
            after = block(text, START, END, request["text"])
        else:
            from tools.crucible import rolling_queue as queue
            if "roadmap_sha256" in request and request["roadmap_sha256"] != sha(before):
                raise NavigationError("stale ROADMAP view; refresh and inspect the current row")
            lines = text.splitlines(keepends=True)
            starts = [i for i, line in enumerate(lines) if line.lstrip().startswith("|") and cells(line) == HEADER]
            if len(starts) != 1:
                raise NavigationError("expected one ROADMAP task table")
            first = starts[0] + 2
            last = first
            while last < len(lines) and lines[last].lstrip().startswith("|"):
                last += 1
            rows = lines[first:last]
            parsed = [cells(row) for row in rows]
            ids = [row[1] for row in parsed]
            if len(set(ids)) != len(ids) or any(len(row) != 7 for row in parsed):
                raise NavigationError("duplicate or malformed task rows")
            task = request.get("task")
            if task not in ids:
                raise NavigationError("unknown existing task ID")
            index = ids.index(task)
            if parsed[index][3] == "closed":
                raise NavigationError("closed work is retained; reopening is outside this editor")
            newline = "\r\n" if "\r\n" in text else "\n"

            def replace(i, column, value):
                if "\n" in value or "\r" in value or "\\" in value:
                    raise NavigationError("queue field must be one Markdown line without backslashes")
                encoded, ticks = [], 0
                for fragment in re.split(r"(`+)", value):
                    if fragment.startswith("`"):
                        count = len(fragment)
                        ticks = count if not ticks else 0 if ticks == count else ticks
                        encoded.append(fragment)
                    else:
                        encoded.append(fragment if ticks else fragment.replace("|", "\\|"))
                if ticks:
                    raise NavigationError("unclosed inline code in queue field")
                cell_value = "".join(encoded)
                parsed[i][column] = value
                # Locate raw delimiters so untouched cells retain exact bytes,
                # including code spans and escaped pipes.
                raw, positions, code, cursor = rows[i], [], 0, 0
                while cursor < len(raw):
                    char = raw[cursor]
                    if char == "\\" and cursor + 1 < len(raw) and raw[cursor + 1] == "|":
                        cursor += 2
                        continue
                    if char == "`":
                        end = cursor
                        while end < len(raw) and raw[end] == "`":
                            end += 1
                        count = end - cursor
                        code = count if not code else 0 if code == count else code
                        cursor = end
                        continue
                    if char == "|" and not code:
                        positions.append(cursor)
                    cursor += 1
                if len(positions) != 8:
                    raise NavigationError("ambiguous raw task row")
                left, right = positions[column] + 1, positions[column + 1]
                rows[i] = raw[:left] + " " + cell_value + " " + raw[right:]

            if op in ("add_task", "add_step", "edit_step", "move_step"):
                from tools.crucible.decision_records import HISTORY
                history = reader.text(HISTORY)
                if op == "add_task":
                    from tools.crucible.navigation import links
                    family = task.split("-")[0]
                    key = queue.next_id(family, text + "\n" + history)
                    ref = queue.field(request, "reference")
                    if (not re.fullmatch(r"[a-zA-Z0-9_./-]+\.md(?:#[a-zA-Z0-9_-]+)?", ref)
                            or ".." in ref or ref.startswith("/") or not links(f"[Detail]({ref})")):
                        raise NavigationError("expected a project Markdown owner path and optional anchor")
                    data = [parsed[index][0], key, queue.field(request, "title", 160), "paused",
                            "unreviewed", queue.field(request, "next_action"), f"[Detail]({ref})"]
                    rows.append("| " + " | ".join(data) + " |" + newline)
                    parsed.append(data)
                else:
                    text, key = queue.edit_steps(text, request, ids, history)
                semantic_summary = {"work_id": key, "project": "RSS"}
            elif op == "move":
                anchors = [key for key in ("before", "after") if key in request]
                if len(anchors) != 1 or request[anchors[0]] not in ids or request[anchors[0]] == task:
                    raise NavigationError("move requires one other existing before/after task")
                row, data = rows.pop(index), parsed.pop(index)
                destination = next(i for i, data in enumerate(parsed) if data[1] == request[anchors[0]])
                destination += anchors[0] == "after"
                rows.insert(destination, row)
                parsed.insert(destination, data)
            elif op == "select":
                if parsed[index][3] == "blocked":
                    raise NavigationError("blocked work needs an explicit update before selection")
                readiness = self.readiness(reader=reader)
                task_readiness = next(row for row in readiness["tasks"] if row["id"] == task)
                if task_readiness["status"] not in ("eligible_by_declarations", "eligible_with_holds"):
                    raise NavigationError("dependency selection refused: " + "; ".join(task_readiness["reasons"]))
                for i, row in enumerate(parsed):
                    if row[3] == "active" and i != index:
                        replace(i, 3, "paused")
                replace(index, 3, "active")
            elif op == "update":
                if not ({"state", "next_action"} & set(request)):
                    raise NavigationError("update requires a state or next action")
                if "state" in request:
                    if request["state"] not in {"paused", "blocked"}:
                        raise NavigationError("update state must be paused or blocked; select activates")
                    replace(index, 3, request["state"])
                if "next_action" in request:
                    if len(request["next_action"]) > 6000:
                        raise NavigationError("next action exceeds 6000 characters")
                    replace(index, 5, request["next_action"])
            elif op == "disposition":
                readiness = self.readiness(reader=reader)
                task_readiness = next(row for row in readiness["tasks"] if row["id"] == task)
                latest = task_readiness["latest_decision"]
                if task_readiness["status"] != "eligible_by_declarations" or parsed[index][3] != "active" or not latest or latest["id"] != request.get("decision_id") or latest["decision"] != "accepted" or latest["completion_boundary"] != "task" or not latest["technical_eligible"]:
                    raise NavigationError("closure requires the latest matching structured accepted-task receipt for an active task")
                ref = "docs/roadmap/ACCEPTANCE_HISTORY.md#structured-decision-" + latest["id"].lower() + "-for-" + task.lower()
                replace(index, 3, "closed")
                replace(index, 5, f"[Structured accepted-task disposition]({ref}) recorded by caller attestation. {parsed[index][5]}")
                # Keep evidence exactly as declared: a closure record cannot upgrade it.
            if sum(row[3] == "active" for row in parsed) > 1:
                raise NavigationError("one active implementation slice permitted")
            # Step edits already contain the original parent table. Its old
            # offsets can point into other text when a step was inserted above it.
            after = text if op in ("add_step", "edit_step", "move_step") else "".join(lines[:first] + rows + lines[last:])
            after = block(after, SUMMARY_START, SUMMARY_END,
                          queue.summary([(row[1], row[3]) for row in parsed]))
        encoded = (b"\xef\xbb\xbf" if before.startswith(b"\xef\xbb\xbf") else b"") + after.encode("utf-8")
        if encoded == before:
            raise NavigationError("operation would make no change")
        return target, before, encoded, after, semantic_summary

    def preview(self, request):
        self.branch()
        request = self.request(request)
        reader = Reader(self.root)
        target, before, after, text, summary = self.candidate(request, reader)
        candidate_reader = CandidateReader(self.root, target, text, policy=reader.policy)
        project = Project(self.root, reader=candidate_reader)
        findings = project.check()
        errors = [finding for finding in findings if finding["level"] == "error"]
        if errors:
            raise NavigationError("candidate navigation errors: " + json.dumps(errors, ensure_ascii=False))
        candidate_reader.stable()
        reader.stable()
        reader.policy.stable()
        inputs = {**candidate_reader.inputs, **reader.inputs}
        return {"schema_version": 1, "root": str(self.root), "request": request, "target": target,
                "before_sha256": sha(before), "after_sha256": sha(after), "inputs": inputs,
                "diff": "".join(difflib.unified_diff(before.decode("utf-8-sig").splitlines(keepends=True),
                         text.splitlines(keepends=True), fromfile=target, tofile=target)),
                "semantic_summary": summary, "findings": findings, "limits": "Preview writes nothing. Dependency prose is retained; inspect it before reordering. Human attestations are not authenticated approval."}

    def apply(self, preview):
        keys = {"schema_version", "root", "request", "target", "before_sha256", "after_sha256", "inputs", "diff", "semantic_summary", "findings", "limits"}
        if not isinstance(preview, dict) or set(preview) != keys or preview.get("root") != str(self.root):
            raise NavigationError("complete preview for this exact root required")
        with self.lock, self.state.lock:
            from tools.crucible.workbench import checked_path
            directory = checked_path(self.state.directory)
            directory.mkdir(parents=True, exist_ok=True)
            lock_path = directory / "workflow-editor.lock"
            checked_path(lock_path)
            try:
                descriptor = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            except FileExistsError as exc:
                raise NavigationError("another editor or retained lock exists; inspect it manually") from exc
            temporary = None
            try:
                os.close(descriptor)
                if not isinstance(preview.get("inputs"), dict):
                    raise NavigationError("invalid preview input bindings")
                bound_reader = Reader(self.root)
                for name, digest in preview["inputs"].items():
                    if not isinstance(name, str) or not isinstance(digest, str) or sha(bound_reader._bytes(name)) != digest:
                        raise NavigationError("stale or altered preview input; preview again")
                fresh = self.preview(preview["request"])
                if any(fresh[key] != preview[key] for key in ("target", "before_sha256", "after_sha256", "inputs", "diff", "semantic_summary")):
                    raise NavigationError("stale or altered preview; preview again")
                reader = Reader(self.root, policy=bound_reader.policy)
                target, before, after, _, _ = self.candidate(fresh["request"], reader)
                destination = reader.path(target)
                fd, temporary = tempfile.mkstemp(prefix=".crucible-edit-", dir=destination.parent)
                with os.fdopen(fd, "wb") as stream:
                    stream.write(after)
                    stream.flush()
                    os.fsync(stream.fileno())
                # Cooperative lock coordinates Crucible clients only. Foreign writers
                # still require exclusive operator control; this is not an OS CAS.
                for name, digest in fresh["inputs"].items():
                    if sha(reader._bytes(name)) != digest:
                        raise NavigationError("source changed before apply; preview again")
                self.branch()
                reader.path(target)
                reader.policy.stable()
                os.replace(temporary, destination)
                temporary = None
                receipt = {**fresh, "id": "edit:" + str(uuid.uuid4()), "applied_at": datetime.now(timezone.utc).isoformat(),
                           "status": "applied",
                           "acceptance": "none inferred; disposition operations record caller assertions only"}
                try:
                    receipt["observed_after_sha256"] = sha(reader._bytes(target))
                    receipt_dir = checked_path(directory / "workflow-receipts")
                    receipt_dir.mkdir(exist_ok=True)
                    receipt_path = checked_path(receipt_dir / (receipt["id"][5:] + ".json"))
                    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
                    receipt["receipt_path"] = str(receipt_path)
                except (OSError, ValueError) as exc:
                    receipt["receipt_error"] = str(exc)
                return receipt
            finally:
                if temporary is not None:
                    Path(temporary).unlink(missing_ok=True)
                lock_path.unlink(missing_ok=True)

    def receipts(self):
        from tools.crucible.workbench import checked_path, read_external
        directory = checked_path(self.state.directory / "workflow-receipts")
        if not directory.exists():
            return []
        paths = sorted(directory.glob("*.json"), key=lambda path: path.stat().st_mtime, reverse=True)
        return [json.loads(read_external(path, 512 * 1024).decode("utf-8")) for path in paths[:50]]

    def readiness(self, *, reader=None):
        from tools.crucible import decision_records
        own_reader = reader is None
        reader = reader or Reader(self.root)
        project = Project(self.root, reader=reader)
        result = decision_records.check(reader, project.records["tasks"])
        reader.stable()
        if own_reader:
            reader.policy.stable()
        return result

    def prepare_decision(self, request):
        from tools.crucible import decision_records
        reader = Reader(self.root)
        project = Project(self.root, reader=reader)
        result = decision_records.prepare(reader, project.records["tasks"], request)
        reader.stable()
        return result

    def completion(self, task):
        project = Project(self.root)
        row = project.records["tasks"].get(task)
        if row is None:
            raise NavigationError("unknown existing task ID")
        readiness = self.readiness(reader=project.reader)
        project.reader.stable()
        project.reader.policy.stable()
        return {"task": row, "context": project.context(task), "inputs": project.reader.inputs,
                "readiness": next(row for row in readiness["tasks"] if row["id"] == task),
                "next_steps": ["Read the scoped next action and retained obligations.",
                               "Bind actual execution evidence and independent review; declared tests are not results.",
                               "Obtain explicit human disposition and record its existing public receipt.",
                               "Preview disposition recording; inspect the diff; apply only within authorized scope."],
                "status": "prepared only; no automatic completion, acceptance, checkpoint or push"}
