"""Loopback-only Sigil Crucible UI; external annotations/config and static checks.

AGPLv3; see LICENSE/LICENSE_INDEX.md. No Git mutation or test dispatch endpoint.
"""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import secrets
import sqlite3
import subprocess
import threading
import time
from urllib.parse import parse_qs, urlsplit
import webbrowser

from tools.crucible.navigation import NavigationError, json_object
from tools.crucible.workbench import Workbench
from tools.crucible.checker_queue import CheckerQueue
from tools.crucible.local_inbox import LocalInbox

ASSETS = Path(__file__).parent / "web"


class WorkbenchServer(ThreadingHTTPServer):
    daemon_threads = True
    block_on_close = False

    def __init__(self, port: int, model: Workbench):
        self.model = model
        self.supervised = self.restart = False
        self.token = secrets.token_urlsafe(32)
        self.cache = None
        self.cached_at = 0.0
        self.lock = threading.RLock()
        self.checks = CheckerQueue(model.root)
        self.inbox = LocalInbox(model.root, model.state.directory)
        from tools.crucible.workflow_editor import WorkflowEditor
        self.editor = WorkflowEditor(model.root, model.state)
        super().__init__(("127.0.0.1", port), Handler)
        self.authority = f"127.0.0.1:{self.server_port}"
        self.url = f"http://{self.authority}"

    def server_close(self):
        self.inbox.close()
        super().server_close()

    def snapshot(self, refresh=False):
        with self.lock:
            try:
                changed = self.model.ensure_admission()
            except (OSError, ValueError):
                self.cache = None
                raise
            if changed:
                self.cache = self.model._last_snapshot
                self.cached_at = time.monotonic()
            if refresh or self.cache is None or time.monotonic() - self.cached_at >= 30:
                self.cache = self.model.snapshot(include_notes=True)
                self.cached_at = time.monotonic()
            return self.cache


