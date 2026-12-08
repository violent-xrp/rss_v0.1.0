# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Disposable worker, restart and worktree proofs. No real service or Desktop paths."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from tools.crucible import assignment_tree as tree, lane_control as lanes, supervisor
from tools.crucible.workbench import LocalState
from tools.crucible.local_inbox import LocalInbox
import test_local_inbox as inbox
import test_cl_inbox_watch as cl


class Controls(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def test_loopback_controls_authentication_restart_and_assets(self):
        import http.client
        import threading
        from tools.crucible.workbench import Workbench
        from tools.crucible.workbench_server import WorkbenchServer
        model = Workbench(Path(__file__).resolve().parents[2], state_dir=self.folder/"external")
        server = WorkbenchServer(0, model)
        self.addCleanup(server.server_close)
        server.inbox.engine = inbox.Stub()
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        def request(path, body=None, expected=200, token=server.token):
            conn = http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=5)
            try:
                conn.request("GET" if body is None else "POST",path,
                             None if body is None else json.dumps(body),
                             {"X-Crucible-Token":token, "Origin":server.url})
                response = conn.getresponse()
                raw=response.read()
                self.assertEqual(response.status,expected,raw[:100])
                return json.loads(raw) if path.startswith("/api/") else raw.decode()
            finally:
                conn.close()
        for path in ("/", "/inbox"):
            html = request(path)
            self.assertIn(server.inbox.project,html)
            self.assertIn("/inbox-window.js",html)
        for path in ("/controls.js","/inbox-window.js"):
            self.assertIn("use strict",request(path))
        request("/api/lanes",{},403,"expired")
        self.assertEqual(request("/api/assignments"),[])
        self.assertFalse(request("/api/lanes")["supervised"])
        request("/api/restart",{},422)
        action=dict(project=server.inbox.project,lane="OL",pause=True,revision=0)
        request("/api/lanes",action)
        request("/api/lanes",action,422)
        self.assertTrue(request("/api/inbox")["paused"])
        server.supervised=True
        request("/api/restart",{})
        self.assertTrue(server.restart)

    def test_supervisor_opens_once_no_crash_loop(self):
        for end in [0, 1]:
            commands = []
            def stub(args):
                commands.append(args)
                return SimpleNamespace(returncode=supervisor.RESTART if len(commands)==1 else end)
            self.assertEqual(supervisor.supervise([],stub), end)
            self.assertEqual(len(commands), 2)
            self.assertIn("--open",commands[0])
            self.assertNotIn("--open",commands[1])

    def test_pauses_are_scoped_and_reject_stale_changes(self):
        p = dict(project="one",revision=0,lane="OL",pause=True)
        self.assertEqual(lanes.controls(self.folder,"one")["paused"],["GK RSS Team"])
        self.assertFalse(list(self.folder.iterdir()))
        lanes.update(self.folder,"one",p)
        for other in [p,dict(p,revision=1,lane="GM"),dict(p,revision=1,lane="GK RSS Team",pause=False)]:
            with self.assertRaises(ValueError):
                lanes.update(self.folder,"one",other)
        with self.assertRaises(ValueError):
            lanes.controls(self.folder,"two")

    def test_cl_silent_until_resumed(self):
        f = cl.CLWatchTests()
        self.addCleanup(f.doCleanups)
        f.setUp()
        f.box["relays"] = [f.row]
        f.save()
        p = dict(project=lanes.project_id(cl.w.ROOT),revision=0,lane="CL",pause=True)
        lanes.update(f.base,p["project"],p)
        def step(seconds):
            self.assertEqual(cl.w.observation(f.base,"chosen"),"paused")
            lanes.update(f.base,p["project"],dict(p,revision=1,pause=False))
        self.assertIn(f.row["id"],cl.w.watch(f.base,"chosen",sleep=step))

    def test_invalid_ol_controls_preserve_unsent_queue(self):
        stub = inbox.Stub()
        stub.release.clear()
        box = LocalInbox(self.folder/"workspace",self.folder,stub)
        self.addCleanup(box.close)
        self.addCleanup(stub.release.set)
        def enqueue(text):
            key = box.action(dict(project=box.project,op="queue",title=text,kind="thread",text=text))["id"]
            box.action(dict(project=box.project,op="run",id=key))
            return key
        first = enqueue("dispatched")
        self.assertTrue(stub.started.wait(3))
        second = enqueue("still in queue")
        (self.folder/"rss-local"/"lanes.json").write_text("{")
        stub.release.set()
        box.worker.submit(lambda: None).result(timeout=5)
        state = box.snapshot()
        self.assertTrue(state["paused"])
        self.assertEqual({t["id"]:t["state"] for t in state["tasks"]},
                         {first:"draft",second:"queued"})
        self.assertEqual(len(stub.sent),1)

    def test_ol_pause_and_thread_separation(self):
        stub = inbox.Stub()
        root = self.folder/"workspace"
        box = LocalInbox(root,self.folder,stub)
        self.addCleanup(box.close)
        def send(op, **args):
            return box.action(dict(project=box.project,op=op,**args))
        k = send("queue",title="Talk",text="private chat",kind="thread")["id"]
        j = send("queue",title="Review",text="isolated",kind="review")["id"]
        p = dict(project=box.project,revision=0,lane="OL",pause=True)
        lanes.update(self.folder/"rss-local",box.project,p)
        with self.assertRaises(ValueError):
            send("run", id=k)
        self.assertFalse(stub.sent)
        lanes.update(self.folder/"rss-local",box.project,dict(p,revision=1,pause=False))
        for key in [k,j]:
            send("run",id=key)
            box.worker.submit(lambda: None).result(timeout=5)
        self.assertNotIn("private chat",str(stub.sent[-1]))
        self.assertNotIn("isolated",str(stub.sent[0]))
        box.close()
        reopened=LocalInbox(root,self.folder,stub)
        self.addCleanup(reopened.close)
        self.assertEqual(reopened.snapshot(k)["thread"][0]["content"],"private chat")


