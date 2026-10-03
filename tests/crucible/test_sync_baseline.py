# ==============================================================================
# RSS v0.1.0 Kernel Runtime
# Module: Baseline Synchronizer Infrastructure Proofs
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
"""Isolated build-tool regression proof; not a kernel/Pact acceptance claim."""
from pathlib import Path as _S3aPath
import sys as _S3aSys
_S3A_ROOT = _S3aPath(__file__).resolve().parents[2]
if str(_S3A_ROOT) not in _S3aSys.path:
    _S3aSys.path.insert(0, str(_S3A_ROOT))
import tempfile
import sys
import unittest
import unittest.mock
from pathlib import Path

from tools.crucible import sync_baseline as sb


HISTORY_IDS = (
    "generator-boundary-results", "input-selection-results",
    "input-selection-inherited-baseline", "resolver-check-results",
    "claim-argument-results", "claim-argument-binding",
    "status-classification-results", "status-classification-inherited-binding",
    "reverse-output-results", "reverse-output-inherited-binding",
    "proof-support-execution", "demo-reference-execution",
)
GENERATED_BEGIN = "<!-- BEGIN GENERATED: baseline · owner sync_baseline.py · do not edit by hand -->"
GENERATED_END = "<!-- END GENERATED -->"


def guide_fixture(endings=("\n",), bom="", final_newline=True, guidance="Operational guidance."):
    """Independent expected bytes: only the current verdict changes."""
    pairs = []

    def add(old, new=None):
        pairs.append((old, old if new is None else new))

    add("# Fixture guide — café")
    add(guidance)
    add(GENERATED_BEGIN)
    add("```text")
    add("RSS v0.1.0 - 171 test functions, 1644 assertions passed, 0 failed",
        "RSS v0.1.0 - 172 test functions, 1655 assertions passed, 0 failed")
    add("```")
    add(GENERATED_END)
    for region_id in HISTORY_IDS:
        add(f"<!-- BEGIN HISTORICAL: {region_id} · owner TESTING.md · do not synchronize -->")
        add("RSS v0.1.0 - 171 test functions, 1644 assertions passed, 0 failed")
        add("Recorded 9,999 assertions, not a current baseline.")
        add(f"<!-- END HISTORICAL: {region_id} -->")
    add("Unchanged authored footer.")
    values = []
    for which in (0, 1):
        content = bom + "".join(
            pair[which] + ("" if not final_newline and index == len(pairs) - 1
                           else endings[index % len(endings)])
            for index, pair in enumerate(pairs)
        )
        values.append(content)
    return tuple(values)


