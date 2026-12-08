# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Read-only RSS activity tests with temporary, isolated records."""
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tools.crucible import activity_view as view


class ActivityViewTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.root = self.folder / "roots"
        self.root.mkdir()
        self.model = SimpleNamespace(root=self.root, taproot=None,
                                     state=SimpleNamespace(directory=self.folder / "state"))

    def observe(self):
        return view.snapshot(self.model, {"jobs": []}, 52123, observe=lambda roots: [])

    def test_missing_records_do_not_create_state(self):
        data = self.observe()
        self.assertEqual(data["rows"][0]["port"], 52123)
        self.assertFalse(self.model.state.directory.exists())
        self.assertTrue(data["warnings"])

    def test_javascript_suite_is_listed_as_test_without_import(self):
        from tools.crucible.workbench import Workbench
        name = "tests/crucible/test_example.cjs"
        reader = SimpleNamespace(policy=SimpleNamespace(names=[name]), inputs={name:"x"*64},
                                 text=lambda _: "throw Error('never run')")
        project = SimpleNamespace(reader=reader, records={"tools": {}})
        row, = Workbench.scripts(self.model, project)["items"]
        self.assertEqual((row["path"], row["category"], row["execution_enabled"]), (name, "test", False))

    def test_history_is_scoped_and_exit_is_not_a_test_pass(self):
        directory = self.model.state.directory
        directory.mkdir()
        path = directory / "activity.jsonl"
        row = dict(version=1, event="start", run_id="one", kind="test", worktree=str(self.root),
                   started_at="2026-12-07", callsign="CX", app="terminal", pid=None,
                   process_created=None, command_label="tests/crucible", suite="Crucible", head="abc")
        end = dict(version=1, event="end", run_id="one", exit_result=0, result_source="manual",
                   ended_at="2026-12-08", tests_run=2)
        foreign = dict(row, worktree=str(self.folder/"outside"), run_id="other", command_label="private")
        path.write_text("".join(json.dumps(x)+"\n" for x in [row, end, foreign]))
        before = path.read_bytes()
        data = self.observe()
        test, = [x for x in data["rows"] if x["kind"]=="test"]
        self.assertEqual((test["state"], test["exit"], test["tests"]), ("ended", 0, 2))
        self.assertNotIn("private", str(data))
        self.assertEqual(path.read_bytes(), before)
        path.write_bytes(before+b"{")
        self.assertIn("ledger", str(self.observe()["warnings"]))

    def test_explicit_script_identity_reuse_and_no_arguments(self):
        item = dict(pid=42, birth="134411320639767300", host="python.exe",
                    path=str(self.root/"tests/crucible/test_activity.py"), argv="SECRET")
        with patch.object(view.activity, "identity", return_value=("running","134411320639767308")):
            rows = list(view.observed_scripts([self.root], [item,item], set()))
            self.assertEqual(len(rows),1)
            self.assertEqual((rows[0]["kind"],rows[0]["suite"]),("test","Crucible"))
            self.assertNotIn("SECRET",str(rows))
            for bad in (dict(birth="1"),dict(path=str(self.folder/"other.py")),
                        dict(path=str(self.root/"../other.py")),dict(path="relative.py")):
                self.assertEqual(list(view.observed_scripts([self.root],[dict(item,**bad)],set())),[])
            self.assertEqual(list(view.observed_scripts([self.root],[item],{42})),[])

    def test_private_paths_never_reach_the_activity_response(self):
        labels = ["local/secret.py", "LOCAL/secret.py", "tools/Local/secret.cmd",
                  ".git/secret.py", "tools/.hidden/secret.js", "tools/.secret.py",
                  "tools/local./secret.py", "tools/locality/public.py"]
        items = [dict(pid=i, birth="134411320639767300", path=str(self.root/name),
                      host="python.exe") for i, name in enumerate(labels, 312)]
        with patch.object(view.activity, "identity", return_value=("running", "134411320639767308")):
            data = view.snapshot(self.model, {"jobs": []}, 52123, observe=lambda _: items)
        self.assertNotIn("secret", json.dumps(data))
        self.assertIn("tools/locality/public.py", json.dumps(data))

    @unittest.skipUnless(os.name == "nt", "Windows observer")
    def test_scan_filters_private_names_before_serialization(self):
        import subprocess
        # Replace the process query with a fixture. No host process enumeration.
        fixture = r"""
function Get-CimInstance {
    $id=200
    foreach ($p in 'local\secret.py','tools\LOCAL\secret.py','.git\secret.py',
                   'tools\.cache\secret.js','tools\locality\public.py') {
        [pscustomobject]@{ProcessId=$id++; Name='python.exe'; CreationDate=(Get-Date);
            CommandLine=('python "C:\Fixture root\'+$p+'"')}
    }
}
"""
        exe = Path(os.environ["SystemRoot"])/"System32/WindowsPowerShell/v1.0/powershell.exe"
        out = subprocess.check_output([str(exe), "-NoProfile", "-NonInteractive", "-Command", fixture + view.SCAN],
            env={**os.environ, "RSS_ACTIVITY_ROOTS": json.dumps([r"C:\Fixture root"])},
            timeout=15, creationflags=subprocess.CREATE_NO_WINDOW)
        self.assertNotIn(b"secret", out)
        self.assertEqual(json.loads(out)["path"], r"C:\Fixture root\tools\locality\public.py")

    def test_checker_status_failure_and_worker_visibility_survive_scan_failure(self):
        def fail(_):
            raise OSError("private failure")
        job = dict(kind="navigation",id="check:1",title="Navigation",status="completed",
                   queued_at="2026-12-06",result=dict(summary=dict(error=1)))
        data=view.snapshot(self.model,{"jobs":[job]},52123,observe=fail)
        self.assertIn("1 error",str(data["rows"]))
        self.assertIn("scan unavailable",str(data["warnings"]))
        self.assertNotIn("private failure",str(data))
        self.assertIn(os.getpid(),[x.get("pid") for x in data["rows"]])
