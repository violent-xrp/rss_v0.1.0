# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Sigil Crucible navigation proofs on disposable data, never project gates.

Licensed under AGPLv3; see LICENSE/LICENSE_INDEX.md.
"""
from pathlib import Path
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).absolute().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.crucible import navigation
from tools.crucible import sigil_crucible as cli


class CrucibleNavigationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="sigil-crucible-navigation-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        subprocess.run(["git", "init", "-b", "root-down-to-hell", str(self.root)],
                       capture_output=True, check=True)
        self.write("ROADMAP.md", """# Roadmap
### Current Build Thread
| Workstream | Task ID | Work | State | Evidence | Next action | Detail owner |
| --- | --- | --- | --- | --- | --- | --- |
| Build system | BUILD-03 | Navigation | active | unreviewed | Inspect | [Owner](docs/TESTING.md#navigation) |
""")
        self.write("docs/PROJECT_CONTROL_SURFACE.md", """# Owners
## Public Control Surfaces
| Surface | Owns | Must Not Own | Maintenance Rule |
| --- | --- | --- | --- |
| `ROADMAP.md` | work | execution | one queue |
| `docs/TESTING.md` | tests | scheduling | keep evidence |
""")
        self.write("docs/TESTING.md", """# Testing
## Navigation
Fixture owner.
### BUILD-03 Command and Effect Inventory
| Entrypoint | Invocation and modes | Effects, outputs and exit/cleanup limits |
| --- | --- | --- |
| `tools/example.py` | `python -B tools/example.py` | can write; no launch here |
""")
        self.write("tools/example.py", "raise AssertionError('tool must not execute')\n")
        self.write("tests/proof.py", "raise AssertionError('proof must not import')\ndef test_declared():\n    assert True\n")
        self.catalog = {"schema_version": 1,
                        "requirements": {"BUILD-03::navigation": {
                            "kind": "development", "component_scope": ["crucible"],
                            "owner": "docs/TESTING.md#navigation", "statement": "Navigate declarations."}},
                        "registered": {"tests/proof.py::test_declared": {
                            "requirements": ["BUILD-03::navigation"], "pact_claims": []}},
                        "standalone_suites": {}}
        self.save()

    def write(self, name, text):
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def save(self):
        self.write("tests/proof_requirements.json", json.dumps(self.catalog, ensure_ascii=False))

    def invoke(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = cli.main(["--root", str(self.root), *args])
        return code, output.getvalue()

    def test_navigation_does_not_execute_or_write(self):
        before = {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        with patch("subprocess.run", side_effect=AssertionError("no processes")), \
                patch.object(Path, "write_text", side_effect=AssertionError("no writes")), \
                patch.object(Path, "write_bytes", side_effect=AssertionError("no writes")):
            project = navigation.Project(self.root)
            self.assertEqual(project.check(), [])
            self.assertFalse(project.envelope(project.context("BUILD-03"))["execution_enabled"])
            self.assertEqual(len(project.get("tools/example.py")["working_source_sha256"]), 64)
        self.assertEqual(before, {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_context_uses_existing_ids_and_excludes_unrelated_data(self):
        self.catalog["requirements"]["OTHER::requirement"] = {
            "kind": "development", "component_scope": ["crucible"],
            "owner": "docs/TESTING.md#navigation", "statement": "Unrelated."}
        self.save()
        self.write("local/ACTIVE_HANDOFF.md", "private sentinel never load")
        project = navigation.Project(self.root)
        result = project.envelope(project.context("BUILD-03"))
        self.assertEqual([r["id"] for r in result["data"]["requirements"]], ["BUILD-03::navigation"])
        self.assertEqual(len(result["data"]["tests"]), 1)
        self.assertEqual(result["data"]["tests"][0]["id"], "tests/proof.py::test_declared")
        self.assertEqual(project.get(result["data"]["tests"][0]["id"])["name"], "test_declared")
        self.assertNotIn("private sentinel", json.dumps(result))
        self.assertNotIn("local/ACTIVE_HANDOFF.md", result["inputs"])

    def test_duplicate_task_and_json_ids_refuse(self):
        roadmap = (self.root / "ROADMAP.md").read_text(encoding="utf-8")
        self.write("ROADMAP.md", roadmap + roadmap.splitlines()[-1] + "\n")
        with self.assertRaisesRegex(navigation.NavigationError, "duplicate tasks"):
            navigation.Project(self.root)
        with self.assertRaisesRegex(navigation.NavigationError, "duplicate JSON key"):
            navigation.json_object('{"registered":{},"registered":{}}')

    def test_markdown_pipes_and_code_spans(self):
        self.assertEqual(navigation.cells(r"| `a|b` | escaped \| pipe | ``x`|y`` |"),
                         ["`a|b`", "escaped | pipe", "``x`|y``"])
        with self.assertRaisesRegex(navigation.NavigationError, "unclosed"):
            navigation.cells("| `unfinished | cell |")

    def test_missing_anchor_and_owner_are_findings(self):
        self.catalog["requirements"]["BUILD-03::navigation"]["owner"] = "docs/TESTING.md#missing"
        self.save()
        findings = navigation.Project(self.root).check()
        self.assertTrue(any("missing owner anchor" in x["reason"] for x in findings))
        roadmap = (self.root / "ROADMAP.md").read_text(encoding="utf-8")
        self.write("ROADMAP.md", roadmap.replace("[Owner](docs/TESTING.md#navigation)", ""))
        self.assertTrue(any("no linked detail owner" in x["reason"] for x in navigation.Project(self.root).check()))

    def test_private_and_traversal_owner_reads_refuse(self):
        for value in ("../outside.md", "local/private.md", ".git/config", "C:/outside.md", "docs//file.md"):
            with self.subTest(path=value):
                self.catalog["requirements"]["BUILD-03::navigation"]["owner"] = value
                self.save()
                with self.assertRaises(navigation.NavigationError):
                    navigation.Project(self.root)

    def test_linked_inputs_refuse(self):
        # An lstat result exercises the same portable and Windows reparse refusal
        # without requiring symlink-creation privileges on the test host.
        original = Path.lstat
        target = self.root / "ROADMAP.md"
        class LinkInfo:
            st_mode = 0o120777
            st_file_attributes = 1024
        def linked(path):
            return LinkInfo() if path == target else original(path)
        with patch.object(Path, "lstat", linked):
            with self.assertRaisesRegex(navigation.NavigationError, "linked/reparse"):
                navigation.Project(self.root)

    def test_declared_methods_and_missing_definitions_are_checked(self):
        self.catalog["standalone_suites"]["tests/suite.py::Suite"] = {
            "requirements": ["BUILD-03::navigation"], "methods": ["test_expected"]}
        self.write("tests/suite.py", "class Suite:\n    def test_actual(self):\n        raise AssertionError('never execute')\n")
        self.save()
        self.assertTrue(any("methods differ" in x["reason"] for x in navigation.Project(self.root).check()))
        self.write("tests/proof.py", "def unrelated():\n    pass\n")
        self.assertTrue(any("missing or duplicate declared test" in x["reason"] for x in navigation.Project(self.root).check()))

    def test_malformed_owner_table_and_catalog_refuse(self):
        roadmap = (self.root / "ROADMAP.md").read_text(encoding="utf-8")
        self.write("ROADMAP.md", "# Roadmap without an owner table\n")
        with self.assertRaisesRegex(navigation.NavigationError, "owner table"):
            navigation.Project(self.root)
        self.write("ROADMAP.md", roadmap)
        for text in ('[]', '{"schema_version":1}', '{"schema_version":2}', '{broken'):
            self.write("tests/proof_requirements.json", text)
            with self.subTest(text=text), self.assertRaises(ValueError):
                navigation.Project(self.root)

    def test_changing_input_refuses_snapshot(self):
        project = navigation.Project(self.root)
        self.write("ROADMAP.md", "Changed since read.\n")
        with self.assertRaisesRegex(navigation.NavigationError, "changed during read"):
            project.envelope({})

    def test_cli_json_human_search_and_unknown_identity(self):
        code, output = self.invoke("--json", "show", "BUILD-03")
        record = json.loads(output)
        self.assertEqual(code, 0)
        self.assertEqual(record["data"]["id"], "BUILD-03")
        code, output = self.invoke("list", "tools", "--search", "example")
        self.assertEqual(code, 0)
        self.assertIn("tools/example.py", output)
        self.assertIn("No cataloged tools or tests were executed", output)
        code, output = self.invoke("--json", "show", "not-present")
        self.assertEqual(code, 2)
        self.assertIn("error", json.loads(output))
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as raised:
            cli.main(["--js", "overview"])
        self.assertEqual(raised.exception.code, 2)

    def test_retired_reference_and_closed_queue_are_not_auto_repaired(self):
        owner = (self.root / "docs/TESTING.md").read_text(encoding="utf-8")
        self.write("docs/TESTING.md", "---\nStatus: Retired\n---\n" + owner)
        roadmap = (self.root / "ROADMAP.md").read_text(encoding="utf-8")
        self.write("ROADMAP.md", roadmap.replace("| active |", "| closed |"))
        project = navigation.Project(self.root)
        findings = project.check()
        self.assertTrue(any(x["level"] == "warning" and "retired" in x["reason"] for x in findings))
        self.assertTrue(any(x["level"] == "info" and "closed task" in x["reason"] for x in findings))
        self.assertEqual(project.get("BUILD-03")["state"], "closed")

    def test_document_index_and_link_checker(self):
        self.write("docs/a.md", "# A\nID: DOC-A\n[Section](TESTING.md#navigation)\n[Code lines](../tests/proof.py#L1)\n")
        self.write("docs/b.md", "# B\nID: DOC-A\n[Missing](a.md#absent)\n[No file](absent.md)\n")
        project = navigation.Project(self.root)
        documents = project.documents()
        self.assertEqual(next(d for d in documents if d['id'] == 'docs/a.md')['document_ids'], ['DOC-A'])
        findings = project.check()
        self.assertTrue(any('duplicate explicit document ID' in f['reason'] for f in findings))
        self.assertTrue(any('broken anchor' in f['reason'] for f in findings))
        self.assertTrue(any('absent.md' in f['reason'] for f in findings))
        self.assertTrue(any(f.get('line') == 3 and 'broken anchor' in f['reason'] for f in findings))
        self.assertNotIn('DOC-A', project.records['docs'])
        self.write('docs/b.md', '# B\n```md\nID: DOC-A\n[Example](absent.md)\n```\n[Valid](a.md#L1-L4)\n[Invalid line](a.md#L999)\n')
        self.write('.gitignore', 'private sentinel, never read\n')
        self.write('docs/control.md', '# Control\n[Public hidden control](../.gitignore)\n')
        project = navigation.Project(self.root)
        findings = project.check()
        self.assertFalse(any('duplicate explicit' in f['reason'] for f in findings))
        self.assertFalse(any('Example' in f['reason'] or '.gitignore' in f['reason'] for f in findings))
        self.assertTrue(any(f.get('line') == 7 and 'L999' in f['reason'] for f in findings))
        self.assertNotIn('.gitignore', project.reader.inputs)

    def test_document_scan_limits_and_boundaries(self):
        self.write('local/secret.md', 'ID: PRIVATE\n')
        self.write('docs/local/secret.md', 'ID: PRIVATE\n')
        self.write('docs/public.md', '# Public\n[Private](../local/secret.md)\n')
        project = navigation.Project(self.root)
        self.assertNotIn('PRIVATE', json.dumps(project.documents()))
        self.assertTrue(any('private project-relative path' in f['reason'] for f in project.check()))
        self.assertFalse(any('/secret.md' in p for p in project.reader.inputs))
        for i in range(201):
            self.write(f'docs/limit-{i}.md', '# Limited\n')
        with self.assertRaisesRegex(navigation.NavigationError, '200 Markdown'):
            navigation.Project(self.root).documents()

    def test_utf8_model_and_hashes_match_input_bytes(self):
        roadmap = (self.root / "ROADMAP.md").read_text(encoding="utf-8")
        self.write("ROADMAP.md", roadmap.replace("Navigation |", "Navigation Ω |"))
        code, output = self.invoke("--json", "overview")
        result = json.loads(output)
        self.assertEqual(code, 0)
        import hashlib
        self.assertEqual(result["inputs"]["ROADMAP.md"], hashlib.sha256((self.root / "ROADMAP.md").read_bytes()).hexdigest())
        self.assertEqual(result["data"]["declared_records"]["tasks"], 1)
        self.assertEqual(navigation.Project(self.root).get("BUILD-03")["title"], "Navigation Ω")

    def test_git_ignored_and_windows_aliases_refuse_before_body_read(self):
        self.write(".gitignore", "docs/agents/\nGEMINI_REVIEW_LOG.md\n")
        self.write("docs/agents/private.md", "PRIVATE SENTINEL")
        self.write("GEMINI_REVIEW_LOG.md", "PRIVATE SENTINEL")
        self.write("local/x.md", "PRIVATE ALIAS SENTINEL")
        self.write("docs/public source with spaces.md", "PUBLIC POSITIVE SENTINEL")
        names = ["docs/agents/private.md", "GEMINI_REVIEW_LOG.md", "local./x.md", "local /x.md",
                 "ROADMAP.md.", "ROADMAP.md ", "/ROADMAP.md", "docs/CON.txt",
                 "//host/share/x.md", "C:x.md", r"\\?\C:\x.md"]
        import os
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes
            short_path = ctypes.WinDLL("kernel32", use_last_error=True).GetShortPathNameW
            short_path.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
            short_path.restype = wintypes.DWORD
            def short_name(path):
                needed = short_path(str(path), None, 0)
                self.assertGreater(needed, 0, "owned 8.3 lookup must succeed")
                buffer = ctypes.create_unicode_buffer(needed)
                written = short_path(str(path), buffer, needed)
                self.assertTrue(0 < written < needed)
                return Path(buffer.value)
            short_root = short_name(self.root)
            short_file = short_name(self.root / "docs/public source with spaces.md")
            self.assertTrue(short_file.samefile(self.root / "docs/public source with spaces.md"))
            alias = short_file.relative_to(short_root).as_posix()
            self.assertNotEqual(alias.casefold(), "docs/public source with spaces.md")
            names.append(alias)
        reader = navigation.Reader(self.root)
        for name in names:
            with self.subTest(name=name):
                # Return a canary rather than throw: a body read must fail an assertion.
                reads, refusal = [], None
                def body_spy(path):
                    reads.append(str(path))
                    return b"PRIVATE BODY READ CANARY"
                with patch.object(Path, "read_bytes", autospec=True, side_effect=body_spy):
                    try:
                        reader._bytes(name)
                    except (navigation.NavigationError, OSError) as exc:
                        refusal = exc
                self.assertEqual(reads, [], "refusal must precede any body read")
                self.assertIsInstance(refusal, navigation.NavigationError,
                                      "filesystem lookup failure is not a policy refusal")
        self.assertEqual(reader._bytes("docs/public source with spaces.md"), b"PUBLIC POSITIVE SENTINEL")
        documents = navigation.Project(self.root).documents()
        self.assertNotIn("PRIVATE SENTINEL", json.dumps(documents))
        self.assertIn("ROADMAP.md", {r["id"] for r in documents})
        subprocess.run(["git", "-C", str(self.root), "add", "-f", "GEMINI_REVIEW_LOG.md"], check=True)
        with self.assertRaises(navigation.NavigationError):
            navigation.Reader(self.root).text("GEMINI_REVIEW_LOG.md")

    def test_admission_fails_closed_and_rechecks_changed_git_membership(self):
        from tools.crucible.public_inputs import GitObserver
        with patch.object(GitObserver, "read", side_effect=navigation.NavigationError("Git unavailable")):
            with self.assertRaisesRegex(navigation.NavigationError, "Git unavailable"):
                navigation.Reader(self.root)
        reader = navigation.Reader(self.root)
        self.assertIn("Fixture owner", reader.text("docs/TESTING.md"))
        self.write(".gitignore", "docs/TESTING.md\n")
        with self.assertRaisesRegex(navigation.NavigationError, "admission changed"):
            reader.policy.stable()

    def test_optional_deleted_document_reports_finding_without_body(self):
        self.write("docs/deleted.md", "# Deleted\n")
        subprocess.run(["git", "-C", str(self.root), "add", "docs/deleted.md"], check=True)
        (self.root / "docs/deleted.md").unlink()
        project = navigation.Project(self.root)
        row = next(r for r in project.documents() if r["id"] == "docs/deleted.md")
        self.assertIn("source_error", row)
        self.assertTrue(any(r["id"] == "docs/deleted.md" for r in project.check()))


if __name__ == "__main__":
    unittest.main()
