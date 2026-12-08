# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Owned external document-maintenance fixtures; no Kernel proof. AGPLv3."""
from copy import deepcopy
import contextlib
import hashlib
import http.client
import io
import json
from pathlib import Path
import subprocess
import sys
import threading
import unittest
from unittest.mock import patch

ROOT = Path(__file__).absolute().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
import test_crucible_navigation as fixture
from tools.crucible.document_lifecycle import DocumentLifecycle, sha, canonical, LIMITS
from tools.crucible.navigation import NavigationError, Reader, Project
from tools.crucible import decision_records as dr, sigil_crucible as cli
from tools.crucible.workbench import Workbench
from tools.crucible.workbench_server import WorkbenchServer

class DocumentLifecycleTests(unittest.TestCase):
    write = fixture.CrucibleNavigationTests.write
    save = fixture.CrucibleNavigationTests.save

    def setUp(self):
        fixture.CrucibleNavigationTests.setUp(self)
        self.write("docs/SIGIL_CRUCIBLE.md", "# Crucible\n## Dated evidence\nOwned historical proof.\n## Current contract\nLive rule retained.\n")
        self.write(dr.HISTORY, "# Acceptance history\nImmutable old prose.\n")
        self.write("docs/landed.md", "# Owned disposition\n## Disposition\nFixture-only landed declaration for BUILD-03.\n")
        self.model = DocumentLifecycle(self.root)

    def request(self):
        entry = dr.reference(Reader(self.root), "docs/landed.md#disposition")
        attestation = {"landed": True, "reference": entry["reference"], "sha256": entry["sha256"]}
        return {"schema_version": 1, "source": "docs/SIGIL_CRUCIBLE.md", "section": "dated-evidence",
                "source_sha256": sha((self.root/"docs/SIGIL_CRUCIBLE.md").read_bytes()),
                "task": "BUILD-03", "reason": "Owned fixture extraction proposal",
                "landed_disposition": deepcopy(attestation), "generator_relocation": deepcopy(attestation),
                "pending_inventory": {"complete": True, "bindings": []}}

    def snapshot(self):
        return {str(p.relative_to(self.root)): sha(p.read_bytes()) for p in self.root.rglob("*") if p.is_file()}

    def receipt(self, reference, *, identifier="DEC-0000000000000001", supersedes=""):
        files = {"tools/example.py": sha((self.root/"tools/example.py").read_bytes())}
        digest = dr.digest(files)
        binding = dr.reference(Reader(self.root), reference)
        return {"schema_version": 1, "id": identifier, "task": "BUILD-03", "candidate": {"files": files, "sha256": digest},
                "scope": "Owned fixture only", "completion_boundary": "slice", "decision": "accepted",
                "review": {**binding, "outcome": "pass", "builder_family": "OpenAI", "reviewer_family": "Anthropic", "candidate_sha256": digest},
                "evidence": [binding], "human_statement": "Owned fixture; not actual approval",
                "remaining_obligations": [], "supersedes": supersedes,
                "authority": "caller-recorded human decision; not authenticated",
                "authorization": "none; action permissions remain separate"}

    def history(self, rows):
        self.write(dr.HISTORY, "# Acceptance history\nImmutable old prose.\n" + "".join(
            dr.RECEIPT_START + "\n```json\n" + json.dumps(row) + "\n```\n" + dr.RECEIPT_END + "\n" for row in rows))

    def invoke(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(io.StringIO()):
            status = cli.main(["--root", str(self.root), "--json", *args])
        return status, json.loads(output.getvalue())

    def test_audit_is_nonwriting_and_roles_and_size_hints_do_not_archive(self):
        self.write("docs/TESTING.md", (self.root/"docs/TESTING.md").read_text(encoding="utf-8") + "\n"*1500)
        before = self.snapshot()
        with patch.object(Path, "write_bytes", side_effect=AssertionError("no writes")), patch.object(Path, "write_text", side_effect=AssertionError("no writes")):
            result = self.model.audit({})
        self.assertEqual(before, self.snapshot())
        self.assertFalse(result["apply_available"])
        self.assertEqual(next(r["role"] for r in result["inventory"] if r["path"] == dr.HISTORY), "Dated evidence")
        self.assertTrue(any("Large current" in f["reason"] for f in result["findings"]))
        self.assertIn("No eligibility inferred", result["archive_status"])

    def test_audit_detects_duplicate_ids_links_and_retired_targets(self):
        self.write("docs/a.md", "# A\nDocument ID: DUP\n[Broken](missing.md)\n[Old](old.md)\n")
        self.write("docs/b.md", "# B\nDocument ID: DUP\n")
        self.write("docs/old.md", "# Old\nStatus: Retired\n")
        result = self.model.audit({})
        reasons = " ".join(f["reason"] for f in result["findings"])
        self.assertIn("duplicate explicit document ID", reasons)
        self.assertIn("unavailable local link", reasons)
        self.assertIn("retired document", reasons)

    def test_audit_excludes_private_ignored_and_keeps_unknown_roles_explicit(self):
        self.write(".gitignore", "docs/ignored.md\nlocal/\n")
        self.write("docs/ignored.md", "PRIVATE")
        self.write("local/secret.md", "PRIVATE")
        self.write("docs/unclassified.md", "# Unclassified\n")
        original = Reader._bytes
        def spy(reader, name):
            self.assertNotIn(name, ("docs/ignored.md", "local/secret.md"))
            return original(reader, name)
        with patch.object(Reader, "_bytes", spy):
            rows = self.model.audit({})["inventory"]
        self.assertNotIn("docs/ignored.md", [r["path"] for r in rows])
        self.assertIn("Unclassified", next(r["role"] for r in rows if r["path"] == "docs/unclassified.md"))

    def test_plan_preserves_bom_crlf_unicode_and_is_exactly_nonwriting(self):
        name = "docs/SIGIL_CRUCIBLE.md"
        raw = b"\xef\xbb\xbf" + "# Crucible\r\n## Dated evidence\r\nProof → retained.\r\n## Current contract\r\nLive rule.\r\n".encode("utf-8")
        (self.root/name).write_bytes(raw)
        before = self.snapshot()
        with patch.object(Path, "write_bytes", side_effect=AssertionError("no writes")), patch.object(Path, "write_text", side_effect=AssertionError("no writes")):
            plan = self.model.plan(self.request())
        self.assertEqual(plan["status"], "proposed")
        payload = raw[plan["span"]["start"]:plan["span"]["end"]]
        self.assertEqual(sha(payload), plan["payload_sha256"])
        self.assertEqual(plan["destinations"]["payload"], "docs/roadmap/archive/" + sha(payload) + "/record.txt")
        header = payload.splitlines(keepends=True)[0]
        replacement = header + b"\r\nHistorical evidence: [preserved original record](roadmap/archive/" + sha(payload).encode() + b"/record.txt).\r\n"
        after = raw[:plan["span"]["start"]] + replacement + raw[plan["span"]["end"]:]
        self.assertEqual(sha(after), plan["after_sha256"])
        self.assertEqual(plan["metadata"]["original_relative_link_base"], "docs")
        self.assertEqual(before, self.snapshot())
        self.assertIn("→", plan["diff"])
        self.assertFalse((self.root/"docs/roadmap/archive").exists())

    def test_pending_whole_file_binding_blocks_and_verify_does_not_credit_archive(self):
        request = self.request()
        files = {request["source"]: request["source_sha256"], ".gitignore": "0"*64}
        request["pending_inventory"]["bindings"] = [{"id": "pending", "files": files, "sha256": sha(canonical(files).encode())}]
        plan = self.model.plan(request)
        self.assertEqual(plan["status"], "blocked")
        self.assertIn("Whole-file", " ".join(plan["blockers"]))
        verified = self.model.verify({"plan": plan})
        self.assertEqual(verified["status"], "blocked")
        self.assertFalse(verified["archive_verified"])

    def test_incomplete_inventory_blocks_even_with_no_known_bindings(self):
        request = self.request()
        request["pending_inventory"]["complete"] = False
        plan = self.model.plan(request)
        self.assertEqual(plan["status"], "blocked")
        self.assertIn("out-of-band", " ".join(plan["blockers"]))

    def test_pending_manifest_digest_alias_private_and_limits_refuse(self):
        base = self.request()
        variants = [
            {"id": "bad", "files": {"docs/a.md": "0"*64}, "sha256": "f"*64},
            {"id": "bad", "files": {"local/a.md": "0"*64}, "sha256": "0"*64},
            {"id": "bad", "files": {"docs/a.md": "0"*64, "docs/A.md": "0"*64}, "sha256": "0"*64},
        ]
        for variant in variants:
            request = deepcopy(base); request["pending_inventory"]["bindings"] = [variant]
            with self.subTest(variant=variant), self.assertRaises(NavigationError):
                self.model.plan(request)
        request = deepcopy(base); request["pending_inventory"]["bindings"] = [{}]*51
        with self.assertRaisesRegex(NavigationError, "inventory"):
            self.model.plan(request)
        self.write("docs/ignored-pending.md", "PRIVATE pending canary")
        self.write(".gitignore", "docs/ignored-pending.md\n")
        original = Reader._bytes
        def spy(reader, name):
            self.assertNotEqual(name, "docs/ignored-pending.md")
            return original(reader, name)
        for name in ("docs/ignored-pending.md", "docs/missing-pending.md", "docs/sigil_crucible.md", "docs"):
            files = {name: "0"*64}
            request = deepcopy(base)
            request["pending_inventory"]["bindings"] = [{"id": "pending", "files": files, "sha256": sha(canonical(files).encode())}]
            with self.subTest(name=name), patch.object(Reader, "_bytes", spy), self.assertRaisesRegex(NavigationError, "admitted"):
                self.model.plan(request)
        files = {"tools/example.py": "0"*64}
        request = deepcopy(base)
        request["pending_inventory"]["bindings"] = [{"id": "pending", "files": files, "sha256": sha(canonical(files).encode())}]
        self.assertEqual(self.model.plan(request)["status"], "proposed")

    def test_source_exclusions_and_aliases_refuse_before_requested_body(self):
        for name in (dr.HISTORY, "docs/claim_matrix.md", "pact/law.md", "local/a.md",
                     "local./a.md", "local /a.md", "/outside/x", "C:x", "//host/share/x", "../x"):
            with self.subTest(name=name):
                request = self.request(); request["source"] = name
                original = Reader._bytes
                def spy(reader, selected):
                    if selected == name:
                        raise AssertionError("excluded requested body read")
                    return original(reader, selected)
                with patch.object(Reader, "_bytes", spy), self.assertRaises(NavigationError):
                    self.model.plan(request)

    def test_unknown_task_heading_and_stale_source_refuse(self):
        for key, value in (("task", "UNKNOWN"), ("section", "missing"), ("source_sha256", "0"*64)):
            request = self.request(); request[key] = value
            with self.subTest(key=key), self.assertRaises(NavigationError):
                self.model.plan(request)

    def test_landing_and_relocation_are_bound_and_false_declarations_block(self):
        request = self.request(); request["landed_disposition"]["landed"] = False
        request["generator_relocation"]["landed"] = False
        self.assertEqual(len(self.model.plan(request)["blockers"]), 2)
        request = self.request(); request["generator_relocation"]["sha256"] = "0"*64
        with self.assertRaisesRegex(NavigationError, "stale landing"):
            self.model.plan(request)
        request = self.request(); request["generator_relocation"]["reference"] = "docs/landed.md"
        with self.assertRaisesRegex(NavigationError, "bounded public heading"):
            self.model.plan(request)

    def test_receipt_referenced_section_and_whole_source_protect(self):
        for ref in ("docs/SIGIL_CRUCIBLE.md#dated-evidence", "docs/SIGIL_CRUCIBLE.md"):
            self.history([self.receipt(ref)])
            rows = dr.receipts(Reader(self.root), Project(self.root).records["tasks"])
            self.assertEqual(len(rows), 1)
            self.assertEqual(self.model.plan(self.request())["status"], "blocked")
        self.history([self.receipt("docs/SIGIL_CRUCIBLE.md#current-contract")])
        self.assertEqual(self.model.plan(self.request())["status"], "proposed")

    def test_legacy_superseded_receipt_still_protects(self):
        first = self.receipt("docs/SIGIL_CRUCIBLE.md#dated-evidence")
        second = self.receipt("docs/landed.md#disposition", identifier="DEC-0000000000000002", supersedes=first["id"])
        self.history([first, second])
        self.assertEqual(len(dr.receipts(Reader(self.root), Project(self.root).records["tasks"])), 2)
        self.assertIn(first["id"], " ".join(self.model.plan(self.request())["blockers"]))

    def test_malformed_and_unresolvable_protection_history_fail_closed(self):
        self.write(dr.HISTORY, "# History\n" + dr.RECEIPT_START + "\nBroken\n")
        with self.assertRaisesRegex(NavigationError, "malformed"):
            self.model.plan(self.request())
        row = self.receipt("docs/SIGIL_CRUCIBLE.md#dated-evidence")
        row["review"]["reference"] = "docs/SIGIL_CRUCIBLE.md#missing"
        self.history([row])
        with self.assertRaisesRegex(NavigationError, "unknown lifecycle heading"):
            self.model.plan(self.request())

    def test_leaf_identity_and_structured_payload_exclusions(self):
        for body in ("### Child\nProof\n", '<a id="retained"></a>\nProof\n', "Document ID: EVIDENCE\nProof\n",
                     dr.RECEIPT_START + "\nNot a real receipt\n"):
            self.write("docs/SIGIL_CRUCIBLE.md", "# Crucible\n## Dated evidence\n" + body + "## Current contract\nLive rule.\n")
            with self.subTest(body=body):
                self.assertEqual(self.model.plan(self.request())["status"], "blocked")

    def test_destination_is_non_circular_and_ignored_collision_refuses(self):
        plan = self.model.plan(self.request())
        self.assertIn(plan["payload_sha256"], plan["destinations"]["metadata"])
        changed = self.request(); changed["reason"] = "Different explanation"
        other = self.model.plan(changed)
        self.assertEqual(other["destinations"], plan["destinations"])
        self.assertNotEqual(other["plan_sha256"], plan["plan_sha256"])
        self.write(".gitignore", "docs/roadmap/archive/\n")
        self.write(plan["destinations"]["metadata"], "Owned collision canary, not an archival operation.")
        self.assertIn("destination already exists", " ".join(self.model.plan(self.request())["blockers"]))

    def test_verify_refuses_tampered_and_stale_source_or_other_input(self):
        plan = self.model.plan(self.request())
        bad = deepcopy(plan); bad["diff"] += "forged"
        with self.assertRaisesRegex(NavigationError, "tampered"):
            self.model.verify({"plan": bad})
        self.write(dr.HISTORY, "# Acceptance history\nLater unrelated historical prose.\n")
        with self.assertRaisesRegex(NavigationError, "changed"):
            self.model.verify({"plan": plan})
        plan = self.model.plan(self.request())
        self.write("docs/SIGIL_CRUCIBLE.md", (self.root/"docs/SIGIL_CRUCIBLE.md").read_text(encoding="utf-8") + "\nChanged\n")
        with self.assertRaisesRegex(NavigationError, "stale"):
            self.model.verify({"plan": plan})

    def test_cli_json_request_and_exit_codes_share_readonly_backend(self):
        path = self.root.parent/(self.root.name+"-request.json")
        self.addCleanup(lambda: path.unlink(missing_ok=True))
        request = self.request()
        path.write_text(json.dumps(request), encoding="utf-8")
        code, result = self.invoke("lifecycle", "plan", "--request-file", str(path))
        self.assertEqual(code, 0)
        self.assertEqual(result["data"], self.model.plan(request))
        path.write_text(json.dumps({"plan": result["data"]}), encoding="utf-8")
        self.assertEqual(self.invoke("lifecycle", "verify", "--request-file", str(path))[0], 0)
        request["pending_inventory"]["complete"] = False
        path.write_text(json.dumps(request), encoding="utf-8")
        self.assertEqual(self.invoke("lifecycle", "plan", "--request-file", str(path))[0], 1)
        self.assertEqual(self.invoke("lifecycle", "verify")[0], 2)
        self.write("docs/broken.md", "# Broken\n[Missing](missing.md)\n")
        self.assertEqual(self.invoke("lifecycle", "audit")[0], 1)

    def test_api_auth_duplicate_json_and_no_apply_route(self):
        server = WorkbenchServer(0, Workbench(self.root, state_dir=self.root.parent/(self.root.name+"-state")))
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(lambda: (server.shutdown(), thread.join(timeout=5)))
        def post(path, body, token=True, origin=None):
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=10)
            headers = {"Content-Type": "application/json"}
            if token: headers["X-Crucible-Token"] = server.token
            if origin: headers["Origin"] = origin
            connection.request("POST", path, json.dumps(body), headers)
            response = connection.getresponse(); data=json.loads(response.read()); connection.close()
            return response.status, data
        with patch.object(DocumentLifecycle, "run", side_effect=AssertionError("admission must precede work")):
            self.assertEqual(post("/api/lifecycle/audit", {"request_text": "{}"}, token=False)[0], 403)
            self.assertEqual(post("/api/lifecycle/audit", {"request_text": "{}"}, origin="https://outside.invalid")[0], 403)
        self.assertEqual(post("/api/lifecycle/audit", {"request_text": "{}"})[0], 200)
        code, refusal = post("/api/lifecycle/audit", {"request_text": '{"x":1,"x":2}'})
        self.assertEqual(code, 422)
        self.assertIn("duplicate", refusal["error"].lower())
        self.assertEqual(post("/api/lifecycle/apply", {"request_text": "{}"})[0], 404)

    def test_unknown_operations_fields_and_document_bounds_refuse(self):
        with self.assertRaisesRegex(NavigationError, "no apply"):
            self.model.run("apply", {})
        with self.assertRaises(NavigationError):
            self.model.audit({"command": "anything"})
        request = self.request(); request["authorization"] = True
        with self.assertRaises(NavigationError):
            self.model.plan(request)
        request = self.request(); request["task"] = []
        with self.assertRaises(NavigationError):
            self.model.plan(request)
        request = self.request(); request["generator_relocation"]["reference"] = 1
        with self.assertRaises(NavigationError):
            self.model.plan(request)
        with patch.object(Project, "documents", return_value=[{}]*501):
            with self.assertRaisesRegex(NavigationError, "500 documents"):
                self.model.audit({})

    def test_source_change_during_final_recheck_is_not_a_pass(self):
        original = Reader.stable
        def changed(reader):
            target = self.root/"docs/landed.md"
            if "docs/landed.md" in reader.inputs:
                target.write_bytes(target.read_bytes()+b"\nConcurrent change\n")
            return original(reader)
        with patch.object(Reader, "stable", changed), self.assertRaisesRegex(NavigationError, "changed"):
            self.model.plan(self.request())
        from tools.crucible.public_inputs import PublicInputs
        admission = PublicInputs.stable
        for operation in ("audit", "plan"):
            self.write(".gitignore", "")
            request = {} if operation == "audit" else self.request()
            def changed_admission(policy):
                self.write(".gitignore", "docs/SIGIL_CRUCIBLE.md\n")
                return admission(policy)
            with self.subTest(operation=operation), patch.object(PublicInputs, "stable", changed_admission):
                with self.assertRaisesRegex(NavigationError, "public admission changed"):
                    self.model.run(operation, request)

if __name__ == "__main__":
    unittest.main()
