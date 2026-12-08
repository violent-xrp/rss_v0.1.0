# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Relay Desk proofs on isolated RSS worktrees and external state.

AGPLv3; see LICENSE/LICENSE_INDEX.md.
"""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).absolute().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
TESTS = str(Path(__file__).parent)
if TESTS not in sys.path:
    sys.path.insert(0, TESTS)

from tools.crucible.navigation import NavigationError
from tools.crucible.public_inputs import GitObserver
from tools.crucible.relay_desk import RelayDesk
from tools.crucible.workbench import LocalState
import test_crucible_navigation as navigation_fixture


class RelayDeskTests(unittest.TestCase):
    write = navigation_fixture.CrucibleNavigationTests.write
    save = navigation_fixture.CrucibleNavigationTests.save

    def setUp(self):
        navigation_fixture.CrucibleNavigationTests.setUp(self)
        state = tempfile.TemporaryDirectory(prefix="crucible-relay-desk-")
        self.addCleanup(state.cleanup)
        self.state_root = Path(state.name)
        self.model = SimpleNamespace(
            root=self.root, git=GitObserver(),
            state=LocalState(self.state_root / "rss", [self.root]),
        )
        self.desk = RelayDesk(self.model)
        self.request = {"task": "BUILD-03", "recipient": "CL", "subject": "Navigation review",
                        "files": ["tools/example.py"], "ask": "Review only the fixture bytes.",
                        "evidence": "TESTING navigation section"}

    def act(self, row, action, **extra):
        return self.desk.act({"id": row["id"], "action": action, **extra})

    def reply(self, row, verdict="PASS", body="Exact reviewer body."):
        return row["reply_template"].replace("<PASS|HOLD|CORRECTIONS>", verdict).replace("<review body>", body)

    def project_bytes(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()}

    def test_round_trip_is_external_and_preserves_exact_reply(self):
        before = self.project_bytes()
        self.assertEqual(self.desk.list_relays(), {"project": "RSS", "relays": []})
        self.assertFalse(self.model.state.directory.exists())
        draft = self.desk.create(self.request)
        self.assertEqual(draft["id"], "RSS-R-0001")
        self.assertEqual(draft["status"], "draft")
        expected = hashlib.sha256((self.root / "tools/example.py").read_bytes()).hexdigest()
        self.assertEqual(draft["files"], {"tools/example.py": expected})
        self.assertIn(expected, draft["request"])
        self.assertIn("TESTING navigation section", draft["request"])
        with self.assertRaisesRegex(NavigationError, "waiting"):
            self.act(draft, "receive", reply=self.reply(draft))
        self.assertEqual(self.act(draft, "sent")["status"], "waiting")
        raw = self.reply(draft, body="  Keep this spacing.\n</script>\n").replace("\n", "\r\n")
        result = self.act(draft, "receive", reply=raw)
        self.assertEqual(result["status"], "needs_cr")
        self.assertEqual(result["provenance"], "operator-recorded, unverified")
        self.assertEqual(result["reply"], raw)
        self.assertEqual(RelayDesk(self.model).list_relays()["relays"], [result])
        with self.assertRaisesRegex(NavigationError, "waiting"):
            self.act(draft, "receive", reply=raw)
        self.assertEqual(self.project_bytes(), before)
        self.assertEqual(list(self.model.state.directory.iterdir()), [self.desk.path])

    def test_wrong_envelope_or_verdict_keeps_the_original_request_waiting(self):
        draft = self.desk.create(self.request)
        self.act(draft, "sent")
        raw = self.reply(draft)
        before = self.desk.path.read_bytes()
        for old, new in (
                ("Project: RSS", "Project: Rose Continuum"),
                (self.desk.mailbox_sha256, "a" * 64),
                ("RSS-R-0001", "RSS-R-9999"),
                ("Task: BUILD-03", "Task: BUILD-04"),
                (draft["candidate_sha256"], "b" * 64),
                (draft["request_binding"], "c" * 64),
                ("From: CL", "From: RCL"),
                ("To: CX", "To: RCD"),
                ("Verdict: PASS", "Verdict: APPROVED"),
                ("Exact reviewer body.", "  ")):
            with self.subTest(header=old), self.assertRaises(NavigationError):
                self.act(draft, "receive", reply=raw.replace(old, new))
        self.assertEqual(self.desk.path.read_bytes(), before)

    def test_stale_candidate_and_task_bindings_refuse_without_recording_a_reply(self):
        draft = self.desk.create(self.request)
        candidate = self.root / "tools/example.py"
        original = candidate.read_bytes()
        self.write("tools/example.py", "# changed source\n")
        with self.assertRaisesRegex(NavigationError, "bindings changed"):
            self.act(draft, "sent")
        candidate.write_bytes(original)
        self.act(draft, "sent")
        roadmap = self.root / "ROADMAP.md"
        self.write("ROADMAP.md", roadmap.read_text(encoding="utf-8").replace("| Inspect |", "| Review |"))
        with self.assertRaisesRegex(NavigationError, "bindings changed"):
            self.act(draft, "receive", reply=self.reply(draft))
        self.assertEqual(self.desk.list_relays()["relays"][0]["status"], "waiting")

    def test_supersession_and_corroboration_preserve_the_review_lanes(self):
        draft = self.desk.create(self.request)
        self.act(draft, "sent")
        self.act(draft, "supersede")
        with self.assertRaisesRegex(NavigationError, "superseded"):
            self.act(draft, "receive", reply=self.reply(draft))
        corroboration = self.desk.create({**self.request, "recipient": "GK RSS Team"})
        self.assertEqual(corroboration["id"], "RSS-R-0002")
        self.act(corroboration, "sent")
        result = self.act(corroboration, "receive", reply=self.reply(corroboration))
        self.assertEqual(result["status"], "corroborated")
        self.assertEqual(result["review_lane"], "same-family corroboration")
        hold = self.desk.create(self.request)
        self.act(hold, "sent")
        self.assertEqual(self.act(hold, "receive", reply=self.reply(hold, "HOLD"))["status"], "blocked")

    def test_handoff_checks_body_hash_recipient_and_pending_state(self):
        draft = self.desk.create(self.request)
        self.assertEqual(draft["request_sha256"], hashlib.sha256(draft["request"].encode()).hexdigest())
        cue = {"id": draft["id"], "recipient": "CL"}
        with self.assertRaises(NavigationError):
            self.desk.cue(cue)
        before = self.desk.path.read_bytes()
        with self.assertRaises(NavigationError):
            self.act(draft, "sent", request_sha256="0" * 64)
        self.assertEqual(self.desk.path.read_bytes(), before)
        self.act(draft, "sent", request_sha256=draft["request_sha256"])
        before = self.desk.path.read_bytes()
        for mismatch in ({"recipient": "GK RSS Team"}, {"recipient": "RCL"}, {"id": "RSS-R-9999"}):
            with self.subTest(mismatch=mismatch), self.assertRaises(NavigationError):
                self.desk.cue({**cue, **mismatch})
        self.assertEqual(self.desk.cue(cue), {
            "project": "RSS", **cue, "request": draft["request"], "request_sha256": draft["request_sha256"],
        })
        self.assertEqual(self.desk.path.read_bytes(), before)
        self.write("tools/example.py", "# drift before manual re-delivery\n")
        with self.assertRaisesRegex(NavigationError, "bindings changed"):
            self.desk.cue(cue)

    def test_replacement_retires_parent_atomically_and_late_reply_refuses(self):
        parent = self.desk.create(self.request)
        self.act(parent, "sent", request_sha256=parent["request_sha256"])
        original = self.desk.path.read_bytes()
        replacement = {**self.request, "subject": "Replacement review", "supersedes": parent["id"]}
        with self.assertRaises(NavigationError):
            self.desk.create({**replacement, "recipient": "GK RSS Team"})
        self.assertEqual(self.desk.path.read_bytes(), original)
        with self.assertRaises(NavigationError):
            self.desk.create({**replacement, "files": ["missing.py"]})
        self.assertEqual(self.desk.path.read_bytes(), original)
        draft = self.desk.create(replacement)
        self.assertEqual(draft["supersedes"], parent["id"])
        rows = {row["id"]: row for row in self.desk.list_relays()["relays"]}
        retired = rows[parent["id"]]
        self.assertEqual(retired["status"], "superseded")
        self.assertEqual(retired["superseded_by"], draft["id"])
        self.assertEqual(retired["request"], parent["request"])
        self.assertEqual(retired["request_sha256"], parent["request_sha256"])
        before = self.desk.path.read_bytes()
        with self.assertRaises(NavigationError):
            self.act(parent, "receive", reply=self.reply(parent))
        with self.assertRaises(NavigationError):
            self.desk.cue({"id": parent["id"], "recipient": "CL"})
        with self.assertRaises(NavigationError):
            self.desk.create(replacement)
        self.assertEqual(self.desk.path.read_bytes(), before)
        self.act(draft, "sent", request_sha256=draft["request_sha256"])
        body = self.reply(draft).replace("\n", "\r\n")
        returned = self.act(draft, "receive", reply=body)
        self.assertEqual(returned["reply_to"], draft["id"])
        self.assertEqual(returned["reply_sha256"], hashlib.sha256(body.encode()).hexdigest())
        self.assertEqual(returned["status"], "needs_cr")
        with self.assertRaises(NavigationError):
            self.desk.cue({"id": draft["id"], "recipient": "CL"})

    def test_original_cr_routed_request_remains_readable_and_hash_bound(self):
        draft = self.desk.create(self.request)
        state = json.loads(self.desk.path.read_bytes())
        row = state["relays"][0]
        row["request"] = row["request"].replace("Return to CX through the RSS mailbox.",
                                               "Return to CX through CR.")
        row["request_sha256"] = hashlib.sha256(row["request"].encode("utf-8")).hexdigest()
        original = json.dumps(state).encode()
        self.desk.path.write_bytes(original)
        listed, = self.desk.list_relays()["relays"]
        self.assertIn("Return to CX through CR.", listed["request"])
        self.assertEqual(listed["request_sha256"], row["request_sha256"])
        self.assertEqual(listed["reply_template"], draft["reply_template"])
        self.assertEqual(self.desk.path.read_bytes(), original)

    def test_legacy_state_stays_byte_identical_until_successful_write(self):
        draft = self.desk.create(self.request)
        state = json.loads(self.desk.path.read_bytes())
        state["schema_version"] = 1
        for key in ("request_sha256", "reply_sha256", "reply_to", "supersedes", "superseded_by"):
            state["relays"][0].pop(key)
        previous = json.dumps(state).encode()
        self.desk.path.write_bytes(previous)
        listed, = self.desk.list_relays()["relays"]
        self.assertEqual(listed["request_sha256"], draft["request_sha256"])
        self.assertEqual(listed["reply_template"], draft["reply_template"])
        self.assertEqual(self.desk.path.read_bytes(), previous)
        with self.assertRaises(NavigationError):
            self.act(listed, "sent", request_sha256="0" * 64)
        self.assertEqual(self.desk.path.read_bytes(), previous)
        self.act(listed, "sent", request_sha256=listed["request_sha256"])
        self.assertEqual(json.loads(self.desk.path.read_bytes())["schema_version"], 2)

    def test_tampered_hash_or_replacement_lineage_refuses(self):
        parent = self.desk.create(self.request)
        self.desk.create({**self.request, "supersedes": parent["id"]})
        original = self.desk.path.read_bytes()
        for field, value in (("request_sha256", "0" * 64), ("superseded_by", None)):
            with self.subTest(field=field):
                state = json.loads(original)
                state["relays"][0][field] = value
                self.desk.path.write_bytes(json.dumps(state).encode())
                with self.assertRaises(NavigationError):
                    self.desk.list_relays()

    def test_private_candidate_and_foreign_or_malformed_store_refuse(self):
        self.write("local/notes.md", "Private fixture sentinel.")
        self.write(".gitignore", "/ignored.md\n")
        self.write("ignored.md", "Git-ignored fixture sentinel.")
        for path in ("local/notes.md", "ignored.md", "../outside.md"):
            with self.subTest(path=path), self.assertRaises(NavigationError):
                self.desk.create({**self.request, "files": [path]})
        with self.assertRaises(NavigationError):
            self.desk.create({**self.request, "task": "BUILD-99"})
        self.desk.create(self.request)
        other = self.state_root / "foreign"
        other.mkdir()
        foreign = RelayDesk(SimpleNamespace(root=self.root, git=self.model.git,
                                            state=LocalState(other, [self.root])))
        foreign.path.write_bytes(self.desk.path.read_bytes())
        with self.assertRaisesRegex(NavigationError, "foreign"):
            foreign.list_relays()
        state = json.loads(self.desk.path.read_bytes())
        state["relays"][0]["recipient"] = []
        self.desk.path.write_text(json.dumps(state), encoding="utf-8")
        with self.assertRaises(NavigationError):
            self.desk.list_relays()


if __name__ == "__main__":
    unittest.main()