class BaselineArchiveTests(unittest.TestCase):
    def test_baseline_archive_regions_preserve_authored_history(self):
        """BUILD-04: archive synchronization owns marked bodies, not dated receipts."""
        from contextlib import ExitStack, redirect_stderr, redirect_stdout
        from io import StringIO
        from unittest.mock import patch

        baseline = sb.Baseline(
            test_functions=172, assertions=1655, failures=0,
            source_modules=36, coverage_percent=87.0,
            claim_sections=60, claim_tags=172, claim_tests=172,
            coverage_modules={"oath.py": 97.3},
        )
        begin = "<!-- BEGIN GENERATED: baseline · owner sync_baseline.py · do not edit by hand -->"
        end = "<!-- END GENERATED -->"
        archives = {"CHANGELOG.md": 1, "docs/roadmap/ACCEPTANCE_HISTORY.md": 2}
        self.assertTrue(sb.GENERATED_BASELINE_BEGIN == begin and sb.GENERATED_BASELINE_END == end,
              "archive ownership uses the documented exact marker pair")
        self.assertTrue(sb.REGION_OWNED_DOCS == archives,
              "archive ownership requires one changelog and two acceptance-history regions")

        def fixture(relative, endings=("\n",), bom="", final_newline=True, orphans=False):
            # Expected text is authored independently of the production rewriters.
            pairs = []

            def add(old, new=None):
                pairs.append((old, old if new is None else new))

            def history(position):
                add(f"## Authored {position} — café")
                add("**Verified baseline:** 171 test functions, 1644 assertions, 0 failures, 86.2% coverage.")
                add("- **24 source modules**")
                add("171 claims / 171 tests / 59 Pact sections")
                add("Current synced public numbers:")
                add("- **171 / 1644 / 0**")
                add("We recorded over 9,999 assertions in this historical receipt.")

            history("before")
            add("## Current Baseline")
            add(begin)
            add("- **171 test functions / 1644 assertions / 0 failures**",
                "- **172 test functions / 1655 assertions / 0 failures**")
            add("- **86.2% statement coverage**", "- **87.0% statement coverage**")
            add("- **24 source modules**", "- **36 source modules**")
            add("- **171 claims / 171 tests / 59 Pact sections**",
                "- **172 claims / 172 tests / 60 Pact sections**")
            if orphans:
                add("We now ship over 9,997 assertions in the suite.")
            add(end)
            if archives[relative] == 2:
                history("between")
                add("## Public Doc Sync")
                add(begin)
                add("Current synced public numbers:")
                add("- **171 / 1644 / 0**", "- **172 / 1655 / 0**")
                add("- 86.2% statement coverage", "- 87.0% statement coverage")
                add("- **171 claims / 171 tests / 59 Pact sections**",
                    "- **172 claims / 172 tests / 60 Pact sections**")
                if orphans:
                    add("We now ship over 9,998 assertions in the suite.")
                add(end)
            history("after")
            before, after = [], []
            for index, (old, new) in enumerate(pairs):
                newline = endings[index % len(endings)]
                if index == len(pairs) - 1 and not final_newline:
                    newline = ""
                before.append(old + newline)
                after.append(new + newline)
            return bom + "".join(before), bom + "".join(after)

        def rejects_region(operation):
            try:
                operation()
            except sb.BaselineRegionError:
                return True
            return False

        def main_probe(root, argv):
            # Both high-level proof producers and the subprocess boundary are mocked.
            # Even a failed preflight-order regression cannot launch a real child.
            stdout, stderr = StringIO(), StringIO()
            results = {
                "parse_acceptance": baseline,
                "count_source_modules": baseline.source_modules,
                "parse_coverage": (baseline.coverage_percent, baseline.coverage_modules),
                "parse_claim_matrix_from_file": (60, 172, 172),
                "rebuild_claim_matrix": (60, 172, 172),
                "collect_inventory": {"summary": {"registered_functions": 172}},
                "compare_matrix_inventory": [],
                "read_claim_inventory": {"summary": {"pact_sections": 60, "pact_tags": 172,
                                                       "pact_tagged_registered_proofs": 172}},
                "prepare_sync_one": sb.PreparedDocument(root / "fixture", None, False,
                    {"file": "fixture", "changed": False, "status": "ok", "orphans": []}),
            }
            with ExitStack() as stack:
                stack.enter_context(patch.object(sb, "REPO_ROOT", root))
                calls = {
                    name: stack.enter_context(patch.object(sb, name, return_value=value))
                    for name, value in results.items()
                }
                calls["run_command"] = stack.enter_context(patch.object(
                    sb, "run_command", side_effect=AssertionError("unexpected command dispatch")))
                calls["subprocess.run"] = stack.enter_context(patch.object(
                    sb.subprocess, "run", side_effect=AssertionError("unexpected child process")))
                stack.enter_context(redirect_stdout(stdout))
                stack.enter_context(redirect_stderr(stderr))
                result = sb.main(argv)
            return result, calls, stdout.getvalue() + stderr.getvalue()

        formats = (
            ("LF", ("\n",), "", True),
            ("CRLF", ("\r\n",), "", True),
            ("mixed", ("\n", "\r\n"), "", True),
            ("BOM", ("\r\n", "\n"), "\ufeff", True),
            ("no final newline", ("\n", "\r\n"), "", False),
        )
        with tempfile.TemporaryDirectory(prefix="rss_baseline_regions_") as temp_root:
            root = Path(temp_root)
            (root / "docs").mkdir()
            (root / "docs" / "TESTING.md").write_bytes(guide_fixture()[0].encode("utf-8"))
            with patch.object(sb, "REPO_ROOT", root):
                for relative in archives:
                    path = root / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    for label, endings, bom, final_newline in formats:
                        original, expected = fixture(relative, endings, bom, final_newline)
                        original_bytes, expected_bytes = original.encode("utf-8"), expected.encode("utf-8")
                        path.write_bytes(original_bytes)
                        regions = sb.baseline_regions(relative, original)
                        self.assertTrue(len(regions) == archives[relative]
                              and all(begin not in original[start:stop] and end not in original[start:stop]
                                      for start, stop in regions),
                              f"{relative} {label}: parser returns only the required body spans")
                        rewritten = sb.rewrite_text(path, original, baseline)
                        self.assertTrue(rewritten == expected,
                              f"{relative} {label}: only live bodies change; authored text and delimiters survive")
                        self.assertTrue(sb.rewrite_text(path, rewritten, baseline) == rewritten,
                              f"{relative} {label}: every generated body is idempotent")
                        preview = sb.sync_one(relative, baseline, check=True)
                        self.assertTrue(preview["changed"] and preview["status"] == "stale" and preview["orphans"] == [],
                              f"{relative} {label}: check mode reports live drift without historical orphans")
                        self.assertTrue(path.read_bytes() == original_bytes,
                              f"{relative} {label}: check mode preserves every original byte")
                        written = sb.sync_one(relative, baseline, check=False)
                        self.assertTrue(written["changed"] and written["status"] == "updated" and written["orphans"] == [],
                              f"{relative} {label}: fixture write reports the live update")
                        self.assertTrue(path.read_bytes() == expected_bytes,
                              f"{relative} {label}: actual write preserves authored UTF-8 and newline bytes")
                        current = sb.sync_one(relative, baseline, check=True)
                        self.assertTrue(not current["changed"] and current["status"] == "ok" and current["orphans"] == []
                              and path.read_bytes() == expected_bytes,
                              f"{relative} {label}: written archive checks clean without further byte changes")

                for relative in archives:
                    original, expected = fixture(relative, ("\r\n", "\n"), "\ufeff", False, orphans=True)
                    path = root / relative
                    path.write_bytes(original.encode("utf-8"))
                    found = sb.sync_one(relative, baseline, check=True)
                    expected_orphans = [
                        f"{relative}:{line_no}: {line}"
                        for line_no, line in enumerate(expected.splitlines(), 1)
                        if "over 9,997 assertions" in line or "over 9,998 assertions" in line
                    ]
                    self.assertTrue(len(expected_orphans) == archives[relative] and found["orphans"] == expected_orphans,
                          f"{relative}: unknown live phrases report original document lines in every region")
                    self.assertTrue(path.read_bytes() == original.encode("utf-8"),
                          f"{relative}: orphan-bearing check leaves the archive byte-identical")

                relative = "docs/roadmap/ACCEPTANCE_HISTORY.md"
                original, expected = fixture(relative, orphans=True)
                authored_breaks = "".join(
                    "Historical separator" + separator
                    for separator in ("\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029")
                )
                for position in ("before", "between"):
                    heading = f"## Authored {position} — café"
                    original = original.replace(heading, authored_breaks + heading)
                    expected = expected.replace(heading, authored_breaks + heading)
                path = root / relative
                original_bytes = original.encode("utf-8")
                path.write_bytes(original_bytes)
                found = sb.sync_one(relative, baseline, check=True)
                expected_orphans = [
                    f"{relative}:{line_no}: {line}"
                    for line_no, line in enumerate(expected.splitlines(), 1)
                    if "over 9,997 assertions" in line or "over 9,998 assertions" in line
                ]
                self.assertEqual(found["orphans"], expected_orphans,
                                 "all authored splitlines separators preserve full-document orphan line numbers")
                self.assertEqual(path.read_bytes(), original_bytes,
                                 "Unicode separator diagnostics leave authored archive bytes unchanged")

                ordinary = (
                    ("README.md",
                     "**Verified baseline:** 171 test functions, 1644 assertions, 0 failures, 86.2% coverage.\n",
                     "**Verified baseline:** 172 test functions, 1655 assertions, 0 failures, 87.0% coverage.\n"),
                    ("docs/roadmap/COVERAGE_TRACKER.md", "oath.py   10.0%\nTOTAL     20.0%\n",
                     "oath.py   97.3%\nTOTAL     87.0%\n"),
                    ("docs/index.html",
                     '<dt>171</dt><dd>test functions</dd><dt>1644</dt><dd>assertions</dd>'
                     '<dt>86.2%</dt><dd>statement coverage</dd><a href="claim_matrix.html">proof</a>\n',
                     '<dt>172</dt><dd>test functions</dd><dt>1655</dt><dd>assertions</dd>'
                     '<dt>87.0%</dt><dd>statement coverage</dd><a href="claim_matrix.md">proof</a>\n'),
                )
                for relative, original, expected in ordinary:
                    self.assertTrue(sb.rewrite_text(root / relative, original, baseline) == expected,
                          f"{relative}: existing unmarked handler remains compatible")

            for relative, count in archives.items():
                block = begin + "\nbody\n" + end + "\n"
                valid = block * count
                invalid = (
                    ("absent", "authored history only\n"),
                    ("missing begin", valid.replace(begin, "", 1)),
                    ("missing end", valid.replace(end, "", 1)),
                    ("reversed", end + "\nbody\n" + begin + "\n" + block * (count - 1)),
                    ("nested", valid.replace(begin, begin + "\n" + begin, 1)),
                    ("extra region", valid + block),
                    ("unknown owner", valid.replace("owner sync_baseline.py", "owner another_tool.py", 1)),
                    ("extra unknown owner", valid + block.replace("owner sync_baseline.py", "owner another_tool.py")),
                    ("malformed begin", valid.replace("BEGIN GENERATED:", "BEGIN GENERATED :", 1)),
                    ("malformed end", valid.replace(end, "<!-- END GENERATED --", 1)),
                    ("inline begin", valid.replace(begin, "authored " + begin, 1)),
                    ("inline end", valid.replace(end, end + " authored", 1)),
                    ("empty", valid.replace("\nbody\n", "\n", 1)),
                    ("whitespace only", valid.replace("\nbody\n", "\n \t\n", 1)),
                )
                for label, malformed in invalid:
                    self.assertTrue(rejects_region(lambda: sb.baseline_regions(relative, malformed)),
                          f"{relative}: {label} marker layout is rejected")
                    with patch.object(sb, "REPO_ROOT", root):
                        self.assertTrue(rejects_region(lambda: sb.rewrite_text(root / relative, malformed, baseline)),
                              f"{relative}: {label} cannot reach an archive rewrite")

                bad_archives = [(label, value.encode("utf-8")) for label, value in invalid]
                bad_archives += [("missing file", None), ("invalid UTF-8", valid.encode("utf-8") + b"\xff")]
                for label, bad_bytes in bad_archives:
                    for argv in ([], ["--check"]):
                        for other in archives:
                            (root / other).write_bytes(fixture(other)[0].encode("utf-8"))
                        path = root / relative
                        if bad_bytes is None:
                            path.unlink()
                        else:
                            path.write_bytes(bad_bytes)
                        (root / "README.md").write_bytes(ordinary[0][1].encode("utf-8"))
                        before = {p.relative_to(root).as_posix(): p.read_bytes()
                                  for p in root.rglob("*") if p.is_file()}
                        result, calls, output = main_probe(root, argv)
                        mode = "check" if argv else "write"
                        self.assertTrue(result == 2, f"{relative} {label} {mode}: main fails closed with exit 2")
                        self.assertTrue(not any(call.called for call in calls.values()),
                              f"{relative} {label} {mode}: preflight runs before all proof, count, sync, and child calls")
                        self.assertTrue(relative in output,
                              f"{relative} {label} {mode}: captured diagnostics identify the invalid archive")
                        after = {p.relative_to(root).as_posix(): p.read_bytes()
                                 for p in root.rglob("*") if p.is_file()}
                        self.assertTrue(after == before,
                              f"{relative} {label} {mode}: no archive or ordinary document is written")

            for relative in archives:
                (root / relative).write_bytes(fixture(relative)[0].encode("utf-8"))
            for argv in ([], ["--check"]):
                result, calls, _output = main_probe(root, argv)
                claim_reader = "read_claim_inventory" if argv else "rebuild_claim_matrix"
                self.assertTrue(result == 0 and calls["parse_acceptance"].called and calls["count_source_modules"].called
                      and calls["parse_coverage"].called and calls[claim_reader].called and calls["prepare_sync_one"].called,
                      "valid ownership preflight permits the expected mocked main pipeline")
                self.assertTrue(not calls["run_command"].called and not calls["subprocess.run"].called,
                      "valid mocked pipeline launches no real command or subprocess")


    def test_atomic_archive_write_failures_preserve_original_bytes(self):
        from unittest.mock import patch

        baseline = sb.Baseline(test_functions=172, assertions=1655, failures=0)
        with tempfile.TemporaryDirectory(prefix="rss_baseline_write_failure_") as temp_root:
            root = Path(temp_root)
            with patch.object(sb, "REPO_ROOT", root):
                for relative, count in sb.REGION_OWNED_DOCS.items():
                    path = root / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    block = (
                        sb.GENERATED_BASELINE_BEGIN + "\r\n"
                        "- **171 test functions / 1644 assertions / 0 failures**\n"
                        + sb.GENERATED_BASELINE_END + "\r\n"
                    )
                    original = ("\ufeffAuthored café\n" + block * count + "Historical receipt without final newline").encode("utf-8")
                    for failure in ("fsync", "replace"):
                        with self.subTest(archive=relative, failure=failure):
                            path.write_bytes(original)
                            before = {p.relative_to(root).as_posix(): p.read_bytes()
                                      for p in root.rglob("*") if p.is_file()}
                            with patch.object(sb.os, failure, side_effect=OSError("injected write failure")) as failed_call:
                                with self.assertRaises(OSError):
                                    sb.sync_one(relative, baseline, check=False)
                            self.assertEqual(failed_call.call_count, 1)
                            self.assertEqual(path.read_bytes(), original,
                                             "write failure must leave authored history and original live bytes intact")
                            after = {p.relative_to(root).as_posix(): p.read_bytes()
                                     for p in root.rglob("*") if p.is_file()}
                            self.assertEqual(after, before,
                                             "owned replacement temporary is removed without touching any other file")


