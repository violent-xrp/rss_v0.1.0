# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Synthetic integration tests for the RSS mailbox and local delivery cues."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).absolute().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.crucible.mailbox_cli import watch
from tools.crucible.navigation import NavigationError
from tools.crucible.relay_desk import RelayDesk
from tools.crucible.workbench import Workbench
import test_crucible_navigation as navigation_fixture


class MailboxCLITests(unittest.TestCase):
    write = navigation_fixture.CrucibleNavigationTests.write
    save = navigation_fixture.CrucibleNavigationTests.save

    def setUp(self):
        navigation_fixture.CrucibleNavigationTests.setUp(self)
        self.external = tempfile.TemporaryDirectory(prefix="rss-mailbox-cli-")
        self.addCleanup(self.external.cleanup)
        self.state_dir = Path(self.external.name) / "rss"
        self.desk = RelayDesk(Workbench(self.root, state_dir=self.state_dir))
        self.request = {"task": "BUILD-03", "recipient": "CL", "subject": "Synthetic CLI handoff",
                        "files": ["tools/example.py"], "ask": "Review these synthetic bytes only.",
                        "evidence": ""}

    def cli(self, role, *args, raw=b"", expect=0, state_dir=None):
        result = subprocess.run([
            sys.executable, "-I", "-S", "-B", "-X", "utf8",
            str(ROOT / "tools/crucible/sigil_crucible.py"), "--root", str(self.root),
            "mailbox", "--state-dir", str(state_dir or self.state_dir), "--role", role, *args,
        ], input=raw, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, expect, (args, result.stdout, result.stderr))
        if expect:
            self.assertEqual(result.stdout, b"")
            return result.stderr.decode("utf-8")
        return json.loads(result.stdout) if result.stdout else None

    def post(self):
        return self.cli("CX", "post", raw=json.dumps(self.request).encode())

    def test_frozen_cx_watch_and_exclusive_mailbox_lock(self):
        from tools.crucible import mailbox_cli as cli
        from tools.crucible.workbench import digest

        base = Path(self.external.name)
        controls = base / "controls"
        controls.mkdir()
        state = base / "state"
        desk = RelayDesk(Workbench(self.root, state_dir=state))
        image, code = cli.watcher_image()
        with self.assertRaisesRegex(NavigationError, "changed since review"):
            cli.freeze_watcher(controls, dict(code, sha256="0" * 64))
        self.assertFalse(list(controls.iterdir()))
        archive = cli.freeze_watcher(controls, code)
        self.assertEqual(archive.read_bytes(), image)
        with self.assertRaises(FileExistsError):
            cli.freeze_watcher(controls, code)
        exe = base / "codex.exe"
        exe.write_bytes(b"Never execute this fixture")
        pin = base / "cl.json"
        pin.write_text(json.dumps(dict(
            project="RSS", sender="CL", recipient="CX", synthetic=False,
            mailbox_sha256=desk.mailbox_sha256, thread_id="bf93ba68-4d41-49d3-a299-029d4122c4b4",
            thread_cwd=str(base), executable=str(exe), executable_sha256=digest(exe.read_bytes()))))
        settings = dict(desk=str(base), workspace=str(self.root), paused=["GM"], watcher=dict(code=code))
        config = controls / "desk.json"
        config.write_text(json.dumps(settings))

        def check(expected, error=b""):
            result = subprocess.run([
                sys.executable, "-I", "-S", "-B", "-X", "utf8", str(archive),
                "--root", str(self.root), "mailbox", "--state-dir", str(state), "--role", "CX",
                "watch", "--controls", str(controls), "--once", "--pin", str(pin),
                "--pin-sha256", digest(pin.read_bytes()),
            ], cwd=base, capture_output=True, timeout=30)
            self.assertEqual(result.returncode, expected, result.stderr)
            self.assertIn(error, result.stderr)
            self.assertEqual(result.stdout, b"")
            self.assertFalse((state / "relay-thread-cues").exists())

        with cli._exclusive_watch(state):
            check(2, b"lock unavailable")
        check(0)
        with self.assertRaisesRegex(NavigationError, "configured frozen watcher"):
            cli._check_image(controls)
        code["files"]["tools/crucible/mailbox_cli.py"] = "0" * 64
        config.write_text(json.dumps(settings))
        check(2, b"module hashes differ")
        archive.write_bytes(image + b"changed")
        check(2, b"path or hash differs")

    def test_cli_round_trip_shares_desk_and_done_only_acknowledges(self):
        posted = self.post()
        relay = posted["id"]
        row, = self.desk.list_relays()["relays"]
        self.assertEqual((row["id"], row["status"]), (relay, "waiting"))
        metadata, = self.cli("CL", "list")["messages"]
        self.assertEqual(metadata["id"], relay)
        self.assertNotIn("body", metadata)
        ping = self.cli("CL", "watch", "--once", "--mode", "speed")
        self.assertEqual((ping["event"], ping["recipient"], ping["id"]),
                         ("relay_pending", "CL", relay))
        self.assertNotIn("body", ping)
        self.assertEqual(self.cli("CX", "list")["messages"], [])
        request = self.cli("CL", "next", "--id", relay)
        self.assertEqual(request["body"], row["request"])
        self.assertEqual(request["sha256"], hashlib.sha256(request["body"].encode()).hexdigest())
        before = self.desk.path.read_bytes()
        self.cli("CL", "done", "--id", relay, "--sha256", "0" * 64, expect=2)
        self.cli("CX", "done", "--id", relay, "--sha256", request["sha256"], expect=2)
        self.assertEqual(self.desk.path.read_bytes(), before)
        acknowledged = self.cli("CL", "done", "--id", relay, "--sha256", request["sha256"])
        self.assertTrue(acknowledged["acknowledged"])
        self.assertEqual(self.cli("CL", "list")["messages"], [])
        self.assertEqual(self.desk.list_relays()["relays"][0]["status"], "waiting")
        with self.assertRaisesRegex(NavigationError, "pending RSS relay"):
            self.desk.cue({"id": relay, "recipient": "CL"})

        raw = request["reply_template"].replace("<PASS|HOLD|CORRECTIONS>", "PASS").replace(
            "<review body>", "Synthetic review.\n").replace("\n", "\r\n").encode("utf-8")
        roadmap_before = (self.root / "ROADMAP.md").read_bytes()
        result = self.cli("CL", "post", "--id", relay, raw=raw)
        self.assertEqual(result["status"], "needs_cr")
        response = self.cli("CX", "next")
        self.assertEqual(response["body"].encode("utf-8"), raw)
        self.assertEqual(response["sha256"], hashlib.sha256(raw).hexdigest())
        self.cli("CX", "done", "--id", relay, "--sha256", response["sha256"])
        self.assertEqual(self.cli("CX", "list")["messages"], [])
        self.assertEqual(self.desk.list_relays()["relays"][0]["status"], "needs_cr")
        self.assertEqual((self.root / "ROADMAP.md").read_bytes(), roadmap_before)

    def test_gk_and_gm_use_separate_direct_inboxes_and_return_to_cx(self):
        before = (self.root / "ROADMAP.md").read_bytes()
        rows = {}
        for role in ("GK RSS Team", "GM"):
            rows[role] = self.cli("CX", "post", raw=json.dumps({**self.request, "recipient": role}).encode())
        for role, expected in (("GK RSS Team", "corroborated"), ("GM", "advisory")):
            with self.subTest(role=role):
                relay_id = rows[role]["id"]
                ping = self.cli(role, "watch", "--once", "--mode", "speed")
                self.assertEqual((ping["id"], ping["recipient"]), (relay_id, role))
                self.assertNotIn("body", ping)
                messages = self.cli(role, "list")["messages"]
                self.assertEqual([item["id"] for item in messages], [relay_id])
                request = self.cli(role, "next", "--id", relay_id)
                self.assertIn("through the RSS mailbox", request["body"])
                raw = request["reply_template"].replace("<PASS|HOLD|CORRECTIONS>", "PASS").replace(
                    "<review body>", "Synthetic secondary review.").encode("utf-8")
                snapshot = self.desk.path.read_bytes()
                self.cli("CL", "post", "--id", relay_id, raw=raw, expect=2)
                self.assertEqual(self.desk.path.read_bytes(), snapshot)
                result = self.cli(role, "post", "--id", relay_id, raw=raw)
                self.assertEqual(result["status"], expected)
        inbox = self.cli("CX", "list")["messages"]
        self.assertEqual([(row["sender"], row["status"]) for row in inbox],
                         [("GK RSS Team", "corroborated"), ("GM", "advisory")])
        self.assertEqual((self.root / "ROADMAP.md").read_bytes(), before)
        self.cli("RGM", "list", expect=2)

    def test_foreign_store_and_reviewer_route_fail_closed(self):
        raw = json.dumps({**self.request, "recipient": "RCL"}).encode()
        self.cli("CX", "post", raw=raw, expect=2)
        self.assertFalse(self.desk.path.exists())
        self.post()
        other = Path(self.external.name) / "other-project"
        other.mkdir()
        copied = other / "relay-desk.json"
        copied.write_bytes(self.desk.path.read_bytes())
        before = copied.read_bytes()
        self.cli("CL", "watch", "--once", state_dir=other, expect=2)
        self.assertEqual(copied.read_bytes(), before)


    def test_explicit_state_cannot_override_launcher_or_live_inside_worktree(self):
        other = Path(self.external.name) / "other-worktree"
        (other / ".git").mkdir(parents=True)
        state_dir = other / "local" / "mailbox"
        stderr = self.cli("CX", "post", raw=json.dumps(self.request).encode(), expect=2,
                          state_dir=state_dir)
        self.assertIn("outside Git worktrees", stderr)
        self.assertFalse(state_dir.exists())
        override = Path(self.external.name) / "override"
        stderr = self.cli("CX", "--state-dir", str(override), "post", expect=2,
                          raw=json.dumps(self.request).encode())
        self.assertIn("exactly one --state-dir", stderr)
        self.assertFalse(override.exists())
        self.assertFalse(self.desk.path.exists())

