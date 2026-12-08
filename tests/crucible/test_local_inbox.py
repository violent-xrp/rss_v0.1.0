# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Disposable inbox checks. No model, live relay, app state or project files required."""
import http.client
import json
from pathlib import Path
import shutil
import sqlite3
import uuid
import tempfile
import threading
import unittest
from unittest.mock import Mock

from tools.crucible.local_inbox import LocalInbox, Engine, Held, PORT, MODEL
from tools.crucible.relay_reference import gm_reference


class Stub:
    def __init__(self):
        self.sent = []
        self.started = threading.Event()
        self.release = threading.Event()
        self.release.set()
        self.fail = False

    def online(self):
        return True

    def generate(self, messages):
        self.sent.append(messages)
        self.started.set()
        if not self.release.wait(5) or self.fail:
            raise Held("Held for review")
        return "draft-" + messages[-1]["content"]


class LocalInboxTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = Path(folder.name)
        self.engine = Stub()
        self.box = LocalInbox(self.base/"A", self.base/"external", self.engine)
        self.addCleanup(self.box.close)

    def act(self, op, **kw):
        return self.box.action(dict(project=self.box.project, op=op, **kw))

    def queue(self, text, kind="question"):
        return self.act("queue", title="Same title", text=text, kind=kind)["id"]

    def finish(self, key):
        self.act("run", id=key)
        self.wait_done()

    def wait_done(self):
        self.box.worker.submit(lambda: None).result(timeout=6)

    def test_empty_view_and_cross_project(self):
        self.assertEqual(self.box.snapshot()["tasks"], [])
        self.assertFalse(self.box.path.parent.exists())
        key = self.queue("only A")
        other = LocalInbox(self.base/"B", self.base/"external", self.engine)
        self.assertNotEqual(self.box.path, other.path)
        self.assertIsNone(other.snapshot(key)["thread"])
        with self.assertRaises(ValueError):
            other.action({"op":"run", "id":key, "project":self.box.project})
        other.path.parent.mkdir(parents=True)
        shutil.copyfile(self.box.path, other.path)
        with self.assertRaises(ValueError):
            other.snapshot()
        self.assertEqual(self.engine.sent, [])

    def test_same_model_separate_context_and_restart(self):
        a = self.queue("alpha", "test")
        b = self.queue("beta")
        self.finish(a)
        self.finish(b)
        self.box = LocalInbox(self.base/"A", self.base/"external", self.engine)
        self.addCleanup(self.box.close)
        self.act("follow", id=a, text="again")
        self.finish(a)
        self.assertEqual([m["content"] for m in self.engine.sent[-1][1:]], ["alpha","draft-alpha","again"])
        self.assertNotIn("alpha", json.dumps(self.engine.sent[1]))
        self.assertNotIn("beta", json.dumps(self.box.snapshot(a)["thread"]))
        self.assertIn("test report", self.engine.sent[0][0]["content"])
        self.assertEqual(len(self.box.snapshot(b)["thread"]), 2)

    def test_reject_foreign_fields_or_unknown_thread(self):
        for args in (dict(op="run", id="ROL-123"),dict(op="queue", kind="execute", title="x", text="y"),
                     dict(op="queue", kind="test", title="x", text="y", inbox="other"),
                     dict(op="queue", kind="test", title="x", text="a"*5501)):
            with self.assertRaises(ValueError):
                self.act(**args)
        self.assertEqual(self.engine.sent, [])

    def test_double_run_and_other_session(self):
        key = self.queue("hold")
        self.engine.release.clear()
        try:
            self.act("run", id=key)
            other = LocalInbox(self.base/"A", self.base/"external", self.engine)
            self.assertEqual(other.snapshot()["tasks"][0]["state"], "unknown")
            with self.assertRaises(ValueError):
                other.action(dict(op="run", id=key, project=other.project))
            with self.assertRaises(ValueError):
                self.act("run", id=key)
        finally:
            self.engine.release.set()
            self.wait_done()
        with self.assertRaises(ValueError):
            self.act("run", id=key)
        self.assertEqual(len(self.engine.sent), 1)

    def test_error_held_no_fallback(self):
        key = self.queue("data")
        self.engine.fail = True
        self.finish(key)
        self.assertEqual(self.box.snapshot()["tasks"][0]["state"], "held")
        self.assertEqual(len(self.box.snapshot(key)["thread"]), 1)
        self.assertEqual(len(self.engine.sent), 1)

    def test_gm_workspace_and_parent_must_both_match(self):
        root = self.base/"A"
        uid, parent = str(uuid.uuid4()), str(uuid.uuid4())
        pin = dict(project="RSS", sender="CX", recipient="GM", workspace=str(root),
                   conversation_id=uid, parent_trajectory_id=parent)
        store = self.base/"metadata"
        (store/"conversations").mkdir(parents=True)
        db = sqlite3.connect(store/"conversation_summaries.db")
        db.execute("CREATE TABLE conversation_summaries(conversation_id,title,workspace_uris)")
        db.execute("INSERT INTO conversation_summaries VALUES(?,?,?)", (uid,"Review",json.dumps([root.as_uri()])))
        db.commit()
        db.close()
        db = sqlite3.connect(store/"conversations"/(uid+".db"))
        db.execute("CREATE TABLE trajectory_meta(trajectory_id,cascade_id)")
        db.execute("INSERT INTO trajectory_meta VALUES(?,?)", (parent,uid))
        db.commit()
        db.close()
        self.assertEqual(gm_reference(root,pin,store)["id"], uid)
        with self.assertRaises(ValueError):
            gm_reference(root,dict(pin,parent_trajectory_id=str(uuid.uuid4())),store)
        other = self.base/"B"
        with self.assertRaises(ValueError):
            gm_reference(other,dict(pin, workspace=str(other)),store)

    def test_fifo_only_runs_selected_tasks(self):
        a, b, c = (self.queue(t) for t in ("one","two","three"))
        self.engine.release.clear()
        try:
            self.act("run", id=b)
            self.assertTrue(self.engine.started.wait(2))
            self.act("run", id=a)
            states = {t["id"]: t["state"] for t in self.box.snapshot()["tasks"]}
            self.assertEqual(states, {b:"running", a:"waiting", c:"queued"})
            self.assertEqual(len(self.engine.sent), 1)
            with self.assertRaises(ValueError):
                self.act("run", id=a)
        finally:
            self.engine.release.set()
            self.wait_done()
        self.assertEqual([[m["content"] for m in msgs[1:]] for msgs in self.engine.sent], [["two"],["one"]])
        self.assertIsNone(self.box.snapshot()["thread"])

    def test_close_returns_unsent_work_to_queue(self):
        a, b = self.queue("first"), self.queue("second")
        self.engine.release.clear()
        try:
            self.act("run", id=a)
            self.assertTrue(self.engine.started.wait(2))
            self.act("run", id=b)
            with self.box.dispatch:
                self.box.stopping = True
        finally:
            self.engine.release.set()
            self.box.close()
        self.assertEqual(len(self.engine.sent), 1)
        states = {t["id"]: t["state"] for t in self.box.snapshot()["tasks"]}
        self.assertEqual(states, {a:"draft", b:"queued"})

    def test_shared_local_model_no_cpu_override(self):
        self.assertEqual(PORT, 11434)
        engine = Engine()
        engine.request = Mock(side_effect=[{"model_info":{"family":"qwen"}},
            {"done":True, "done_reason":"stop", "prompt_eval_count":24, "message":{"content":"OK"}}])
        self.assertEqual(engine.generate([]), "OK")
        path, payload = engine.request.call_args.args
        self.assertEqual((path,payload["model"]), ("/api/chat",MODEL))
        self.assertNotIn("num_gpu",payload["options"])
        self.assertNotIn("truncate",payload)
        self.assertEqual(payload["options"]["num_ctx"],4096)
        self.assertEqual(payload["keep_alive"],0)

    def test_preflight_timeout_is_held_without_sending(self):
        engine = self.box.engine = Engine()
        engine.online = lambda: True
        engine.request = Mock(side_effect=TimeoutError())
        key = self.queue("private")
        self.finish(key)
        engine.request.assert_called_once_with("/api/show", {"model": MODEL})
        task = self.box.snapshot()["tasks"][0]
        self.assertEqual(task["state"], "held")
        self.assertIn("No prompt sent", task["error"])

    def test_interrupted_chat_cannot_be_resubmitted(self):
        engine = self.box.engine = Engine()
        engine.online = lambda: True
        for problem in (TimeoutError(), ConnectionResetError(), BrokenPipeError(),
                        http.client.IncompleteRead(b"partial"), ValueError("internal"),
                        json.JSONDecodeError("internal", "secret", 0)):
            with self.subTest(problem=type(problem)):
                engine.request = Mock(side_effect=[{"model_info":{"family":"qwen"}}, problem])
                key = self.queue("private")
                self.finish(key)
                snap = self.box.snapshot(key)
                task = next(t for t in snap["tasks"] if t["id"] == key)
                self.assertEqual(task["state"], "unknown")
                self.assertNotIn("internal", task["error"])
                self.assertEqual(len(snap["thread"]), 1)
                with self.assertRaises(ValueError):
                    self.act("run", id=key)
                self.assertEqual(engine.request.call_count, 2)

    def test_failed_save_and_failed_recovery_do_not_leave_phantom_runs(self):
        for failed_states in ("'draft'", "'draft','unknown'"):
            with self.subTest(failed_states=failed_states):
                key = self.queue("payload")
                db = self.box.connect(True)
                try:
                    db.execute("DROP TRIGGER IF EXISTS fail_save")
                    db.execute(f"""CREATE TRIGGER fail_save BEFORE UPDATE ON tasks
                        WHEN NEW.state IN ({failed_states})
                        BEGIN SELECT RAISE(ABORT, 'save failed'); END""")
                    db.commit()
                    self.finish(key)
                    snap = self.box.snapshot(key)
                    self.assertEqual(next(t for t in snap["tasks"] if t["id"] == key)["state"], "unknown")
                    self.assertEqual(len(snap["thread"]), 1)
                    with self.assertRaises(ValueError):
                        self.act("run", id=key)
                    disk = db.execute("SELECT state FROM tasks WHERE id=?", (key,)).fetchone()[0]
                    self.assertEqual(disk, "unknown" if failed_states == "'draft'" else "running")
                finally:
                    db.close()

    def test_budget_checked_on_return(self):
        engine = Engine()
        for count in (None, 3585, True):
            engine.request = Mock(side_effect=[{"model_info":{"family":"qwen"}},
                {"done":True, "done_reason":"stop", "prompt_eval_count":count, "message":{"content":"text"}}])
            with self.assertRaisesRegex(Held, "budget"):
                engine.generate([])

    def test_reject_remote_before_prompt_and_never_start_server(self):
        engine = Engine()
        engine.request = Mock(return_value={"remote_host":"remote", "model_info":{"family":"qwen"}})
        with self.assertRaises(ValueError):
            engine.generate([{"role":"user", "content":"private"}])
        engine.request.assert_called_once_with("/api/show", {"model":MODEL})
        with self.assertRaises(ValueError):
            self.act("start")
