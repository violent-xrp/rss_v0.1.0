# ==============================================================================
# RSS v0.1.0 Kernel Runtime
# Module: Project Status Infrastructure Proofs
# Copyright (c) 2025-2026 Christain Robert Rose
#
# DUAL-LICENSE NOTICE:
# This software is released under a Dual-License model.
#
# 1. GNU Affero General Public License v3.0 (AGPLv3)
#    You may use, distribute, and modify this code under the terms of the AGPLv3.
#    If you convey this software, or a work based on it, the combined work must
#    be licensed as a whole under the AGPLv3 with source made available.
#    Network use counts: if you run a modified version on a server and let users
#    interact with it remotely, you must offer those users the complete
#    corresponding source under the AGPLv3.
#
# 2. Commercial / Contractor License Exception
#    If you wish to use this software in a closed-source, proprietary, or
#    commercial environment (including SaaS or network-accessible deployments)
#    without adhering to the AGPLv3 open-source requirements, you must obtain
#    a separate Contractor License from the author.
#
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
#
# This notice is a summary; the binding terms are LICENSE/AGPLv3.md and,
# where executed, a signed commercial agreement.
# ==============================================================================
"""BUILD-03: standalone Sigil Crucible status-caller proofs, not kernel totals.

Run from the repository root: python -B tests/crucible/test_project_status.py -v
Earlier methods use synthetic children; E1 observes sync main and an owned acceptance child, not a live gate or Kernel runtime.
"""
from pathlib import Path as _S3aPath
import sys as _S3aSys
_S3A_ROOT = _S3aPath(__file__).resolve().parents[2]
if str(_S3A_ROOT) not in _S3aSys.path:
    _S3aSys.path.insert(0, str(_S3A_ROOT))
import contextlib
import copy
import io
import json
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.crucible import build_project_status as status


MISSING = "build_pact_code_map: docs/pact_code_map.md is missing"
STALE = (
    "build_pact_code_map: docs/pact_code_map.md is stale; "
    "run python tools/crucible/build_pact_code_map.py"
)
INPUT_FAILURE = "build_pact_code_map: input selection failed: selected file missing"



def inventory_record():
    """Synthetic schema fixture; never discovers or imports repository proofs."""
    return {
        "schema_version": 1,
        "requirements": {},
        "registered": [{
            "identity": "tests/test_one.py::test_one", "line": 1,
            "pact_claims": [["§0.1"]], "claim_descriptions": ["fixture"],
            "requirements": [],
        }],
        "standalone_suites": [],
        "source_hashes": {
            "tests/test_all.py": "a" * 64,
            "tests/proof_requirements.json": "b" * 64,
            "tests/test_one.py": "c" * 64,
            "pact/pact_section0.md": "d" * 64,
        },
        "summary": {
            "registered_functions": 1, "pact_tagged_registered_proofs": 1,
            "pact_tags": 1, "pact_sections": 1,
            "non_pact_tagged_registered_proofs": 0, "mixed_proofs": 0,
            "architecture_only_proofs": 0, "standalone_suites": 0,
            "standalone_methods": 0,
        },
    }


def mixed_inventory_record():
    record = inventory_record()
    record["requirements"] = {
        "DOCS-04::architecture": {
            "kind": "architecture", "component_scope": ["kernel"],
            "owner": "docs/TESTING.md#fixture", "statement": "No demo import.",
        },
        "BUILD-03::standalone": {
            "kind": "development", "component_scope": ["crucible"],
            "owner": "docs/TESTING.md#fixture", "statement": "Status reporting.",
        },
    }
    record["registered"].extend([
        {"identity": "tests/test_one.py::test_mixed", "line": 4,
         "pact_claims": [["§0.1"]], "claim_descriptions": ["mixed fixture"],
         "requirements": ["DOCS-04::architecture"]},
        {"identity": "tests/test_one.py::test_architecture", "line": 8,
         "pact_claims": [], "claim_descriptions": [],
         "requirements": ["DOCS-04::architecture"]},
    ])
    record["standalone_suites"] = [{
        "identity": "tests/crucible/test_fixture.py::FixtureTests", "line": 1,
        "methods": [{"name": "test_first", "line": 2}, {"name": "test_second", "line": 5}],
        "requirements": ["BUILD-03::standalone"],
    }]
    record["source_hashes"]["tests/crucible/test_fixture.py"] = "e" * 64
    record["summary"].update({
        "registered_functions": 3, "pact_tagged_registered_proofs": 2,
        "pact_tags": 2, "non_pact_tagged_registered_proofs": 2,
        "mixed_proofs": 1, "architecture_only_proofs": 1,
        "standalone_suites": 1, "standalone_methods": 2,
    })
    return record


