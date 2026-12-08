# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Read-only relay projection. All files and process observations are fixtures."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.crucible.relay_reference import exchange, routes


class BoardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = p = Path(temp.name)
        (p / "rss-local").mkdir()
        (p / "state").mkdir()
        self.row = dict(id="example", status="waiting", recipient="CL", task="work",
                        subject="review", updated_at="2026-01-02", verdict=None,
                        request_sha256="a"*64, reply_sha256=None, reply_ack_sha256=None,
                        evidence="PRIVATE", body="PRIVATE")
        self.write("state/relay-desk.json", dict(project="RSS", schema_version=3,
                   mailbox_sha256="m", relays=[self.row]))
        self.pin = dict(recipient="CX", project="RSS", synthetic=False, mailbox_sha256="m",
                        thread_id="return", thread_cwd=str(p), executable=str(p/"host"),
                        executable_sha256=hashlib.sha256(b"host").hexdigest())
        (p/"host").write_bytes(b"host")
        digests = []
        for role in ("CL", "GM"):
            self.write(role, dict(self.pin, sender=role))
            digests.append(hashlib.sha256((p/role).read_bytes()).hexdigest())
        self.settings = dict(workspace=str(p), desk=str(p), pins=str(p), CL="CL", GM="GM",
                             cl_target=dict(title="fixture", session="id", workspace=str(p)),
                             watcher=dict(pid=123, created="100", pins=digests, mode="normal"))
        self.write("rss-local/desk.json", self.settings)

    def write(self, name, data):
        (self.root/name).write_text(json.dumps(data), encoding="utf-8")

    def board(self, state="running", created="100"):
        with patch("tools.crucible.activity.identity", return_value=(state, created)):
            return routes(self.root, self.root, board=True)

    def test_projection_is_read_only(self):
        def tree():
            return {f: (f.read_bytes(), f.stat().st_mtime_ns)
                    for f in self.root.rglob("*") if f.is_file()}
        before = tree()
        data = self.board()
        self.assertEqual(data["watcher"], "running")
        self.assertEqual(data["routes"]["CL"]["target"]["title"], "fixture")
        self.assertNotIn("PRIVATE", json.dumps(data))
        self.assertNotIn("target", routes(self.root, self.root)["CL"])
        self.assertEqual(before, tree())

    def test_request_and_reply_directions(self):
        self.assertEqual(exchange(self.row)["phase"], "request pending")
        self.row.update(request_ack_sha256="a"*64)
        self.assertEqual(exchange(self.row)["phase"], "awaiting reply")
        for status in ("advisory", "blocked", "needs_cr", "corroborated"):
            reply = dict(self.row, status=status, reply_sha256="b"*64, verdict="PASS")
            r = exchange(reply)
            self.assertEqual((r["sender"], r["recipient"], r["phase"]), ("CL","CX","reply pending"))
            self.assertEqual(exchange(dict(reply, reply_ack_sha256="b"*64))["phase"], "acknowledged")

    def test_bad_receipts_are_not_successes(self):
        for delta in [dict(request_ack_sha256="x"), dict(status="unknown"),
                      dict(status="blocked"), dict(status="blocked", reply_sha256="b", reply_ack_sha256="c")]:
            with self.assertRaises(ValueError):
                exchange(dict(self.row, **delta))

    def test_reused_pid_and_unknown_process(self):
        self.assertEqual(self.board(created="200")["watcher"], "ended")
        self.assertEqual(self.board("unknown", None)["watcher"], "unknown")

    def test_changed_host_and_pin(self):
        (self.root/"host").write_bytes(b"changed")
        self.assertEqual(self.board()["routes"]["GM"]["status"], "Return executable changed")
        self.write("GM", dict(self.pin, sender="GM", extra=True))
        self.assertEqual(self.board()["watcher"], "pins changed")

    def test_wrong_return_thread_rejected(self):
        self.write("GM", dict(self.pin, sender="GM", thread_id="other"))
        with self.assertRaises(ValueError):
            self.board()

    def test_cl_only_does_not_open_gm(self):
        self.settings["paused"] = ["GM"]
        watcher = self.settings["watcher"]
        watcher.update(senders=["CL"], pins=watcher["pins"][:1])
        self.write("rss-local/desk.json", self.settings)
        (self.root/"GM").unlink()
        with patch("tools.crucible.relay_reference.gm_reference") as lookup:
            data = self.board()
            lookup.assert_not_called()
        self.assertEqual((data["watcher"], data["senders"]), ("running", ["CL"]))
        self.assertTrue(data["routes"]["GM"]["paused"])
        watcher["senders"] = ["CL", "GM"]
        self.write("rss-local/desk.json", self.settings)
        with self.assertRaises(ValueError):
            self.board()

    def test_wake_before_and_after_reply(self):
        self.write("rss-local/cl-watch.json", dict(session="id", state="woke", relay=self.row["id"]))
        self.assertEqual(self.board()["routes"]["CL"]["pickup"], "woke for example")
        self.row.update(status="advisory", reply_sha256="a"*64, verdict="PASS")
        self.write("state/relay-desk.json", dict(project="RSS", schema_version=3,
                   mailbox_sha256="m", relays=[self.row]))
        self.assertEqual(self.board()["routes"]["CL"]["pickup"], "awaiting rearm")

    def test_receipt_is_bound_to_reply_and_thread(self):
        digest = "b"*64
        self.row.update(id="RSS-R-0042", status="needs_cr", reply_sha256=digest, verdict="PASS")
        self.write("state/relay-desk.json", dict(project="RSS", schema_version=3,
                   mailbox_sha256="m", relays=[self.row]))
        self.assertEqual(self.board()["exchanges"][0]["cue"], "no receipt")
        (self.root/"state/relay-thread-cues").mkdir()
        path = f"state/relay-thread-cues/RSS-R-0042-{digest}.json"
        receipt = dict(schema_version=1, project="RSS", sender="CL", recipient="CX", synthetic=False,
                       id="RSS-R-0042", sha256=digest, thread_id="return", status="queued",
                       message_id="12345678-1234-1234-1234-123456789abc")
        for change, expected in [({}, "queued"), ({"status":"held"}, "held"),
                                 ({"thread_id":"other"}, "unconfirmed"), ({"sender":"GM"}, "unconfirmed"),
                                 ({"sha256":"0"*64}, "unconfirmed"), ({"synthetic":True}, "unconfirmed")]:
            self.write(path, dict(receipt, **change))
            item = self.board()["exchanges"][0]
            self.assertEqual((item["cue"], item["phase"]), (expected, "reply pending"))
            self.assertNotIn("message_id", item)

    def test_absent_config_and_missing_active_pin(self):
        (self.root/"CL").unlink()
        with self.assertRaises(FileNotFoundError):
            self.board()
        (self.root/"rss-local/desk.json").unlink()
        self.assertEqual(self.board(), {})

    def test_no_cross_project_target(self):
        self.settings["cl_target"]["workspace"] = "other"
        self.write("rss-local/desk.json", self.settings)
        self.assertNotIn("target", self.board()["routes"]["CL"])
        self.settings["workspace"] = str(self.root/"other")
        self.write("rss-local/desk.json", self.settings)
        with self.assertRaises(ValueError):
            self.board()
