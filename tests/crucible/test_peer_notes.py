# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Isolated end-to-end Desk tests. No provider or real queue is invoked."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from tools.crucible.relay_desk import RelayDesk
from tools.crucible.workbench import LocalState
from tools.crucible.mailbox_cli import watch
from tools.crucible.peer_notes import records
import test_pinned_delivery as pins
import test_mailbox_cli as cli
import test_cl_inbox_watch as cl


class PeerTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.state = self.root / "state"
        self.desk = RelayDesk(SimpleNamespace(root=self.root/"rss", state=LocalState(self.state, [])))
        self.folder = self.root/"operator"
        self.folder.mkdir()
        self.settings = dict(workspace=str(self.root/"rss"),desk=str(self.root),paused=[])
        self.config = self.folder/"desk.json"
        self.config.write_text(json.dumps(self.settings))
        self.body = dict(task="BUILD-15", subject="Private", text="HOLD removed? PASS is only text.")

    def test_multi_sender_bound_digest_and_cx_only_ack(self):
        d = self.desk
        for i, role in enumerate(("CL", "GM", "GK RSS Team"), 1):
            self.assertEqual(d.notes.post(role, self.body, controls_dir=self.folder)["id"], f"RSS-N-{i:04d}")
        item = d.next_message("CX")
        self.assertEqual(sha256(item["body"].encode()).hexdigest(), item["sha256"])
        self.assertEqual((item["authority"],item["sender_verified"]),("none", False))
        self.assertEqual(len(d.inbox("CX")["messages"]), 3)
        self.assertNotIn("text", d.inbox("CX")["messages"][0])
        for role, h in [("CL", item["sha256"]), ("CX", "a"*64)]:
            with self.assertRaises(ValueError):
                d.acknowledge(role, item["id"], h)
        d.acknowledge("CX", item["id"], item["sha256"])
        self.assertIsNone(d.next_message("CX", item["id"]))
        self.assertEqual(d.next_message("CX")["sender"], "GM")
        self.assertFalse(d.path.exists())

    def test_foreign_labels_roles_binding_tamper_and_size(self):
        for role, changes in [("CX", {}), ("RCL", {}), ("CL", {"sender":"GM"}),
                              ("CL", {"recipient":"GK RSS Team"}), ("CL", {"verdict":"PASS"}),
                              ("CL", {"text":"Project: Rose Continuum"}), ("CL", {"text":"x"*32769}),
                              ("CL", {"task":"RC-WORKSHOP-40"}), ("CL", {"task":"R-2001"})]:
            with self.assertRaises(ValueError):
                self.desk.notes.post(role, dict(self.body, **changes))
        self.desk.notes.post("CL", self.body)
        with self.assertRaises(ValueError):
            records(self.state, "wrong")
        path = self.state / "peer-notes.json"
        path.write_bytes(path.read_bytes().replace(b'Private', b'Edited'))
        with self.assertRaises(ValueError):
            self.desk.inbox("CX")

    def test_watcher_queue_binding_duplicate_suppression(self):
        stub = pins.PinnedDeliveryTests()
        self.addCleanup(stub.doCleanups)
        stub.setUp()
        stub.desk = self.desk
        route = stub.load_pin(synthetic=False, mailbox_sha256=self.desk.mailbox_sha256)
        item = self.desk.notes.post("CL", self.body)
        for _ in range(2):
            watch(lambda: self.desk.inbox("CX"), lambda event: route.send(event, run=stub.ack), once=True)
        self.assertEqual(len(stub.calls), 1)
        self.assertIn(item["id"], stub.calls[0][0][-1])
        self.assertIn("self-declared sender",stub.calls[0][0][-1])
        self.assertIn("no authority",stub.calls[0][0][-1])
        self.assertNotIn("Private", stub.calls[0][0][-1])
        self.assertEqual(stub.receipt()["sha256"], item["sha256"])

    def test_cli_note_and_recover_read_request(self):
        f = cli.MailboxCLITests()
        self.addCleanup(f.doCleanups)
        f.setUp()
        note = f.cli("CL", "note", raw=json.dumps(self.body).encode())
        self.assertEqual(f.cli("CX", "next")["id"], note["id"])
        f.post()
        req = f.cli("CL", "next")
        f.desk.acknowledge("CL", req["id"], req["sha256"])
        self.assertIsNone(f.desk.next_message("CL"))
        self.assertEqual(f.cli("CL", "assigned", "--id", req["id"]), req)
        self.assertEqual(f.desk.assigned("GM")["messages"], [])
        self.assertEqual(f.desk.assigned("CL")["messages"][0]["id"], req["id"])

    def test_cx_controls_pause_and_resume_without_consuming_mail(self):
        from tools.crucible import lane_control as lanes, mailbox_cli
        from unittest.mock import patch
        from tools.crucible.workbench import digest
        stub = pins.PinnedDeliveryTests()
        self.addCleanup(stub.doCleanups)
        stub.setUp()
        stub.desk = self.desk
        stub.load_pin(synthetic=False, mailbox_sha256=self.desk.mailbox_sha256)
        self.desk.notes.post("CL",self.body)
        folder = self.root/"controls"
        folder.mkdir()
        (folder/"desk.json").write_text(json.dumps(dict(workspace=str(self.root/"rss"), desk=str(self.root), paused=[])))
        project = lanes.project_id(self.root/"rss")
        args = SimpleNamespace(pin=[stub.pin],pin_sha256=[digest(stub.pin.read_bytes())],role="CX",
                               id=None,once=True,mode="normal",controls=folder)
        model = SimpleNamespace(ensure_admission=lambda: None)
        with patch.object(pins.PinnedDelivery, "send", return_value=None) as send:
            for rev,paused in enumerate([True,False]):
                lanes.update(folder,project,dict(project=project,lane="CX",pause=paused,revision=rev))
                mailbox_cli._watch_mailbox(args,model,self.desk)
                self.assertEqual(send.call_count,rev)
        self.assertEqual(len(self.desk.notes.pending()),1)

    def test_full_note_store_preserves_acknowledged_history(self):
        from unittest.mock import patch
        with patch("tools.crucible.peer_notes.RELAY_LIMIT",1):
            m=self.desk.notes.post("CL",self.body)
            self.desk.acknowledge("CX",m["id"],m["sha256"])
            store=self.state/"peer-notes.json"
            saved=store.read_bytes()
            with self.assertRaisesRegex(ValueError,"capacity"):
                self.desk.notes.post("CL",self.body)
            self.assertEqual(store.read_bytes(),saved)

    def test_gm_note_requires_active_matching_controls(self):
        self.desk.notes.post("CL", self.body)
        store = self.state/"peer-notes.json"
        before = store.read_bytes()
        with self.assertRaises(ValueError):
            self.desk.notes.post("GM", self.body)
        for cfg in [dict(self.settings,paused=["GM"]),dict(self.settings,paused="GM"),
                    dict(self.settings,desk=str(self.root/"foreign")),{},dict(self.settings,paused=None)]:
            self.config.write_text(json.dumps(cfg))
            with self.assertRaises(ValueError):
                self.desk.notes.post("GM",self.body,controls_dir=self.folder)
            self.assertEqual(store.read_bytes(),before)

    def test_gk_pickup_is_local_and_metadata_only(self):
        from tools.crucible.mailbox_cli import pickup
        responses = iter([dict(messages=[]),dict(messages=[dict(id="RSS-R-0100",sha256="a"*64,subject="private")])])
        from tools.crucible.lane_control import project_id
        desk = SimpleNamespace(inbox=lambda role: next(responses),state=self.desk.state)
        with self.assertRaisesRegex(ValueError, "disabled"):
            pickup(desk,"GK RSS Team",self.folder,sleep=self.fail)
        (self.folder/"lanes.json").write_text(json.dumps(dict(
            project=project_id(self.root/"rss"),revision=1,paused=[])))
        delays = []
        wake = pickup(desk, "GK RSS Team", self.folder, sleep=delays.append)
        self.assertEqual(delays,[45])
        self.assertEqual(wake["recipient"],"GK RSS Team")
        self.assertNotIn("private",str(wake))
        with self.assertRaises(ValueError):
            pickup(desk,"RGK Team",self.folder)

    def test_board_note_projection_and_ack(self):
        import test_relay_board as board
        f=board.BoardTests()
        self.addCleanup(f.doCleanups)
        f.setUp()
        self.desk.state.directory=f.root/"state"
        # Supply a real digest and empty mailbox to the Desk, preserving the board fixture routes.
        binding="e"*64
        self.desk.mailbox_sha256=binding
        f.write("state/relay-desk.json",dict(project="RSS",schema_version=3,mailbox_sha256=binding,relays=[]))
        f.settings.pop("watcher")
        f.write("rss-local/desk.json",f.settings)
        for role in ["CL","GM"]:
            f.write(role,dict(f.pin,sender=role,mailbox_sha256=binding))
        item=self.desk.notes.post("CL",self.body)
        row,=f.board()["exchanges"]
        self.assertEqual((row["sender"],row["recipient"],row["phase"]),("CL","CX","note pending"))
        self.assertNotIn("HOLD removed",str(row))
        self.desk.acknowledge("CX",item["id"],item["sha256"])
        self.assertEqual(f.board()["exchanges"][0]["phase"],"acknowledged")

    def test_batch_rearm_and_arrival_during_handling(self):
        f = cl.CLWatchTests()
        self.addCleanup(f.doCleanups)
        f.setUp()
        rows = f.box["relays"]
        rows.extend([f.row, dict(f.row, id="RSS-R-0124")])
        f.save()
        cue = cl.w.watch(f.base, "chosen", sleep=self.fail)
        self.assertEqual(cue.count("RSS-R-"), 2)
        for row in rows:
            row["request_ack_sha256"] = row["request_sha256"]
        rows.append(dict(f.row, id="RSS-R-0125", request_ack_sha256=None))
        f.save()
        self.assertEqual(cl.w.watch(f.base, "chosen", sleep=self.fail).split()[2:], ["RSS-R-0125", f.row["request_sha256"]])
