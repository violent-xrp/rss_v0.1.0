# Copyright (c) 2025-2026 Christain Robert Rose
# Contact: christain@rosesigilsystems.com  (Subject: "RSS Commercial License")
"""Sigil Crucible workbench proofs on owned fixtures, never RSS runtime gates.

AGPLv3; see LICENSE/LICENSE_INDEX.md.
"""
from pathlib import Path
from contextlib import closing
import http.client
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).absolute().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.crucible import sigil_crucible as cli
from tools.crucible import workbench as wb
from tools.crucible.workbench_server import WorkbenchServer
from tools.crucible import checker_queue
sys.path.insert(0, str(Path(__file__).parent))
import test_crucible_navigation as navigation_fixture


class FakeGit:
    def __init__(self, root):
        self.root = root
        self.calls = []
        self.outputs = {
            "worktrees": f"worktree {root}\nHEAD {'a'*40}\nbranch refs/heads/root-down-to-hell\n\n",
            "status": " M ROADMAP.md\0", "untracked": "tools/custom.py\0", "upstream": "2 1\n",
            "files": "tools/custom.py\0tests/proof.py\0src/rss/core/fake.py\0local/secret.py\0",
            "history": f"{'a'*40}\x1f{'b'*40}\x1fHEAD -> root-down-to-hell\x1f2026-10-05T00:00:00Z\x1fFirst <script>\n{'b'*40}\x1f\x1fmain\x1f2026-10-04T00:00:00Z\x1fPrevious\n",
            "graph": "* aaaaaaa First\n* bbbbbbb Previous\n"}

    def read(self, root, operation):
        self.calls.append((str(root), operation))
        if operation == "root":
            return str(root)
        if operation == "ignored":
            return self.outputs.get("ignored", "")
        if operation == "files":
            return "\0".join(p.relative_to(Path(root)).as_posix() for p in Path(root).rglob("*")
                             if p.is_file() and ".git" not in p.relative_to(Path(root)).parts)
        value = self.outputs[operation]
        if isinstance(value, Exception):
            raise value
        return value