def sync_payload(record=None):
    if record is None:
        record = mixed_inventory_record()
    return {
        "baseline": {
            "test_functions": record["summary"]["registered_functions"],
            "assertions": 17, "failures": 0, "source_modules": 4,
            "coverage_percent": 80.0,
        },
        "proof_inventory": record,
        "results": [],
    }


class ProjectStatusTests(unittest.TestCase):
    def setUp(self):
        # If the mocked dispatch is bypassed, refuse the real subprocess seam.
        self.child_guard = self.enterContext(
            patch.object(subprocess, "Popen", side_effect=AssertionError("child forbidden"))
        )
        self.addCleanup(self.child_guard.assert_not_called)

    def collect(self, returncode, stdout="", stderr=""):
        result = subprocess.CompletedProcess([], returncode, stdout, stderr)
        with patch.object(status, "run_command", return_value=result) as command:
            gate = status.collect_pact_code_map_gate()
        command.assert_called_once_with([
            status.sys.executable, "tools/crucible/build_pact_code_map.py", "--check",
        ])
        return gate

    def test_success_preserves_current_contract(self):
        for stdout, stderr in (("[pact-code-map] current\n", ""), ("", "warning\n")):
            with self.subTest(stdout=stdout, stderr=stderr):
                self.assertEqual(self.collect(0, stdout, stderr), status.GateResult(
                    "Reverse Pact-code map", status.STATUS_OK,
                    "docs/pact_code_map.md is current", 0,
                ))

    def test_exact_freshness_diagnostics_are_stale(self):
        for message in (MISSING, STALE):
            for ending in ("", "\n", "\r\n"):
                with self.subTest(message=message, ending=repr(ending)):
                    self.assertEqual(self.collect(1, stderr=message + ending), status.GateResult(
                        "Reverse Pact-code map", status.STATUS_STALE, message, 1,
                    ))

    def test_other_exit_one_failures_are_failed(self):
        for stderr in (INPUT_FAILURE, "build_pact_code_map: permission denied", "", "\n"):
            with self.subTest(stderr=stderr):
                gate = self.collect(1, stderr=stderr)
                self.assertEqual(gate.status, status.STATUS_FAILED)
                self.assertEqual(gate.stale_count, 0)
                self.assertEqual(gate.detail, stderr.strip() or "exit 1")

    def test_noisy_freshness_diagnostics_fail_closed(self):
        for message in (MISSING, STALE):
            bad_diagnostics = (
                "noise\n" + message + "\n", message + "\nnoise\n",
                "\n" + message, message + "\n\n", message + "\r\n\r\n",
                " " + message, message + " ", message + "\t\n",
                message + "\r", message + "\v", message + "\u2028",
                "Traceback (most recent call last):\n" + message,
            )
            for diagnostic in bad_diagnostics:
                with self.subTest(diagnostic=repr(diagnostic)):
                    gate = self.collect(1, stderr=diagnostic)
                    self.assertEqual(gate.status, status.STATUS_FAILED)
                    self.assertEqual(gate.stale_count, 0)

    def test_any_stdout_makes_freshness_ambiguous(self):
        for message in (MISSING, STALE):
            for stdout in ("noise", " ", "\n", "\r\n", message + "\n"):
                with self.subTest(message=message, stdout=repr(stdout)):
                    gate = self.collect(1, stdout, message + "\n")
                    self.assertEqual(gate.status, status.STATUS_FAILED)
                    self.assertEqual(gate.stale_count, 0)
        gate = self.collect(1, stdout=MISSING + "\n")
        self.assertEqual(gate.status, status.STATUS_FAILED)
        self.assertEqual(gate.detail, MISSING)

    def test_other_nonzero_exits_never_mean_stale(self):
        for code in (2, 3, -1):
            for stderr in (MISSING + "\n", STALE + "\r\n", ""):
                with self.subTest(code=code, stderr=stderr):
                    gate = self.collect(code, stderr=stderr)
                    self.assertEqual(gate.status, status.STATUS_FAILED)
                    self.assertEqual(gate.stale_count, 0)
                    self.assertEqual(gate.detail, stderr.strip() or f"exit {code}")

    def test_magnitude_distinguishes_all_known_states(self):
        baseline = status.GateResult("Baseline sync", status.STATUS_STALE, "fixture", 7)
        for state, word in (
            (status.STATUS_OK, "current"),
            (status.STATUS_STALE, "stale"),
            (status.STATUS_FAILED, "failed"),
        ):
            with self.subTest(state=state):
                reverse = status.GateResult("Reverse Pact-code map", state, "fixture")
                self.assertEqual(status.drift_magnitude_line([baseline, reverse]),
                    f"Baseline doc targets stale: 7; reverse Pact-code map: {word}.")

    def test_absent_or_unknown_reverse_state_is_unavailable(self):
        baseline = status.GateResult("Baseline sync", status.STATUS_STALE, "fixture", 7)
        for gates, count in (
            ([], 0), ([baseline], 7),
            ([baseline, status.GateResult("Reverse Pact-code map", "UNKNOWN", "fixture")], 7),
        ):
            with self.subTest(gates=gates):
                self.assertEqual(status.drift_magnitude_line(gates),
                    f"Baseline doc targets stale: {count}; reverse Pact-code map: unavailable.")

    def test_collected_gate_agrees_with_page_status_table_and_magnitude(self):
        snapshot = status.ProjectSnapshot(1, 2, 0, 3, 80.0, 1, 1, 1, inventory_record())
        baseline = status.GateResult("Baseline sync", status.STATUS_OK, "fixture")
        for code, stdout, stderr, state, word in (
            (0, "current\n", "", status.STATUS_OK, "current"),
            (1, "", MISSING + "\n", status.STATUS_STALE, "stale"),
            (1, "", STALE + "\r\n", status.STATUS_STALE, "stale"),
            (1, "", INPUT_FAILURE + "\n", status.STATUS_FAILED, "failed"),
            (1, "", "noise\n" + STALE + "\n", status.STATUS_FAILED, "failed"),
            (2, "", MISSING + "\n", status.STATUS_FAILED, "failed"),
        ):
            with self.subTest(code=code, stderr=stderr):
                reverse = self.collect(code, stdout, stderr)
                gates = [baseline, reverse]
                page = status.render_markdown(snapshot, gates)
                self.assertEqual(status.classify_drift_light(gates), state)
                self.assertIn(f"**Status:** {state}\n", page)
                self.assertIn(
                    f"| Reverse Pact-code map | generated code-to-Pact reference map freshness | {state} |",
                    page,
                )
                self.assertIn(
                    f"**Magnitude:** Baseline doc targets stale: 0; reverse Pact-code map: {word}.\n",
                    page,
                )


    def docs_fixture(self, record):
        root = _S3aPath(self.enterContext(tempfile.TemporaryDirectory(prefix="status-accounting-")))
        (root / "docs").mkdir()
        (root / "ROADMAP.md").write_text(
            "**3 test functions / 17 assertions / 0 failures**\n"
            "**80.0% statement coverage**\n**4 source modules**\n", encoding="utf-8",
        )
        (root / "TRUTH_REGISTER.md").write_text("fixture\n", encoding="utf-8")
        (root / "docs/claim_matrix.md").write_text(
            status.proof_inventory.render_inventory_block(record), encoding="utf-8",
        )
        return root

    def test_sync_payload_requires_valid_machine_inventory(self):
        valid = sync_payload()
        snapshot = status.ProjectSnapshot.from_sync_payload(valid)
        self.assertEqual(snapshot.accounting_summary["registered_functions"], 3)
        self.assertEqual(snapshot.claim_tests, 2)
        bad_records = (None, "legacy prose", {}, {"schema_version": 999})
        for record in bad_records:
            with self.subTest(record=record):
                payload = copy.deepcopy(valid)
                payload["proof_inventory"] = record
                with self.assertRaisesRegex(RuntimeError, "[Ii]nvalid|missing"):
                    status.ProjectSnapshot.from_sync_payload(payload)
        malformed = copy.deepcopy(valid)
        malformed["proof_inventory"]["summary"]["registered_functions"] = 99
        with self.assertRaisesRegex(RuntimeError, "invalid proof inventory"):
            status.ProjectSnapshot.from_sync_payload(malformed)
        missing_baseline = {"proof_inventory": valid["proof_inventory"]}
        with self.assertRaisesRegex(RuntimeError, "baseline"):
            status.ProjectSnapshot.from_sync_payload(missing_baseline)
        skipped = copy.deepcopy(valid)
        skipped["claim_matrix_skipped"] = True
        with self.assertRaisesRegex(RuntimeError, "skipped claim matrix"):
            status.ProjectSnapshot.from_sync_payload(skipped)
        for error in ("claim matrix inventory is stale", "", False, 0, {}, []):
            with self.subTest(accounting_error=error):
                failed = copy.deepcopy(valid)
                failed["accounting_error"] = error
                with self.assertRaisesRegex(RuntimeError, "proof accounting error"):
                    status.ProjectSnapshot.from_sync_payload(failed)
        permitted = copy.deepcopy(valid)
        permitted["accounting_error"] = None
        self.assertEqual(
            status.ProjectSnapshot.from_sync_payload(permitted).accounting_summary,
            snapshot.accounting_summary,
        )

    def test_sync_gate_refuses_absent_payload_and_changed_identities(self):
        record = mixed_inventory_record()
        payload = sync_payload(record)
        result = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        with patch.object(status, "run_command", return_value=result), \
                patch.object(status, "current_inventory", return_value=record):
            snapshot, gate = status.collect_sync_baseline_gate()
        self.assertEqual(gate.status, status.STATUS_OK)
        self.assertEqual(snapshot.test_functions, 3)
        result = subprocess.CompletedProcess([], 1, json.dumps(payload), "")
        with patch.object(status, "run_command", return_value=result), \
                patch.object(status, "current_inventory", return_value=record):
            _, gate = status.collect_sync_baseline_gate()
        self.assertEqual(gate.status, status.STATUS_STALE)
        wrong = copy.deepcopy(payload)
        wrong["proof_inventory"]["registered"][0]["identity"] = "tests/test_one.py::test_other"
        self.assertEqual(wrong["proof_inventory"]["summary"], record["summary"])
        for result in (
            subprocess.CompletedProcess([], 1, "not json", "failed"),
            subprocess.CompletedProcess([], 0, json.dumps(wrong), ""),
            subprocess.CompletedProcess(
                [], 1, json.dumps(dict(payload, accounting_error="invalid matrix")), "",
            ),
        ):
            with self.subTest(output=result.stdout), \
                    patch.object(status, "run_command", return_value=result), \
                    patch.object(status, "current_inventory", return_value=record):
                with self.assertRaisesRegex(RuntimeError, "parse|differs from current sources|proof accounting error"):
                    status.collect_sync_baseline_gate()

    def test_docs_only_route_validates_inventory_and_separate_counts(self):
        record = mixed_inventory_record()
        root = self.docs_fixture(record)
        with patch.object(status, "current_inventory", return_value=record) as discover:
            snapshot, gates = status.collect_assumed_green_gates(root)
        discover.assert_called_once_with(root)
        page = status.render_markdown(snapshot, gates)
        for expected in (
            "| Acceptance runner | 3 / 17 / 0 |",
            "| Registered acceptance functions | 3 |",
            "| Pact-tagged registered proofs | 2 |",
            "| Non-Pact requirement-tagged registered proofs | 2 |",
            "| Mixed Pact/non-Pact registered proofs | 1 |",
            "| Architecture-only registered proofs | 1 |",
            "| Standalone suites / methods | 1 / 2 |",
            "Proof categories overlap", "not added acceptance executions",
        ):
            self.assertIn(expected, page)

    def test_docs_only_route_rejects_missing_malformed_or_stale_inventory(self):
        record = mixed_inventory_record()
        root = self.docs_fixture(record)
        matrix = root / "docs/claim_matrix.md"
        block = matrix.read_text(encoding="utf-8")
        wrong = copy.deepcopy(record)
        wrong["registered"][0]["identity"] = "tests/test_one.py::test_other"
        with patch.object(status, "current_inventory", return_value=record):
            self.assertEqual(status.snapshot_from_synced_docs(root).test_functions, 3)
            for text in (
                "3 sections, 2 claims, 2 tests", block + block,
                "<!-- BEGIN PROOF INVENTORY: 1 -->\n{bad json}\n<!-- END PROOF INVENTORY: 1 -->",
                status.proof_inventory.render_inventory_block(wrong),
            ):
                with self.subTest(text=text[:80]):
                    matrix.write_text(text, encoding="utf-8")
                    with self.assertRaisesRegex(RuntimeError, "inventory|current sources"):
                        status.snapshot_from_synced_docs(root)
                    self.assertEqual(matrix.read_text(encoding="utf-8"), text)
            matrix.unlink()
            with self.assertRaises(FileNotFoundError):
                status.snapshot_from_synced_docs(root)

    def test_count_disagreement_refuses_normal_and_docs_only_snapshots(self):
        record = mixed_inventory_record()
        payload = sync_payload(record)
        payload["baseline"]["test_functions"] = 4
        with self.assertRaisesRegex(RuntimeError, "acceptance function count"):
            status.ProjectSnapshot.from_sync_payload(payload)
        root = self.docs_fixture(record)
        roadmap = root / "ROADMAP.md"
        roadmap.write_text(roadmap.read_text(encoding="utf-8").replace("3 test functions", "4 test functions"),
                           encoding="utf-8")
        with patch.object(status, "current_inventory", return_value=record):
            with self.assertRaisesRegex(RuntimeError, "synced acceptance count"):
                status.snapshot_from_synced_docs(root)

    def test_invalid_accounting_stops_default_and_check_before_render_or_write(self):
        record = mixed_inventory_record()
        root = self.docs_fixture(record)
        matrix = root / "docs/claim_matrix.md"
        matrix.write_text("legacy matrix", encoding="utf-8")
        page_path = root / "docs/PROJECT_STATUS.md"
        page_path.write_bytes(b"published sentinel\x00")
        payload = sync_payload(record)
        del payload["proof_inventory"]
        result = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        for args in ([], ["--check"], ["--stdout"], ["--assume-gates-passed"],
                     ["--check", "--assume-gates-passed"], ["--stdout", "--assume-gates-passed"]):
            with self.subTest(args=args), \
                    patch.object(status, "REPO_ROOT", root), \
                    patch.object(status, "run_command", return_value=result), \
                    patch.object(status, "current_inventory", return_value=record), \
                    patch.object(status, "render_markdown", side_effect=AssertionError("render forbidden")) as render, \
                    patch.object(status.Path, "write_text", side_effect=AssertionError("write forbidden")) as write, \
                    contextlib.redirect_stdout(io.StringIO()) as out, \
                    contextlib.redirect_stderr(io.StringIO()) as err:
                self.assertEqual(status.main(args), 2)
                self.assertEqual(out.getvalue(), "")
                self.assertIn("inventory", err.getvalue())
                render.assert_not_called()
                write.assert_not_called()
                self.assertEqual(page_path.read_bytes(), b"published sentinel\x00")

    def test_normal_and_docs_only_summaries_agree_without_combining_totals(self):
        record = mixed_inventory_record()
        root = self.docs_fixture(record)
        payload = sync_payload(record)
        result = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        with patch.object(status, "current_inventory", return_value=record), \
                patch.object(status, "run_command", return_value=result):
            normal, baseline = status.collect_sync_baseline_gate(root)
            docs_only, gates = status.collect_assumed_green_gates(root)
        normal_page = status.render_markdown(normal, [baseline, gates[1]])
        docs_page = status.render_markdown(docs_only, gates)
        self.assertEqual(normal_page, docs_page)
        self.assertEqual(normal.test_functions, 3)
        self.assertEqual(normal.claim_tests, 2)
        self.assertEqual(normal.accounting_summary["standalone_methods"], 2)
        self.assertNotIn("| Registered acceptance functions | 5 |", normal_page)


    def test_acceptance_evidence_failure_refuses_status_publication(self):
        import importlib.util
        from pathlib import Path
        # The earlier methods are synthetic-only. This method first obtains real
        # observed sync stdout/stderr; restore setUp's child tripwire for that run.
        self.doCleanups()
        suite_path = Path(__file__).with_name("test_sync_baseline.py")
        spec = importlib.util.spec_from_file_location("e1_sync_fixture", suite_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        fixture = module.AcceptanceOutcomeTests()
        with tempfile.TemporaryDirectory(prefix="rss_e1_status_Ω_") as directory:
            root = Path(directory).resolve()
            self.assertFalse(root.is_relative_to(Path(__file__).resolve().parents[2]))
            fixture.seed(root)
            (root / "tests/test_all.py").write_text(
                f"print({fixture.VERDICT!r})\nraise SystemExit(1)\n", encoding="utf-8")
            result, observed = fixture.run_fixture_child(root, ["--check", "--require-clean", "--json"])
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(observed["calls"], ["inventory", "acceptance"])
            self.assertEqual(observed["children"][0]["returncode"], 1)
            payload = status.extract_json_payload(result.stdout)
            self.assertIsNone(payload["baseline"])
            self.assertEqual(payload["acceptance_error"]["child_exit"], 1)
            self.assertIn("sync_baseline: acceptance child exited 1", result.stderr)
            self.assertIsNone(status.extract_json_payload(result.stdout + "\n" + result.stderr))
            page = root / "docs/PROJECT_STATUS.md"
            for absent in (False, True):
                if absent:
                    page.unlink()
                else:
                    page.write_bytes(b"status sentinel\x00")
                for args in ([], ["--check"], ["--stdout"]):
                    with self.subTest(absent=absent, args=args), \
                            patch.object(status, "REPO_ROOT", root), \
                            patch.object(status, "run_command", return_value=result) as command, \
                            patch.object(status.ProjectSnapshot, "from_sync_payload") as parse, \
                            patch.object(status, "render_markdown") as render, \
                            patch.object(status.Path, "write_text") as write, \
                            patch.object(subprocess, "Popen", side_effect=AssertionError("unexpected Status child")) as child, \
                            contextlib.redirect_stdout(io.StringIO()) as out, \
                            contextlib.redirect_stderr(io.StringIO()) as err:
                        self.assertEqual(status.main(args), 2)
                        self.assertEqual(out.getvalue(), "")
                        self.assertEqual(err.getvalue(),
                            "build_project_status: could not parse sync_baseline JSON payload (exit 2)\n")
                        command.assert_called_once_with([
                            status.sys.executable, "tools/crucible/sync_baseline.py",
                            "--check", "--require-clean", "--json"])
                        parse.assert_not_called(); render.assert_not_called()
                        write.assert_not_called(); child.assert_not_called()
                        self.assertEqual(page.exists(), not absent)
                        if not absent:
                            self.assertEqual(page.read_bytes(), b"status sentinel\x00")
        self.assertFalse(root.exists())


if __name__ == "__main__":
    unittest.main()