class Trees(unittest.TestCase):
    def test_preservation_before_supervised_removal(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root=Path(temp.name)/"roots"
        root.mkdir()
        state=LocalState(root.parent/"private",[root])
        git=tree.git
        git(root,"init","-b",tree.RETURN)
        for k,v in [("user.name","Fixture"),("user.email","fixture@example.invalid"),("commit.gpgSign","false")]:
            git(root,"config",k,v)
        (root/".gitignore").write_text("scratch\n")
        git(root,"add",".gitignore")
        git(root,"commit","-m","base")
        row=tree.register(root,state,"CL","BUILD-15","fixture")
        key=row["key"]
        path=Path(row["path"])
        def observe():
            return tree.inspect(root,state,key)
        self.assertEqual(observe()["status"],"operator review")
        (path/"scratch").write_text("only copy")
        self.assertEqual(observe()["status"],"preserve files")
        (path/"scratch").unlink()
        (path/"file").write_text("work")
        self.assertEqual(observe()["status"],"preserve files")
        git(path,"add","file")
        git(path,"commit","-m","change")
        outside=observe()
        self.assertEqual(outside["status"],"return commits first")
        with self.assertRaises(ValueError):
            tree.retire(root,state,key,outside["head"],outside["target"],True)
        git(root,"merge","--ff-only",outside["head"])
        ready=observe()
        for target,confirm in [(outside["target"],True),(ready["target"],False)]:
            with self.assertRaises(ValueError):
                tree.retire(root,state,key,ready["head"],target,confirm)
        with self.assertRaises(ValueError):
            tree.key_path(root,"../roots")
        from unittest.mock import patch
        original = tree.inspect
        def late_write(*args):
            record = original(*args)
            (path/"scratch").write_text("late data")
            return record
        with patch.object(tree,"inspect",side_effect=late_write):
            with self.assertRaisesRegex(ValueError,"New files"):
                tree.retire(root,state,key,ready["head"],ready["target"],True)
        self.assertEqual((path/"scratch").read_text(),"late data")
        (path/"scratch").unlink()
        tree.retire(root,state,key,ready["head"],ready["target"],True)
        self.assertFalse(path.exists())
        self.assertEqual((root/"file").read_text(),"work")
        self.assertEqual(tree.inventory(root,state)[0]["status"],"closed")