class MixedCurrentBaselineTests(unittest.TestCase):
    def setUp(self):
        self.baseline = sb.Baseline(172, 1655, 0, source_modules=25, coverage_percent=87.0,
                                   claim_sections=60, claim_tags=171, claim_tests=171)

    def seed(self, root, guide=None):
        for relative, count in {"CHANGELOG.md": 1, "docs/roadmap/ACCEPTANCE_HISTORY.md": 2}.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text((GENERATED_BEGIN + "\n- **171 test functions / 1644 assertions / 0 failures**\n"
                             + GENERATED_END + "\n") * count, encoding="utf-8")
        path = root / "docs" / "TESTING.md"
        path.write_bytes((guide if guide is not None else guide_fixture()[0]).encode("utf-8"))
        (root / "README.md").write_bytes(b"- **171 test functions / 1644 assertions / 0 failures**\n")
        (root / "preserved.bin").write_bytes(b"unrelated sentinel\x00")

    def inventory(self):
        # Main-pipeline tests mock static discovery and compare; the independent
        # inventory suite owns schema/parser tests. Distinct counts are deliberate.
        return {"summary": {
            "registered_functions": 172, "pact_tagged_registered_proofs": 171,
            "pact_tags": 171, "pact_sections": 60,
            "non_pact_tagged_registered_proofs": 1, "mixed_proofs": 0,
            "architecture_only_proofs": 1, "standalone_suites": 1,
            "standalone_methods": 5,
        }, "registered": ["tests/test_fixture.py::test_owned"], "source_hashes": {"fixture": "bound"}}

    def invoke(self, root, args=(), *, record=None, inventory_error=None,
               rebuild_error=None, acceptance=None, collected=None):
        from contextlib import ExitStack, redirect_stderr, redirect_stdout
        from copy import deepcopy
        from io import StringIO
        from unittest.mock import patch
        inventory = self.inventory()
        out, err = StringIO(), StringIO()
        with ExitStack() as stack:
            stack.enter_context(patch.object(sb, "REPO_ROOT", root))
            stack.enter_context(patch.object(sb, "CURRENT_DOCS", ["README.md", "docs/TESTING.md"]))
            calls = {}
            mocks = {
                "collect_inventory": deepcopy(inventory),
                "parse_acceptance": acceptance or sb.Baseline(172, 1655, 0),
                "count_source_modules": 25,
                "parse_coverage": (87.0, {}),
                "rebuild_claim_matrix": (60, 171, 171),
                "read_claim_inventory": deepcopy(record if record is not None else inventory),
            }
            for name, value in mocks.items():
                calls[name] = stack.enter_context(patch.object(sb, name, return_value=value))
            if inventory_error is not None:
                calls["collect_inventory"].side_effect = inventory_error
            elif collected is not None:
                calls["collect_inventory"].side_effect = collected
            if rebuild_error is not None:
                calls["rebuild_claim_matrix"].side_effect = rebuild_error
            calls["compare"] = stack.enter_context(patch.object(sb, "compare_matrix_inventory",
                side_effect=lambda left, right: [] if left == right else ["fixture identity or binding mismatch"]))
            calls["publish"] = stack.enter_context(patch.object(sb, "publish_prepared", wraps=sb.publish_prepared))
            calls["command"] = stack.enter_context(patch.object(sb, "run_command",
                side_effect=AssertionError("unexpected command dispatch")))
            calls["child"] = stack.enter_context(patch.object(sb.subprocess, "run",
                side_effect=AssertionError("unexpected child dispatch")))
            stack.enter_context(redirect_stdout(out))
            stack.enter_context(redirect_stderr(err))
            code = sb.main(list(args))
        calls["command"].assert_not_called()
        calls["child"].assert_not_called()
        return code, calls, out.getvalue(), err.getvalue()

    def files(self, root):
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    def test_mixed_current_rewrites_only_generated_and_preserves_history_bytes(self):
        from unittest.mock import patch
        self.assertEqual(tuple(sb.TESTING_HISTORICAL_IDS), HISTORY_IDS)
        formats = (("LF", ("\n",), "", True), ("CRLF", ("\r\n",), "", True),
                   ("mixed BOM", ("\n", "\r\n"), "\ufeff", False))
        with tempfile.TemporaryDirectory(prefix="rss_testing_ownership_") as directory:
            root = Path(directory)
            self.seed(root)
            path = root / "docs/TESTING.md"
            with patch.object(sb, "REPO_ROOT", root):
                for label, endings, bom, final in formats:
                    with self.subTest(format=label):
                        original, expected = guide_fixture(endings, bom, final)
                        path.write_bytes(original.encode("utf-8"))
                        spans = sb.testing_regions(original)
                        self.assertEqual(len(spans.generated), 1)
                        self.assertEqual(len(spans.historical), 12)
                        result = sb.sync_one("docs/TESTING.md", self.baseline, True)
                        self.assertEqual(result["status"], "stale")
                        self.assertEqual(result["orphans"], [])
                        self.assertEqual(path.read_bytes(), original.encode("utf-8"))
                        result = sb.sync_one("docs/TESTING.md", self.baseline, False)
                        self.assertEqual(result["status"], "updated")
                        self.assertEqual(path.read_bytes(), expected.encode("utf-8"))
                        current = sb.sync_one("docs/TESTING.md", self.baseline, True)
                        self.assertEqual(current["status"], "ok")
                        self.assertEqual(current["orphans"], [])
                        self.assertEqual(sb.rewrite_text(path, expected, self.baseline), expected)

    def test_guidance_orphans_keep_full_document_lines_and_block_single_write(self):
        from unittest.mock import patch
        breaks = "\v\f\x1c\x1d\x1e\x85\u2028\u2029"
        guidance = "Authored separators:" + breaks + "Still current: over 9,997 assertions."
        original, _expected = guide_fixture(guidance=guidance)
        expected_line = next(i for i, line in enumerate(original.splitlines(), 1) if "9,997" in line)
        with tempfile.TemporaryDirectory(prefix="rss_testing_orphan_") as directory:
            root = Path(directory)
            self.seed(root, original)
            before = self.files(root)
            with patch.object(sb, "REPO_ROOT", root):
                for check in (True, False):
                    result = sb.sync_one("docs/TESTING.md", self.baseline, check)
                    self.assertEqual(result["orphans"], [
                        f"docs/TESTING.md:{expected_line}: Still current: over 9,997 assertions."])
                    self.assertEqual(self.files(root), before)
                valid, _expected = guide_fixture(guidance="Current measured 1655 assertions.")
                path = root / "docs/TESTING.md"
                path.write_bytes(valid.encode("utf-8"))
                self.assertEqual(sb.sync_one("docs/TESTING.md", self.baseline, True)["orphans"], [])
                changed = sb.Baseline(172, 1660, 0)
                result = sb.sync_one("docs/TESTING.md", changed, False)
                self.assertTrue(any("Current measured 1655 assertions" in line for line in result["orphans"]))
                self.assertEqual(path.read_bytes(), valid.encode("utf-8"))

    def invalid_guides(self):
        original = guide_fixture()[0]
        first = f"<!-- BEGIN HISTORICAL: {HISTORY_IDS[0]} · owner TESTING.md · do not synchronize -->"
        ending = f"<!-- END HISTORICAL: {HISTORY_IDS[0]} -->"
        start = original.index(first)
        end = original.index(ending) + len(ending)
        historical_block = original[start:end]
        return (
            ("missing", original.replace(historical_block, "")),
            ("duplicate", original + "\n" + historical_block),
            ("unknown", original.replace(HISTORY_IDS[0], "unknown-evidence")),
            ("mismatched", original.replace(ending, f"<!-- END HISTORICAL: {HISTORY_IDS[1]} -->", 1)),
            ("nested", original.replace(first, first + "\n" + GENERATED_BEGIN, 1)),
            ("wrong owner", original.replace("owner TESTING.md", "owner other.md", 1)),
            ("indented", original.replace(first, " " + first, 1)),
            ("inline", original.replace(first, "text " + first, 1)),
            ("empty", original.replace(historical_block, first + "\n \t\n" + ending)),
            ("duplicate generated", original + "\n" + GENERATED_BEGIN + "\nbody\n" + GENERATED_END),
            ("unterminated fence", original + "\n```text\n"),
            ("hidden missing marker", original.replace(first, "```text\n" + first, 1)),
            ("missing generated end", original.replace(GENERATED_END, "", 1)),
            ("malformed generated", original.replace(GENERATED_BEGIN, GENERATED_BEGIN.replace("GENERATED:", "GENERATED :"), 1)),
            ("inline end", original.replace(ending, ending + " suffix", 1)),
        )

    def test_testing_marker_grammar_and_fenced_examples(self):
        original = guide_fixture()[0]
        example = "~~~text\n" + GENERATED_BEGIN + "\nexample\n" + GENERATED_END + "\n~~~\n"
        example += "````text\n<!-- BEGIN HISTORICAL: unknown · owner TESTING.md · do not synchronize -->\n```\n````\n"
        self.assertEqual(len(sb.testing_regions(example + original).historical), 12)
        for label, text in self.invalid_guides():
            with self.subTest(case=label), self.assertRaisesRegex(sb.BaselineRegionError, "docs/TESTING.md"):
                sb.testing_regions(text)

    def test_invalid_testing_preflight_blocks_all_effects(self):
        valid = guide_fixture()[0]
        cases = (("absent file", None), ("invalid UTF-8", valid.encode("utf-8") + b"\xff")) + tuple(
            (label, text.encode("utf-8")) for label, text in self.invalid_guides())
        with tempfile.TemporaryDirectory(prefix="rss_testing_preflight_") as directory:
            root = Path(directory)
            for label, case in cases:
                for args in ((), ("--check",)):
                    self.seed(root)
                    path = root / "docs/TESTING.md"
                    if case is None:
                        path.unlink()
                    else:
                        path.write_bytes(case)
                    before = self.files(root)
                    code, calls, _out, err = self.invoke(root, args)
                    self.assertEqual(code, 2, (label, args))
                    self.assertIn("docs/TESTING.md", err)
                    for call in calls.values():
                        call.assert_not_called()
                    self.assertEqual(self.files(root), before)

    def test_preparation_orphan_blocks_all_current_document_publication(self):
        original, _expected = guide_fixture(guidance="We now promise 9,997 assertions.")
        with tempfile.TemporaryDirectory(prefix="rss_testing_barrier_") as directory:
            root = Path(directory)
            self.seed(root, original)
            before = self.files(root)
            for args in ((), ("--check",)):
                code, calls, out, _err = self.invoke(root, args)
                self.assertEqual(code, 1)
                self.assertIn("9,997 assertions", out)
                calls["publish"].assert_not_called()
                calls["parse_acceptance"].assert_called_once()
                self.assertEqual(self.files(root), before)
            self.seed(root)
            code, calls, _out, err = self.invoke(root)
            self.assertEqual((code, err), (0, ""))
            self.assertEqual(calls["publish"].call_count, 2)
            self.assertIn(b"172 test functions / 1655 assertions", (root / "README.md").read_bytes())
            self.assertEqual((root / "docs/TESTING.md").read_bytes(), guide_fixture()[1].encode("utf-8"))
            code, _calls, _out, err = self.invoke(root, ("--check",))
            self.assertEqual((code, err), (0, ""))

    def test_accounting_compares_identity_and_execution_in_both_modes(self):
        from copy import deepcopy
        with tempfile.TemporaryDirectory(prefix="rss_sync_accounting_") as directory:
            root = Path(directory)
            self.seed(root)
            code, _calls, _out, err = self.invoke(root)
            self.assertEqual((code, err), (0, ""))
            # 171 Pact-tagged proofs and 172 registrations is the valid control.
            before = self.files(root)
            changed = deepcopy(self.inventory())
            changed["registered"] = ["tests/test_fixture.py::test_substituted"]
            for args in ((), ("--check",)):
                code, calls, _out, err = self.invoke(root, args, record=changed)
                self.assertEqual(code, 1)
                self.assertIn("claim matrix inventory is stale", err)
                calls["publish"].assert_not_called()
                self.assertEqual(self.files(root), before)
                code, calls, _out, err = self.invoke(root, args, acceptance=sb.Baseline(171, 1655, 0))
                self.assertEqual(code, 1)
                self.assertIn("executed acceptance function count", err)
                calls["parse_coverage"].assert_not_called()
                calls["publish"].assert_not_called()
                changed_binding = deepcopy(self.inventory())
                changed_binding["source_hashes"]["fixture"] = "changed"
                code, calls, _out, err = self.invoke(root, args,
                    collected=[self.inventory(), changed_binding])
                self.assertEqual(code, 1)
                self.assertIn("changed during measurement", err)
                calls["rebuild_claim_matrix"].assert_not_called()
                calls["publish"].assert_not_called()
                self.assertEqual(self.files(root), before)

    def test_static_inventory_failure_precedes_proof_dispatch(self):
        with tempfile.TemporaryDirectory(prefix="rss_sync_inventory_refusal_") as directory:
            root = Path(directory)
            self.seed(root)
            before = self.files(root)
            for args in ((), ("--check",), ("--no-claim",)):
                code, calls, _out, err = self.invoke(root, args,
                    inventory_error=sb.InventoryError("missing reviewed requirement"))
                self.assertEqual(code, 1)
                self.assertIn("missing reviewed requirement", err)
                calls["parse_acceptance"].assert_not_called()
                calls["parse_coverage"].assert_not_called()
                calls["rebuild_claim_matrix"].assert_not_called()
                calls["publish"].assert_not_called()
                self.assertEqual(self.files(root), before)

    def test_failed_matrix_rebuild_never_uses_old_file_or_stdout_summary(self):
        import subprocess
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(prefix="rss_sync_matrix_refusal_") as directory:
            root = Path(directory)
            self.seed(root)
            script = root / "tools/crucible/build_claim_matrix.py"
            script.parent.mkdir(parents=True)
            script.write_text("# fixture entrypoint", encoding="utf-8")
            matrix = root / "docs/claim_matrix.md"
            matrix.write_text("60 distinct Pact sections referenced across 171 claim tags on 171 test functions", encoding="utf-8")
            old = matrix.read_bytes()
            with patch.object(sb, "REPO_ROOT", root), \
                    patch.object(sb, "run_command", return_value=subprocess.CompletedProcess([], 1, "60 sections, 171 claims, 171 tests", "injected refusal")), \
                    patch.object(sb, "parse_claim_matrix_from_file", side_effect=AssertionError("fallback forbidden")) as parsed:
                with self.assertRaisesRegex(sb.InventoryError, "rebuild failed"):
                    sb.rebuild_claim_matrix()
                parsed.assert_not_called()
                script.unlink()
                with self.assertRaisesRegex(sb.InventoryError, "missing; no matrix fallback"):
                    sb.rebuild_claim_matrix()
                parsed.assert_not_called()
            self.assertEqual(matrix.read_bytes(), old)
            with patch.object(sb, "REPO_ROOT", root):
                with self.assertRaises(sb.InventoryError):
                    sb.parse_claim_matrix_from_file()
            before = self.files(root)
            code, calls, _out, err = self.invoke(root, rebuild_error=sb.InventoryError("generator failed"))
            self.assertEqual(code, 1)
            self.assertIn("generator failed", err)
            calls["read_claim_inventory"].assert_not_called()
            calls["publish"].assert_not_called()
            self.assertEqual(self.files(root), before)

    def test_generated_region_orphans_are_not_exempt(self):
        from unittest.mock import patch
        original = guide_fixture()[0].replace("```text\n", "We now ship 9,997 assertions.\n```text\n", 1)
        with tempfile.TemporaryDirectory(prefix="rss_sync_current_orphan_") as directory:
            root = Path(directory)
            self.seed(root, original)
            before = self.files(root)
            with patch.object(sb, "REPO_ROOT", root):
                result = sb.sync_one("docs/TESTING.md", self.baseline, False)
            self.assertEqual(result["status"], "blocked")
            self.assertEqual(len(result["orphans"]), 1)
            self.assertIn("9,997 assertions", result["orphans"][0])
            self.assertEqual(self.files(root), before)

    def test_testing_owned_write_failures_preserve_original_bytes(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(prefix="rss_sync_guide_write_failure_") as directory:
            root = Path(directory)
            self.seed(root, guide_fixture(("\r\n", "\n"), "\ufeff", False)[0])
            before = self.files(root)
            with patch.object(sb, "REPO_ROOT", root):
                for operation in ("fsync", "replace"):
                    with self.subTest(operation=operation), \
                            patch.object(sb.os, operation, side_effect=OSError("publication failed")) as failing:
                        with self.assertRaisesRegex(OSError, "publication failed"):
                            sb.sync_one("docs/TESTING.md", self.baseline, False)
                        self.assertEqual(failing.call_count, 1)
                        self.assertEqual(self.files(root), before)


class AcceptanceOutcomeTests(unittest.TestCase):
    """BUILD-03: outcome integrity before owner work, not child confinement."""

    VERDICT = "RSS v0.1.0 - 172 test functions, 1655 assertions passed, 0 failed"

    def seed(self, root):
        MixedCurrentBaselineTests().seed(root)
        (root / "docs/claim_matrix.md").write_bytes(b"matrix sentinel\x00")
        (root / "tests").mkdir(exist_ok=True)

    def invoke(self, root, args=(), result=None):
        from contextlib import ExitStack, redirect_stderr, redirect_stdout
        from io import StringIO
        from unittest.mock import patch
        inventory = MixedCurrentBaselineTests().inventory()
        calls, children = [], []
        original_command = sb.run_command
        original_prepare, original_publish = sb.prepare_sync_one, sb.publish_prepared

        def observe(name, value):
            def call(*args, **kwargs):
                calls.append(name)
                return value(*args, **kwargs) if callable(value) else value
            return call

        def command(args):
            calls.append("acceptance")
            if isinstance(result, OSError):
                raise result
            child = original_command(args) if result is None else result
            children.append({"args": args, "returncode": child.returncode,
                             "stdout": child.stdout, "stderr": child.stderr})
            return child

        out, err = StringIO(), StringIO()
        with ExitStack() as stack:
            stack.enter_context(patch.object(sb, "REPO_ROOT", root))
            stack.enter_context(patch.object(sb, "CURRENT_DOCS", ["README.md", "docs/TESTING.md"]))
            for name, value in {
                "collect_inventory": observe("inventory", inventory),
                "run_command": command,
                "count_source_modules": observe("modules", 25),
                "parse_coverage": observe("coverage", (87.0, {})),
                "rebuild_claim_matrix": observe("matrix-write", (60, 171, 171)),
                "read_claim_inventory": observe("matrix-read", inventory),
                "compare_matrix_inventory": lambda left, right: [] if left == right else ["fixture mismatch"],
                "prepare_sync_one": observe("prepare", original_prepare),
                "publish_prepared": observe("publish", original_publish),
            }.items():
                stack.enter_context(patch.object(sb, name, side_effect=value))
            stack.enter_context(redirect_stdout(out)); stack.enter_context(redirect_stderr(err))
            code = sb.main(list(args))
        return code, calls, out.getvalue(), err.getvalue(), children

    def run_fixture_child(self, root, args):
        """Observed main route: real preflight/acceptance child, explicit owner stubs."""
        import json
        import subprocess
        import sys
        source = Path(__file__).resolve()
        program = root / "sync_observer.py"
        program.write_text(
            "import importlib.util,json,pathlib,sys\n"
            "import importlib.abc\n"
            "class RefuseKernel(importlib.abc.MetaPathFinder):\n"
            " def find_spec(self, fullname, path=None, target=None):\n"
            "  if fullname.split('.')[0] in {'rss','rss_demo','examples'}:\n"
            "   raise RuntimeError('unexpected Kernel import: '+fullname)\n"
            "sys.meta_path.insert(0, RefuseKernel())\n"
            f"spec=importlib.util.spec_from_file_location('e1_fixture_suite', {str(source)!r})\n"
            "module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)\n"
            f"root=pathlib.Path({str(root)!r})\n"
            f"code,calls,out,err,children=module.AcceptanceOutcomeTests().invoke(root,{list(args)!r})\n"
            "(root/'observation.json').write_text(json.dumps({'code':code,'calls':calls,"
            "'children':children,'executable':sys.executable,'version':sys.version,"
            "'source':module.sb.__file__}),encoding='utf-8')\n"
            "sys.stdout.write(out);sys.stderr.write(err);raise SystemExit(code)\n",
            encoding="utf-8")
        # Test watchdog only; production run_command still has no deadline.
        result = subprocess.run([sys.executable, "-B", str(program)], cwd=root,
                                capture_output=True, text=True, encoding="utf-8", timeout=30)
        observation = json.loads((root / "observation.json").read_text(encoding="utf-8"))
        return result, observation

    def test_acceptance_evidence_requires_successful_child_and_single_stdout_verdict(self):
        import subprocess
        from unittest.mock import patch
        clean = self.VERDICT
        for stdout in (clean, clean + "\n", "café Ω\r\n" + clean + "\r\nlog\r\n",
                       clean + ", 0 ERRORS\n"):
            with self.subTest(positive=stdout), patch.object(sb, "run_command", return_value=
                    subprocess.CompletedProcess([], 0, stdout, "diagnostic only\n")):
                baseline = sb.parse_acceptance()
                self.assertEqual((baseline.test_functions, baseline.assertions, baseline.failures), (172, 1655, 0))
        cases = (
            (1, clean, "", "acceptance child exited 1"),
            (23, clean, "", "acceptance child exited 23"),
            (1, clean + ", 1 ERRORS", "", "acceptance child exited 1"),
            (0, clean + ", 1 ERRORS", "", "reports failures or ERRORS"),
            (0, clean.replace("0 failed", "1 failed"), "", "reports failures or ERRORS"),
            (0, "", "", "found 0"),
            (0, "", clean, "found 0"),
            (0, "quoted: " + clean, "", "found 0"),
            (0, clean + " trailing", "", "malformed"),
            (0, clean.removesuffix(" failed"), "", "malformed"),
            (0, clean + "\n" + clean, "", "found 2"),
            (0, clean + "\nRSS v0.1.0 - broken test functions", "", "found 2"),
        )
        for code, stdout, stderr, cause in cases:
            with self.subTest(code=code, stdout=stdout, stderr=stderr), \
                    patch.object(sb, "run_command", return_value=subprocess.CompletedProcess([], code, stdout, stderr)):
                with self.assertRaises(sb.AcceptanceEvidenceError) as raised:
                    sb.parse_acceptance()
                self.assertIn(cause, str(raised.exception))
                self.assertEqual(raised.exception.child_exit, code)
        with patch.object(sb, "run_command", side_effect=OSError("owned launch refusal")):
            with self.assertRaisesRegex(sb.AcceptanceEvidenceError, "launch/read failed.*owned launch refusal") as raised:
                sb.parse_acceptance()
            self.assertIsNone(raised.exception.child_exit)
            self.assertIsInstance(raised.exception.__cause__, OSError)

    def test_acceptance_failure_blocks_downstream_and_publication(self):
        import itertools
        import json
        import subprocess
        outcomes = (
            subprocess.CompletedProcess([], 1, self.VERDICT, "fixture error\n"),
            subprocess.CompletedProcess([], 0, self.VERDICT + ", 1 ERRORS", ""),
            subprocess.CompletedProcess([], 0, "", self.VERDICT),
            subprocess.CompletedProcess([], 0, self.VERDICT + "\n" + self.VERDICT, ""),
            OSError("owned launch refusal"),
        )
        with tempfile.TemporaryDirectory(prefix="rss_e1_barrier_") as directory:
            root = Path(directory)
            for flags in itertools.product((False, True), repeat=4):
                args = [flag for enabled, flag in zip(flags, ("--check", "--require-clean", "--no-cov", "--no-claim")) if enabled]
                for absent in (False, True):
                    for outcome in outcomes:
                        with self.subTest(args=args, absent=absent, outcome=repr(outcome)):
                            self.seed(root)
                            if absent:
                                (root / "README.md").unlink(); (root / "docs/claim_matrix.md").unlink()
                            before = MixedCurrentBaselineTests().files(root)
                            code, calls, out, err, _children = self.invoke(root, args + ["--json"], outcome)
                            self.assertEqual(code, 2, (calls, out, err))
                            self.assertEqual(calls, ["inventory", "acceptance"])
                            self.assertEqual(MixedCurrentBaselineTests().files(root), before)
                            payload = json.loads(out[out.index("{"):])
                            self.assertIsNone(payload["baseline"])
                            self.assertEqual(payload["results"], [])
                            self.assertIsNone(payload["stale_or_changed"])
                            self.assertEqual(payload["proof_inventory"], MixedCurrentBaselineTests().inventory())
                            self.assertEqual(payload["check"], flags[0])
                            self.assertEqual(payload["claim_matrix_skipped"], flags[3])
                            self.assertEqual(payload["acceptance_error"]["child_exit"],
                                             None if isinstance(outcome, OSError) else outcome.returncode)
                            self.assertIn("sync_baseline: " + payload["acceptance_error"]["reason"], err)
                            self.assertNotIn("RESULT:", out)
                            self.assertNotIn("Traceback", err)

    def test_acceptance_success_preserves_sync_modes(self):
        import itertools
        import subprocess
        from unittest.mock import patch
        result = subprocess.CompletedProcess([], 0, self.VERDICT, "")
        with tempfile.TemporaryDirectory(prefix="rss_e1_success_") as directory:
            root = Path(directory)
            for flags in itertools.product((False, True), repeat=4):
                args = [flag for enabled, flag in zip(flags, ("--check", "--require-clean", "--no-cov", "--no-claim")) if enabled]
                for absent in (False, True):
                    self.seed(root)
                    if absent:
                        (root / "README.md").unlink()
                    before = MixedCurrentBaselineTests().files(root)
                    code, calls, _out, err, _children = self.invoke(root, args, result)
                    self.assertEqual((code, err), (1 if flags[0] else 0, ""), (args, calls))
                    self.assertEqual(calls[:3], ["inventory", "acceptance", "modules"])
                    self.assertEqual("coverage" in calls, not flags[2])
                    self.assertEqual("matrix-write" in calls, not flags[0] and not flags[3])
                    self.assertEqual("matrix-read" in calls, not flags[3])
                    self.assertEqual(calls.count("prepare"), 2)
                    if flags[0]:
                        self.assertNotIn("publish", calls)
                        self.assertEqual(MixedCurrentBaselineTests().files(root), before)
                    else:
                        self.assertEqual(calls.count("publish"), 2)
                        if absent:
                            self.assertFalse((root / "README.md").exists())
                        else:
                            self.assertIn(b"172 test functions", (root / "README.md").read_bytes())
                        current, current_calls, _out, err, _children = self.invoke(root, args + ["--check"], result)
                        self.assertEqual((current, err), (0, ""))
                        self.assertNotIn("publish", current_calls)
            wrong = subprocess.CompletedProcess([], 0, self.VERDICT.replace("172 test", "173 test"), "")
            code, calls, _out, err, _children = self.invoke(root, (), wrong)
            self.assertEqual(code, 1)
            self.assertEqual(calls, ["inventory", "acceptance"])
            self.assertIn("executed acceptance function count", err)
            with patch.object(sb, "run_command", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    sb.parse_acceptance()

    def test_acceptance_cli_failure_preserves_owned_outputs(self):
        import json
        repo = Path(__file__).resolve().parents[2]
        cases = ((1, self.VERDICT, "", "acceptance child exited 1"),
                 (0, self.VERDICT + ", 1 ERRORS", "", "reports failures or ERRORS"),
                 (0, "", self.VERDICT, "found 0"),
                 (0, self.VERDICT + "\n" + self.VERDICT, "", "found 2"))
        with tempfile.TemporaryDirectory(prefix="rss_e1_child_Ω_") as directory:
            root = Path(directory).resolve()
            self.assertFalse(root.is_relative_to(repo))
            for check in (False, True):
                for child_exit, stdout, stderr, cause in cases:
                    with self.subTest(check=check, child_exit=child_exit, cause=cause):
                        self.seed(root)
                        script = root / "tests/test_all.py"
                        script.write_text(f"import sys\nsys.stdout.write({stdout!r})\nsys.stderr.write({stderr!r})\nraise SystemExit({child_exit})\n", encoding="utf-8")
                        sentinels = {n: (root / n).read_bytes() for n in ("README.md", "docs/TESTING.md", "docs/claim_matrix.md", "preserved.bin")}
                        args = ["--json"] + (["--check"] if check else [])
                        result, observed = self.run_fixture_child(root, args)
                        self.assertEqual(result.returncode, 2, (result.stdout, result.stderr, observed))
                        self.assertEqual(observed["calls"], ["inventory", "acceptance"])
                        self.assertEqual(len(observed["children"]), 1)
                        child = observed["children"][0]
                        self.assertEqual((child["returncode"], child["stdout"], child["stderr"]), (child_exit, stdout, stderr))
                        payload = json.loads(result.stdout[result.stdout.index("{"):])
                        self.assertIn(cause, payload["acceptance_error"]["reason"])
                        self.assertEqual(payload["acceptance_error"]["child_exit"], child_exit)
                        for name, content in sentinels.items():
                            self.assertEqual((root / name).read_bytes(), content)
            # The same assembled path succeeds; setup refusal cannot count as a negative.
            self.seed(root)
            (root / "tests/test_all.py").write_text(f"print({self.VERDICT!r})\n", encoding="utf-8")
            positive, observed = self.run_fixture_child(root, ["--json"])
            self.assertEqual(positive.returncode, 0, positive.stderr)
            self.assertIn("publish", observed["calls"])
            self.assertEqual(observed["children"][0]["returncode"], 0)
            self.assertIn(b"172 test functions", (root / "README.md").read_bytes())
        self.assertFalse(root.exists())



class RunCommandOwnershipTests(unittest.TestCase):
    """BUILD-03 E2 ownership proofs for sync_baseline.run_command (contract K1-K4 / C1-C3)."""

    @classmethod
    def setUpClass(cls):
        import tools.crucible.sync_baseline as sb_mod
        cls.sb = sb_mod
        cls.repo_root = str(_S3A_ROOT)

    def test_platform_gate_refuse_message(self):
        # L2: refuse path must not require WinAPI load; primary is ownership-unavailable.
        sb = self.sb
        with unittest.mock.patch.object(sb, "_platform_supports_job_ownership", return_value=False):
            with self.assertRaises(sb.ChildSupervisionError) as ctx:
                sb.run_command([sys.executable, "-c", "pass"])
            self.assertIn("ownership unavailable on this platform", str(ctx.exception))
            self.assertEqual(ctx.exception.primary, "ownership unavailable on this platform")

    def test_off_windows_refuse_via_os_name_gate(self):
        sb = self.sb
        with unittest.mock.patch.object(sb, "_platform_supports_job_ownership", return_value=False):
            with self.assertRaises(sb.ChildSupervisionError) as ctx:
                sb.run_command(["git", "--version"])
            exc = ctx.exception
            self.assertIsInstance(exc, OSError)
            self.assertIsInstance(exc, sb.ChildSupervisionError)
            self.assertIn("unavailable on this platform", exc.primary)

        # Also exercise the real gate function against os.name.
        with unittest.mock.patch.object(sb.os, "name", "posix"):
            self.assertFalse(sb._platform_supports_job_ownership())
            with self.assertRaises(sb.ChildSupervisionError):
                sb.run_command([sys.executable, "-c", "pass"])

    def test_happy_path_ownership_idle_and_streams(self):
        sb = self.sb
        result = sb.run_command([
            sys.executable, "-c",
            "import sys; sys.stdout.write('OUT-OK\\n'); sys.stderr.write('ERR-OK\\n')",
        ])
        self.assertEqual(result.returncode, 0)
        self.assertIn("OUT-OK", result.stdout)
        self.assertIn("ERR-OK", result.stderr)
        self.assertTrue(sb._windows_apis_loaded())

        script = "import os; os.write(1, b'A\\r\\nB\\rC\\n'); os.write(2, b'D\\r\\nE\\rF\\n')"
        expected = sb.subprocess.run(
            [sys.executable, "-c", script], capture_output=True, text=True,
            encoding="utf-8", errors="replace", check=False,
        )
        actual = sb.run_command([sys.executable, "-c", script])
        self.assertEqual((actual.returncode, actual.stdout, actual.stderr),
                         (expected.returncode, expected.stdout, expected.stderr))
        self.assertEqual(actual.stdout, "A\nB\nC\n")
        self.assertEqual(actual.stderr, "D\nE\nF\n")

    def test_pipe_readers_do_not_deadlock_on_both_streams(self):
        sb = self.sb
        # Child writes large volumes to both stdout and stderr concurrently.
        script = (
            "import sys\n"
            "chunk = b'X' * 4096\n"
            "for _ in range(64):\n"
            "    sys.stdout.buffer.write(chunk)\n"
            "    sys.stderr.buffer.write(chunk)\n"
            "    sys.stdout.buffer.flush()\n"
            "    sys.stderr.buffer.flush()\n"
        )
        result = sb.run_command([sys.executable, "-c", script])
        self.assertEqual(result.returncode, 0, (result.stdout[:80], result.stderr[:80]))
        self.assertEqual(result.stdout.count("X"), 64 * 4096)
        self.assertEqual(result.stderr.count("X"), 64 * 4096)

    def test_assign_fail_uses_terminate_process_not_job(self):
        sb = self.sb
        api = sb._get_winapi()
        kernel32 = api["kernel32"]
        calls = {"TerminateProcess": 0, "TerminateJobObject": 0, "Assign": 0}
        observed = []
        real_assign = kernel32.AssignProcessToJobObject
        real_tp = kernel32.TerminateProcess
        real_tj = kernel32.TerminateJobObject
        real_obs = sb._observe_process_exit

        def assign_fail(h_job, h_process):
            calls["Assign"] += 1
            api["ctypes"].set_last_error(5)  # ACCESS_DENIED
            return 0

        def tp(h, code):
            calls["TerminateProcess"] += 1
            return real_tp(h, code)

        def tj(h, code):
            calls["TerminateJobObject"] += 1
            return real_tj(h, code)

        def obs(api_arg, h_process, secondary):
            ok = real_obs(api_arg, h_process, secondary)
            observed.append(ok)
            return ok

        kernel32.AssignProcessToJobObject = assign_fail
        kernel32.TerminateProcess = tp
        kernel32.TerminateJobObject = tj
        sb._observe_process_exit = obs
        try:
            with self.assertRaises(sb.ChildSupervisionError) as ctx:
                sb.run_command([sys.executable, "-c", "import time; time.sleep(30)"])
            exc = ctx.exception
            self.assertIn("AssignProcessToJobObject failed", exc.primary)
            self.assertGreaterEqual(calls["Assign"], 1)
            self.assertGreaterEqual(calls["TerminateProcess"], 1)
            self.assertEqual(calls["TerminateJobObject"], 0)
            # Observed exit required (not call-order alone).
            self.assertTrue(observed, "assign-fail must observe process exit")
            self.assertTrue(observed[0], f"assign-fail exit not observed: {exc.secondary}")
            self.assertFalse(
                any("STILL_ACTIVE" in s for s in exc.secondary),
                exc.secondary,
            )
        finally:
            kernel32.AssignProcessToJobObject = real_assign
            kernel32.TerminateProcess = real_tp
            kernel32.TerminateJobObject = real_tj
            sb._observe_process_exit = real_obs

    def test_truncated_pid_list_does_not_claim_idle(self):
        sb = self.sb
        # Unit-test the idle helper: truncated (complete=False) must not be idle,
        # even if the truncated view shows zero PIDs in the list buffer.
        with unittest.mock.patch.object(
            sb, "query_job_process_id_list", return_value=(False, 3, [])
        ):
            self.assertFalse(sb.job_membership_idle(object()))
        with unittest.mock.patch.object(
            sb, "query_job_process_id_list", return_value=(True, 0, [])
        ):
            self.assertTrue(sb.job_membership_idle(object()))
        with unittest.mock.patch.object(
            sb, "query_job_process_id_list", return_value=(True, 2, [1, 2])
        ):
            self.assertFalse(sb.job_membership_idle(object()))

        # Direct-child exit alone cannot establish job shutdown.
        with unittest.mock.patch.object(sb, "_request_terminate_job", return_value=False), \
             unittest.mock.patch.object(sb, "_observe_process_exit_nonblocking", return_value=True):
            for idle in (False, True):
                notes = []
                with unittest.mock.patch.object(sb, "job_membership_idle", return_value=idle):
                    self.assertEqual(sb._shutdown_after_job_terminate({}, 1, 2, notes), idle)
                if not idle:
                    self.assertIn("shutdown_unconfirmed", " ".join(notes))
            notes = []
            with unittest.mock.patch.object(sb, "job_membership_idle", side_effect=OSError("query-refused")):
                self.assertFalse(sb._shutdown_after_job_terminate({}, 1, 2, notes))
            self.assertIn("query-refused", " ".join(notes))
        with unittest.mock.patch.object(sb, "_request_terminate_job", return_value=True), \
             unittest.mock.patch.object(sb, "_observe_process_exit", return_value=True), \
             unittest.mock.patch.object(sb, "_wait_job_idle", side_effect=OSError("query-refused")):
            notes = []
            self.assertFalse(sb._shutdown_after_job_terminate({}, 1, 2, notes))
            self.assertIn("shutdown_unconfirmed", " ".join(notes))
        # Pin job close before reader joins on the post-resume query failure.
        events = []
        close = sb._close_handle
        join = sb.threading.Thread.join
        def observed_close(api, handle):
            events.append("close")
            return close(api, handle)
        def query_failure(api, handle):
            events.append("query-failed")
            raise OSError("post-resume-query-refused")
        def observed_join(thread, *args, **kwargs):
            events.append("join")
            return join(thread, *args, **kwargs)
        with unittest.mock.patch.object(sb, "_wait_job_idle", side_effect=query_failure), \
             unittest.mock.patch.object(sb, "_close_handle", side_effect=observed_close), \
             unittest.mock.patch.object(sb.threading.Thread, "join", new=observed_join):
            with self.assertRaises(sb.ChildSupervisionError) as ctx:
                sb.run_command([sys.executable, "-c", "print('finished')"])
        self.assertEqual(ctx.exception.primary, "job idle observation failed")
        self.assertIn("post-resume-query-refused", str(ctx.exception))
        tail = events[events.index("query-failed") + 1:]
        self.assertEqual(tail[0], "close")
        self.assertIn("join", tail)

    def test_k4_nested_outer_job_assign_into_empty_inner(self):
        """K4: fresh child joins an outer job then calls run_command.

        Do NOT AssignProcessToJobObject on the test-runner process.
        SETUP_FAIL only if that child cannot establish the outer job or empty inner job.
        Nested-assign failure after valid setup scores red (not skip).
        """
        import json
        import os
        import subprocess

        helper = r"""
import json, os, sys
sys.path.insert(0, os.environ["RSS_REPO_ROOT"])
from tools.crucible import sync_baseline as sb
api = sb._get_winapi()
ctypes = api["ctypes"]
wintypes = api["wintypes"]
kernel32 = api["kernel32"]
h_outer = kernel32.CreateJobObjectW(None, None)
if not h_outer:
    print(json.dumps({"status": "SETUP_FAIL", "reason": "CreateJobObjectW outer"}))
    raise SystemExit(0)
try:
    kernel32.GetCurrentProcess.restype = wintypes.HANDLE
    kernel32.GetCurrentProcess.argtypes = []
    cur = kernel32.GetCurrentProcess()
    if not kernel32.AssignProcessToJobObject(h_outer, cur):
        err = ctypes.get_last_error()
        print(json.dumps({
            "status": "SETUP_FAIL",
            "reason": f"AssignProcessToJobObject outer err={err}",
        }))
        raise SystemExit(0)
    try:
        result = sb.run_command([sys.executable, "-c", "print('K4-NEST-OK')"])
    except sb.ChildSupervisionError as exc:
        setup = exc.primary.startswith((
            "CreateJobObjectW failed:",
            "SetInformationJobObject(KILL_ON_JOB_CLOSE) failed:",
        ))
        status = "SETUP_FAIL" if setup else "NEST_FAIL"
        print(json.dumps({"status": status, "reason": exc.primary, "error": str(exc)}))
        raise SystemExit(0)
    print(json.dumps({
        "status": "OK",
        "returncode": result.returncode,
        "stdout": result.stdout,
    }))
finally:
    kernel32.CloseHandle(h_outer)
"""
        env = os.environ.copy()
        env["RSS_REPO_ROOT"] = self.repo_root
        proc = subprocess.run(
            [sys.executable, "-c", helper],
            cwd=self.repo_root,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode != 0 and not proc.stdout.strip():
            self.fail(f"K4 helper crashed: rc={proc.returncode} stderr={proc.stderr[:500]}")
        try:
            payload = json.loads(proc.stdout.strip().splitlines()[-1])
        except Exception as exc:
            self.fail(f"K4 helper bad stdout: {proc.stdout!r} / {proc.stderr!r} ({exc})")
        if payload.get("status") == "SETUP_FAIL":
            self.skipTest(f"SETUP_FAIL: {payload.get('reason')}")
        if payload.get("status") == "NEST_FAIL":
            self.fail(f"nested assign/run failed after valid outer setup: {payload.get('error')}")
        self.assertEqual(payload.get("status"), "OK", payload)
        self.assertEqual(payload.get("returncode"), 0)
        self.assertIn("K4-NEST-OK", payload.get("stdout", ""))

    def test_run_command_waits_for_in_job_descendant(self):
        """Descendant that outlives the direct child: run_command must not return early."""
        import os
        import time

        sb = self.sb
        with tempfile.TemporaryDirectory() as tmp:
            marker = os.path.join(tmp, "grandchild_done.txt")
            # Grandchild DEVNULL stdio so pipe EOF is not the waiter; job idle is.
            # os._exit so interpreter shutdown does not wait on Popen.
            script = (
                "import os, subprocess, sys\n"
                f"marker = {marker!r}\n"
                "code = (\n"
                "    'import time, pathlib\\n'\n"
                "    'time.sleep(1.2)\\n'\n"
                "    'pathlib.Path(%r).write_text(\"done\")' % marker\n"
                ")\n"
                "subprocess.Popen(\n"
                "    [sys.executable, '-c', code],\n"
                "    stdin=subprocess.DEVNULL,\n"
                "    stdout=subprocess.DEVNULL,\n"
                "    stderr=subprocess.DEVNULL,\n"
                ")\n"
                "print('CHILD-EXIT', flush=True)\n"
                "os._exit(0)\n"
            )
            t0 = time.monotonic()
            result = sb.run_command([sys.executable, "-c", script])
            elapsed = time.monotonic() - t0
            self.assertEqual(result.returncode, 0, (result.stdout, result.stderr))
            self.assertTrue(
                os.path.exists(marker),
                "run_command returned before in-job descendant finished",
            )
            self.assertGreaterEqual(
                elapsed, 1.0,
                f"returned too fast ({elapsed:.3f}s); descendant not awaited",
            )

    def test_late_assign_escaped_grandchild_negative(self):
        """Rows 2c/4: READY->SPAWN_NOW->GRANDCHILD_STARTED then late assign; grandchild outside job.

        Setup failure is not a passing negative. Escaped grandchild needs owned-handle cleanup
        and observed exit (job terminate is not its cleanup).
        """
        import os
        import subprocess
        import time

        sb = self.sb
        api = sb._get_winapi()
        ctypes = api["ctypes"]
        wintypes = api["wintypes"]
        kernel32 = api["kernel32"]

        PROCESS_TERMINATE = 0x0001
        SYNCHRONIZE = 0x00100000
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        PROCESS_SET_QUOTA = 0x0100
        gc_access = PROCESS_TERMINATE | SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION
        child_access = PROCESS_SET_QUOTA | PROCESS_TERMINATE | SYNCHRONIZE

        with tempfile.TemporaryDirectory() as tmp:
            ready = os.path.join(tmp, "READY")
            spawn_now = os.path.join(tmp, "SPAWN_NOW")
            started = os.path.join(tmp, "GRANDCHILD_STARTED")
            release = os.path.join(tmp, "RELEASE")
            child_script = (
                "import os, subprocess, sys, time\n"
                f"ready, spawn_now, started, release = {ready!r}, {spawn_now!r}, {started!r}, {release!r}\n"
                "with open(ready, 'w') as f: f.write('1')\n"
                "deadline = time.time() + 20\n"
                "while not os.path.exists(spawn_now):\n"
                "    if time.time() > deadline:\n"
                "        raise SystemExit('SETUP_FAIL handshake SPAWN_NOW')\n"
                "    time.sleep(0.05)\n"
                "gc_code = (\n"
                "    'import os, time\\n'\n"
                "    'r = %r\\n'\n"
                "    'd = time.time() + 30\\n'\n"
                "    'while not os.path.exists(r):\\n'\n"
                "    '    if time.time() > d: break\\n'\n"
                "    '    time.sleep(0.05)'\n"
                ") % release\n"
                "g = subprocess.Popen(\n"
                "    [sys.executable, '-c', gc_code],\n"
                "    stdin=subprocess.DEVNULL,\n"
                "    stdout=subprocess.DEVNULL,\n"
                "    stderr=subprocess.DEVNULL,\n"
                ")\n"
                "with open(started, 'w') as f: f.write(str(g.pid))\n"
                "deadline = time.time() + 30\n"
                "while not os.path.exists(release):\n"
                "    if time.time() > deadline:\n"
                "        break\n"
                "    time.sleep(0.05)\n"
            )

            h_job = kernel32.CreateJobObjectW(None, None)
            if not h_job:
                self.skipTest("SETUP_FAIL: could not create job for late-assign fixture")
            h_gc = None
            h_child = None
            proc = None
            try:
                proc = subprocess.Popen(
                    [sys.executable, "-c", child_script],
                    cwd=self.repo_root,
                )
                deadline = time.time() + 20
                while not os.path.exists(ready):
                    if time.time() > deadline:
                        self.skipTest("SETUP_FAIL: READY handshake timeout")
                    if proc.poll() is not None:
                        self.skipTest(
                            f"SETUP_FAIL: child exited before READY rc={proc.returncode}"
                        )
                    time.sleep(0.05)
                with open(spawn_now, "w") as f:
                    f.write("1")
                deadline = time.time() + 20
                while not os.path.exists(started):
                    if time.time() > deadline:
                        self.skipTest("SETUP_FAIL: GRANDCHILD_STARTED handshake timeout")
                    if proc.poll() is not None and not os.path.exists(started):
                        self.skipTest("SETUP_FAIL: child exited before GRANDCHILD_STARTED")
                    time.sleep(0.05)
                with open(started, encoding="utf-8") as f:
                    gc_pid = int(f.read().strip())

                kernel32.OpenProcess.restype = wintypes.HANDLE
                kernel32.OpenProcess.argtypes = [
                    wintypes.DWORD, wintypes.BOOL, wintypes.DWORD,
                ]
                h_gc = kernel32.OpenProcess(gc_access, False, gc_pid)
                if not h_gc:
                    self.skipTest(
                        f"SETUP_FAIL: OpenProcess grandchild failed "
                        f"err={ctypes.get_last_error()}"
                    )

                h_child = kernel32.OpenProcess(child_access, False, proc.pid)
                if not h_child:
                    self.skipTest(
                        f"SETUP_FAIL: OpenProcess direct child failed "
                        f"err={ctypes.get_last_error()}"
                    )
                if not kernel32.AssignProcessToJobObject(h_job, h_child):
                    err = ctypes.get_last_error()
                    self.skipTest(f"SETUP_FAIL: late AssignProcessToJobObject err={err}")

                in_job = wintypes.BOOL(False)
                if not kernel32.IsProcessInJob(h_gc, h_job, ctypes.byref(in_job)):
                    self.fail(
                        f"IsProcessInJob(grandchild) API failed: {ctypes.get_last_error()}"
                    )
                self.assertFalse(
                    bool(in_job.value),
                    "NEGATIVE requires escaped grandchild outside the job",
                )

                secondary = []
                if not kernel32.TerminateProcess(h_gc, 1):
                    err = ctypes.get_last_error()
                    if err != api["ERROR_ACCESS_DENIED"]:
                        secondary.append(f"TerminateProcess failed: {err}")
                observed = sb._observe_process_exit(api, h_gc, secondary)
                self.assertTrue(
                    observed,
                    f"escaped grandchild exit unconfirmed: {secondary}",
                )
            finally:
                try:
                    with open(release, "w") as f:
                        f.write("1")
                except OSError:
                    pass
                if h_child:
                    kernel32.CloseHandle(h_child)
                if h_gc:
                    kernel32.CloseHandle(h_gc)
                if proc is not None:
                    try:
                        proc.wait(timeout=10)
                    except Exception:
                        try:
                            proc.kill()
                        except Exception:
                            pass
                kernel32.CloseHandle(h_job)

    def test_old_subprocess_run_returns_while_descendant_alive(self):
        """Old-source comparison: bare subprocess.run returns while a descendant lives.

        Grandchild uses DEVNULL stdio and the child os._exit so neither pipe EOF nor
        interpreter shutdown waits on the descendant. run_command still waits (job idle);
        subprocess.run must not. These proofs would fail against the pre-ownership helper.
        """
        import os
        import subprocess
        import time

        with tempfile.TemporaryDirectory() as tmp:
            marker = os.path.join(tmp, "gc_done.txt")
            script = (
                "import os, subprocess, sys\n"
                f"marker = {marker!r}\n"
                "code = (\n"
                "    'import time, pathlib\\n'\n"
                "    'time.sleep(1.5)\\n'\n"
                "    'pathlib.Path(%r).write_text(\"done\")' % marker\n"
                ")\n"
                "subprocess.Popen(\n"
                "    [sys.executable, '-c', code],\n"
                "    stdin=subprocess.DEVNULL,\n"
                "    stdout=subprocess.DEVNULL,\n"
                "    stderr=subprocess.DEVNULL,\n"
                ")\n"
                "print('CHILD-EXIT', flush=True)\n"
                "os._exit(0)\n"
            )
            result = subprocess.run(
                [sys.executable, "-c", script],
                cwd=self.repo_root,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(
                os.path.exists(marker),
                "subprocess.run unexpectedly waited for descendant; comparison invalid",
            )
            # Marker absence is the discriminator, not interpreter start-up time.
            deadline = time.time() + 5
            while not os.path.exists(marker) and time.time() < deadline:
                time.sleep(0.05)
            self.assertTrue(os.path.exists(marker), "descendant never finished (fixture leak)")

    def test_child_supervision_error_str_preserves_primary_and_secondary(self):
        sb = self.sb
        exc = sb.ChildSupervisionError("primary-reason", ["sec-a", "sec-b"])
        text = str(exc)
        self.assertIn("primary-reason", text)
        self.assertIn("sec-a", text)
        self.assertIn("sec-b", text)
        self.assertEqual(exc.primary, "primary-reason")
        self.assertEqual(exc.secondary, ["sec-a", "sec-b"])

    def test_module_count_git_stays_on_run_command(self):
        """C1: count_source_modules uses run_command (no Python-only dispatch split)."""
        sb = self.sb
        seen = []
        real = sb.run_command

        def wrapper(args):
            seen.append(list(args))
            return real(args)

        with unittest.mock.patch.object(sb, "run_command", side_effect=wrapper):
            n = sb.count_source_modules()
        self.assertIsInstance(n, int)
        self.assertTrue(seen)
        self.assertEqual(seen[0][0], "git")
        self.assertIn("ls-files", seen[0])


if __name__ == "__main__":
    unittest.main()
