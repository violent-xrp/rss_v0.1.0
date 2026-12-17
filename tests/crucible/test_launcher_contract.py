# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""BUILD-01 launcher tests. Intercept all acceptance and coverage children."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import run_coverage
from tools.crucible import coverage_runner

spec = importlib.util.spec_from_file_location("tested_sync", ROOT / "docs/sync_baseline.py")
sync = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = sync
spec.loader.exec_module(sync)
sync = sys.modules[sync.main.__module__]


class LauncherContract(unittest.TestCase):
    def test_shared_settings(self):
        with patch.object(run_coverage, "REPO_ROOT", Path("fixture")):
            self.assertEqual(coverage_runner.REPO_ROOT, Path("fixture"))

    def test_sync_contract(self):
        guard = patch("subprocess.Popen", side_effect=AssertionError("child processes forbidden"))
        popen = guard.start()
        self.addCleanup(guard.stop)
        def invoke(rc, failures, *args, coverage=False, existing=False):
            text = f"RSS v0.1.0 - 2 test functions, 4 assertions passed, {failures} failed"
            out, err = io.StringIO(), io.StringIO()
            children = [subprocess.CompletedProcess([], rc, text, "")]
            if coverage:
                children.append(subprocess.CompletedProcess([], 7, "TOTAL 3 0 100%", "[coverage] refused"))
            else:
                args += ("--no-cov",)
            with tempfile.TemporaryDirectory() as tmp, patch.object(sync, "REPO_ROOT", Path(tmp)), \
                    patch.object(sync, "run_command", side_effect=children) as child, \
                    patch.object(sync, "count_source_modules", return_value=1), \
                    patch.object(sync, "sync_one", return_value={"file":"sample", "status":"ok", "changed":False}) as doc, \
                    contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                if existing:
                    (Path(tmp) / "rss.db").write_bytes(b"keep")
                code = sync.main(["--json", "--no-claim", *args])
                if existing:
                    child.assert_not_called()
                if code == 2:
                    doc.assert_not_called()
                return code, json.loads(out.getvalue()[out.getvalue().index("{"):]), err.getvalue()

        for args in [(), ("--require-clean",), ("--check",), ("--check", "--require-clean")]:
            for rc in (0, 1):
                code, data, _ = invoke(rc, 1, *args)
                self.assertEqual(code, 2)
                self.assertTrue(data["blocked_by_require_clean"])
                self.assertEqual(data["baseline"]["failures"], 1)
            self.assertEqual(invoke(0, 0, *args)[0], 0)
        for options in (dict(rc=1), dict(rc=0, existing=True)):
            code, data, _ = invoke(failures=0, **options)
            self.assertEqual(code, 2)
            self.assertTrue(data["acceptance_unavailable"])
        code, data, err = invoke(0, 0, coverage=True)
        self.assertEqual(code, 2)
        self.assertTrue(data["coverage_unavailable"])
        self.assertIn("[coverage] refused", err)
        popen.assert_not_called()


if __name__ == "__main__":
    unittest.main()
