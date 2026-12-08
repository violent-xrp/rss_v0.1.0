# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Decision/dependency proofs on owned fixtures; no Kernel gates. AGPLv3."""
from pathlib import Path
import contextlib
import copy
import http.client
import io
import json
import sys
import threading
import unittest

ROOT = Path(__file__).absolute().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
import test_crucible_editor as fixture
from tools.crucible import decision_records as dr, sigil_crucible as cli
from tools.crucible.navigation import NavigationError, Project, Reader
from tools.crucible.workflow_editor import sha
from tools.crucible.workbench import Workbench
from tools.crucible.workbench_server import WorkbenchServer


class CrucibleDecisionTests(unittest.TestCase):
    setUp = fixture.CrucibleEditorTests.setUp
    write = fixture.CrucibleEditorTests.write
    save = fixture.CrucibleEditorTests.save
    bytes = fixture.CrucibleEditorTests.bytes
    preview = fixture.CrucibleEditorTests.preview

    def prepare(self, task="BUILD-03", boundary="slice"):
        return self.editor.prepare_decision({"task": task, "scope": "Owned fixture scope only", "completion_boundary": boundary, "files": ["tools/example.py"]})

    def request(self, **changes):
        packet = self.prepare(boundary="task")
        self.write("docs/receipt.md", "# Receipt\n## Review\nOwned independent review: " + packet["candidate"]["sha256"] + "\n## Disposition\nOwned fixture evidence.\n")
        return {"operation": "decision", "task": "BUILD-03", "scope": packet["scope"], "completion_boundary": "task", "candidate": packet["candidate"], "decision": "accepted", "review_reference": "docs/receipt.md#review", "review_outcome": "pass", "builder_family": "OpenAI", "reviewer_family": "Anthropic", "evidence_references": ["docs/receipt.md#disposition"], "human_statement": "Owned fixture human decision, never project approval", "remaining_obligations": [], "human_disposition": True, "receipt_id": "DEC-0123456789abcdef", "supersedes": "", **changes}

    def record(self, **changes):
        return self.editor.apply(self.editor.preview(self.request(**changes)))

    def edge(self, kind="technical", condition="accepted_task", **changes):
        return {"task": "BUILD-04", "kind": kind, "requires": "BUILD-03", "condition": condition, "reason": "Fixture prerequisite", **changes}

    def set_edges(self, edges, task="BUILD-04"):
        return self.editor.apply(self.preview("dependencies", task=task, edges=edges))

    def test_preparation_hashes_exact_files_and_writes_nothing(self):
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        packet = self.prepare()
        self.assertEqual(set(packet["candidate"]["files"]), {"tools/example.py"})
        self.assertEqual(packet["candidate"]["sha256"], dr.digest(packet["candidate"]["files"]))
        self.assertFalse(packet["approval_authenticated"])
        self.assertIn("omitted", packet["omissions"])
        self.assertEqual(packet["decision"], "pending human decision")
        self.assertEqual(before, {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.assertFalse(self.state.directory.exists())

    def test_append_preserves_history_bom_crlf_and_does_not_close(self):
        original = b"\xef\xbb\xbf# History\r\nOld decision bytes.\r\n"
        (self.root / dr.HISTORY).write_bytes(original)
        result = self.record()
        self.assertEqual(result["target"], dr.HISTORY)
        self.assertTrue(self.bytes(dr.HISTORY).startswith(original))
        self.assertNotIn(b"\n", self.bytes(dr.HISTORY).replace(b"\r\n", b""))
        self.assertEqual(Project(self.root).get("BUILD-03")["state"], "active")
        self.assertEqual(self.editor.readiness()["receipts"][0]["current_binding"], "matches")

    def test_acceptance_requires_different_family_pass_and_no_task_debt(self):
        for change in ({"reviewer_family": "OpenAI"}, {"review_outcome": "pending"}, {"remaining_obligations": ["Unfinished requirement"]}, {"human_disposition": False}):
            with self.subTest(change=change), self.assertRaises(NavigationError):
                self.editor.preview(self.request(**change))
        self.assertNotIn(dr.RECEIPT_START.encode(), self.bytes(dr.HISTORY))

    def test_slice_acceptance_keeps_debt_and_cannot_satisfy_task_or_close(self):
        self.record(completion_boundary="slice", remaining_obligations=["Remaining candidate obligation"])
        self.set_edges([self.edge()])
        readiness = self.editor.readiness()
        row = next(r for r in readiness["tasks"] if r["id"] == "BUILD-04")
        self.assertEqual(row["status"], "blocked_by_declarations")
        self.assertEqual(readiness["receipts"][0]["remaining_obligations"], ["Remaining candidate obligation"])
        with self.assertRaises(NavigationError):
            self.preview("disposition", task="BUILD-03", decision_id="DEC-0123456789abcdef")

    def test_changed_candidate_or_review_bytes_block_prerequisite(self):
        self.record()
        self.set_edges([self.edge()])
        self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "eligible_by_declarations")
        self.write("tools/example.py", "# Different source\n")
        self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "blocked_by_declarations")
        self.assertEqual(self.editor.readiness()["receipts"][0]["current_binding"], "changed")
        self.write("docs/receipt.md", "# Receipt\n## Review\nChanged review\n## Disposition\nFixture human decision.\n")
        self.assertTrue(any("receipt/evidence" in r["reason"] for r in self.editor.readiness()["receipts"][0]["changes"]))

    def test_reference_sections_ignore_fenced_headings_and_unrelated_appends(self):
        self.write("docs/receipt.md", "# Receipt\n## Review\nProof\n```md\n## Fake\n```\n## Disposition\nHuman\n")
        first = dr.reference(Reader(self.root), "docs/receipt.md#review")
        with self.assertRaises(NavigationError):
            dr.reference(Reader(self.root), "docs/receipt.md#fake")
        self.write("docs/receipt.md", self.bytes("docs/receipt.md").decode().replace("\r\n", "\n") + "\n## Later\nUnrelated\n")
        self.assertEqual(first, dr.reference(Reader(self.root), "docs/receipt.md#review"))

    def test_supersession_is_append_only_and_latest_decision_controls(self):
        self.record()
        before = self.bytes(dr.HISTORY)
        with self.assertRaisesRegex(NavigationError, "supersedes"):
            self.editor.preview(self.request(receipt_id="DEC-fedcba9876543210"))
        self.record(receipt_id="DEC-fedcba9876543210", supersedes="DEC-0123456789abcdef", decision="changes_requested", review_outcome="changes_requested")
        self.assertTrue(self.bytes(dr.HISTORY).startswith(before))
        self.set_edges([self.edge()])
        self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "blocked_by_declarations")
        with self.assertRaises(NavigationError):
            self.preview("disposition", task="BUILD-03", decision_id="DEC-0123456789abcdef")

    def test_invalid_edges_ids_self_cycles_and_duplicate_edges_refuse(self):
        for edges in ([self.edge(requires="UNKNOWN")], [self.edge(requires="BUILD-04")], [self.edge(), self.edge()], [self.edge(condition="disposition_recorded")], [self.edge(extra="unknown")], [self.edge(requires=[])]):
            with self.subTest(edges=edges), self.assertRaises(NavigationError):
                self.preview("dependencies", task="BUILD-04", edges=edges)
        self.set_edges([self.edge()])
        with self.assertRaisesRegex(NavigationError, "cycle"):
            self.preview("dependencies", task="BUILD-03", edges=[self.edge(task="BUILD-03", requires="BUILD-04")])

    def test_authorization_hold_is_never_met_or_removable(self):
        edge = self.edge(kind="authorization", condition="explicit_authorization", requires="git.push")
        self.set_edges([edge])
        self.record()
        self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "eligible_with_holds")
        with self.assertRaisesRegex(NavigationError, "holds"):
            self.preview("dependencies", task="BUILD-04", edges=[])
        selection = self.preview("select", task="BUILD-04")
        self.editor.apply(selection)
        self.assertEqual(Project(self.root).get("BUILD-04")["state"], "active")
        self.assertEqual(Project(self.root).get("BUILD-04")["evidence"], "unreviewed")
        self.record(task="BUILD-04", receipt_id="DEC-fedcba9876543210")
        self.assertTrue(self.editor.readiness()["tasks"][1]["latest_decision"]["technical_eligible"])
        with self.assertRaisesRegex(NavigationError, "closure"):
            self.preview("disposition", task="BUILD-04", decision_id="DEC-fedcba9876543210")

    def test_unassessed_is_not_empty_prerequisites_or_selectable(self):
        source = self.bytes().decode().replace("\r\n", "\n")
        start, end = source.index(dr.DEPENDENCY_START), source.index(dr.DEPENDENCY_END) + len(dr.DEPENDENCY_END)
        self.write("ROADMAP.md", source[:start] + source[end:])
        self.assertIn("unassessed", self.editor.readiness()["tasks"][1]["reasons"][0])
        with self.assertRaisesRegex(NavigationError, "dependency"):
            self.preview("select", task="BUILD-04")

    def test_decision_only_sequence_accepts_deferral_but_technical_requires_completion(self):
        self.record(decision="deferred", review_outcome="pending", completion_boundary="slice", remaining_obligations=["Review later"])
        self.set_edges([self.edge(kind="sequence", condition="disposition_recorded")])
        self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "eligible_by_declarations")
        self.set_edges([self.edge()])
        self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "blocked_by_declarations")

    def test_private_self_binding_and_unknown_receipt_fields_refuse(self):
        for files in (["local/ACTIVE_HANDOFF.md"], [dr.HISTORY], ["../private.md"], ["tools/example.py", "tools/example.py"]):
            with self.subTest(files=files), self.assertRaises((OSError, NavigationError)):
                self.editor.prepare_decision({"task": "BUILD-03", "scope": "Fixture", "completion_boundary": "slice", "files": files})
        for change in ({"review_reference": dr.HISTORY}, {"candidate": []}, {"command": "run something"}):
            with self.subTest(change=change), self.assertRaises(NavigationError):
                self.editor.preview(self.request(**change))

    def test_stale_receipt_preview_refuses_apply_after_source_change(self):
        preview = self.editor.preview(self.request())
        before = self.bytes(dr.HISTORY)
        self.write("tools/example.py", "# Changed\n")
        with self.assertRaisesRegex(NavigationError, "stale"):
            self.editor.apply(preview)
        self.assertEqual(self.bytes(dr.HISTORY), before)

    def test_malformed_receipt_history_and_dependency_block_are_check_errors(self):
        self.write(dr.HISTORY, "# History\n" + dr.RECEIPT_START + "\nMalformed\n")
        self.assertTrue(any(r["level"] == "error" and r["id"] == "decision-dependencies" for r in Project(self.root).check()))
        self.write(dr.HISTORY, "# History\n")
        self.write("ROADMAP.md", self.bytes().decode().replace("\r\n", "\n") + dr.DEPENDENCY_START)
        self.assertTrue(any(r["level"] == "error" and r["id"] == "decision-dependencies" for r in Project(self.root).check()))

    def test_cli_structured_request_matches_service_and_refuses_mixed_flags(self):
        path = self.state.directory.parent / "request.json"
        request = {"task": "BUILD-03", "scope": "Fixture", "completion_boundary": "slice", "files": ["tools/example.py"]}
        path.write_text(json.dumps(request), encoding="utf-8")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = cli.main(["--root", str(self.root), "--json", "edit", "prepare-decision", "--request-file", str(path), "--state-dir", str(self.state.directory)])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(output.getvalue())["data"], self.editor.prepare_decision(request))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["--root", str(self.root), "--json", "edit", "prepare-decision", "--request-file", str(path), "--task", "BUILD-03"]), 2)

    def test_http_decision_routes_require_token_and_share_backend(self):
        server = WorkbenchServer(0, Workbench(self.root, state_dir=self.state.directory))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        def call(method, path, body=None, token=True):
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=15)
            headers = {"Content-Type": "application/json"}
            if token: headers["X-Crucible-Token"] = server.token
            connection.request(method, path, None if body is None else json.dumps(body), headers)
            response = connection.getresponse()
            result = response.status, json.loads(response.read())
            connection.close()
            return result
        self.assertEqual(call("GET", "/api/editor/readiness", token=False)[0], 403)
        self.assertEqual(call("GET", "/api/editor/readiness")[1], self.editor.readiness())
        request = {"task": "BUILD-03", "scope": "Fixture", "completion_boundary": "slice", "files": ["tools/example.py"]}
        self.assertEqual(call("POST", "/api/editor/prepare-decision", request, False)[0], 403)
        self.assertEqual(call("POST", "/api/editor/prepare-decision", request)[1], self.editor.prepare_decision(request))
        code, preview = call("POST", "/api/editor/preview", self.request())
        self.assertEqual(code, 200)
        self.assertEqual(call("POST", "/api/editor/apply", preview)[0], 200)
        self.assertEqual(call("POST", "/api/editor/apply", preview)[0], 422)


    def test_ignored_candidate_and_review_reference_cannot_bind(self):
        self.write(".gitignore", "docs/private.md\n")
        self.write("docs/private.md", "PRIVATE DECISION SENTINEL")
        with self.assertRaises(NavigationError):
            self.editor.prepare_decision({"task": "BUILD-03", "scope": "Fixture", "completion_boundary": "slice", "files": ["docs/private.md"]})
        request = self.request(review_reference="docs/private.md")
        with self.assertRaises(NavigationError):
            self.editor.preview(request)
        self.assertEqual(self.editor.prepare_decision({"task": "BUILD-03", "scope": "Fixture", "completion_boundary": "slice", "files": ["tools/example.py"]})["candidate"]["files"].keys(), {"tools/example.py"})


    def test_historical_scheduling_survives_real_candidate_review_and_evidence_drift(self):
        original = self.bytes("tools/example.py").decode()
        for decision in ("accepted", "changes_requested", "deferred"):
            for source in ("tools/example.py", "docs/receipt.md", "missing candidate"):
                with self.subTest(decision=decision, source=source):
                    self.write(dr.HISTORY, "# History\n")
                    self.write("tools/example.py", original)
                    self.record(decision=decision, completion_boundary="slice", review_outcome="pass" if decision == "accepted" else "pending", remaining_obligations=["Retained scope"])
                    self.set_edges([self.edge(kind="sequence", condition="disposition_recorded")])
                    if source == "missing candidate": (self.root / "tools/example.py").unlink()
                    elif source == "docs/receipt.md":
                        body = self.bytes(source).decode().replace("Owned independent review:", "Changed review:").replace("Owned fixture evidence.", "Changed evidence.")
                        self.write(source, body)
                    else: self.write(source, "# Candidate genuinely changed\n")
                    ready = self.editor.readiness()
                    self.assertEqual(ready["tasks"][1]["status"], "eligible_by_declarations")
                    self.assertTrue(ready["tasks"][1]["warnings"])
                    self.assertTrue(ready["receipts"][0]["drift"])
                    if source == "missing candidate":
                        # Queue Apply also checks navigation; restore a changed public
                        # tool before exercising that separate technical transition.
                        self.write("tools/example.py", "# Restored after absence, still changed\n")
                    self.set_edges([self.edge()])
                    self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "blocked_by_declarations")

    def test_legacy_receipt_is_scheduling_only_never_technical_or_closure(self):
        self.record()
        self.write(dr.HISTORY, self.bytes(dr.HISTORY).decode().replace('"schema_version": 2', '"schema_version": 1'))
        self.set_edges([self.edge(kind="sequence", condition="disposition_recorded")])
        ready = self.editor.readiness()
        self.assertEqual(ready["tasks"][1]["status"], "eligible_by_declarations")
        self.assertEqual(ready["receipts"][0]["coverage"], "legacy scheduling only")
        self.assertEqual(ready["receipts"][0]["current_binding"], "matches")
        self.assertFalse(ready["receipts"][0]["technical_eligible"])
        self.set_edges([self.edge()])
        self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "blocked_by_declarations")
        with self.assertRaisesRegex(NavigationError, "closure"):
            self.preview("disposition", task="BUILD-03", decision_id="DEC-0123456789abcdef")
        self.record(receipt_id="DEC-fedcba9876543210", supersedes="DEC-0123456789abcdef")
        self.assertEqual(self.editor.readiness()["receipts"][-1]["schema_version"], 2)
        self.assertTrue(self.editor.readiness()["receipts"][-1]["technical_eligible"])

    def test_malformed_newer_or_out_of_chain_receipt_never_falls_back(self):
        self.record()
        self.set_edges([self.edge(kind="sequence", condition="disposition_recorded")])
        valid = self.bytes(dr.HISTORY).decode()
        row = dr.receipts(Reader(self.root), Project(self.root).records["tasks"])[0]
        newer = copy.deepcopy(row); newer["id"] = "DEC-fedcba9876543210"; newer["supersedes"] = ""
        for malformed in (valid + dr.RECEIPT_START + "\nMalformed\n", dr.append_receipt(valid, newer)):
            self.write(dr.HISTORY, malformed)
            before = self.bytes(dr.HISTORY)
            with self.assertRaises(NavigationError): self.editor.readiness()
            self.assertEqual(self.bytes(dr.HISTORY), before)
        self.write(dr.HISTORY, valid)
        self.assertEqual(self.editor.readiness()["tasks"][1]["status"], "eligible_by_declarations")

    def test_review_requires_literal_heading_digest_and_independent_nonhistory_file(self):
        request = self.request()
        for body in ("Missing hash", "a" + request["candidate"]["sha256"], request["candidate"]["sha256"] + "F", "0" * 64):
            self.write("docs/receipt.md", "# Receipt\n## Review\n" + body + "\n## Disposition\nProof\n")
            with self.subTest(body=body), self.assertRaisesRegex(NavigationError, "literally"):
                self.editor.preview(request)
        self.write("docs/receipt.md", "# Receipt\n## Review\n" + request["candidate"]["sha256"].upper() + "\n## Disposition\nProof\n")
        self.assertIn('"schema_version": 2', self.editor.preview(request)["diff"])
        with self.assertRaisesRegex(NavigationError, "heading section"):
            self.editor.preview({**request, "review_reference": "docs/receipt.md"})
        self.write(dr.HISTORY, "# History\n## Prior review\n" + request["candidate"]["sha256"] + "\n## Later\nOther\n")
        with self.assertRaisesRegex(NavigationError, "decision history"):
            self.editor.preview({**request, "review_reference": dr.HISTORY + "#prior-review"})
        packet = self.editor.prepare_decision({"task": "BUILD-03", "scope": "Self-review fixture", "completion_boundary": "slice", "files": ["docs/receipt.md"]})
        with self.assertRaisesRegex(NavigationError, "candidate file"):
            self.editor.preview({**request, "candidate": packet["candidate"]})

    def test_history_append_span_refuses_and_bounded_evidence_preserves_prefix(self):
        self.write(dr.HISTORY, "# History\n## Earlier evidence\nOwned proof\n")
        for ref in (dr.HISTORY, dr.HISTORY + "#history", dr.HISTORY + "#earlier-evidence"):
            with self.subTest(ref=ref), self.assertRaisesRegex(NavigationError, "history reference includes append destination; select an earlier bounded section"):
                self.editor.preview(self.request(evidence_references=[ref]))
        self.write(dr.HISTORY, self.bytes(dr.HISTORY).decode() + "## Later event\nOther\n")
        original = self.bytes(dr.HISTORY)
        bound = dr.reference(Reader(self.root), dr.HISTORY + "#earlier-evidence")
        self.record(evidence_references=[dr.HISTORY + "#earlier-evidence"])
        self.assertTrue(self.bytes(dr.HISTORY).startswith(original))
        self.assertEqual(bound, dr.reference(Reader(self.root), dr.HISTORY + "#earlier-evidence"))
        self.assertEqual(self.editor.readiness()["receipts"][0]["current_binding"], "matches")

    def test_blank_registered_families_refuse_without_history_writes(self):
        before = self.bytes(dr.HISTORY)
        for field in ("builder_family", "reviewer_family"):
            for value in ("", "UNKNOWN"):
                with self.subTest(field=field, value=value), self.assertRaisesRegex(NavigationError, "registered model family"):
                    self.editor.preview(self.request(**{field: value}))
        self.assertEqual(self.bytes(dr.HISTORY), before)

if __name__ == "__main__":
    unittest.main()
