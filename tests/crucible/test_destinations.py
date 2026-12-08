# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Only temporary metadata and config. No Claude launch or mailbox writes."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from tools.crucible import destinations as dest
from tools.crucible.cl_inbox_watch import exclusive


class DestinationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)/"Roots"
        self.root.mkdir()
        self.directory = self.root.parent/"external"
        self.local = self.directory/"rss-local"
        self.local.mkdir(parents=True)
        self.store = self.root.parent/"sessions"
        self.folder = self.store/str(uuid4())/str(uuid4())
        self.folder.mkdir(parents=True)
        self.old = self.session("Current")
        self.new = self.session("Next")
        self.config = dict(workspace=str(self.root), cl_target=dict(workspace=str(self.root),
                           session=self.old, title="Current"), paused=["GM"], CL="proof", GM="keep",
                           watcher={"pid":1234}, unrelated="unchanged")
        self.path = self.local/"desk.json"
        self.path.write_text(json.dumps(self.config))
        self.board = dict(routes={"CL":dict(target=self.config["cl_target"], pickup="off",
                          status="Return executable matches"),"GM":dict(paused=True)},
                          watcher="running", senders=["CL"], thread="return", exchanges=[])
        mock = patch.object(dest, "routes", return_value=self.board)
        mock.start()
        self.addCleanup(mock.stop)

    def session(self, title, **kw):
        sid = "local_"+str(uuid4())
        data = dict(sessionId=sid, cwd=str(self.root), originCwd=str(self.root),
                    title=title, isArchived=False, summary="PRIVATE")
        data.update(kw)
        (self.folder/(sid+".json")).write_text(json.dumps(data))
        return sid

    def preview(self):
        return dest.snapshot(self.root, self.directory, self.store)

    def choose(self, body):
        return dest.select(self.root, self.directory, body, self.store)

    def test_project_filter_and_minimal_fields(self):
        self.session("RoseC", cwd="other")
        self.session("Mixed", originCwd="other")
        self.session("Archived", isArchived=True)
        self.session("Mismatch", sessionId=self.old)
        before = self.path.read_bytes()
        view = self.preview()
        self.assertEqual([r["session"] for r in view["choices"]], [self.old, self.new])
        self.assertNotIn("PRIVATE", json.dumps(view))
        self.assertEqual(before, self.path.read_bytes())
        self.assertEqual(list(self.local.iterdir()), [self.path])

    def test_explicit_switch_preserves_other_settings_and_backup(self):
        raw = self.path.read_bytes()
        result = self.choose(dict(session=self.new,revision=self.preview()["revision"]))
        self.assertEqual(result, {"title":"Next","session":self.new})
        self.config["cl_target"].update(result)
        self.assertEqual(json.loads(self.path.read_bytes()), self.config)
        self.assertEqual(next(self.local.glob("desk-before-*.json")).read_bytes(), raw)

    def test_no_switch_on_profile_or_config_drift(self):
        action = dict(session=self.new, revision=self.preview()["revision"])
        self.session("Additional")
        with self.assertRaises(ValueError):
            self.choose(action)
        action["revision"] = self.preview()["revision"]
        self.path.write_text(json.dumps(self.config, indent=2))
        with self.assertRaises(ValueError):
            self.choose(action)

    def test_active_task_or_pending_request_blocks_switch(self):
        action = dict(session=self.new, revision=self.preview()["revision"])
        with exclusive(self.local), self.assertRaises(OSError):
            self.choose(action)
        self.board["exchanges"] = [dict(recipient="CL",phase="request pending")]
        with self.assertRaises(ValueError):
            self.choose(action)
        self.assertEqual(json.loads(self.path.read_bytes()),self.config)

    def test_unknown_target_and_extra_instructions_rejected(self):
        action = dict(session=self.session("Other", cwd="Wrong"), revision=self.preview()["revision"])
        with self.assertRaises(ValueError):
            self.choose(action)
        with self.assertRaises(ValueError):
            self.choose(dict(action, session=self.new, command="invalid"))
        self.assertEqual(json.loads(self.path.read_bytes()), self.config)

    def test_duplicate_profile_anchor_is_ambiguous(self):
        other = self.folder.parent/str(uuid4())
        other.mkdir()
        (other/(self.old+".json")).write_text("{}")
        with self.assertRaises(ValueError):
            self.preview()
