# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Synthetic pinned-thread transport checks. Never runs Codex."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).absolute().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.crucible.navigation import NavigationError
from tools.crucible.pinned_delivery import PinnedDelivery, ROUTE
from tools.crucible.workbench import LocalState, digest


class PinnedDeliveryTests(unittest.TestCase):
    thread = "bf93ba68-4d41-49d3-a299-029d4122c4b4"
    message = "9d8a6073-2866-4c0f-b89e-d1df25683a2d"
    event = {**ROUTE, "id": "RSS-R-0001", "sha256": "a" * 64, "subject": "private subject"}

    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="rss-pinned-fixture-")
        self.addCleanup(temp.cleanup)
        directory = Path(temp.name)
        cwd = directory / "thread-workspace"
        cwd.mkdir()
        executable = directory / "codex.exe"
        executable.write_bytes(b"Synthetic executable. Never execute.")
        state = LocalState(directory / "state", [cwd])
        self.pending = {**self.event, "body": "private message body"}
        self.desk = SimpleNamespace(state=state, mailbox_sha256="b" * 64, next_message=self.next_message)
        self.pin = directory / "pin.json"
        self.config = {**ROUTE, "mailbox_sha256": self.desk.mailbox_sha256, "thread_id": self.thread,
                       "thread_cwd": str(cwd), "executable": str(executable),
                       "executable_sha256": digest(executable.read_bytes()), "synthetic": True}
        self.calls = []
        self.route = self.load_pin()

    def next_message(self, role, identity):
        self.assertEqual((role, identity), ("CX", "RSS-R-0001"))
        return self.pending

    def load_pin(self, **changes):
        raw = json.dumps({**self.config, **changes}).encode()
        self.pin.write_bytes(raw)
        return PinnedDelivery.load(self.pin, digest(raw), self.desk)

    def ack(self, args, **kwargs):
        self.calls.append((args, kwargs))
        return subprocess.CompletedProcess(
            args, 0, stdout=b"", stderr=f"Queued message {self.message} for thread {self.thread}.\n".encode())

    def receipt(self):
        path, = (self.desk.state.directory / "relay-thread-cues").glob("*.json")
        return json.loads(path.read_bytes())

    def test_only_one_queue_for_exact_pending_message(self):
        event = self.route.send(self.event, run=self.ack)
        self.assertEqual(event["message_id"], self.message)
        self.assertEqual(self.receipt()["status"], "queued")
        argv, options = self.calls[0]
        self.assertEqual(argv[:7], [self.config["executable"], "queue", "-C", self.config["thread_cwd"],
                                   "--thread", self.thread, "--message"])
        self.assertIn("SYNTHETIC CL to CX", argv[7])
        self.assertIn("No action requested", argv[7])
        self.assertNotIn("private", argv[7])
        self.assertEqual(options["timeout"], 15)
        self.assertIsNone(self.route.send(self.event, run=self.ack))
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.pending["body"], "private message body")

    def test_gm_pin_sends_only_its_exact_pending_reply(self):
        route = self.load_pin(sender="GM")
        self.pending = {**self.pending, "sender": "GM"}
        with self.assertRaises(NavigationError):
            route.send(self.event, run=self.ack)
        self.assertEqual(self.calls, [])
        accepted = route.send({**self.event, "sender": "GM"}, run=self.ack)
        self.assertEqual(accepted["sender"], "GM")
        self.assertEqual(self.receipt()["sender"], "GM")
        self.assertIn("SYNTHETIC GM to CX", self.calls[0][0][7])

    def test_pinned_watch_fans_in_only_explicit_reviewer_routes(self):
        from tools.crucible.mailbox_cli import _watch_mailbox

        from tools.crucible.lane_control import project_id
        folder = self.pin.parent/"operator"
        folder.mkdir()
        cfg = dict(workspace=str(self.pin.parent/"rss"),desk=str(self.pin.parent),paused=[])
        (folder/"desk.json").write_text(json.dumps(cfg))
        (folder/"lanes.json").write_text(json.dumps(dict(
            project=project_id(self.pin.parent/"rss"),revision=1,paused=[])))
        pins, hashes = [], []
        for index, sender in enumerate(("GK RSS Team", "GM"), start=1):
            path = self.pin.with_name(f"prepared-{index}.json")
            raw = json.dumps({**self.config, "sender": sender, "synthetic": False}).encode()
            path.write_bytes(raw)
            pins.append(path)
            hashes.append(digest(raw))
        rows = [
            {**self.event, "id": f"RSS-R-{index:04d}", "sender": sender, "task": "BUILD-12"}
            for index, sender in enumerate(("CL", "GM", "GK RSS Team"), start=1)
        ]
        self.desk.inbox = lambda role: {"project": "RSS", "recipient": role, "messages": rows}
        model = SimpleNamespace(ensure_admission=lambda: None)
        args = SimpleNamespace(pin=pins, pin_sha256=hashes, role="CX", id=None, once=True, mode="speed")
        sent = []

        def fake_send(route, event):
            sent.append((route.sender, event["sender"], event["id"]))
            return {"event": "relay_queued"}

        with patch.object(PinnedDelivery, "send", fake_send), patch("tools.crucible.mailbox_cli._emit"):
            with self.assertRaisesRegex(NavigationError,"controls"):
                _watch_mailbox(args,model,self.desk)
            args.controls = folder
            self.assertEqual(_watch_mailbox(args, model, self.desk), 0)
            self.assertEqual(sent, [("GM", "GM", "RSS-R-0002"),
                                    ("GK RSS Team", "GK RSS Team", "RSS-R-0003")])
            args.id = "RSS-R-0001"
            with self.assertRaises(NavigationError):
                _watch_mailbox(args, model, self.desk)

    def test_paused_gm_and_mid_batch_pause_preserve_exact_items(self):
        from tools.crucible import mailbox_cli as cli
        folder = self.pin.parent/"operator"
        folder.mkdir()
        def pause(value):
            (folder/"desk.json").write_text(json.dumps(dict(workspace=str(self.pin.parent/"rss"),
                desk=str(self.pin.parent),paused=["GM"] if value else [])))
        pins, hashes = [], []
        for sender in ("CL", "GM"):
            path = self.pin.with_name(sender+".json")
            raw = json.dumps({**self.config, "sender": sender, "synthetic": False}).encode()
            path.write_bytes(raw)
            pins.append(path)
            hashes.append(digest(raw))
        rows = [dict(self.event, task="BUILD-15"),
                dict(self.event, sender="GM",task="BUILD-15",id="RSS-R-0002"),
                dict(self.event, sender="GM",task="BUILD-15",id="RSS-N-0001")]
        self.desk.inbox=lambda role: dict(project="RSS",recipient=role,messages=rows)
        args=SimpleNamespace(pin=pins,pin_sha256=hashes,role="CX",id=None,once=True,
                             mode="normal",controls=folder)
        sent=[]
        def send(route,event):
            sent.append(event["id"])
            if event["sender"] == "CL":
                pause(True)
        model=SimpleNamespace(ensure_admission=lambda:None)
        with patch.object(PinnedDelivery,"send",send):
            pause(True)
            cli._watch_mailbox(args,model,self.desk)
            self.assertEqual(sent,["RSS-R-0001"])
            sent.clear()
            pause(False)
            args.once=False
            original=cli.watch
            ticks=[]
            def step(seconds):
                ticks.append(seconds)
                self.assertLessEqual(len(ticks),2)
                if len(sent)==1:
                    pause(False)
                else:
                    raise KeyboardInterrupt
            with patch.object(cli,"watch",lambda read,emit,**kw:original(read,emit,sleep=step,**kw)):
                cli._watch_mailbox(args,model,self.desk)
            self.assertEqual(sent,["RSS-R-0001","RSS-R-0002","RSS-N-0001"])

    def run_watcher(self, rows, run, *, once=False, lookup=None, controls=None, extra=()):
        """Use the real watcher and receipts, with a fake queue and two polls."""
        from tools.crucible import mailbox_cli as cli

        route = self.load_pin(synthetic=False)
        args = SimpleNamespace(pin=[self.pin], pin_sha256=[route.pin_sha256], role="CX",
                               id=None, once=once, mode="normal", controls=controls)
        for path in extra:
            args.pin.append(path)
            args.pin_sha256.append(digest(path.read_bytes()))
        self.desk.inbox = lambda role: dict(project="RSS", recipient=role, messages=rows)
        self.desk.next_message = lookup or (lambda role, rid: next(r for r in rows if r["id"] == rid))
        model = SimpleNamespace(ensure_admission=lambda: None)
        watch, send = cli.watch, PinnedDelivery.send
        events, ticks = [], []

        def step(seconds):
            ticks.append(seconds)
            if len(ticks) == 2:
                raise KeyboardInterrupt

        with patch.object(cli, "watch", lambda *a, **kw: watch(*a, sleep=step, **kw)), \
                patch.object(PinnedDelivery, "send", lambda route, e: send(route, e, run=run)), \
                patch.object(cli, "_emit", events.append):
            self.assertEqual(cli._watch_mailbox(args, model, self.desk), 0)
        self.assertEqual(ticks, [] if once else [600, 600])
        return events

    def test_held_cl_does_not_block_gk_and_paused_gk_stays_pending(self):
        from tools.crucible.lane_control import project_id
        folder = self.pin.parent / "operator"
        folder.mkdir()
        (folder / "desk.json").write_text(json.dumps(dict(
            workspace=str(self.pin.parent), desk=str(self.pin.parent), paused=["GM"])))
        gk = "GK RSS Team"
        pin = self.pin.with_name("gk.json")
        pin.write_text(json.dumps(dict(self.config, synthetic=False, sender=gk)))
        first = dict(self.event, task="BUILD-15")
        second = dict(first, sender=gk, id="RSS-R-0002", sha256="b"*64)
        def timeout(argv, **kw):
            raise subprocess.TimeoutExpired(argv, 15)
        self.run_watcher([first], timeout, controls=folder)
        def poll():
            return self.run_watcher([first, second], self.ack, controls=folder, extra=[pin])
        self.assertEqual([e["event"] for e in poll()], ["relay_held"])
        self.assertEqual(self.calls, [])
        (folder / "lanes.json").write_text(json.dumps(dict(
            project=project_id(self.pin.parent), revision=1, paused=[])))
        events = poll()
        self.assertEqual([(e["event"], e["sender"]) for e in events],
                         [("relay_held", "CL"), ("relay_queued", gk)])
        self.assertEqual(events[1]["thread_id"], self.thread)
        self.assertEqual([e["event"] for e in poll()], ["relay_held"])
        self.assertEqual(len(self.calls), 1)
        self.assertIn("GK RSS Team to CX", self.calls[0][0][-1])
        self.assertNotIn("private", str((self.calls[0][0], events)))

    def test_timeout_isolated_across_polls_and_restart(self):
        first = dict(self.event, task="BUILD-15")
        second = dict(first, id="RSS-N-0002", sha256="b" * 64)

        def queue(argv, **options):
            if first["id"] in argv[-1]:
                self.calls.append((argv, options))
                raise subprocess.TimeoutExpired(argv, 15)
            return self.ack(argv, **options)

        events = self.run_watcher([first, second], queue)
        self.assertEqual([e["event"] for e in events], ["relay_held", "relay_queued"])
        self.assertIn("no retry", events[0]["reason"])
        self.assertEqual(events[0]["sender"], "CL")
        self.assertEqual(events[0]["sha256"], first["sha256"])
        self.assertEqual(events[1]["id"], second["id"])
        self.assertNotIn("private", json.dumps(events))
        directory = self.desk.state.directory / "relay-thread-cues"
        receipts = {p.name: p.read_bytes() for p in directory.glob("*.json")}
        self.assertEqual({r["id"]: r["status"] for r in map(json.loads, receipts.values())},
                         {first["id"]: "held", second["id"]: "queued"})
        third = dict(first, id="RSS-R-0003", sha256="c" * 64)
        restarted = self.run_watcher([first, second, third], queue)
        self.assertEqual([(e["event"], e["id"]) for e in restarted],
                         [("relay_held", first["id"]), ("relay_queued", third["id"])])
        self.assertEqual(len(self.calls), 3)
        for name, raw in receipts.items():
            self.assertEqual((directory / name).read_bytes(), raw)

    def test_ack_between_list_and_send_skips_only_that_item(self):
        first = dict(self.event, task="BUILD-15")
        second = dict(first, id="RSS-R-0002")
        events = self.run_watcher([first, second], self.ack,
                                  lookup=lambda role, rid: None if rid == first["id"] else second)
        self.assertEqual([(e["event"], e["id"]) for e in events],
                         [("relay_no_longer_pending", first["id"]), ("relay_queued", second["id"])])
        self.assertEqual(self.receipt()["id"], second["id"])
        self.assertEqual(len(self.calls), 1)

    def test_one_shot_failure_and_persistent_binding_mismatch_still_raise(self):
        first = dict(self.event, task="BUILD-15")
        with self.assertRaisesRegex(NavigationError, "pending RSS relay"):
            self.run_watcher([first], self.ack, lookup=lambda role, rid: dict(first, sha256="d" * 64))
        self.assertEqual(self.calls, [])
        with self.assertRaisesRegex(NavigationError, "held"):
            self.run_watcher([first], lambda *a, **kw: subprocess.CompletedProcess(a, 1), once=True)
        self.assertEqual(self.receipt()["status"], "held")

    def test_unfinished_reservation_blocks_only_its_cue_but_corruption_stops_watch(self):
        first = dict(self.event, task="BUILD-15")
        second = dict(first, id="RSS-R-0002")
        route = self.load_pin(synthetic=False)
        with self.desk.state.lock, self.desk.state.writer():
            path, receipt = route._reserve(first["id"], first["sha256"])
        original = path.read_bytes()
        events = self.run_watcher([first, second], self.ack)
        self.assertEqual([(e["event"], e["id"]) for e in events],
                         [("relay_reserved", first["id"]), ("relay_queued", second["id"])])
        self.assertEqual(path.read_bytes(), original)
        path.write_text(json.dumps(dict(receipt, status="invalid")))
        with self.assertRaisesRegex(NavigationError, "invalid delivery reservation"):
            self.run_watcher([first, dict(second, id="RSS-R-0003")], self.ack)
        self.assertEqual(len(self.calls), 1)

    def test_interrupted_queue_holds_attempt_and_stops_batch(self):
        def interrupt(*args, **kwargs):
            raise KeyboardInterrupt

        first = dict(self.event, task="BUILD-15")
        with self.assertRaisesRegex(NavigationError, "interrupted"):
            self.run_watcher([first, dict(first, id="RSS-R-0002")], interrupt)
        self.assertEqual(self.receipt()["status"], "held")

    def test_wrong_ack_holds_and_never_retries(self):
        def wrong_ack(args, **options):
            self.calls.append(args)
            return subprocess.CompletedProcess(args, 0, stdout=(
                f"Queued message {self.message} for thread {self.message}.\n").encode(), stderr=b"")

        with self.assertRaisesRegex(NavigationError, "held"):
            self.route.send(self.event, run=wrong_ack)
        self.assertEqual(self.receipt()["status"], "held")
        with self.assertRaisesRegex(NavigationError, "no retry"):
            self.route.send(self.event, run=self.ack)
        self.assertEqual(len(self.calls), 1)

    def test_timeout_is_held_and_never_retries(self):
        def timeout(args, **options):
            self.calls.append(args)
            raise subprocess.TimeoutExpired(args, 15)

        with self.assertRaisesRegex(NavigationError, "held"):
            self.route.send(self.event, run=timeout)
        self.assertEqual(self.receipt()["status"], "held")
        with self.assertRaisesRegex(NavigationError, "no retry"):
            self.route.send(self.event, run=self.ack)
        self.assertEqual(len(self.calls), 1)

    def test_foreign_pin_and_stale_reply_fail_before_reservation(self):
        for override in ({"project": "Rose Continuum"}, {"mailbox_sha256": "c" * 64},
                         {"executable_sha256": "d" * 64}, {"thread_id": "thread-name"}):
            with self.subTest(override=override), self.assertRaises(NavigationError):
                self.load_pin(**override)
        self.route = self.load_pin()
        self.pending = None
        with self.assertRaisesRegex(NavigationError, "pending RSS relay"):
            self.route.send(self.event, run=self.ack)
        self.assertFalse((self.desk.state.directory / "relay-thread-cues").exists())
        self.assertEqual(self.calls, [])

    def test_pin_change_and_foreign_sender_never_send(self):
        with self.assertRaisesRegex(NavigationError, "CL to CX"):
            self.route.send({**self.event, "sender": "RCL"}, run=self.ack)
        self.pin.write_bytes(self.pin.read_bytes() + b"\n")
        with self.assertRaisesRegex(NavigationError, "changed"):
            self.route.send(self.event, run=self.ack)
        self.assertEqual(self.calls, [])
