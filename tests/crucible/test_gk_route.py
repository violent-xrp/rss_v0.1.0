# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Offline destination and cue checks. No app or transport calls."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from uuid import uuid4

from tools.crucible.gk_route import ROLE, attended_cue, board_status, project_id


class DirectTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = root = Path(tmp.name)
        self.local = root / "rss-local"
        self.local.mkdir()
        (root / "state").mkdir()
        self.exe = root / "Grok Bot.exe"
        self.exe.write_bytes(b"fixture")
        (self.local / "desk.json").write_text(json.dumps(dict(workspace=str(root), desk=str(root))))
        self.pin = dict(project="RSS", workspace=project_id(root), mailbox_sha256="b"*64,
                        recipient=ROLE, agent=str(uuid4()), thread="001234abcd",
                        executable=str(self.exe), executable_sha256=hashlib.sha256(b"fixture").hexdigest())
        self.rid = "RSS-R-0031"
        request = (f"Project: RSS\nMailbox SHA-256: {'b'*64}\nRelay: {self.rid}\n"
                   f"Task: BUILD-03\nCandidate SHA-256: {'c'*64}\nRequest binding: {'d'*64}\n"
                   f"From: CX\nTo: {ROLE}\nTitle: PRIVATE")
        self.digest = hashlib.sha256(request.encode()).hexdigest()
        self.row = dict(id=self.rid, request=request, request_sha256=self.digest, recipient=ROLE,
                        status="waiting", request_ack_sha256=None, reply_sha256=None)
        self.write(self.pin, self.row)

    def write(self, pin, *rows):
        (self.local / "gk-direct.json").write_text(json.dumps(pin))
        (self.root / "state/relay-desk.json").write_text(json.dumps(dict(
            project="RSS", schema_version=3, mailbox_sha256="b"*64, relays=rows)))

    def preview(self):
        return attended_cue(self.root, self.local, self.rid, self.digest)

    def test_shared_chat_requires_observed_cue_bound_reply_and_same_cx(self):
        from tools.crucible.lane_control import update
        project = project_id(self.root)
        resume = dict(project=project, revision=0, lane=ROLE, pause=False)
        config = dict(workspace=str(self.root), desk=str(self.root), pins=str(self.local), CL="cl.json")
        config[ROLE] = "gk.json"
        (self.local / "desk.json").write_text(json.dumps(config))
        cl = dict(project="RSS", sender="CL", recipient="CX", synthetic=False,
                  mailbox_sha256="b"*64, thread_id=str(uuid4()))
        (self.local / "cl.json").write_text(json.dumps(cl))
        gk = self.local / "gk.json"
        gk.write_text(json.dumps(dict(cl, sender=ROLE)))
        reply = "\n".join(self.row["request"].splitlines()[:6]+["From: "+ROLE, "To: CX", "Verdict: PASS"])
        rh = hashlib.sha256(reply.encode()).hexdigest()
        row = dict(self.row, reply=reply, reply_to=self.rid, request_ack_sha256=self.digest,
                   reply_sha256=rh, status="corroborated", verdict="PASS")
        pin = dict(self.pin, mode="attended-main-bot", heading="GK",
                   evidence=dict(id=self.rid, request_sha256=self.digest, reply_sha256=rh,
                                 return_pin_sha256=hashlib.sha256(gk.read_bytes()).hexdigest()))
        del pin["thread"], pin["agent"]
        self.write(pin, row)
        with self.assertRaises(ValueError):
            update(self.local, project, resume)
        receipts = self.local / "gk-outbound"
        receipts.mkdir()
        (receipts / f"{self.rid}-{self.digest}.json").write_text(json.dumps(dict(
            project="RSS", sender="CX", recipient=ROLE, id=self.rid, sha256=self.digest,
            mode=pin["mode"], status="observed_in_direct_chat")))
        for change in (dict(reply=reply+"!"), dict(request_ack_sha256=None), dict(reply_to="RSS-R-0002")):
            self.write(pin, dict(row, **change))
            with self.assertRaises(ValueError):
                update(self.local, project, resume)
        self.write(pin, row)
        self.assertIn("Paused", board_status(self.root, self.local))
        self.assertEqual(update(self.local, project, resume)["paused"], [])
        self.assertIn("attended Project RSS", board_status(self.root, self.local))
        (self.local / "cl.json").write_text(json.dumps(dict(cl, thread_id=str(uuid4()))))
        self.assertIn("Held", board_status(self.root, self.local))

    def test_exact_thread_no_body_or_writes(self):
        def files():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        before = files()
        data = self.preview()
        self.assertEqual(data["link"], f"grokbot://app/v1/thread?agent={self.pin['agent']}&id=001234abcd")
        self.assertEqual(data["status"], "preview only")
        self.assertIn("Project RSS", data["cue"])
        self.assertIn(self.digest, data["cue"])
        self.assertNotIn("PRIVATE", str(data))
        self.assertIn("attended", board_status(self.root, self.local))
        self.assertEqual(files(), before)

    def test_mixed_project_invalid_thread_and_changed_app_held(self):
        for change in (dict(project="Rose Continuum"), dict(workspace="foreign"), dict(agent="GK"),
                       dict(thread=None), dict(thread="001234abcd&agent=wrong"), dict(mailbox_sha256="a"*64)):
            self.write(dict(self.pin, **change), self.row)
            self.assertIn("Held", board_status(self.root, self.local))
            with self.assertRaises(ValueError):
                self.preview()
        self.write(self.pin, self.row)
        self.exe.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "executable hash"):
            self.preview()
        (self.local / "gk-direct.json").unlink()
        self.assertIn("thread needed", board_status(self.root, self.local))

    def test_wrong_recipient_stale_digest_and_duplicate_refused(self):
        for change in (dict(recipient="CL"), dict(request="wrong"), dict(status="superseded"),
                       dict(request_ack_sha256=self.digest), dict(reply_sha256=self.digest)):
            self.write(self.pin, dict(self.row, **change))
            with self.assertRaises(ValueError):
                self.preview()
        self.write(self.pin, self.row, self.row)
        with self.assertRaises(ValueError):
            self.preview()

    def test_board_endpoint_exposes_status_only(self):
        from http.client import HTTPConnection
        import threading
        from unittest.mock import patch
        from tools.crucible.workbench import Workbench
        from tools.crucible.workbench_server import WorkbenchServer

        workspace = Path(__file__).resolve().parents[2]
        self.pin["workspace"] = project_id(workspace)
        self.write(self.pin, self.row)
        (self.local / "desk.json").write_text(json.dumps(dict(workspace=str(workspace), desk=str(self.root))))
        server = WorkbenchServer(0, Workbench(workspace, state_dir=self.root))
        self.addCleanup(server.server_close)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        conn = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
        self.addCleanup(conn.close)
        with patch("tools.crucible.relay_reference.routes", return_value={"routes": {}}):
            conn.request("GET", "/api/relay-board", headers={"X-Crucible-Token": server.token})
            response = conn.getresponse()
            self.assertEqual(response.status, 200)
            data = json.loads(response.read())
        self.assertIn("attended", data["gk_direct"])
        for private in (self.pin["agent"], self.pin["thread"], "PRIVATE", str(self.exe)):
            self.assertNotIn(private, str(data))
