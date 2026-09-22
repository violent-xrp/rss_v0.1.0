# ==============================================================================
# RSS v0.1.0 Kernel Runtime
# Module: Static Proof Accounting Infrastructure Proofs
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
"""Static accounting proofs on owned synthetic Git fixtures; no kernel imports."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import copy
import json
import os
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.crucible import proof_inventory as inventory

SIGN = chr(167)


class ProofInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="rss-proof-inventory-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.git("init", "-q")
        self.write("pact/root.md", "# Section 1\n## **1.1 Detail**\n")
        self.write("docs/owner.md", "# Fixture Contract\n")
        self.write("tests/test_pact.py", "def test_pact():\n    # CLAIM: " + SIGN + "1 — fixture\n    assert True\n")
        self.write("tests/test_boundary.py", "def test_boundary():\n    # REQUIREMENT: DOCS-04::fixture-boundary\n    assert True\n")
        self.write("tests/test_all.py", "from test_pact import test_pact\nfrom test_boundary import test_boundary\nTESTS = [test_pact, test_boundary]\n")
        self.write("tests/crucible/test_unit.py", "import unittest\nclass FixtureTests(unittest.TestCase):\n    def test_case(self):\n        self.assertTrue(True)\n")
        self.catalog = {
            "schema_version": 1,
            "requirements": {"DOCS-04::fixture-boundary": {
                "kind": "architecture", "component_scope": ["kernel", "crucible"],
                "owner": "docs/owner.md#fixture-contract", "statement": "Fixture dependency requirement."}},
            "registered": {
                "tests/test_pact.py::test_pact": {"pact_claims": [[SIGN + "1"]], "requirements": []},
                "tests/test_boundary.py::test_boundary": {"pact_claims": [], "requirements": ["DOCS-04::fixture-boundary"]}},
            "standalone_suites": {"tests/crucible/test_unit.py::FixtureTests": {
                "methods": ["test_case"], "requirements": ["DOCS-04::fixture-boundary"]}},
        }
        self.save_catalog()
        self.git("add", "--", ".")

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        env["GIT_CONFIG_NOSYSTEM"] = "1"
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        return subprocess.run(["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args],
                              cwd=self.root, env=env, capture_output=True, check=True)

    def write(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def save_catalog(self):
        self.write(inventory.CATALOG, json.dumps(self.catalog, ensure_ascii=False, indent=2))

    def collect(self):
        with patch.object(Path, "write_text", side_effect=AssertionError("inventory write forbidden")), \
                patch.object(Path, "write_bytes", side_effect=AssertionError("inventory write forbidden")):
            return inventory.collect_inventory(self.root)

    def test_categories_and_machine_record_roundtrip(self):
        record = self.collect()
        self.assertEqual(record["summary"], {
            "registered_functions": 2, "pact_tagged_registered_proofs": 1,
            "pact_tags": 1, "pact_sections": 1, "non_pact_tagged_registered_proofs": 1,
            "mixed_proofs": 0, "architecture_only_proofs": 1,
            "standalone_suites": 1, "standalone_methods": 1})
        parsed = inventory.read_matrix_inventory(inventory.render_inventory_block(record))
        self.assertEqual(inventory.compare_matrix_inventory(parsed, record), [])
        self.assertNotIn("docs/owner.md", record["source_hashes"])
        self.assertIn("pact/root.md", record["source_hashes"])

    def test_removed_tag_and_section_cannot_change_expectations(self):
        path = "tests/test_pact.py"
        original = (self.root / path).read_text(encoding="utf-8")
        self.collect()
        self.write(path, "def test_pact():\n    assert True\n")
        with self.assertRaisesRegex(inventory.InventoryError, "observed requirement edges"):
            self.collect()
        self.write(path, original.replace(SIGN + "1 —", SIGN + "1, " + SIGN + "1.1 —"))
        self.catalog["registered"][path + "::test_pact"]["pact_claims"] = [[SIGN + "1", SIGN + "1.1"]]
        self.save_catalog()
        self.collect()
        self.write(path, original)
        with self.assertRaisesRegex(inventory.InventoryError, "observed requirement edges"):
            self.collect()

    def test_registry_alias_duplicates_and_missing_members_fail(self):
        self.collect()
        source = (self.root / inventory.REGISTRY).read_text(encoding="utf-8")
        mutations = [
            (source.replace("TESTS =", "from test_pact import test_pact as twin\nTESTS =").replace("test_pact, test_boundary", "test_pact, twin, test_boundary"), "duplicate registered identity"),
            (source.replace("test_pact, test_boundary", "test_pact"), "unclassified top-level"),
            (source + "TESTS.append(test_boundary)\n", "unsupported dynamic TESTS"),
            (source + "TESTS += [test_boundary]\n", "exactly one literal"),
            (source.replace("TESTS =", "test_pact = lambda: None\nTESTS ="), "shadowed"),
        ]
        for text, cause in mutations:
            with self.subTest(cause=cause):
                self.write(inventory.REGISTRY, text)
                with self.assertRaisesRegex(inventory.InventoryError, cause):
                    self.collect()
        self.write(inventory.REGISTRY, source)
        self.collect()

    def test_catalog_identity_omission_and_schema_duplicates_fail(self):
        self.collect()
        original = copy.deepcopy(self.catalog)
        del self.catalog["registered"]["tests/test_boundary.py::test_boundary"]
        self.save_catalog()
        with self.assertRaisesRegex(inventory.InventoryError, "registered identity set"):
            self.collect()
        self.catalog = original
        self.save_catalog()
        text = (self.root / inventory.CATALOG).read_text(encoding="utf-8")
        self.write(inventory.CATALOG, text.replace('"schema_version": 1', '"schema_version": 1, "schema_version": 1'))
        with self.assertRaisesRegex(inventory.InventoryError, "duplicate JSON key"):
            self.collect()
        self.save_catalog()
        self.catalog["extra"] = True
        self.save_catalog()
        with self.assertRaisesRegex(inventory.InventoryError, "unknown schema fields"):
            self.collect()

    def test_requirement_owner_and_pact_resolution_fail_closed(self):
        self.collect()
        original = copy.deepcopy(self.catalog)
        self.catalog["registered"]["tests/test_boundary.py::test_boundary"]["requirements"] = ["DOCS-04::unknown"]
        self.save_catalog()
        with self.assertRaisesRegex(inventory.InventoryError, "unknown requirement"):
            self.collect()
        self.catalog = original
        self.catalog["requirements"]["DOCS-04::fixture-boundary"]["owner"] = "docs/owner.md#absent"
        self.save_catalog()
        with self.assertRaisesRegex(inventory.InventoryError, "owner cannot resolve"):
            self.collect()
        self.catalog["requirements"]["DOCS-04::fixture-boundary"]["owner"] = "docs/owner.md#fixture-contract"
        self.save_catalog()
        self.write("pact/root.md", "# Section 2\n")
        with self.assertRaisesRegex(inventory.InventoryError, "Pact section cannot resolve"):
            self.collect()

    def test_mixed_proof_keeps_both_edges_without_double_registration(self):
        self.collect()
        path = "tests/test_boundary.py"
        text = (self.root / path).read_text(encoding="utf-8")
        self.write(path, text.replace("    assert True", "    # CLAIM: " + SIGN + "1 — mixed\n    assert True"))
        self.catalog["registered"][path + "::test_boundary"]["pact_claims"] = [[SIGN + "1"]]
        self.save_catalog()
        summary = self.collect()["summary"]
        self.assertEqual((summary["registered_functions"], summary["pact_tagged_registered_proofs"],
                          summary["mixed_proofs"], summary["architecture_only_proofs"]), (2, 2, 1, 0))

    def test_nested_unicode_source_uses_explicit_registry_import(self):
        self.collect()
        old = "tests/test_pact.py"
        new = "tests/nested/test_Ω.py"
        text = (self.root / old).read_text(encoding="utf-8")
        self.write(new, text)
        self.git("add", "--", new)
        self.git("rm", "--cached", "--", old)
        self.write(inventory.REGISTRY, (self.root / inventory.REGISTRY).read_text(encoding="utf-8").replace("from test_pact import", "from nested.test_Ω import"))
        self.catalog["registered"][new + "::test_pact"] = self.catalog["registered"].pop(old + "::test_pact")
        self.save_catalog()
        self.assertEqual(self.collect()["registered"][0]["identity"], new + "::test_pact")
        self.write("tests/nested/test_extra.py", "def test_extra():\n    assert True\n")
        self.git("add", "--", "tests/nested/test_extra.py")
        with self.assertRaisesRegex(inventory.InventoryError, "unclassified top-level"):
            self.collect()

    def test_fake_metadata_and_nested_comments_do_not_satisfy_edges(self):
        self.collect()
        path = "tests/test_pact.py"
        original = (self.root / path).read_text(encoding="utf-8")
        mutations = [
            ('def test_pact():\n    text = "# CLAIM: ' + SIGN + '1 — fake"\n    assert True\n', "observed requirement edges"),
            ('# CLAIM: ' + SIGN + '1 — outside\ndef test_pact():\n    assert True\n', "outside an owning"),
            ('def test_pact():\n    def inner():\n        # CLAIM: ' + SIGN + '1 — nested\n        assert True\n    assert True\n', "nested definition"),
        ]
        for text, cause in mutations:
            with self.subTest(cause=cause):
                self.write(path, text)
                with self.assertRaisesRegex(inventory.InventoryError, cause):
                    self.collect()
        self.write(path, original)
        self.collect()

    def test_standalone_inventory_omissions_and_unsupported_bases_fail(self):
        self.collect()
        path = "tests/crucible/test_unit.py"
        original = (self.root / path).read_text(encoding="utf-8")
        self.write(path, original + "    def test_extra(self):\n        self.assertTrue(True)\n")
        with self.assertRaisesRegex(inventory.InventoryError, "standalone method set"):
            self.collect()
        self.write(path, original.replace("unittest.TestCase", "SomeMixin"))
        with self.assertRaisesRegex(inventory.InventoryError, "unsupported or duplicate standalone"):
            self.collect()
        self.write(path, original + "\nclass InheritedTests(FixtureTests):\n    pass\n")
        with self.assertRaisesRegex(inventory.InventoryError, "unsupported inherited standalone"):
            self.collect()
        self.write(path, original + "\ndef load_tests(loader, tests, pattern):\n    return tests\n")
        with self.assertRaisesRegex(inventory.InventoryError, "unsupported dynamic standalone"):
            self.collect()

    def test_equal_counts_do_not_hide_changed_edges_bindings_or_order(self):
        record = self.collect()
        mutated = copy.deepcopy(record)
        mutated["registered"].reverse()
        self.assertEqual(mutated["summary"], record["summary"])
        self.assertIn("proof inventory differs: registered", inventory.compare_matrix_inventory(mutated, record))
        mutated = copy.deepcopy(record)
        mutated["source_hashes"][inventory.REGISTRY] = "0" * 64
        self.assertIn("proof inventory differs: source_hashes", inventory.compare_matrix_inventory(mutated, record))
        mutated = copy.deepcopy(record)
        mutated["registered"][0]["pact_claims"] = [[SIGN + "1.1"]]
        self.assertIn("proof inventory differs: registered", inventory.compare_matrix_inventory(mutated, record))

    def test_standard_unittest_skip_metadata_preserves_declared_inventory(self):
        self.collect()
        path = "tests/crucible/test_unit.py"
        original = (self.root / path).read_text(encoding="utf-8")
        for decorator in ('unittest.skip("fixture")', 'unittest.skipIf(True, "fixture")',
                          'unittest.skipUnless(False, "fixture")'):
            with self.subTest(decorator=decorator):
                self.write(path, original.replace("    def test_case", "    @" + decorator + "\n    def test_case"))
                self.assertEqual(self.collect()["summary"]["standalone_methods"], 1)
        self.write(path, original.replace("    def test_case", "    @arbitrary_wrapper\n    def test_case"))
        with self.assertRaisesRegex(inventory.InventoryError, "unsupported standalone method"):
            self.collect()

    def test_machine_records_reject_legacy_malformed_and_forged_totals(self):
        record = self.collect()
        block = inventory.render_inventory_block(record)
        for text in ("legacy matrix", block + "\n" + block, block.replace(inventory.BEGIN, inventory.BEGIN.replace(": 1", ": 2")),
                     block.replace('"schema_version": 1', '"schema_version": true')):
            with self.subTest(text=text[:40]):
                with self.assertRaises(inventory.InventoryError):
                    inventory.read_matrix_inventory(text)
        record["summary"]["registered_functions"] = 999
        with self.assertRaisesRegex(inventory.InventoryError, "summary differs"):
            inventory.render_inventory_block(record)

    def test_duplicate_sections_tags_and_untracked_catalog_refuse(self):
        self.collect()
        self.catalog["registered"]["tests/test_pact.py::test_pact"]["pact_claims"] = [[SIGN + "1", SIGN + "1"]]
        self.save_catalog()
        with self.assertRaisesRegex(inventory.InventoryError, "duplicate entries"):
            self.collect()
        self.catalog["registered"]["tests/test_pact.py::test_pact"]["pact_claims"] = [[SIGN + "1"], [SIGN + "1"]]
        self.save_catalog()
        with self.assertRaisesRegex(inventory.InventoryError, "duplicate Pact tag"):
            self.collect()
        self.catalog["registered"]["tests/test_pact.py::test_pact"]["pact_claims"] = [[SIGN + "1"]]
        self.save_catalog()
        self.git("rm", "--cached", "--", inventory.CATALOG)
        with self.assertRaisesRegex(inventory.InventoryError, "untracked entrypoint candidate"):
            self.collect()

    def test_inventory_import_has_no_proof_or_kernel_dependencies(self):
        code = '''
import importlib.abc, importlib, sys
class Refused(RuntimeError): pass
class Blocker(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname in {"rss", "rss_demo", "test_support", "proof_support"} or fullname.startswith(("rss.", "rss_demo.", "tests.")):
            raise Refused("blocked:" + fullname)
guard = Blocker()
sys.meta_path.insert(0, guard)
try:
    importlib.import_module("rss")
except Refused as error:
    assert str(error) == "blocked:rss"
else:
    raise AssertionError("positive control failed")
from tools.crucible import proof_inventory
assert guard in sys.meta_path
assert not any(n == "rss" or n.startswith("rss.") for n in sys.modules)
print("positive-control-and-import-ok")
'''
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
        result = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=env,
                                capture_output=True, text=True, encoding="utf-8", timeout=30)
        self.assertEqual((result.returncode, result.stdout.strip(), result.stderr),
                         (0, "positive-control-and-import-ok", ""))


if __name__ == "__main__":
    unittest.main()