class CrucibleWorkbenchTests(unittest.TestCase):
    write = navigation_fixture.CrucibleNavigationTests.write
    save = navigation_fixture.CrucibleNavigationTests.save

    def setUp(self):
        navigation_fixture.CrucibleNavigationTests.setUp(self)
        self.state_dir = self.root.parent / (self.root.name + "-notes")
        self.state_temp = tempfile.TemporaryDirectory(prefix="crucible-workbench-state-")
        self.addCleanup(self.state_temp.cleanup)
        self.state_dir = Path(self.state_temp.name) / "state"
        self.external = Path(self.state_temp.name) / "receipts"
        self.external.mkdir()
        self.write("tools/custom.py", '"""Fixture tool: inspect data."""\nraise RuntimeError("must never import")\n')
        self.write("src/rss/core/fake.py", '"""Kernel fixture module."""\nraise RuntimeError("must never import")\n')
        self.write("local/secret.py", 'raise RuntimeError("private")\n')
        for number in range(8):
            self.write(f"pact/pact_section{number}_fixture.md", f"# Section {number}\n\nExact working Pact text {number}.\n")
        self.git = FakeGit(self.root)
        self.model = wb.Workbench(self.root, state_dir=self.state_dir, evidence=[self.external], git=self.git)

    def receipt(self, name, data):
        path = self.external / name
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_shared_model_has_observed_roles_and_no_private_script_reads(self):
        before = {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        snap = self.model.snapshot()
        self.assertFalse(snap["annotations_included"])
        self.assertNotIn("notes", snap)
        self.assertEqual(snap["data"]["git"]["worktrees"][0]["role"], "Reviewed staging bench")
        self.assertEqual(snap["data"]["git"]["worktrees"][0]["ahead"], 2)
        self.assertEqual(len(snap["data"]["scripts"]["items"]), 4)
        self.assertFalse(any(r.get("path") == "local/secret.py" for r in snap["data"]["scripts"]["items"]))
        self.assertEqual(before, {str(p): p.read_bytes() for p in self.root.rglob("*") if p.is_file()})
        self.assertFalse(self.state_dir.exists())
        self.assertFalse(any(name.startswith("rss") for name in sys.modules))

    def test_git_rename_counts_and_unavailable_state(self):
        self.git.outputs["status"] = "R  new name.py\0old name.py\0 M normal.py\0"
        row = self.model.snapshot()["data"]["git"]["worktrees"][0]
        self.assertEqual(row["tracked_changes"], 2)
        self.assertEqual(row["changes"][0]["original_path"], "old name.py")
        self.git.outputs["status"] = wb.NavigationError("observer unavailable")
        self.assertEqual(self.model.snapshot()["data"]["git"]["worktrees"][0]["status"], "unavailable")

    def test_git_observer_fixed_commands_disable_hooks_and_optional_locks(self):
        with patch.dict(os.environ, {"GIT_DIR": "attacker", "GIT_WORK_TREE": "attacker"}), patch.object(wb.subprocess, "Popen") as spawn:
            spawn.return_value.wait.return_value = 0
            wb.GitObserver("git").read(self.root, "history")
            argv = spawn.call_args.args[0]
            env = spawn.call_args.kwargs["env"]
            self.assertIn("--no-optional-locks", argv)
            self.assertIn("core.fsmonitor=false", argv)
            self.assertNotIn("GIT_DIR", env)
            self.assertEqual(env["GIT_OPTIONAL_LOCKS"], "0")
            self.assertFalse(spawn.call_args.kwargs.get("shell", False))
        with self.assertRaises(wb.NavigationError):
            wb.GitObserver("git").read(self.root, "push")

    def test_git_timeout_reports_failure_and_reaps_direct_child(self):
        with patch.object(wb.subprocess, "Popen") as spawn:
            spawn.return_value.wait.side_effect = [subprocess.TimeoutExpired("git", 6), 1]
            with self.assertRaisesRegex(wb.NavigationError, "timed out"):
                wb.GitObserver("git").read(self.root, "status")
            spawn.return_value.kill.assert_called_once()
            self.assertEqual(spawn.return_value.wait.call_count, 2)

    def test_real_git_observation_preserves_head_index_and_files(self):
        with tempfile.TemporaryDirectory(prefix="crucible-owned-git-") as directory:
            root = Path(directory)
            def git(*args):
                return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True).stdout
            git("init", "-b", "main")
            (root / "test.py").write_text('"""fixture"""\n', encoding="utf-8")
            git("add", "test.py")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", "Fixture")
            (root / "test.py").write_text('"""changed fixture"""\n', encoding="utf-8")
            head = git("rev-parse", "HEAD")
            index = (root / ".git/index").read_bytes()
            source = (root / "test.py").read_bytes()
            observer = wb.GitObserver()
            for operation in ("worktrees", "status", "untracked", "files", "history", "graph", "head", "branch"):
                observer.read(root, operation)
            self.assertEqual(head, git("rev-parse", "HEAD"))
            self.assertEqual(index, (root / ".git/index").read_bytes())
            self.assertEqual(source, (root / "test.py").read_bytes())

    def test_atomic_notes_revision_conflict_and_explicit_export(self):
        snap = self.model.snapshot()
        row = snap["data"]["project"]
        body = {"id": row["id"], "fingerprint": row["fingerprint"], "text": "Private working note <script>", "reviewed": True, "revision": 0}
        saved = self.model.save_note(body, snap)
        self.assertEqual(saved["revision"], 1)
        self.assertEqual(saved["notes"][row["id"]]["reviewed_for"], row["fingerprint"])
        with self.assertRaisesRegex(wb.NavigationError, "another view"):
            self.model.save_note(body, snap)
        self.assertNotIn("notes", self.model.snapshot())
        self.assertIn("Private working note", self.model.snapshot(include_notes=True)["notes"][row["id"]]["text"])
        self.assertEqual(list(self.state_dir.glob("*.tmp")), [])

    def test_stale_fingerprint_and_wrong_note_shape_refuse(self):
        snap = self.model.snapshot()
        row = snap["data"]["scripts"]["items"][0]
        body = {"id": row["id"], "fingerprint": "wrong", "text": "Note", "reviewed": True, "revision": 0}
        with self.assertRaisesRegex(wb.NavigationError, "changed"):
            self.model.save_note(body, snap)
        body.update(fingerprint=row["fingerprint"], reviewed="yes")
        with self.assertRaisesRegex(wb.NavigationError, "invalid note"):
            self.model.save_note(body, snap)

    def test_annotation_store_in_project_and_linked_evidence_refused(self):
        with self.assertRaises(wb.NavigationError):
            wb.Workbench(self.root, state_dir=self.root / "notes", git=self.git)
        with patch.object(wb.Path, "lstat") as observe:
            observe.return_value.st_mode = 0o120777
            observe.return_value.st_file_attributes = 0
            with self.assertRaises(wb.NavigationError):
                wb.read_external(self.external / "anything")

    def test_manifest_match_mismatch_missing_and_no_writes(self):
        payload = self.external / "payload.txt"
        payload.write_bytes(b"snapshot bytes")
        manifest = self.receipt("evidence-hashes.json", {"payload.txt": wb.digest(payload.read_bytes())})
        snap = self.model.snapshot()
        result = self.model.verify_manifest("evidence:" + str(manifest), snap)
        self.assertEqual(result["status"], "MATCH")
        payload.write_bytes(b"changed")
        self.assertEqual(self.model.verify_manifest("evidence:" + str(manifest), snap)["status"], "FINDINGS")
        payload.unlink()
        self.assertEqual(self.model.verify_manifest("evidence:" + str(manifest), snap)["outcomes"][0]["status"], "UNAVAILABLE")
        self.assertFalse(self.state_dir.exists())
        candidate = self.external / "candidate-example"
        candidate.mkdir()
        (candidate / "sample.txt").write_bytes(b"candidate")
        binding = self.receipt("candidate-example-binding.json", {"sample.txt": wb.digest(b"candidate")})
        self.assertEqual(self.model.verify_manifest("evidence:" + str(binding), self.model.snapshot())["status"], "MATCH")

    def test_manifest_traversal_absolute_and_changed_receipt_refused(self):
        manifest = self.receipt("evidence-hashes.json", {"../outside.txt": "a" * 64})
        with self.assertRaises(wb.NavigationError):
            self.model.verify_manifest("evidence:" + str(manifest), self.model.snapshot())
        snap = self.model.snapshot()
        manifest.write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(wb.NavigationError, "changed"):
            self.model.verify_manifest("evidence:" + str(manifest), snap)
        self.receipt("evidence-hashes.json", {str(self.root / "ROADMAP.md"): "a" * 64})
        with self.assertRaises(wb.NavigationError):
            self.model.verify_manifest("evidence:" + str(manifest), self.model.snapshot())

    def test_backup_jsonl_verifies_copied_payload_not_live_source(self):
        payload = self.external / "payload"
        payload.mkdir()
        (payload / "copy.txt").write_bytes(b"copied")
        manifest = self.external / "files.jsonl"
        manifest.write_text(json.dumps({"source": str(self.root / "missing.txt"), "backup": "payload/copy.txt", "sha256": wb.digest(b"copied")})+"\n", encoding="utf-8")
        self.assertEqual(self.model.verify_manifest("evidence:"+str(manifest), self.model.snapshot())["status"], "MATCH")

    def test_pact_file_mirror_preserves_bytes_without_ratification(self):
        path = self.root / "pact/pact_section0_fixture.md"
        path.write_bytes(b"# Pact\r\nExact text\r\n")
        row = self.model.snapshot()["data"]["pact"]["sections"][0]
        self.assertEqual(row["text"].encode(), path.read_bytes())
        self.assertEqual(row["sha256"], wb.digest(path.read_bytes()))
        self.assertEqual(row["kernel_text_sha256"], wb.digest(b"# Pact\nExact text\n"))
        self.assertNotIn("sealed_sha256", row)
        self.assertEqual(row["title"], "Pact")
        path.write_bytes(b"\xef\xbb\xbf# Pact\r\nExact text\r\n")
        row = self.model.snapshot()["data"]["pact"]["sections"][0]
        self.assertEqual(row["text"].encode(), path.read_bytes())
        self.assertEqual(row["kernel_text_sha256"], wb.digest(b"\xef\xbb\xbf# Pact\nExact text\n"))

    def test_offline_sealed_pact_latest_hash_and_live_wal_refusal(self):
        database = Path(self.state_temp.name) / "offline.db"
        with closing(sqlite3.connect(database)) as connection:
            with connection:
                connection.executescript("CREATE TABLE amendment_records(section_id,proposal_id,new_version,new_hash,ratified_at); CREATE TABLE amendment_proposals(proposal_id,proposed_text);")
                for n in (1,2):
                    text = f"Sealed text {n}"
                    connection.execute("INSERT INTO amendment_proposals VALUES (?,?)", (str(n),text))
                    connection.execute("INSERT INTO amendment_records VALUES (?,?,?,?,?)", ("S1",str(n),str(n),wb.digest(text.encode()),f"2026-10-0{n}"))
        self.model.canon_db = database
        before = database.read_bytes()
        result = self.model.snapshot()["data"]["pact"]
        self.assertEqual(result["sections"][1]["text"], "Sealed text 2")
        self.assertFalse(result["sections"][1]["file_matches_seal"])
        self.assertEqual(database.read_bytes(), before)
        with closing(sqlite3.connect(database)) as connection:
            with connection:
                connection.execute("UPDATE amendment_records SET new_hash=? WHERE proposal_id='2'", ("f"*64,))
        result = self.model.snapshot()["data"]["pact"]
        self.assertTrue(any("mismatch" in error for error in result["errors"]))
        self.assertNotIn("sealed_sha256", result["sections"][1])
        Path(str(database)+"-wal").write_bytes(b"refuse")
        result = self.model.snapshot()["data"]["pact"]
        self.assertTrue(any("WAL" in error for error in result["errors"]))
        self.assertNotIn("sealed_sha256", result["sections"][1])

    def test_source_registration_and_compact_llm_selection(self):
        self.receipt("fixture-results.json", [{"label":"fixture", "exit":1},{"label":"retry", "exit":0}])
        self.model.register_source({"kind":"backup", "path":str(self.external), "revision":0})
        snap = self.model.snapshot()
        self.assertTrue(any(row["kind"]=="backup" for row in snap["sources"]))
        selected = wb.select_view(snap, "scripts", "custom.py")
        self.assertEqual(len(selected["data"]["items"]), 1)
        self.assertNotIn("notes", selected)
        self.assertNotIn("pact", wb.select_view(snap,"overview")["data"])
        self.assertIn("serve", cli.parser().format_help())
        receipt = next(r for r in snap["data"]["evidence"]["items"] if r["title"] == "fixture-results.json")
        self.assertEqual(receipt["declared"]["recorded_nonzero_exits"], 1)
        self.assertEqual(receipt["recorded_status"], "recorded failures")
        self.assertEqual(len(snap["sources"]), 1)

    def test_checker_queue_single_flight_and_refusal(self):
        queue = checker_queue.CheckerQueue(self.root)
        for body in ({}, {'kind':'kernel'}, {'kind':'navigation', 'command':'python tests/test_all.py'}):
            with self.assertRaises(wb.NavigationError):
                queue.submit(body)
        entered, release = threading.Event(), threading.Event()
        calls = []
        def observer(root):
            calls.append(root)
            entered.set()
            if not release.wait(5):
                raise RuntimeError('fixture observer not released')
            if len(calls) == 2:
                raise RuntimeError('fixture read failure')
            return {'findings': [], 'summary': {'error':0,'warning':0,'info':0}, 'inputs':{'fixture':'a'*64}}
        with patch.object(checker_queue, 'check_project', observer):
            queue.submit({'kind':'navigation'})
            self.assertTrue(entered.wait(5))
            for _ in range(3):
                queue.submit({'kind':'navigation'})
            with self.assertRaisesRegex(wb.NavigationError,'queue is full'):
                queue.submit({'kind':'navigation'})
            self.assertEqual(len(calls),1)
            copy = queue.snapshot()
            copy['jobs'][0]['status']='tampered'
            self.assertEqual(queue.snapshot()['jobs'][0]['status'],'running')
            release.set()
            worker=queue.worker
            worker.join(5)
            self.assertFalse(worker.is_alive())
        self.assertEqual([j['status'] for j in queue.snapshot()['jobs']], ['completed','failed','completed','completed'])
        self.assertEqual(len(calls),4)
        before = {p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        policy = wb.resolve_policy(self.root, self.git)
        with patch('tools.crucible.navigation.resolve_policy', return_value=policy), \
                patch('subprocess.run',side_effect=AssertionError('no commands')), \
                patch('subprocess.Popen',side_effect=AssertionError('no commands')):
            result=checker_queue.check_project(self.root)
        self.assertEqual(result['summary']['error'],0)
        self.assertEqual(before,{p:p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_http_checker_routes_and_queues(self):
        server=WorkbenchServer(0,self.model)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        def request(path,method='GET',body=None,token=True):
            conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=10)
            headers={'Content-Type':'application/json'}
            if token:headers['X-Crucible-Token']=server.token
            conn.request(method,path,body=json.dumps(body) if body is not None else None,headers=headers)
            response=conn.getresponse();status=response.status;data=json.loads(response.read());conn.close()
            return status,data
        self.assertEqual(request('/api/check','POST',{'kind':'navigation'},False)[0],403)
        self.assertEqual(request('/api/check','POST',{'kind':'navigation','command':'anything'})[0],422)
        self.assertEqual(request('/api/check','POST',{'kind':'navigation'})[0],202)
        worker=server.checks.worker
        if worker:worker.join(5)
        jobs=request('/api/checks')[1]['jobs']
        self.assertEqual(jobs[0]['status'],'completed')
        self.assertEqual(jobs[0]['result']['summary']['error'],0)
        self.assertIn('checks',request('/api/state')[1])
        self.assertEqual(request('/api/run','POST',{'command':'anything'})[0],404)
        queue=wb.select_view(self.model.snapshot(),'queue')['data']
        self.assertEqual(queue['pending'][0]['id'],'BUILD-03')
        self.assertEqual(queue['history'],[])

    def test_source_search_literal_lines_private_exclusion_and_stale_refusal(self):
        self.write('docs/search.md', '# Search\nNeedle alpha <script>\nNeedle beta\nLiteral [.*] here\n')
        self.write('local/secret.py', 'Needle alpha private\n')
        snap = self.model.snapshot()
        row = snap['data']['project']
        self.model.save_note({'id':row['id'],'fingerprint':row['fingerprint'],'text':'PrivateNeedle',
                              'reviewed':False,'revision':snap['local_revision']},snap)
        self.model.snapshot(include_notes=True)
        result = self.model.search('"Needle alpha"', 'documents')
        self.assertEqual([(h['path'],h['line']) for h in result['hits']],[('docs/search.md',2)])
        self.assertEqual(self.model.search('[.*]', 'documents')['total_hits'],1)
        self.assertEqual(self.model.search('PrivateNeedle')['total_hits'],0)
        self.assertFalse(any('local/' in h['path'] for h in self.model.search('Needle')['hits']))
        for query in ('x','"unfinished', 'a b c d e f g h i'):
            with self.assertRaises(wb.NavigationError): self.model.search(query)
        self.assertIn('<script>',self.model.search_source('docs/search.md')['text'])
        self.write('docs/search.md','# Changed\n')
        with self.assertRaisesRegex(wb.NavigationError,'changed'):self.model.search_source('docs/search.md')

    def test_typed_relationships_maps_and_context_do_not_infer_results(self):
        self.write('src/rss/core/fake.py','from tools import custom\n# §0.5 citation\n')
        self.write('docs/map.md','# Boundary map\n`src/rss/core/fake.py`\n[Owner](TESTING.md#navigation)\n')
        self.catalog['registered']['tests/proof.py::test_declared']['pact_claims']=[['§0.5']]
        self.save()
        self.receipt('fixture-results.json',{'recorded_status':'PASS','source':'src/rss/core/fake.py'})
        snap=self.model.snapshot()
        self.assertIn('docs/map.md',snap['data']['maps'])
        packet=self.model.trace('script:src/rss/core/fake.py')
        self.assertTrue(any(e['kind']=='static import' and e['to']=='script:tools/custom.py' for e in packet['relationships']))
        self.assertTrue(any(e['kind']=='document path citation' for e in packet['relationships']))
        self.assertTrue(packet['receipt_text_mentions'])
        self.assertNotIn('PASS',json.dumps(packet))
        proof=self.model.trace('tests/proof.py::test_declared')
        self.assertTrue(any(e['kind']=='declared requirement proof' for e in proof['relationships']))
        self.assertTrue(any(e['kind']=='declared Pact claim' and e['claim']=='§0.5' for e in proof['relationships']))
        self.assertFalse(proof['notes_included'])
        with self.assertRaises(wb.NavigationError):self.model.trace('../local/secret.py')

    def test_explorer_caps_truncation_and_method_sources_are_explicit(self):
        from tools.crucible.explorer import Explorer
        exp=Explorer([{'id':'fixture','path':'file.py'}])
        exp.add('fixture','file.py','tools','needle\n'*110,'a'*64)
        self.assertEqual(len(exp.search('needle')['hits']),100)
        self.assertTrue(exp.search('needle')['truncated'])
        exp.MAX_BYTES=1
        exp.rows['omitted']={'id':'omitted'}
        exp.add('omitted','other.py','tools','needle','b'*64)
        self.assertEqual(exp.metadata()['files'],1)
        self.assertTrue(exp.metadata()['errors'])
        method=Path(self.state_temp.name)/'method'
        for name in ('README.md','docs/WORKTREE_GUIDE.md','docs/WORKFLOW_RULES.md'):
            file=method/name;file.parent.mkdir(parents=True,exist_ok=True);file.write_text('# Method\nMethodNeedle\n',encoding='utf-8')
        model=wb.Workbench(self.root,state_dir=self.state_dir,taproot=method,git=self.git)
        snap=model.snapshot()
        self.assertEqual(len(snap['data']['method']['documents']),3)
        self.assertEqual(model.search('MethodNeedle','method')['total_hits'],3)
        self.assertIn('MethodNeedle',model.inspect('method-doc:README.md',snap)['text'])

    def test_http_discovery_routes_require_token_and_refuse_unobserved_paths(self):
        server=WorkbenchServer(0,self.model)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        def get(path,token=True):
            conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=10)
            conn.request('GET',path,headers={'X-Crucible-Token':server.token} if token else {})
            response=conn.getresponse();code=response.status;data=json.loads(response.read());conn.close()
            return code,data
        for path in ('/api/search?q=Fixture','/api/context?id=BUILD-03','/api/search-source?id=ROADMAP.md'):
            self.assertEqual(get(path,False)[0],403)
            self.assertEqual(get(path)[0],200)
        self.assertEqual(get('/api/search?q=x')[0],422)
        self.assertEqual(get('/api/search-source?id=local/secret.py')[0],422)
        self.assertEqual(get('/api/context?id=not-observed')[0],422)
        self.assertNotIn('notes',get('/api/context?id=BUILD-03')[1])

    def test_precise_excerpt_sections_symbols_lines_and_ambiguity(self):
        self.write('docs/excerpts.md','# Root\n## Pick\nFirst\n### Child\nNested\n## Pick\nSecond\n## Other\nEnd\n')
        self.write('tools/custom.py','def outer():\n    def inner():\n        return 1\n    return inner()\n\nclass A:\n    @staticmethod\n    def run():\n        return 2\nclass B:\n    def run(self):\n        return 3\n')
        self.model.snapshot()
        section=self.model.excerpt('docs/excerpts.md',section='pick')
        self.assertEqual((section['start_line'],section['requested_end_line']),(2,5))
        self.assertNotIn('Second',section['text'])
        self.assertIn('Second',self.model.excerpt('docs/excerpts.md',section='pick-1')['text'])
        symbol=self.model.excerpt('script:tools/custom.py',symbol='A.run')
        self.assertEqual(symbol['start_line'],7)
        self.assertIn('@staticmethod',symbol['text'])
        self.assertEqual(self.model.excerpt('script:tools/custom.py',start=2,end=3)['text'],'    def inner():\n        return 1')
        for options in ({'symbol':'run'},{'symbol':'not_present'},{'section':'pick','symbol':'run'},{'start':0},{'start':True},{'start':4,'end':3}):
            with self.assertRaises(wb.NavigationError):self.model.excerpt('script:tools/custom.py',**options)
        with self.assertRaises(wb.NavigationError):self.model.excerpt('local/secret.py')

    def test_context_packet_budget_provenance_and_private_exclusion(self):
        self.write('AGENTS.md','# Instructions\n## Authority and boundaries\nHuman scope controls actions.\n## Other\nOther.\n')
        self.write('docs/TESTING.md',(self.root/'docs/TESTING.md').read_text()+'\n'+('Large public fixture detail.\n'*600))
        self.model.snapshot()
        packet=self.model.context_packet({'id':'BUILD-03','max_chars':8000})
        from tools.crucible.context_service import encoded
        self.assertLessEqual(len(encoded(packet)),8000)
        self.assertEqual(len(encoded(packet)),packet['size']['serialized_characters'])
        self.assertIsNone(packet['size']['token_count'])
        self.assertEqual(packet['record']['next_action'],'Inspect')
        self.assertEqual(packet['record_source']['path'],'ROADMAP.md')
        self.assertTrue(any(e['source_id']=='AGENTS.md' for e in packet['excerpts']))
        self.assertTrue(packet['omission_count'])
        self.assertNotIn('local/secret.py',json.dumps(packet))
        self.assertNotIn('notes',packet)
        self.assertFalse(self.state_dir.exists())
        for body in ({'id':'BUILD-03','max_chars':True},{'id':'BUILD-03','max_chars':2000},{'id':'BUILD-03','command':'anything'}):
            with self.assertRaises(wb.NavigationError):self.model.context_packet(body)
        self.write('ROADMAP.md',(self.root/'ROADMAP.md').read_text().replace('Inspect','Do not run anything'))
        with self.assertRaisesRegex(wb.NavigationError,'changed'):self.model.context_packet({'id':'BUILD-03'})

    def test_context_packet_hash_comparison_is_observational(self):
        self.model.snapshot()
        prior=self.model.context_packet({'id':'tests/proof.py::test_declared'})
        self.write('tests/proof.py',(self.root/'tests/proof.py').read_text()+'\n# changed public source\n')
        self.model.snapshot()
        packet=self.model.context_packet({'id':'tests/proof.py::test_declared','previous':prior})
        self.assertTrue(any(c['status']=='source changed' and c['id']=='script:tests/proof.py' for c in packet['changes']))
        self.assertTrue(packet['previous_binding_supplied'])
        self.assertIn('not authenticated history',packet['selection'])
        with self.assertRaises(wb.NavigationError):self.model.context_packet({'id':'BUILD-03','previous':{'source_bindings':{'anything':'bad'}}})
        with self.assertRaises(wb.NavigationError):self.model.context_packet({'id':'BUILD-03','previous':{'source_bindings':{str(i):'a'*64 for i in range(101)}}})
        with self.assertRaises(wb.NavigationError):self.model.context_packet({'id':'ROADMAP.md','query':'"unfinished'})

    def test_context_packet_preserves_critical_record_or_refuses_small_limit(self):
        text=(self.root/'ROADMAP.md').read_text().replace('| Inspect |','| '+('Pending human permission. '*250)+' |')
        self.write('ROADMAP.md',text)
        self.model.snapshot()
        with self.assertRaisesRegex(wb.NavigationError,'mandatory scope'):self.model.context_packet({'id':'BUILD-03','max_chars':4000})
        packet=self.model.context_packet({'id':'BUILD-03','max_chars':32000})
        self.assertEqual(packet['record']['next_action'],'Pending human permission. '*249+'Pending human permission.')
        self.write('tools/custom.py','raise RuntimeError("must not execute")\n'+('content\n'*400))
        self.model.snapshot()
        result=self.model.excerpt('script:tools/custom.py',start=1,end=350,max_chars=500)
        self.assertEqual(result['characters'],500)
        self.assertGreater(result['omitted_characters'],0)
        self.assertTrue(result['partial_final_line'])

    def test_http_context_packet_and_excerpt_routes_refuse_commands_and_private_sources(self):
        server=WorkbenchServer(0,self.model)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        def request(path,body=None,token=True):
            conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=10)
            headers={'Content-Type':'application/json'}
            if token:headers['X-Crucible-Token']=server.token
            conn.request('POST' if body is not None else 'GET',path,body=json.dumps(body) if body is not None else None,headers=headers)
            response=conn.getresponse();code=response.status;data=json.loads(response.read());conn.close();return code,data
        self.assertEqual(request('/api/excerpt?id=ROADMAP.md')[0],200)
        self.assertEqual(request('/api/excerpt?id=ROADMAP.md',token=False)[0],403)
        self.assertEqual(request('/api/excerpt?id=local/secret.py')[0],422)
        self.assertEqual(request('/api/excerpt?id=ROADMAP.md&command=anything')[0],422)
        for _ in range(20):
            self.assertEqual(request('/api/packet',{'id':'BUILD-03'},token=False)[0],403)
        conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=10)
        conn.request('POST','/api/packet',body='{malformed',headers={'Content-Type':'application/json'})
        response=conn.getresponse()
        self.assertEqual(response.status,403)
        response.read();conn.close()
        self.assertEqual(request('/api/packet',{'id':'BUILD-03','command':'anything'})[0],422)
        code,packet=request('/api/packet',{'id':'BUILD-03','max_chars':8000})
        self.assertEqual(code,200)
        self.assertIsNone(packet['size']['token_count'])
        self.assertNotIn('notes',packet)

    def test_http_token_origin_routes_and_notes_default_exclusion(self):
        server = WorkbenchServer(0, self.model)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        def request(path, headers=None, method="GET", body=None):
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=10)
            connection.request(method,path,body=body,headers=headers or {})
            response = connection.getresponse()
            data = response.read()
            result = response.status, response.getheader("Content-Security-Policy"), data
            connection.close()
            return result
        code,csp,html = request("/")
        self.assertEqual(code, 200)
        self.assertIn(b"Sigil Crucible", html)
        self.assertIn("frame-ancestors 'none'", csp)
        self.assertEqual(request("/api/state")[0], 403)
        headers={"X-Crucible-Token":server.token}
        self.assertEqual(request("/api/state",{**headers,"Origin":"https://attacker.invalid"})[0],403)
        self.assertEqual(request("/api/state",{**headers,"Host":"attacker.invalid"})[0],403)
        self.assertEqual(request("/api/state",{**headers,"Sec-Fetch-Site":"cross-site"})[0],403)
        data=json.loads(request("/api/state",headers)[2])
        self.assertNotIn("notes",data)
        self.assertIn("notes",json.loads(request("/api/state?notes=1",headers)[2]))
        self.assertEqual(request("/api/run",{**headers,"Content-Type":"application/json"},"POST","{}")[0],404)
        self.assertEqual(request("/api/note",{"Content-Type":"application/json"},"POST","{}")[0],403)
        self.assertEqual(request("/../local/secret.py")[0],404)
        self.assertEqual(request("/app.js")[0],200)
        row=data["data"]["project"]
        body=json.dumps({"id":row["id"],"fingerprint":row["fingerprint"],"text":"Local HTTP fixture note","reviewed":True,"revision":data["local_revision"]})
        self.assertEqual(request("/api/note",{**headers,"Content-Type":"application/json"},"POST",body)[0],200)
        self.assertEqual(request("/api/note",{**headers,"Content-Type":"application/json"},"POST",body)[0],422)
        self.assertEqual(request("/api/stop",{**headers,"Content-Type":"application/json"},"POST","{}")[0],200)


    def test_rooted_manifest_escape_refuses_without_outside_read(self):
        outside = self.external.parent / "outside-owned.md"
        outside.write_bytes(b"OUTSIDE BODY CANARY")
        # This rooted name points to an existing owned file, never a host file.
        rooted_owned = outside.as_posix().split(":", 1)[-1]
        names = ["/x/ROADMAP.md", rooted_owned, "//host/share/x", "C:x",
                 r"\\host\share\x", r"\\?\C:\x", "../outside-owned.md"]
        original_read = wb.read_external
        for name in names:
            with self.subTest(name=name):
                manifest = self.receipt("evidence-hashes.json", {name: wb.digest(b"OUTSIDE BODY CANARY")})
                snap = self.model.snapshot()
                reads, refusal = [], None
                def body_spy(path, *args, **kwargs):
                    if Path(path) == manifest:
                        return original_read(path, *args, **kwargs)
                    reads.append(str(path))
                    return b"OUTSIDE BODY CANARY"
                with patch.object(wb, "read_external", side_effect=body_spy):
                    try:
                        self.model.verify_manifest("evidence:" + str(manifest), snap)
                    except (wb.NavigationError, OSError) as exc:
                        refusal = exc
                self.assertEqual(reads, [], "invalid manifest name must not read any payload body")
                self.assertIsInstance(refusal, wb.NavigationError,
                                      "missing/outside filesystem outcome is not a policy refusal")
        manifest = self.receipt("evidence-hashes.json", {"payload.txt": wb.digest(b"positive")})
        (self.external / "payload.txt").write_bytes(b"positive")
        self.assertEqual(self.model.verify_manifest("evidence:" + str(manifest), self.model.snapshot())["status"], "MATCH")

    def test_copied_hidden_and_local_payloads_are_hash_only(self):
        (self.external / "local").mkdir()
        (self.external / "local/private.md").write_bytes(b"COPIED PRIVATE SENTINEL")
        (self.external / ".gitignore").write_bytes(b"local/")
        manifest = self.receipt("evidence-hashes.json", {".gitignore": wb.digest(b"local/"),
                               "local/private.md": wb.digest(b"COPIED PRIVATE SENTINEL")})
        snap = self.model.snapshot()
        result = self.model.verify_manifest("evidence:" + str(manifest), snap)
        self.assertEqual(result["status"], "MATCH")
        self.assertNotIn("COPIED PRIVATE SENTINEL", json.dumps(result))
        self.assertEqual(self.model.search("COPIED PRIVATE SENTINEL")["hits"], [])
        (self.external / "before-reconstruction").mkdir()
        (self.external / "before-reconstruction/README.md").write_text("RECOVERY RECEIPT POSITIVE", encoding="utf-8")
        self.model.snapshot()
        self.assertTrue(self.model.search("RECOVERY RECEIPT POSITIVE")["hits"])

    def test_initial_saved_and_containing_worktree_sources_refuse(self):
        paths = [self.root, self.root / "local", self.root.parent, self.state_dir]
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes
            short_path = ctypes.WinDLL("kernel32", use_last_error=True).GetShortPathNameW
            short_path.argtypes = [wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD]
            short_path.restype = wintypes.DWORD
            needed = short_path(str(self.root), None, 0)
            self.assertGreater(needed, 0, "owned 8.3 lookup must succeed")
            buffer = ctypes.create_unicode_buffer(needed)
            written = short_path(str(self.root), buffer, needed)
            self.assertTrue(0 < written < needed)
            alias = Path(buffer.value)
            self.assertNotEqual(str(alias).casefold(), str(self.root).casefold())
            self.assertTrue(alias.samefile(self.root))
            paths.extend([alias, alias / "local", Path("\\\\?\\" + str(self.root)),
                          Path("\\\\?\\" + str(self.root / "local"))])
        for path in paths:
            with self.subTest(path=path), self.assertRaises(wb.NavigationError):
                wb.Workbench(self.root, state_dir=self.state_dir, evidence=[path], git=self.git)
        with self.assertRaises(wb.NavigationError):
            self.model.register_source({"kind": "evidence", "path": str(self.root), "revision": 0})
        state = self.model.state.update(0, lambda s: s["sources"].append({"kind": "evidence", "path": str(self.root)}))
        snap = self.model.snapshot()
        self.assertTrue(next(r for r in snap["sources"] if r["path"] == str(self.root))["source_error"])
        self.assertFalse(any(r["source_root"] == str(self.root) for r in snap["data"]["evidence"]["items"]))
        preview = self.model.unregister_preview({"kind": "evidence", "path": str(self.root), "revision": state["revision"]})
        self.assertEqual(self.model.unregister_apply(preview)["removed"], 1)

    def test_cached_ignore_and_pact_stray_never_return_private_bodies(self):
        self.write("docs/ignored.md", "PRIVATE CACHE SENTINEL")
        self.model.snapshot()
        self.assertTrue(self.model.search("PRIVATE CACHE SENTINEL")["hits"])
        self.git.outputs["ignored"] = "docs/ignored.md\0pact/pact_section0_stray.md\0"
        self.write("pact/pact_section0_stray.md", "IGNORED PACT SENTINEL")
        self.assertEqual(self.model.search("PRIVATE CACHE SENTINEL")["hits"], [])
        with self.assertRaises(wb.NavigationError):
            self.model.search_source("docs/ignored.md")
        snap = self.model.snapshot()
        self.assertEqual(len(snap["data"]["pact"]["sections"]), 8)
        self.assertNotIn("IGNORED PACT SENTINEL", json.dumps(snap))
        self.assertIn("ROADMAP.md", self.model.explorer.sources)

    def test_unregister_exact_preview_stale_notes_and_launch_refusal(self):
        saved = self.external.parent / "saved"
        saved.mkdir()
        (saved / "README.md").write_text("SAVED RECEIPT SENTINEL", encoding="utf-8")
        self.model.register_source({"kind": "backup", "path": str(saved), "revision": 0})
        self.model.snapshot()
        preview = self.model.unregister_preview({"kind": "backup", "path": str(saved), "revision": 1})
        self.assertNotIn("notes", preview)
        snap = self.model.snapshot()
        row = snap["data"]["project"]
        self.model.save_note({"id": row["id"], "fingerprint": row["fingerprint"], "text": "PRESERVED NOTE",
                              "reviewed": False, "revision": 1}, snap)
        with self.assertRaises(wb.NavigationError):
            self.model.unregister_apply(preview)
        preview = self.model.unregister_preview({"kind": "backup", "path": str(saved), "revision": 2})
        self.model.unregister_apply(preview)
        self.assertEqual(self.model.search("SAVED RECEIPT SENTINEL")["hits"], [])
        self.assertEqual(self.model.state.load()["notes"][row["id"]]["text"], "PRESERVED NOTE")
        self.assertTrue((saved / "README.md").exists())
        with self.assertRaisesRegex(wb.NavigationError, "launch source"):
            self.model.unregister_preview({"kind": "evidence", "path": str(self.external), "revision": 3})
        with self.assertRaisesRegex(wb.NavigationError, "launch source"):
            self.model.unregister_preview({"kind": "evidence", "path": self.external.as_posix(), "revision": 3})
        self.model.state.update(3, lambda s: s["sources"].append({"kind": "evidence", "path": self.external.as_posix()}))
        (self.external / "README.md").write_text("SLASH SPELLING POSITIVE", encoding="utf-8")
        self.model.snapshot()
        self.assertTrue(self.model.search("SLASH SPELLING POSITIVE")["hits"])

    def test_missing_registration_and_foreign_writer_lock_preserved(self):
        missing = self.external.parent / "gone"
        self.model.state.update(0, lambda s: s["sources"].append({"kind": "backup", "path": str(missing)}))
        preview = self.model.unregister_preview({"kind": "backup", "path": str(missing), "revision": 1})
        self.assertEqual(self.model.unregister_apply(preview)["removed"], 1)
        lock = self.state_dir / "annotations.lock"
        lock.write_text('{"nonce":"FOREIGN","pid":1}', encoding="utf-8")
        with self.assertRaisesRegex(wb.NavigationError, "writer lock"):
            self.model.state.update(2, lambda s: None)
        self.assertEqual(json.loads(lock.read_text())["nonce"], "FOREIGN")
        lock.unlink()  # Fixture owns this synthetic foreign lock.
        with self.model.state.writer():
            lock.write_text('{"nonce":"REPLACED"}', encoding="utf-8")
        self.assertTrue(lock.exists())

    def test_bounded_admission_queries_and_discovery_failure(self):
        self.git.calls.clear()
        self.model.snapshot()
        self.assertEqual(sum(op == "files" for _, op in self.git.calls), 2)
        self.assertEqual(sum(op == "ignored" for _, op in self.git.calls), 2)
        self.git.outputs["worktrees"] = wb.NavigationError("strict discovery failed")
        with self.assertRaisesRegex(wb.NavigationError, "strict discovery failed"):
            self.model.search("Fixture")
        self.assertFalse(hasattr(self.model, "explorer"))

    def test_manifest_size_and_admission_path_caps_are_explicit(self):
        manifest = self.external / "evidence-hashes.json"
        manifest.write_bytes(b" " * (4 * 1024 * 1024 + 1))
        with self.assertRaisesRegex(wb.NavigationError, "manifest over 4 MiB"):
            self.model.verify_manifest("evidence:" + str(manifest), self.model.snapshot())
        original = self.git.read
        def capped(root, operation):
            return "\0".join(f"docs/{i}.md" for i in range(5001)) if operation == "files" else original(root, operation)
        with patch.object(self.git, "read", capped), self.assertRaisesRegex(wb.NavigationError, "5000 paths"):
            self.model.snapshot()

    def test_state_byte_binding_and_startup_seed_contention(self):
        self.model.seed_sources()
        path = self.state_dir / "annotations.json"
        raw, state = self.model.state.read_state()
        path.write_bytes(raw + b" ")  # Same parsed revision, different complete bytes.
        with self.assertRaises(wb.NavigationError):
            self.model.state.update(state["revision"], lambda s: None, expected_sha256=wb.digest(raw))
        extra = self.external.parent / "extra"
        extra.mkdir()
        model = wb.Workbench(self.root, state_dir=self.state_dir, evidence=[extra], git=self.git)
        lock = self.state_dir / "annotations.lock"
        lock.write_text('{"nonce":"FOREIGN SEED"}', encoding="utf-8")
        with self.assertRaisesRegex(wb.NavigationError, "writer lock"):
            model.seed_sources()
        self.assertEqual(json.loads(lock.read_text())["nonce"], "FOREIGN SEED")
        with self.assertRaisesRegex(wb.NavigationError, "must be absolute"):
            wb.Workbench(self.root, state_dir=self.state_dir, evidence=["relative"], git=self.git)

    def test_unregistration_api_requires_token_and_exact_preview(self):
        saved = self.external.parent / "http-saved"
        saved.mkdir()
        self.model.register_source({"kind": "evidence", "path": str(saved), "revision": 0})
        server = WorkbenchServer(0, self.model)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        def call(route, body, token=True, origin=None):
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            headers = {"Host": server.authority, "Content-Type": "application/json", "Origin": origin or server.url}
            if token:
                headers["X-Crucible-Token"] = server.token
            connection.request("POST", route, json.dumps(body), headers)
            response = connection.getresponse()
            result = response.status, json.loads(response.read())
            connection.close()
            return result
        request = {"kind": "evidence", "path": str(saved), "revision": 1}
        route = "/api/source/unregister-preview"
        self.assertEqual(call(route, request, token=False)[0], 403)
        self.assertEqual(call(route, request, origin="https://outside.invalid")[0], 403)
        code, preview = call(route, request)
        self.assertEqual(code, 200)
        self.assertEqual(call("/api/source/unregister-apply", preview)[0], 200)
        self.assertEqual(call("/api/source/unregister-apply", preview)[0], 422)

if __name__ == "__main__":
    unittest.main()