class Handler(BaseHTTPRequestHandler):
    server: WorkbenchServer

    def log_message(self, format, *args):
        # No request paths, notes, local source names or bearer tokens in logs.
        return

    def send(self, code, data, content_type="application/json; charset=utf-8"):
        if isinstance(data, (dict, list)):
            data = json.dumps(data, ensure_ascii=False).encode("utf-8")
        elif isinstance(data, str):
            data = data.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)

    def admitted(self, api=False):
        if self.headers.get("Host") != self.server.authority:
            self.send(403, {"error": "unexpected Host"})
            return False
        origin = self.headers.get("Origin")
        if (origin is not None and origin != self.server.url) or self.headers.get("Sec-Fetch-Site") == "cross-site":
            self.send(403, {"error": "cross-origin request refused"})
            return False
        if api and not secrets.compare_digest(self.headers.get("X-Crucible-Token", ""), self.server.token):
            self.send(403, {"error": "missing or invalid workbench token"})
            return False
        return True

    def do_GET(self):
        split = urlsplit(self.path)
        if not self.admitted(api=split.path.startswith("/api/")):
            return
        try:
            if split.path in {"/", "/inbox"}:
                text = (ASSETS / ("index.html" if split.path == "/" else "inbox.html")).read_text(encoding="utf-8")
                self.send(200, text.replace("__CRUCIBLE_TOKEN__", self.server.token).replace("__CRUCIBLE_PROJECT__", self.server.inbox.project), "text/html; charset=utf-8")
            elif split.path in {"/app.js", "/queue.js", "/style.css", "/inbox.js", "/inbox.css", "/board.js", "/board.css", "/destinations.js", "/inbox-window.js", "/controls.js", "/activity.js", "/activity.css"}:
                name = split.path[1:]
                self.send(200, (ASSETS / name).read_bytes(), "text/javascript; charset=utf-8" if name.endswith("js") else "text/css; charset=utf-8")
            elif split.path == "/api/destinations":
                from tools.crucible.destinations import snapshot
                try:
                    result = snapshot(self.server.model.root, self.server.model.state.directory)
                except (OSError, ValueError, KeyError, TypeError, sqlite3.Error):
                    self.send(422, {"error": "Could not match the selected Claude session to this workspace. Check the Desk configuration and Claude profile."})
                    return
                self.send(200, result)
            elif split.path in {"/api/relay-reference", "/api/relay-board"}:
                from tools.crucible.relay_reference import routes
                try:
                    result = routes(self.server.model.root, self.server.model.state.directory,
                                    board=split.path == "/api/relay-board")
                    if result and split.path == "/api/relay-board":
                        from tools.crucible.gk_route import board_status
                        result["gk_direct"] = board_status(
                            self.server.model.root, self.server.model.state.directory / "rss-local")
                except (OSError, ValueError, KeyError, TypeError, sqlite3.Error):
                    self.send(422, {"error": "Desk references unavailable or mismatched."})
                    return
                self.send(200, result)
            elif split.path == "/api/assignments":
                from tools.crucible.assignment_tree import inventory
                self.send(200, inventory(self.server.model.root, self.server.model.state))
            elif split.path == "/api/lanes":
                from tools.crucible.lane_control import controls
                from tools.crucible.gk_route import verified_main
                state = controls(self.server.inbox.path.parent.parent, self.server.inbox.project)
                self.send(200, dict(state, supervised=self.server.supervised,
                                    gk_verified=verified_main(self.server.inbox.path.parent.parent, state["project"])))
            elif split.path == "/api/inbox":
                self.send(200, self.server.inbox.snapshot(parse_qs(split.query).get("id", [""])[0]))
            elif split.path == "/api/state":
                query = parse_qs(split.query)
                data = dict(self.server.snapshot(query.get("refresh") == ["1"]))
                data["checks"] = self.server.checks.snapshot()
                if query.get("notes") != ["1"]:
                    data.pop("notes", None)
                    data["annotations_included"] = False
                self.send(200, data)
            elif split.path == "/api/inspect":
                identity = parse_qs(split.query).get("id", [""])[0]
                self.send(200, self.server.model.inspect(identity, self.server.snapshot()))
            elif split.path == "/api/activity":
                from tools.crucible.activity_view import snapshot as activity_snapshot
                self.send(200, activity_snapshot(self.server.model, self.server.checks.snapshot(), self.server.server_port))
            elif split.path == "/api/checks":
                self.send(200, self.server.checks.snapshot())
            elif split.path == "/api/editor/receipts":
                self.send(200, self.server.editor.receipts())
            elif split.path == "/api/editor/readiness":
                with self.server.lock:
                    self.send(200, self.server.editor.readiness())
            elif split.path == "/api/editor/completion":
                query = parse_qs(split.query)
                if set(query) != {"task"}:
                    raise NavigationError("completion requires only a task ID")
                self.send(200, self.server.editor.completion(query["task"][0]))
            elif split.path == "/api/excerpt":
                query = parse_qs(split.query)
                if set(query)-{"id", "start", "end", "section", "symbol", "max_chars"}:
                    raise NavigationError("Unexpected excerpt parameter")
                options = {key:int(query[key][0]) for key in ("start", "end", "max_chars") if key in query}
                options.update({key:query[key][0] for key in ("section", "symbol") if key in query})
                with self.server.lock:
                    self.server.snapshot()
                    self.send(200, self.server.model.excerpt(query.get("id", [""])[0], **options))
            elif split.path in {"/api/search", "/api/context", "/api/search-source"}:
                query = parse_qs(split.query)
                with self.server.lock:
                    self.server.snapshot()
                    if split.path == "/api/search-source":
                        result = self.server.model.search_source(query.get("id", [""])[0])
                    elif split.path == "/api/context":
                        result = self.server.model.trace(query.get("id", [""])[0])
                    else:
                        result = self.server.model.search(query.get("q", [""])[0], query.get("area", [""])[0], query.get("match", ["all"])[0])
                    self.send(200, result)
            else:
                self.send(404, {"error": "route not found"})
        except (OSError, ValueError, sqlite3.Error, subprocess.SubprocessError) as exc:
            self.send(422, {"error": str(exc)})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 128 * 1024 or self.headers.get("Transfer-Encoding"):
                self.send(413, {"error": "invalid or oversized request"})
                return
            self.connection.settimeout(5)
            # Consume only bounded framing before refusal. Closing with unread
            # request bytes can abort a refusal response on Windows. Admission
            # still precedes JSON parsing, source access and every operation.
            raw = self.rfile.read(length)
            if len(raw) != length:
                raise NavigationError("incomplete request body")
            if not self.admitted(api=True):
                return
            body = json_object(raw.decode("utf-8"))
            if not isinstance(body, dict):
                raise NavigationError("expected request object")
            if self.path == "/api/lanes":
                from tools.crucible.lane_control import update
                box = self.server.inbox
                with self.server.lock, box.dispatch, self.server.model.state.writer():
                    result = update(box.path.parent.parent, box.project, body)
                self.send(200, result)
                return
            if self.path == "/api/destinations/cl":
                from tools.crucible.destinations import select
                try:
                    with self.server.lock:
                        result = select(self.server.model.root, self.server.model.state.directory, body)
                except (OSError, ValueError, KeyError, TypeError, sqlite3.Error):
                    self.send(409, {"error": "Selection not saved. Check for active pickup, pending mail or changed destinations, then refresh."})
                    return
                self.send(200, result)
                return
            if self.path == "/api/inbox":
                self.send(200, self.server.inbox.action(body))
                return
            if self.path == "/api/check":
                with self.server.lock:
                    if self.server.restart:
                        raise ValueError("Workbench restarting.")
                    self.send(202, self.server.checks.submit(body))
                return
            with self.server.lock:
                if self.path in {"/api/lifecycle/audit", "/api/lifecycle/plan", "/api/lifecycle/verify"}:
                    from tools.crucible.document_lifecycle import DocumentLifecycle, strict
                    strict(body, ("request_text",))
                    if not isinstance(body["request_text"], str):
                        raise NavigationError("lifecycle request_text must be JSON text")
                    request = json_object(body["request_text"])
                    self.send(200, DocumentLifecycle(self.server.model.root).run(self.path.rsplit("/", 1)[1], request))
                elif self.path == "/api/editor/prepare-decision":
                    self.send(200, self.server.editor.prepare_decision(body))
                elif self.path == "/api/editor/preview":
                    self.send(200, self.server.editor.preview(body))
                elif self.path == "/api/editor/apply":
                    result = self.server.editor.apply(body)
                    self.server.cache = None
                    self.send(200, result)
                elif self.path == "/api/packet":
                    self.server.snapshot(refresh=True)
                    self.send(200, self.server.model.context_packet(body))
                elif self.path == "/api/note":
                    result = self.server.model.save_note(body, self.server.snapshot(refresh=True))
                    self.server.cache = None
                    self.send(200, {"revision": result["revision"]})
                elif self.path == "/api/source":
                    result = self.server.model.register_source(body)
                    self.server.cache = None
                    self.send(200, {"revision": result["revision"]})
                elif self.path == "/api/source/unregister-preview":
                    self.send(200, self.server.model.unregister_preview(body))
                elif self.path == "/api/source/unregister-apply":
                    result = self.server.model.unregister_apply(body)
                    self.server.cache = None
                    self.send(200, result)
                elif self.path == "/api/verify":
                    self.send(200, self.server.model.verify_manifest(body.get("id", ""), self.server.snapshot(refresh=True)))
                elif self.path == "/api/restart":
                    if body or not self.server.supervised or self.server.restart:
                        raise ValueError("Restart requires the supervising launcher.")
                    if any(job.get("status") in ("running", "queued", "waiting") for job in self.server.checks.snapshot().get("jobs", [])):
                        raise ValueError("Finish the running check first.")
                    self.server.restart = True
                    self.send(200, {"status": "restarting"})
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                elif self.path == "/api/stop":
                    self.send(200, {"status": "stopping this workbench"})
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                else:
                    self.send(404, {"error": "route not found"})
        except (OSError, ValueError, sqlite3.Error, subprocess.SubprocessError) as exc:
            self.send(422, {"error": str(exc)})


def serve(model: Workbench, port=0, open_browser=False, *, supervised=False):
    # Observe discovered worktrees before writing external configuration.
    model.snapshot()
    model.seed_sources()
    with WorkbenchServer(port, model) as server:
        server.supervised = supervised
        print(f"Sigil Crucible: {server.url}", flush=True)
        print("Local observation, external notes and fixed read-only checker. Stop with Ctrl+C or the Stop workbench button.", flush=True)
        if open_browser:
            webbrowser.open(server.url)
        try:
            server.serve_forever(poll_interval=0.25)
        except KeyboardInterrupt:
            pass
    from tools.crucible.supervisor import RESTART
    return RESTART if server.restart else 0
