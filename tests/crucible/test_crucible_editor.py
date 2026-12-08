# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Documentation editor proofs on owned fixtures, not kernel gates. AGPLv3."""
from pathlib import Path
import contextlib
import http.client
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

ROOT = Path(__file__).absolute().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
import test_crucible_navigation as fixture
from tools.crucible import sigil_crucible as cli
from tools.crucible.navigation import NavigationError, Project
from tools.crucible.workbench import LocalState, Workbench
from tools.crucible.workbench_server import WorkbenchServer
from tools.crucible.workflow_editor import WorkflowEditor, START, END, SUMMARY_START, SUMMARY_END, catalog, sha



def fixture_text(raw, model):
    """Replace only the owned block in fixture data, never project documents."""
    from tools.crucible import decision_records as dr
    from tools.crucible.workflow_editor import block
    text = raw.decode("utf-8-sig")
    return block(text, dr.DEPENDENCY_START, dr.DEPENDENCY_END, "```json\n" + json.dumps(model) + "\n```")

class CrucibleEditorTests(unittest.TestCase):
    def write(self, name, text):
        # write_text translates LF on Windows; normalize fixture input first.
        return fixture.CrucibleNavigationTests.write(self, name, text.replace("\r\n", "\n"))
    save = fixture.CrucibleNavigationTests.save

    def setUp(self):
        fixture.CrucibleNavigationTests.setUp(self)
        self.external = tempfile.TemporaryDirectory(prefix="crucible-editor-receipts-")
        self.addCleanup(self.external.cleanup)
        self.state = LocalState(Path(self.external.name) / "state", [self.root])
        self.editor = WorkflowEditor(self.root, self.state)
        subprocess.run(["git", "init", "-b", "root-down-to-hell", str(self.root)], capture_output=True, check=True)
        roadmap = (self.root / "ROADMAP.md").read_text(encoding="utf-8")
        from tools.crucible.rolling_queue import summary
        ordered = summary([("BUILD-03", "active"), ("BUILD-04", "paused"), ("BUILD-05", "blocked")])
        roadmap = roadmap.replace("### Current Build Thread\n", "### Current Build Thread\n" + SUMMARY_START + "\n" + ordered + "\n" + SUMMARY_END + "\n")
        roadmap += "| Build system | BUILD-04 | Second `a|b` | paused | unreviewed | Inspect \\| retained | [Owner](docs/TESTING.md#navigation) |\n"
        roadmap += "| Build system | BUILD-05 | Third | blocked | unreviewed | External condition | [Owner](docs/TESTING.md#navigation) |\n\nUnowned trailing prose.\n"
        self.write("ROADMAP.md", roadmap)
        for name in ("docs/TESTING.md", "docs/SIGIL_CRUCIBLE.md"):
            original = (self.root / name).read_text(encoding="utf-8") if (self.root / name).exists() else "# Crucible\n"
            self.write(name, original + "\n## Workflow notes\n" + START + "\nOriginal notes.\n" + END + "\nUnowned ending.\n")
        self.write("docs/receipt.md", "# Existing receipt\n## Review\nFixture independent review.\n## Disposition\nFixture human decision.\n")
        from tools.crucible.decision_records import DEPENDENCY_START, DEPENDENCY_END, HISTORY
        self.write(HISTORY, "# Acceptance history\nHistorical prose retained.\n")
        self.write("ROADMAP.md", roadmap + "\n" + DEPENDENCY_START + "\n```json\n" + json.dumps({"schema_version": 2, "assessed_tasks": ["BUILD-03", "BUILD-04", "BUILD-05"], "no_prerequisite_reasons": {task: "Explicit owned fixture assessment" for task in ("BUILD-03", "BUILD-04", "BUILD-05")}, "edges": []}) + "\n```\n" + DEPENDENCY_END + "\n")

    def bytes(self, name="ROADMAP.md"):
        return (self.root / name).read_bytes()

    def preview(self, operation, **kwargs):
        if operation == "dependencies":
            kwargs.setdefault("roadmap_sha256", sha(self.bytes()))
        return self.editor.preview({"operation": operation, **kwargs})

    def rolling(self):
        from tools.crucible.rolling_queue import START, END
        self.write("ROADMAP.md", self.bytes().decode() + "\n" + START + """
| Step ID | Phase | Owner | Requirement | Acceptance check |
| --- | --- | --- | --- | --- |
| BUILD-03.1 | building | CX | Keep IDs | Compare after move |
| BUILD-03.3 | proposed | — | Review | Compare before and after |
| BUILD-03.4 | retired | — | Old | Retained |
""" + END + "\nReserved BUILD-18.\n")

    def test_rolling_queue_stable_step_ids_and_digest(self):
        self.rolling()
        original = sha(self.bytes())
        def preview(op, **kw):
            return self.editor.preview(dict(operation=op, task="BUILD-03", roadmap_sha256=sha(self.bytes()), **kw))
        first = preview("add_step", scope="Check route", check="Observe arrival")
        other = preview("move_step", step="BUILD-03.3", before="BUILD-03.1")
        self.assertEqual(first["semantic_summary"]["work_id"], "BUILD-03.5")
        self.editor.apply(first)
        with self.assertRaisesRegex(NavigationError, "stale"):
            self.editor.apply(other)
        with self.assertRaisesRegex(NavigationError, "stale"):
            self.editor.preview(dict(operation="move", task="BUILD-03", after="BUILD-04", roadmap_sha256=original))
        self.editor.apply(preview("move_step", step="BUILD-03.3", before="BUILD-03.1"))
        self.editor.apply(preview("edit_step", step="BUILD-03.1", phase="review", owner="CL",
                                  scope="Renamed", check="Compare IDs"))
        self.editor.apply(preview("move", after="BUILD-04"))
        row = Project(self.root).records["tasks"]["BUILD-03"]
        self.assertEqual((row["rank"], row["project_key"]), (2, "RSS/BUILD-03"))
        self.assertEqual([x["id"] for x in row["steps"]], ["BUILD-03."+n for n in "3145"])
        self.assertEqual(row["steps"][1]["scope"], "Renamed")
        self.assertEqual(row["steps"][2]["phase"], "retired")
        self.assertEqual(row["state"], "active")

    def test_rolling_queue_reserves_history_and_rejects_cross_parent_and_injection(self):
        self.rolling()
        from tools.crucible.rolling_queue import outside_order
        refs = outside_order(self.bytes().decode(), Project(self.root).records["tasks"])
        self.assertIn("BUILD-18", [r["id"] for r in refs])
        self.assertFalse({"BUILD-03", "BUILD-04", "BUILD-05"} & {r["id"] for r in refs})
        from tools.crucible.decision_records import HISTORY
        self.write(HISTORY, self.bytes(HISTORY).decode()+"\nRetained BUILD-22\n")
        req = dict(operation="add_task", task="BUILD-03", title="New work", next_action="Read owner",
                   reference="docs/TESTING.md#navigation", roadmap_sha256=sha(self.bytes()))
        result = self.editor.preview(req)
        self.assertEqual(result["semantic_summary"]["work_id"], "BUILD-23")
        for bad in (dict(title="bad|field"), dict(reference="../other.md"), dict(reference="missing.md"),
                    dict(next_action="action\n| injected |"), dict(task="BUILD-999")):
            with self.assertRaises(NavigationError):
                self.editor.preview(dict(req, **bad))
        for bad in (dict(step="BUILD-03.4"), dict(task="BUILD-04"), dict(phase="accepted")):
            with self.assertRaises(NavigationError):
                self.editor.preview(dict(dict(operation="edit_step", task="BUILD-03", step="BUILD-03.1",
                    owner="CX", scope="Read", check="Compare", phase="building", roadmap_sha256=sha(self.bytes())), **bad))
        self.editor.apply(result)
        row = Project(self.root).records["tasks"]["BUILD-23"]
        self.assertEqual((row["state"], row["evidence"]), ("paused", "unreviewed"))

    def test_rolling_queue_rejects_orphans_and_summary_drift(self):
        self.rolling()
        expected = self.bytes().decode()
        self.write("ROADMAP.md", expected.replace("Current slice: BUILD-03.", "Current slice: BUILD-04."))
        self.assertTrue(any("summary differs" in f["reason"] for f in Project(self.root).check()))
        for bad in ("BUILD-04.0", "BUILD-99.1", "BUILD-03.1", "BUILD-03.1.1"):
            self.write("ROADMAP.md", expected.replace("BUILD-03.3", bad))
            with self.assertRaises(NavigationError):
                Project(self.root)

    def test_rolling_queue_missing_required_steps_and_legacy_summary_drift(self):
        from tools.crucible.rolling_queue import REQUIRED, START, END
        self.rolling()
        text = self.bytes().decode()
        without = text[:text.index(START)] + text[text.index(END) + len(END):]
        self.write("ROADMAP.md", REQUIRED + "\n" + without)
        with self.assertRaisesRegex(NavigationError, "Restore the ROADMAP steps block"):
            Project(self.root)
        self.write("ROADMAP.md", without.replace("Current slice: BUILD-03.", "Current slice: BUILD-04."))
        self.assertTrue(any("summary differs" in f["reason"] for f in Project(self.root).check()))

    def test_rolling_queue_insert_above_task_table_and_refuse_retired_anchor(self):
        from tools.crucible.rolling_queue import START, END
        self.rolling()
        text = self.bytes().decode()
        i, j = text.index(START), text.index(END) + len(END)
        self.write("ROADMAP.md", text[i:j] + "\n" + text[:i] + text[j:])
        before = self.bytes()
        with self.assertRaisesRegex(NavigationError, "live step"):
            self.preview("move_step", task="BUILD-03", step="BUILD-03.1", before="BUILD-03.4",
                         roadmap_sha256=sha(before))
        self.editor.apply(self.preview("add_step", task="BUILD-03", scope="Check", check="Compare",
                                       roadmap_sha256=sha(before)))
        self.assertEqual(self.bytes().split(END.encode())[1], before.split(END.encode())[1])
        self.assertIn(b"| BUILD-03.5 | proposed |", self.bytes())

    def test_preview_is_nonwriting_and_move_preserves_rows_and_prose(self):
        before = self.bytes()
        preview = self.preview("move", task="BUILD-04", before="BUILD-03")
        self.assertEqual(self.bytes(), before)
        self.assertFalse(self.state.directory.exists())
        result = self.editor.apply(preview)
        after = self.bytes()
        self.assertEqual(result["status"], "applied")
        self.assertEqual(result["after_sha256"], sha(after))
        self.assertEqual(list(Project(self.root).records["tasks"]), ["BUILD-04", "BUILD-03", "BUILD-05"])
        for row in before.splitlines():
            if row.startswith(b"| Build system"):
                self.assertIn(row, after.splitlines())
        self.assertEqual(after.split(b"Unowned trailing prose.")[1], before.split(b"Unowned trailing prose.")[1])
        self.assertEqual(len(self.editor.receipts()), 1)

    def test_select_single_active_preserves_evidence_and_raw_other_cells(self):
        before = self.bytes()
        self.editor.apply(self.preview("select", task="BUILD-04"))
        tasks = Project(self.root).records["tasks"]
        self.assertEqual([row["id"] for row in tasks.values() if row["state"] == "active"], ["BUILD-04"])
        self.assertEqual(tasks["BUILD-03"]["state"], "paused")
        self.assertIn(b"Second `a|b`", self.bytes())
        self.assertIn(b"Inspect \\| retained", self.bytes())
        self.assertEqual(tasks["BUILD-04"]["evidence"], "unreviewed")
        self.assertNotEqual(before, self.bytes())

    def test_stale_or_tampered_preview_and_other_source_changes_refuse(self):
        preview = self.preview("update", task="BUILD-03", next_action="Read specific evidence")
        altered = dict(preview, after_sha256="0" * 64)
        with self.assertRaisesRegex(NavigationError, "altered preview"):
            self.editor.apply(altered)
        (self.root / "docs/TESTING.md").write_bytes(self.bytes("docs/TESTING.md") + b"\r\nChanged input\r\n")
        before = self.bytes()
        with self.assertRaisesRegex(NavigationError, "stale"):
            self.editor.apply(preview)
        self.assertEqual(self.bytes(), before)
        self.assertEqual(self.editor.receipts(), [])

    def test_unknown_fields_paths_marker_injection_and_invalid_states_refuse(self):
        requests = [
            {"operation": "move", "task": "BUILD-03", "before": "BUILD-04", "command": "danger"},
            {"operation": "document", "document": "pact/example.md", "text": "bad"},
            {"operation": "document", "document": "docs/TESTING.md", "text": START},
            {"operation": "update", "task": "BUILD-03", "state": "closed"},
            {"operation": "update", "task": "BUILD-03", "next_action": "row\ninjection"},
            {"operation": "move", "task": "UNKNOWN", "before": "BUILD-04"},
            {"operation": "move", "task": "BUILD-03", "before": "BUILD-04", "after": "BUILD-05"},
            {"operation": "select", "task": "BUILD-05"},
            {"operation": []},
        ]
        before = self.bytes()
        for request in requests:
            with self.subTest(request=request), self.assertRaises(NavigationError):
                self.editor.preview(request)
        self.assertEqual(self.bytes(), before)

    def test_document_edit_preserves_unowned_bytes_and_checks_links(self):
        name = "docs/TESTING.md"
        before = self.bytes(name)
        self.editor.apply(self.preview("document", document=name, text="New technical note."))
        after = self.bytes(name)
        self.assertEqual(before.split(START.encode())[0], after.split(START.encode())[0])
        self.assertEqual(before.split(END.encode())[1], after.split(END.encode())[1])
        with self.assertRaisesRegex(NavigationError, "navigation errors"):
            self.preview("document", document=name, text="[Broken](absent.md)")

    def test_main_branch_and_retained_lock_refuse_apply(self):
        preview = self.preview("update", task="BUILD-03", next_action="Read evidence")
        subprocess.run(["git", "-C", str(self.root), "symbolic-ref", "HEAD", "refs/heads/main"], capture_output=True, check=True)
        before = self.bytes()
        with self.assertRaisesRegex(NavigationError, "restricted to Roots"):
            self.editor.apply(preview)
        self.assertEqual(before, self.bytes())
        subprocess.run(["git", "-C", str(self.root), "symbolic-ref", "HEAD", "refs/heads/root-down-to-hell"], capture_output=True, check=True)
        self.state.directory.mkdir(exist_ok=True)
        retained = self.state.directory / "workflow-editor.lock"
        retained.write_text("inspect before removing", encoding="utf-8")
        with self.assertRaisesRegex(NavigationError, "retained lock"):
            self.editor.apply(preview)
        self.assertTrue(retained.exists())
        self.assertEqual(before, self.bytes())

    def test_completion_and_disposition_do_not_infer_acceptance(self):
        before = self.bytes()
        prepared = self.editor.completion("BUILD-03")
        self.assertIn("no automatic completion", prepared["status"])
        self.assertEqual(self.bytes(), before)
        request = {"task": "BUILD-03", "decision_id": "DEC-0123456789abcdef"}
        with self.assertRaises(NavigationError):
            self.preview("disposition", **request)
        packet = self.editor.prepare_decision({"task": "BUILD-03", "scope": "Fixture scope", "completion_boundary": "task", "files": ["tools/example.py"]})
        self.write("docs/receipt.md", "# Receipt\n## Review\nReviewed candidate " + packet["candidate"]["sha256"] + "\n## Disposition\nOwned evidence.\n")
        self.editor.apply(self.preview("decision", task="BUILD-03", scope=packet["scope"], completion_boundary="task", candidate=packet["candidate"], decision="accepted", review_reference="docs/receipt.md#review", review_outcome="pass", builder_family="OpenAI", reviewer_family="Anthropic", evidence_references=["docs/receipt.md#disposition"], human_statement="Fixture human acceptance only", remaining_obligations=[], human_disposition=True, receipt_id=request["decision_id"], supersedes=""))
        self.editor.apply(self.preview("disposition", **request))
        row = Project(self.root).get("BUILD-03")
        self.assertEqual((row["state"], row["evidence"]), ("closed", "unreviewed"))
        self.assertIn("caller attestation", row["next_action"])
        with self.assertRaisesRegex(NavigationError, "reopening"):
            self.preview("select", task="BUILD-03")

    def test_replace_failure_cleans_owned_temp_and_receipt_failure_reports_applied(self):
        preview = self.preview("update", task="BUILD-03", next_action="Read evidence")
        before = self.bytes()
        with patch("tools.crucible.workflow_editor.os.replace", side_effect=OSError("fixture failure")):
            with self.assertRaises(OSError):
                self.editor.apply(preview)
        self.assertEqual(self.bytes(), before)
        self.assertEqual(list(self.root.glob(".crucible-edit-*")), [])
        self.assertFalse((self.state.directory / "workflow-editor.lock").exists())
        with patch.object(Path, "write_text", side_effect=OSError("receipt fixture failure")):
            result = self.editor.apply(preview)
        self.assertEqual(result["status"], "applied")
        self.assertIn("receipt_error", result)
        self.assertEqual(sha(self.bytes()), result["after_sha256"])

    def test_cli_preview_and_apply_use_shared_contract(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = cli.main(["--root", str(self.root), "--json", "edit", "preview", "--operation", "update", "--task", "BUILD-03", "--next-action", "Read evidence", "--state-dir", str(self.state.directory)])
        self.assertEqual(code, 0)
        envelope = json.loads(output.getvalue())
        path = Path(self.external.name) / "preview.json"
        path.write_text(json.dumps(envelope), encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            code = cli.main(["--root", str(self.root), "--json", "edit", "apply", "--preview-file", str(path), "--state-dir", str(self.state.directory)])
        self.assertEqual(code, 0)
        self.assertEqual(Project(self.root).get("BUILD-03")["next_action"], "Read evidence")
        ids = [row["id"] for row in catalog()]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(row["invocation"] and row["effects"] and row["inputs"] for row in catalog()))
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = cli.main(["--root", str(self.root), "edit", "tools", "--state-dir", str(self.state.directory)])
        self.assertEqual(code, 0)
        self.assertIn("inputs: task, before OR after", output.getvalue())
        self.assertIn("effects: Reorders one ROADMAP row", output.getvalue())

    def test_http_editor_admission_and_shared_preview_apply(self):
        model = Workbench(self.root, state_dir=self.state.directory)
        server = WorkbenchServer(0, model)
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        def post(path, body, token=True):
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=15)
            headers = {"Content-Type": "application/json"}
            if token: headers["X-Crucible-Token"] = server.token
            connection.request("POST", path, json.dumps(body), headers)
            response = connection.getresponse()
            result = response.status, json.loads(response.read())
            connection.close()
            return result
        request = {"operation": "update", "task": "BUILD-03", "next_action": "HTTP explicit edit"}
        before = self.bytes()
        self.assertEqual(post("/api/editor/preview", request, False)[0], 403)
        self.assertEqual(post("/api/editor/preview", {**request, "command": "danger"})[0], 422)
        code, preview = post("/api/editor/preview", request)
        self.assertEqual(code, 200)
        self.assertEqual(self.bytes(), before)
        self.assertEqual(post("/api/editor/apply", preview, False)[0], 403)
        self.assertEqual(post("/api/editor/apply", preview)[0], 200)
        self.assertEqual(post("/api/editor/apply", preview)[0], 422)
        self.assertEqual(Project(self.root).get("BUILD-03")["next_action"], "HTTP explicit edit")

    def test_bom_crlf_preserved_and_linked_document_refused(self):
        text = self.bytes().decode().replace("\r\n", "\n").replace("\n", "\r\n")
        (self.root / "ROADMAP.md").write_bytes(b"\xef\xbb\xbf" + text.encode())
        self.editor.apply(self.preview("update", task="BUILD-03", next_action="Unicode \u03a3 and pipe | value with `x|y`"))
        self.assertTrue(self.bytes().startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\n", self.bytes().replace(b"\r\n", b""))
        self.assertEqual(Project(self.root).get("BUILD-03")["next_action"], "Unicode \u03a3 and pipe | value with `x|y`")
        target = self.root / "docs/SIGIL_CRUCIBLE.md"
        target.unlink()
        try:
            target.symlink_to(self.root / "docs/TESTING.md")
        except OSError:
            # Windows symbolic links require an enabled OS privilege.
            with patch("tools.crucible.navigation.Reader.path", side_effect=NavigationError("linked/reparse input refused")):
                with self.assertRaisesRegex(NavigationError, "linked/reparse"):
                    self.preview("document", document="docs/SIGIL_CRUCIBLE.md", text="new")
        else:
            with self.assertRaisesRegex(NavigationError, "linked/reparse"):
                self.preview("document", document="docs/SIGIL_CRUCIBLE.md", text="new")


    def test_tampered_apply_ignored_input_refuses_before_body(self):
        self.write(".gitignore", "docs/private.md\n")
        self.write("docs/private.md", "PRIVATE APPLY SENTINEL")
        preview = self.preview("update", task="BUILD-03", next_action="Fixture change")
        preview["inputs"]["docs/private.md"] = "a" * 64
        before = self.bytes()
        from tools.crucible.navigation import Reader
        original = Reader._bytes
        def guarded(reader, name):
            if name == "docs/private.md":
                reader.path(name)  # Must refuse before opening the private body.
                raise AssertionError("private apply input admitted")
            return original(reader, name)
        with patch.object(Reader, "_bytes", guarded), self.assertRaises(NavigationError):
            self.editor.apply(preview)
        self.assertEqual(before, self.bytes())


    def test_explicit_no_prerequisite_intent_reason_and_clear_transition(self):
        from tools.crucible import decision_records as dr
        model = self.editor.readiness()["dependencies"]
        model["assessed_tasks"].remove("BUILD-04")
        del model["no_prerequisite_reasons"]["BUILD-04"]
        self.write("ROADMAP.md", fixture_text(self.bytes(), model))
        before = self.bytes()
        for extras in ({}, {"assessed_no_prerequisites": {"reason": " "}},
                       {"assessed_no_prerequisites": {"reason": "x" * 1001}},
                       {"assessed_no_prerequisites": {"reason": "bad\x00"}},
                       {"assessed_no_prerequisites": {"reason": "<!-- crucible:bad -->"}},
                       {"assessed_no_prerequisites": {"reason": "```bad"}},
                       {"clear_assessment": False}):
            with self.subTest(extras=extras), self.assertRaises(NavigationError):
                self.preview("dependencies", task="BUILD-04", edges=[], **extras)
            self.assertEqual(self.bytes(), before)
        preview = self.preview("dependencies", task="BUILD-04", edges=[], assessed_no_prerequisites={"reason": "  Explicit none  "})
        self.assertEqual(self.bytes(), before)
        self.editor.apply(preview)
        self.assertEqual(self.editor.readiness()["dependencies"]["no_prerequisite_reasons"]["BUILD-04"], "Explicit none")
        clear = self.preview("dependencies", task="BUILD-04", edges=[], clear_assessment=True)
        self.assertEqual(clear["semantic_summary"]["assessment_transitions"], [{"task": "BUILD-04", "from": "assessed", "to": "unassessed"}])
        self.editor.apply(clear)
        self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "unassessed")
        with self.assertRaisesRegex(NavigationError, "dependency selection"):
            self.preview("select", task="BUILD-04")
        edge = {"task": "BUILD-04", "kind": "sequence", "requires": "BUILD-03", "condition": "disposition_recorded", "reason": "Explicit prerequisite"}
        self.editor.apply(self.preview("dependencies", task="BUILD-04", edges=[edge]))
        for extras in ({}, {"clear_assessment": True}):
            with self.assertRaises(NavigationError):
                self.preview("dependencies", task="BUILD-04", edges=[], **extras)
        self.editor.apply(self.preview("dependencies", task="BUILD-04", edges=[], assessed_no_prerequisites={"reason": "Reviewed last-edge removal"}))

    def test_v2_membership_is_exact_and_inconsistent_models_never_repair(self):
        from tools.crucible import decision_records as dr
        import copy
        model = self.editor.readiness()["dependencies"]
        tasks = Project(self.root).records["tasks"]
        for kind in ("missing", "extra", "duplicate", "unsorted", "unknown_reason", "edge_and_reason"):
            bad = copy.deepcopy(model)
            if kind == "missing": bad["assessed_tasks"].remove("BUILD-04")
            if kind == "extra": del bad["no_prerequisite_reasons"]["BUILD-04"]
            if kind == "duplicate": bad["assessed_tasks"].append("BUILD-04")
            if kind == "unsorted": bad["assessed_tasks"].reverse()
            if kind == "unknown_reason": bad["no_prerequisite_reasons"]["UNKNOWN"] = "No"
            if kind == "edge_and_reason": bad["edges"] = [{"task": "BUILD-04", "kind": "sequence", "requires": "BUILD-03", "condition": "disposition_recorded", "reason": "Edge"}]
            with self.subTest(kind=kind), self.assertRaises(NavigationError):
                dr.validate_dependencies(bad, tasks)
            self.write("ROADMAP.md", fixture_text(self.bytes(), bad))
            before = self.bytes()
            with self.assertRaises(NavigationError): self.editor.readiness()
            self.assertEqual(self.bytes(), before)
        self.write("ROADMAP.md", fixture_text(self.bytes(), model))
        dr.validate_dependencies(model, tasks)

    def test_first_v2_edit_carries_legacy_empty_assessment_visibly(self):
        model = {"schema_version": 1, "assessed_tasks": ["BUILD-03", "BUILD-04"], "edges": []}
        self.write("ROADMAP.md", fixture_text(self.bytes(), model))
        before = self.bytes()
        self.assertEqual(self.editor.readiness()["tasks"][0]["status"], "unassessed")
        preview = self.preview("dependencies", task="BUILD-04", edges=[], assessed_no_prerequisites={"reason": "Only selected task assessed"})
        self.assertEqual(self.bytes(), before)
        self.assertIn("BUILD-03: v1 empty assessment -> unassessed", preview["semantic_summary"]["migration_warnings"])
        self.assertEqual(preview["semantic_summary"]["schema_transition"], "v1 -> v2; compact format")
        self.editor.apply(preview)
        result = self.editor.readiness()
        self.assertEqual(result["dependencies"]["assessed_tasks"], ["BUILD-04"])
        self.assertEqual(Project(self.root).get("BUILD-03")["state"], "active")
        with self.assertRaisesRegex(NavigationError, "dependency selection"):
            self.preview("select", task="BUILD-03")

    def test_dependency_stale_load_preview_apply_and_summary_tamper_refuse(self):
        before = self.bytes()
        base = sha(before)
        self.write("ROADMAP.md", before.decode() + "\nUnrelated queue note\n")
        after_change = self.bytes()
        with self.assertRaisesRegex(NavigationError, "stale ROADMAP"):
            self.preview("dependencies", task="BUILD-04", edges=[], roadmap_sha256=base, assessed_no_prerequisites={"reason": "New reason"})
        self.assertEqual(self.bytes(), after_change)
        preview = self.preview("dependencies", task="BUILD-04", edges=[], assessed_no_prerequisites={"reason": "New reason"})
        import copy
        altered = copy.deepcopy(preview)
        altered["semantic_summary"]["holds_unchanged"] = ["false permission"]
        with self.assertRaisesRegex(NavigationError, "altered preview"):
            self.editor.apply(altered)
        self.assertEqual(self.bytes(), after_change)
        self.assertEqual(self.editor.receipts(), [])
        self.write("ROADMAP.md", after_change.decode() + "\nChanged after preview\n")
        latest = self.bytes()
        with self.assertRaisesRegex(NavigationError, "stale"):
            self.editor.apply(preview)
        self.assertEqual(self.bytes(), latest)
        self.assertEqual(self.editor.receipts(), [])

    def test_dependency_compact_order_bom_crlf_noop_and_unowned_bytes(self):
        from tools.crucible import decision_records as dr
        text = self.bytes().decode().replace("\r\n", "\n").replace("\n", "\r\n")
        (self.root / "ROADMAP.md").write_bytes(b"\xef\xbb\xbf" + text.encode())
        before = self.bytes()
        edge = {"task": "BUILD-04", "kind": "sequence", "requires": "BUILD-03", "condition": "disposition_recorded", "reason": "One edge"}
        preview = self.preview("dependencies", task="BUILD-04", edges=[edge])
        self.assertEqual(preview["semantic_summary"]["edges_added"], [edge])
        self.editor.apply(preview)
        after = self.bytes()
        self.assertTrue(after.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\n", after.replace(b"\r\n", b""))
        self.assertEqual(before.split(dr.DEPENDENCY_START.encode())[0], after.split(dr.DEPENDENCY_START.encode())[0])
        self.assertEqual(before.split(dr.DEPENDENCY_END.encode())[1], after.split(dr.DEPENDENCY_END.encode())[1])
        line = next(line for line in after.decode('utf-8-sig').splitlines() if '"kind":' in line)
        self.assertEqual(list(json.loads(line.strip().rstrip(','))), ["task", "kind", "requires", "condition", "reason"])
        with self.assertRaisesRegex(NavigationError, "no change"):
            self.preview("dependencies", task="BUILD-04", edges=[edge])
        self.assertEqual(after, self.bytes())
        second = {"task": "BUILD-03", "kind": "authorization", "requires": "git.push", "condition": "explicit_authorization", "reason": "Hold"}
        self.editor.apply(self.preview("dependencies", task="BUILD-03", edges=[second]))
        model = self.editor.readiness()["dependencies"]
        self.assertEqual(model["edges"], [edge, second])
        update = {**edge, "reason": "Changed reason"}
        preview = self.preview("dependencies", task="BUILD-04", edges=[update])
        self.assertEqual(preview["semantic_summary"]["holds_unchanged"], [second])
        self.editor.apply(preview)
        self.assertEqual(self.editor.readiness()["dependencies"]["edges"], [update, second])

    def test_dependency_cli_request_carries_base_and_semantic_summary(self):
        request = {"operation": "dependencies", "task": "BUILD-04", "edges": [], "roadmap_sha256": sha(self.bytes()), "assessed_no_prerequisites": {"reason": "Explicit CLI fixture assessment"}}
        path = Path(self.external.name) / "dependency-request.json"
        path.write_text(json.dumps(request), encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = cli.main(["--root", str(self.root), "--json", "edit", "preview", "--request-file", str(path), "--state-dir", str(self.state.directory)])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output.getvalue())["data"], self.editor.preview(request))

if __name__ == "__main__":
    unittest.main()
