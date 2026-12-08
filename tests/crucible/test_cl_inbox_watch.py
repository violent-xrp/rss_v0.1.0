# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Disposable CL wait-loop tests. No live relay, Claude invocation or network."""
from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.crucible import cl_inbox_watch as w


class CLWatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        (self.base / "state").mkdir()
        self.config = dict(workspace=str(w.ROOT), desk=str(self.base), pins=str(self.base), CL="pin",
                           cl_target=dict(workspace=str(w.ROOT), session="chosen"))
        self.pin = dict(project="RSS", sender="CL", recipient="CX", synthetic=False, mailbox_sha256="fixture")
        self.row = dict(id="RSS-R-0123", status="waiting", recipient="CL", request="fixture body",
                        request_sha256=hashlib.sha256(b"fixture body").hexdigest(), request_ack_sha256=None)
        self.box = dict(project="RSS", schema_version=3, mailbox_sha256="fixture", relays=[])
        self.save()

    def save(self):
        for name, data in [("desk.json", self.config), ("pin", self.pin), ("state/relay-desk.json", self.box)]:
            (self.base / name).write_text(json.dumps(data), encoding="utf8")

    def test_empty_checks_silent_then_one_wake(self):
        out = io.StringIO()
        ticks = []
        def step(seconds):
            ticks.append(seconds)
            self.assertEqual(out.getvalue(), "")
            self.assertEqual(w.observation(self.base, "chosen"), "watching")
            self.assertLessEqual(len(ticks), 3)
            if len(ticks) == 3:
                self.box["relays"].append(self.row)
                self.save()
        with redirect_stdout(out):
            cue = w.watch(self.base, "chosen", sleep=step)
        self.assertEqual(ticks, [45]*3)
        self.assertEqual(cue, "WAKE inbox RSS-R-0123 "+self.row["request_sha256"])
        self.assertEqual(w.observation(self.base, "chosen"), "awaiting rearm")
        self.assertNotIn("fixture body", (self.base/"cl-watch.json").read_text())
        self.assertEqual(w.read(self.base/"state/relay-desk.json"), self.box)

    def test_skip_other_roles_done_and_drafts(self):
        self.box["relays"] = [dict(self.row, recipient="GM"), dict(self.row, status="draft"),
                              dict(self.row, status="blocked"), dict(self.row, request_ack_sha256=self.row["request_sha256"])]
        self.save()
        self.assertIsNone(w.pending(self.base, "chosen"))

    def test_wrong_session_workspace_or_desk(self):
        with self.assertRaises(ValueError):
            w.pending(self.base, "other")
        for obj, key, value in [(self.config, "workspace", str(self.base)), (self.pin, "synthetic", True),
                                (self.box, "project", "RoseC"), (self.box, "mailbox_sha256", "different")]:
            old = obj[key]
            obj[key] = value
            self.save()
            with self.assertRaises(ValueError):
                w.pending(self.base, "chosen")
            obj[key] = old

    def test_invalid_body_or_id_never_cued(self):
        for delta in (dict(request="changed"), dict(id="invalid")):
            self.box["relays"] = [dict(self.row, **delta)]
            self.save()
            with self.assertRaises(ValueError):
                w.pending(self.base, "chosen")

    def test_duplicate_refused_then_can_rearm(self):
        with w.exclusive(self.base):
            with self.assertRaises(OSError):
                with w.exclusive(self.base):
                    self.fail("duplicate watcher")
        with w.exclusive(self.base):
            pass

    def test_heartbeat_must_match_process_and_session(self):
        self.assertEqual(w.observation(self.base, "chosen"), "off")
        record = dict(session="chosen", checked=w.time.time(), state="watching", pid=123, created="old")
        w.publish(self.base, record)
        with patch.object(w, "identity", return_value=("running", "new")):
            self.assertEqual(w.observation(self.base, "chosen"), "unconfirmed")
        self.assertEqual(w.observation(self.base, "other"), "target changed")
        w.publish(self.base, dict(record, checked=record["checked"]-135))
        self.assertEqual(w.observation(self.base, "chosen"), "stale")