class LocalWatchTests(unittest.TestCase):
    def snapshot(self, *numbers):
        return {"project": "RSS", "recipient": "CL", "messages": [
            {"id": f"RSS-R-{number:04d}", "sha256": f"{number:064x}", "sender": "CX",
             "recipient": "CL", "task": "BUILD-03", "subject": "Synthetic watch",
             "body": "Sentinel body must never appear in a local ping"}
            for number in numbers
        ]}

    def test_watch_cadences_and_one_ping_per_id_and_hash(self):
        for mode, interval in (("normal", 600), ("speed", 30)):
            with self.subTest(mode=mode):
                reads = iter((self.snapshot(1), self.snapshot(1, 2), self.snapshot(2)))
                events, delays = [], []

                def sleep(seconds):
                    delays.append(seconds)
                    if len(delays) == 3:
                        raise KeyboardInterrupt

                with self.assertRaises(KeyboardInterrupt):
                    watch(lambda: next(reads), events.append, mode=mode, sleep=sleep)
                self.assertEqual(delays, [interval] * 3)
                self.assertEqual([row["id"] for row in events], ["RSS-R-0001", "RSS-R-0002"])
                self.assertTrue(all("body" not in row for row in events))

    def test_watch_refuses_read_error_without_emitting_or_retrying(self):
        events, delays = [], []

        def broken():
            raise NavigationError("foreign mailbox")

        with self.assertRaisesRegex(NavigationError, "foreign mailbox"):
            watch(broken, events.append, sleep=delays.append)
        self.assertEqual((events, delays), ([], []))
