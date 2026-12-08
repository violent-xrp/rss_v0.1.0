"""Sigil Crucible observations and local annotations, outside the RSS kernel.

AGPLv3; see LICENSE/LICENSE_INDEX.md. No runtime imports or command dispatch.
"""
from __future__ import annotations

import ast
from contextlib import closing, contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import subprocess
import tempfile
import threading
import uuid

from tools.crucible.navigation import NavigationError, Project, Reader, json_object
from tools.crucible.public_inputs import (NotAdmitted, GitObserver, checked_path, canonical,
                                         contains, structural_name, resolve_policy)
from tools.crucible.explorer import Explorer, organize_documents


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fingerprint(row: dict) -> str:
    return digest(json.dumps(row, sort_keys=True, ensure_ascii=False).encode("utf-8"))


def source_key(path):
    """Lexical identity permits removal of missing/invalid saved selections."""
    return os.path.normcase(os.path.abspath(path))


def read_external(path: Path, cap: int = 4 * 1024 * 1024) -> bytes:
    path = checked_path(path)
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_size > cap:
        raise NavigationError(f"non-regular or oversized evidence: {path.name}")
    with path.open("rb") as stream:
        data = stream.read(cap + 1)
    if len(data) > cap:
        raise NavigationError(f"oversized evidence: {path.name}")
    return data


def worktree_blocks(text: str) -> list[dict]:
    rows = []
    for block in text.strip().split("\n\n"):
        row = {}
        for line in block.splitlines():
            key, _, value = line.partition(" ")
            row[key] = value
        if "worktree" in row:
            # Git quotes exceptional paths in this non-NUL format; do not guess.
            if row["worktree"].startswith('"'):
                row["unavailable"] = "quoted worktree path needs manual inspection"
            rows.append(row)
    return rows


def status_records(text: str) -> list[dict]:
    parts = iter(text.split("\0"))
    rows = []
    for value in parts:
        if not value:
            continue
        if len(value) < 4 or value[2] != " ":
            raise NavigationError("malformed Git status record")
        row = {"status": value[:2], "path": value[3:]}
        if "R" in value[:2] or "C" in value[:2]:
            row["original_path"] = next(parts, "")
            if not row["original_path"]:
                raise NavigationError("missing Git rename source")
        rows.append(row)
    return rows


def role(branch: str) -> str:
    return {"main": "Release-safe truth", "root-down-to-hell": "Reviewed staging bench",
            "test-roots-lab": "Experimental lab"}.get(branch, "Additional worktree")


class LocalState:
    """Atomic, versioned notes/config in an external local-only directory."""
    def __init__(self, directory: Path, roots: list[Path]):
        self.directory = checked_path(directory)
        for root in roots:
            root_key, directory_key = canonical(root), canonical(self.directory)
            if contains(root_key, directory_key) or contains(directory_key, root_key):
                raise NavigationError("note storage must be separate from project worktrees")
        self.lock = threading.RLock()

    def read_state(self):
        path = checked_path(self.directory / "annotations.json")
        raw = read_external(path) if path.exists() else b""
        data = json_object(raw.decode("utf-8-sig")) if raw else {
            "schema_version": 1, "revision": 0, "notes": {}, "sources": []}
        if (data.get("schema_version") != 1 or type(data.get("revision")) is not int
                or not isinstance(data.get("notes"), dict) or not isinstance(data.get("sources"), list)):
            raise NavigationError("unsupported or malformed local annotation state")
        if len(data["sources"]) > 50 or len(data["notes"]) > 5000:
            raise NavigationError("local annotation count cap exceeded")
        for row in data["sources"]:
            if (not isinstance(row, dict) or row.get("kind") not in {"backup", "evidence"}
                    or not isinstance(row.get("path"), str) or not Path(row["path"]).is_absolute()):
                raise NavigationError("malformed local source record")
        for key, row in data["notes"].items():
            if (not isinstance(row, dict) or not isinstance(row.get("text"), str) or len(row["text"]) > 20000
                    or not isinstance(row.get("updated_at"), str)
                    or row.get("reviewed_for") is not None and not re.fullmatch(r"[a-f0-9]{64}", str(row["reviewed_for"]))):
                raise NavigationError(f"malformed local note: {key}")
        return raw, data

    def load(self) -> dict:
        return self.read_state()[1]

    @contextmanager
    def writer(self):
        checked_path(self.directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        path = checked_path(self.directory / "annotations.lock")
        nonce = uuid.uuid4().hex
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            raise NavigationError("annotations writer lock exists; verify its owner before manual recovery") from None
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(json.dumps({"nonce": nonce, "pid": os.getpid(),
                                         "created_at": datetime.now(timezone.utc).isoformat()}).encode())
                stream.flush()
                os.fsync(stream.fileno())
            yield
        finally:
            try:
                owner = json_object(read_external(path, cap=2048).decode())
                if owner.get("nonce") == nonce:
                    path.unlink()
            except (OSError, ValueError):
                pass  # Never delete a foreign, missing, malformed or replaced lock.

    def update(self, revision: int, change, *, expected_sha256=None) -> dict:
        with self.lock, self.writer():
            raw, state = self.read_state()
            if (type(revision) is not int or revision != state["revision"]
                    or expected_sha256 is not None and digest(raw) != expected_sha256):
                raise NavigationError("notes/config changed in another view; reload before saving")
            change(state)
            state["revision"] += 1
            encoded = (json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
            if len(encoded) > 4 * 1024 * 1024 or len(state["notes"]) > 5000 or len(state["sources"]) > 50:
                raise NavigationError("local annotations exceed size/count caps")
            checked_path(self.directory / "annotations.json")
            handle, name = tempfile.mkstemp(prefix="annotation-", suffix=".tmp", dir=self.directory)
            try:
                with os.fdopen(handle, "wb") as stream:
                    stream.write(encoded)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(name, self.directory / "annotations.json")
            finally:
                if os.path.exists(name):
                    os.unlink(name)
            return state


class Workbench:
    def __init__(self, root: Path, *, state_dir=None, evidence=(), backups=(), taproot=None,
                 canon_db=None, git=None):
        self.root = checked_path(root)
        self.git = git or GitObserver()
        self.taproot = Path(taproot) if taproot else None
        if self.taproot is None:
            sibling = self.root.parent / "rss-taproot"
            if sibling.is_dir() and (sibling / "AGENTS.md").is_file():
                self.taproot = checked_path(sibling)
        self.canon_db = Path(canon_db) if canon_db else None
        evidence, backups = tuple(evidence), tuple(backups)
        if any(not Path(p).is_absolute() for p in (*evidence, *backups)):
            raise NavigationError("launch receipt directory must be absolute")
        self.initial_sources = [{"kind": "evidence", "path": str(checked_path(Path(p)))} for p in evidence]
        self.initial_sources += [{"kind": "backup", "path": str(checked_path(Path(p)))} for p in backups]
        default = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / ".local/share"))) / "RSS/SigilCrucible" / digest(str(self.root).casefold().encode())[:12]
        self.state = LocalState(Path(state_dir or default), [self.root, *([self.taproot] if self.taproot else [])])
        self.lock = threading.RLock()
        self._observation_stamp = None
        self.policy = None
        self.method_policy = None
        self._context_read = False
        self._protected = self.protection()
        for row in self.initial_sources:
            self.validate_source(row)

    def protection(self):
        roots = [self.root, self.state.directory]
        for repo in [self.root, *([self.taproot] if self.taproot else [])]:
            # Discovery errors must not be swallowed by the presentation observer.
            blocks = worktree_blocks(self.git.read(repo, "worktrees"))
            if not blocks:
                raise NavigationError("worktree protection discovery unavailable")
            for row in blocks:
                if "unavailable" in row or not Path(row["worktree"]).is_absolute():
                    raise NavigationError("unresolved worktree protection path")
                roots.append(Path(row["worktree"]))
            roots.append(repo)
        return frozenset(canonical(root) for root in roots)

    def validate_source(self, row):
        if row.get("kind") not in {"evidence", "backup"} or not isinstance(row.get("path"), str):
            raise NavigationError("choose evidence or backup and an absolute directory")
        path = Path(row["path"])
        appdata = os.environ.get("LOCALAPPDATA")
        appdata_key = canonical(Path(appdata)) if appdata else None
        private_local = any(part.name.casefold() == "local" and canonical(part) != appdata_key
                            for part in [path, *path.parents])
        if not path.is_absolute() or private_local or any(p.endswith((".", " ")) for p in path.parts):
            raise NavigationError("private/aliased receipt directory refused")
        path = checked_path(path)
        name = canonical(path)
        if any(contains(root, name) or contains(name, root) for root in self._protected):
            raise NavigationError("receipt directory overlaps a worktree or notes store")
        if not path.is_dir():
            raise NavigationError("selected receipt directory unavailable")
        return path

    def observe_admission(self):
        policy = resolve_policy(self.root, self.git)
        method_policy = resolve_policy(self.taproot, self.git) if self.taproot else None
        protected = self.protection()
        raw, _ = self.state.read_state()
        return policy, protected, (policy.names, protected, digest(raw), tuple(
            (r["kind"], r["path"]) for r in self.initial_sources),
            method_policy.names if method_policy else None), method_policy

    def invalidate(self):
        self._observation_stamp = None
        for name in ("explorer", "context_inputs", "_last_snapshot"):
            if hasattr(self, name):
                delattr(self, name)

    def ensure_admission(self):
        with self.lock:
            try:
                observed = self.observe_admission()
                if observed[2] != self._observation_stamp or not hasattr(self, "explorer"):
                    self.snapshot(include_notes=True, _observed=observed)
                    return True
                self.policy, self._protected = observed[:2]
                self.method_policy = observed[3]
                return False
            except (OSError, ValueError):
                self.invalidate()
                raise

    def receipt_bytes(self, row, cap=4 * 1024 * 1024):
        path = Path(row["path"])
        current = next((r for r in self.sources(self.state.load())
                        if "source_error" not in r
                        and canonical(Path(r["path"])) == canonical(Path(row["source_root"]))
                        and r["kind"] == row["kind"]), None)
        if not current or "source_error" in current:
            raise NavigationError("receipt source no longer admitted")
        base = self.validate_source(current)
        if not contains(canonical(base), canonical(path)):
            raise NavigationError("receipt outside its registered directory")
        relative = path.relative_to(base)
        if len(relative.parts) > 1 and not (len(relative.parts) == 2 and relative.parts[0] in {
                "before-reconstruction", "after-reconstruction"}):
            raise NavigationError("copied payload bodies are excluded from receipt reading")
        return read_external(path, cap=cap)

    def git_snapshot(self, repository=None) -> dict:
        repository = checked_path(repository or self.root)
        result = {"worktrees": [], "commits": [], "graph": "", "errors": []}
        try:
            rows = worktree_blocks(self.git.read(repository, "worktrees"))
            for row in rows:
                branch = row.get("branch", "detached").removeprefix("refs/heads/")
                item = {"id": "worktree:" + row["worktree"], "path": row["worktree"],
                        "branch": branch, "head": row.get("HEAD", "unknown"), "role": role(branch),
                        "locked": "locked" in row, "prunable": "prunable" in row}
                try:
                    if "unavailable" in row or "bare" in row:
                        raise NavigationError(row.get("unavailable", "bare repository"))
                    path = checked_path(Path(row["worktree"]))
                    item["changes"] = status_records(self.git.read(path, "status"))
                    item["tracked_changes"] = len(item["changes"])
                    item["untracked_files"] = len([x for x in self.git.read(path, "untracked").split("\0") if x])
                    item["status"] = "dirty" if item["tracked_changes"] or item["untracked_files"] else "clean"
                    try:
                        ahead, behind = self.git.read(path, "upstream").strip().split()
                        item.update(ahead=int(ahead), behind=int(behind), comparison="upstream (local refs; no fetch)")
                    except (OSError, ValueError):
                        item["comparison"] = "No observable upstream comparison"
                except (OSError, ValueError) as exc:
                    item.update(status="unavailable", error=str(exc))
                result["worktrees"].append(item)
            for line in self.git.read(repository, "history").splitlines():
                fields = line.split("\x1f", 4)
                if len(fields) == 5:
                    sha, parents, refs, when, subject = fields
                    result["commits"].append({"id": "git:" + sha, "sha": sha, "parents": parents.split(),
                                               "refs": refs, "time": when, "title": subject})
            result["graph"] = self.git.read(repository, "graph")
        except (OSError, ValueError) as exc:
            result["errors"].append(str(exc))
        return result

    def scripts(self, project: Project) -> dict:
        rows, errors = [], []
        try:
            paths = sorted(project.reader.policy.names)
            if len(paths) > 5000:
                raise NavigationError("script inventory file selection exceeds 5000 paths")
            for name in paths:
                if Path(name).suffix.lower() not in {".py", ".ps1", ".cmd", ".bat", ".sh", ".js", ".mjs", ".cjs"}:
                    continue
                try:
                    text = project.reader.text(name)
                    documented = project.records["tools"].get(name, {})
                    tree = ast.parse(text) if name.endswith(".py") else None
                    summary = ast.get_docstring(tree) if tree else None
                    if not summary:
                        summary = next((s.strip("# /;-\t") for s in text.splitlines()[:45]
                                        if s.strip().startswith(("#", "//", "REM ")) and len(s.strip()) > 12), None)
                    summary = (summary or "Purpose not documented; inspect source before use.").split("\n\n")[0]
                    category = ("kernel module" if name.startswith("src/rss/") else "test" if name.startswith("tests/")
                                else "Crucible tool" if name.startswith("tools/crucible/") or name in {"run_coverage.py", "Open_Sigil_Crucible.cmd"}
                                else "demo / application")
                    rows.append({"id": "script:" + name, "path": name, "category": category,
                                 "title": name, "summary": summary[:1400], "sha256": project.reader.inputs[name],
                                 "invocation": documented.get("invocation", "Not in the command/effect owner"),
                                 "effects": documented.get("effects", "Not characterized by this inventory"),
                                 "documented": bool(documented), "execution_enabled": False})
                except (OSError, ValueError, SyntaxError) as exc:
                    errors.append({"path": name, "error": str(exc)})
        except (OSError, ValueError) as exc:
            errors.append({"error": str(exc)})
        return {"items": rows, "errors": errors, "scope": "Git cached plus nonignored untracked scripts; source read without import"}

    def pact(self, reader: Reader) -> dict:
        rows, errors = [], []
        for number in range(8):
            paths = sorted(name for name in reader.policy.names
                           if re.fullmatch(rf"pact/pact_section{number}_[^/]+\.md", name))
            if len(paths) != 1:
                errors.append(f"Section {number}: expected one Pact file")
                continue
            name = paths[0]
            try:
                reader.text(name)
            except (FileNotFoundError, NotAdmitted) as exc:
                errors.append(f"Section {number}: unavailable: {exc}")
                continue
            text = reader._bytes(name).decode("utf-8")  # preserve a UTF-8 BOM as kernel UTF-8 reading does
            title = next((line.strip("#* ") for line in text.splitlines() if line.startswith("# ")), name)
            rows.append({"id": f"pact:S{number}", "section": f"S{number}", "path": name, "title": title,
                         "text": text, "sha256": reader.inputs[name],
                         "kernel_text_sha256": digest(text.replace("\r\n", "\n").replace("\r", "\n").encode()),
                         "source": "working Pact file; sealed database not observed"})
        if self.canon_db:
            try:
                path = checked_path(self.canon_db)
                if not path.is_file() or path.stat().st_size > 256 * 1024 * 1024:
                    raise NavigationError("canon database missing or larger than 256 MiB")
                if any(os.path.lexists(str(path) + suffix) for suffix in ("-wal", "-shm")):
                    raise NavigationError("live WAL/SHM canon refused; select a closed offline database")
                before = (path.stat().st_size, path.stat().st_mtime_ns)
                with closing(sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)) as connection:
                    connection.set_progress_handler(lambda: 1, 1000000)
                    seals = connection.execute("SELECT r.section_id, r.new_version, r.new_hash, p.proposed_text, r.ratified_at "
                        "FROM amendment_records r JOIN amendment_proposals p ON r.proposal_id=p.proposal_id "
                        "ORDER BY r.ratified_at DESC, r.rowid DESC LIMIT 10000").fetchall()
                if (path.stat().st_size, path.stat().st_mtime_ns) != before or any(os.path.lexists(str(path) + suffix) for suffix in ("-wal", "-shm")):
                    raise NavigationError("canon database changed during observation")
                if len(seals) == 10000:
                    raise NavigationError("canon query cap reached; select a smaller dedicated offline export")
                latest = {}
                for section, version, sha, text, when in seals:
                    if (not all(isinstance(value, str) for value in (section, version, sha, text, when))
                            or not re.fullmatch(r"S[1-7]", section)
                            or not re.fullmatch(r"[a-fA-F0-9]{64}", sha)
                            or len(text.encode("utf-8")) > 4 * 1024 * 1024):
                        raise NavigationError("malformed or oversized recorded canon row")
                    latest.setdefault(section, (version, sha, text, when))
                replacements = []
                for row in rows:
                    if row["section"] == "S0" or row["section"] not in latest:
                        continue
                    version, sha, text, when = latest[row["section"]]
                    if digest(text.encode("utf-8")) != sha:
                        raise NavigationError(f"sealed text/hash mismatch: {row['section']}")
                    replacements.append((row, dict(text=text, sealed_sha256=sha, sealed_version=version, ratified_at=when,
                               canon_database=str(path), file_matches_seal=row["kernel_text_sha256"] == sha,
                               source="latest recorded sealed canon in selected offline database")))
                for row, values in replacements:
                    row.update(values)
            except (OSError, ValueError, sqlite3.Error) as exc:
                errors.append(str(exc))
        for name in ("src/rss/governance/constitution.py", "src/rss/audit/pact_canon_export.py"):
            try:
                reader.text(name)
            except (FileNotFoundError, NotAdmitted):
                errors.append(f"Optional source mirror unavailable: {name}")
        return {"sections": rows, "errors": errors,
                "limit": "File mirror is not ratification. Offline seals are local recorded canon, not independent authenticity proof. Section 0 stays file-sourced."}

    def sources(self, state: dict) -> list[dict]:
        result = {}
        for row in [*self.initial_sources, *state["sources"]]:
            key = str(Path(row["path"]).absolute()).casefold()
            saved = any(r["kind"] == row["kind"] and r["path"] == row["path"] for r in state["sources"])
            initial = any(source_key(r["path"]) == source_key(row["path"]) for r in self.initial_sources)
            value = {"kind": row["kind"], "path": row["path"], "origin": "launch" if initial else "saved", "saved": saved}
            try:
                self.validate_source(value)
            except (OSError, ValueError) as exc:
                value["source_error"] = str(exc)
            result[key] = value
        return list(result.values())

    def evidence(self, sources: list[dict]) -> dict:
        rows, errors = [], []
        for source in sources:
            path = Path(source["path"])
            try:
                self.validate_source(source)
                # Receipt/manifest files only, two levels; never descend into payloads/checkouts.
                paths = list(path.iterdir())
                for child in list(paths):
                    if child.is_dir() and not child.is_symlink() and child.name in {"before-reconstruction", "after-reconstruction"}:
                        checked_path(child)
                        paths.extend(child.iterdir())
                for file in sorted(paths):
                    lower = file.name.lower()
                    if not file.is_file() or file.suffix.lower() not in {".json", ".jsonl", ".md", ".txt"}:
                        continue
                    if not any(word in lower for word in ("report", "verification", "results", "hash", "binding", "manifest", "files.jsonl", "restore_check", "readme", "reconciliation", "stdout", "stderr")):
                        continue
                    row = {"id": "evidence:" + str(file), "title": file.relative_to(path).as_posix(),
                           "path": str(file), "source_root": str(path), "kind": source["kind"],
                           "bytes": file.stat().st_size, "source": "selected external receipt; no current revalidation"}
                    if row["bytes"] <= 4 * 1024 * 1024:
                        data = self.receipt_bytes(row)
                        row["sha256"] = digest(data)
                        if file.suffix.lower() == ".json":
                            try:
                                obj = json_object('{"records":' + data.decode("utf-8-sig") + '}')["records"]
                                if isinstance(obj, dict):
                                    row["declared"] = {k: obj[k] for k in ("status", "fixture_tests", "fixture_failures", "fixture_errors", "files", "bytes", "allCopiedBytesHashVerified", "scope", "scopeLimit") if k in obj}
                                    if isinstance(obj.get("status"), str):
                                        row["recorded_status"] = "recorded " + obj["status"]
                                elif isinstance(obj, list):
                                    runs = [r for r in obj if isinstance(r, dict) and type(r.get("exit")) is int]
                                    if runs:
                                        failed = sum(r["exit"] != 0 for r in runs)
                                        row["declared"] = {"recorded_runs": len(obj), "recorded_exit_coverage": len(runs),
                                                           "recorded_nonzero_exits": failed,
                                                           "labels": [r.get("label", "unnamed") for r in runs[:30]]}
                                        row["recorded_status"] = "recorded failures" if failed else "recorded zero exits"
                            except ValueError:
                                pass
                    else:
                        row["limit"] = "Large receipt not loaded; inspect with a dedicated verifier"
                    rows.append(row)
                    if len(rows) >= 250:
                        raise NavigationError("receipt selection capped at 250 files")
            except (OSError, ValueError) as exc:
                errors.append({"path": str(path), "error": str(exc)})
        return {"items": rows, "errors": errors,
                "limit": "Receipts may be historical. SHA256 of a receipt is not proof that its payloads or claims hold."}

    def snapshot(self, *, include_notes=False, _observed=None) -> dict:
        with self.lock:
            policy, protected, stamp, method_policy = _observed or self.observe_admission()
            self.invalidate()
            self.policy, self._protected = policy, protected
            self.method_policy = method_policy
            project = Project(self.root, reader=Reader(self.root, policy=policy))
            local = self.state.load()
            git = self.git_snapshot()
            # Also refuse annotation state under any discovered sibling worktree.
            LocalState(self.state.directory, [Path(row["path"]) for row in git["worktrees"]])
            scripts = self.scripts(project)
            pact = self.pact(project.reader)
            sources = self.sources(local)
            evidence = self.evidence(sources)
            method = {"id": "method:taproot", "title": "Why Taproot exists",
                      "summary": "Taproot owns reusable operating method: attribution, review independence, postures and lane discipline. RSS owns its kernel, Pact and project queue; Crucible provides the development workbench.",
                      "path": str(self.taproot) if self.taproot else "Not selected", "observed": [], "documents": []}
            method_text = {}
            if self.taproot:
                method["git"] = self.git_snapshot(self.taproot)
                LocalState(self.state.directory, [Path(row["path"]) for row in method["git"]["worktrees"]])
                method_reader = Reader(self.taproot, policy=method_policy)
                for name in ("README.md", "docs/WORKTREE_GUIDE.md", "docs/WORKFLOW_RULES.md"):
                    try:
                        data = method_reader._bytes(name)
                        method["observed"].append({"path": name, "sha256": digest(data)})
                        identity = "method-doc:" + name
                        method["documents"].append({"id": identity, "path": name, "title": "Taproot / " + name,
                                                    "category": "method document", "sha256": digest(data)})
                        method_text[identity] = data.decode("utf-8-sig")
                    except (OSError, ValueError) as exc:
                        method.setdefault("errors", []).append(str(exc))
                method_reader.stable()
                method_reader.policy.stable()
            record_groups = {k: list(v.values()) for k, v in project.records.items() if k != "tools"}
            record_groups["docs"] = [*project.documents(),
                                     *(row for row in record_groups["docs"] if row.get("collection")
                                       or not row["id"].endswith(".md"))]
            for row in [*record_groups["docs"], *record_groups["tests"]]:
                if row.get("collection"):
                    continue
                name = row.get("file", row["id"])
                try:
                    project.reader.text(name)
                    row["working_source_sha256"] = project.reader.inputs[name]
                except (OSError, ValueError) as exc:
                    row["source_error"] = str(exc)
            organize_documents(record_groups["docs"], project.reader)
            data = {"project": {"id": "project:overview", "title": "Rose Sigil Systems", "root": str(self.root),
                                "execution_enabled": False, "notes_store": str(self.state.directory),
                                "summary": "Crucible builds and observes; the Sigil Kernel governs runtime decisions. ROADMAP selects work. TESTING owns commands and evidence."},
                    **record_groups, "scripts": scripts, "git": git, "pact": pact, "evidence": evidence, "method": method}
            from tools.crucible.workflow_editor import catalog
            data["operator_tools"] = catalog()
            from tools.crucible.rolling_queue import PHASES, outside_order
            data["queue"] = {"sha256": project.reader.inputs["ROADMAP.md"], "phases": list(PHASES),
                             "mentions": outside_order(project.reader.text("ROADMAP.md"), project.records["tasks"])}
            from tools.crucible import decision_records
            try:
                model = decision_records.dependencies(project.reader, project.records["tasks"])
                assessed, _ = decision_records.assessment(model)
                data["queue"].update(assessed=sorted(assessed), edges=model["edges"])
            except (ValueError, OSError) as error:
                data["queue"]["error"] = str(error)
            for row in self.entities(data):
                row["fingerprint"] = fingerprint(row)
            explorer = Explorer(self.entities(data))
            indexed_paths = set()
            for row in [*data["docs"], *scripts["items"], *data["tests"], *pact["sections"]]:
                name = row.get("file", row.get("path", row["id"]))
                if name in indexed_paths or name not in project.reader.cache:
                    continue
                if not name.endswith((".md", ".py", ".ps1", ".cmd", ".bat", ".sh", ".js", ".mjs", ".cjs")):
                    continue
                indexed_paths.add(name)
                area = ("pact" if row["id"].startswith("pact:") else "documents" if name.endswith(".md")
                        else "kernel" if name.startswith("src/rss/") else "proofs" if name.startswith("tests/")
                        else "tools" if row.get("category") == "Crucible tool" else "application")
                explorer.add(row["id"], name, area, project.reader.cache[name], project.reader.inputs[name])
            for row in method["documents"]:
                explorer.add(row["id"], row["path"], "method", method_text[row["id"]], row["sha256"])
            for row in evidence["items"]:
                try:
                    if "sha256" not in row:
                        raise NavigationError("large receipt excluded from search")
                    content = self.receipt_bytes(row)
                    if digest(content) != row["sha256"]:
                        raise NavigationError("receipt changed during indexing")
                    explorer.add(row["id"], row["path"], "evidence", content.decode("utf-8-sig"), row["sha256"])
                except (OSError, ValueError) as exc:
                    explorer.errors.append({"id": row["id"], "reason": str(exc)})
            explorer.relationships(data)
            data["discovery"] = explorer.metadata()
            data["maps"] = [row["id"] for row in data["docs"] if row.get("in_map_library")]
            project.reader.stable()
            policy.stable()
            if self.protection() != protected or digest(self.state.read_state()[0]) != stamp[2]:
                raise NavigationError("source protection/config changed during observation")
            self._observation_stamp = stamp
            self.explorer = explorer
            self.context_inputs = dict(project.reader.inputs)
            result = {"schema_version": 1, "name": "Sigil Crucible", "observed_at": datetime.now(timezone.utc).isoformat(),
                      "scope": "local observational workbench; not acceptance or execution authority",
                      "inputs": dict(sorted(project.reader.inputs.items())), "data": data,
                      "local_revision": local["revision"], "sources": sources,
                      "annotations_included": include_notes}
            if include_notes:
                result["notes"] = local["notes"]
            self._last_snapshot = result
            return result

    @staticmethod
    def entities(data):
        method_git = data["method"].get("git", {})
        return [data["project"], data["method"], *data["method"].get("documents", []), *data["tasks"], *data["docs"], *data["requirements"], *data["tests"],
                *data.get("operator_tools", []), *data["scripts"]["items"], *data["git"]["worktrees"], *data["git"]["commits"],
                *data["pact"]["sections"], *data["evidence"]["items"], *method_git.get("worktrees", []), *method_git.get("commits", [])]

    def save_note(self, body: dict, snapshot: dict) -> dict:
        entity = next((row for row in self.entities(snapshot["data"]) if row["id"] == body.get("id")), None)
        if not entity or body.get("fingerprint") != entity["fingerprint"]:
            raise NavigationError("selected observation changed; reload before saving notes")
        text = body.get("text")
        if not isinstance(text, str) or len(text) > 20000 or type(body.get("reviewed")) is not bool:
            raise NavigationError("invalid note (maximum 20000 characters)")
        def change(state):
            state["notes"][entity["id"]] = {"text": text, "reviewed_for": entity["fingerprint"] if body["reviewed"] else None,
                                           "updated_at": datetime.now(timezone.utc).isoformat()}
        return self.state.update(body.get("revision"), change)

    def search(self, query, area="", match="all"):
        with self.lock:
            self.ensure_admission()
            return self.explorer.search(query, area, match)

    def trace(self, identity):
        with self.lock:
            self.ensure_admission()
            return self.explorer.context(identity)

    def excerpt(self, identity, **options):
        from tools.crucible.context_service import ContextService
        with self.lock:
            self.ensure_admission()
            self._context_read = True
            try:
                result = ContextService(self).excerpt(identity, **options)
                self.policy.stable()
                if self.method_policy:
                    self.method_policy.stable()
                return result
            finally:
                self._context_read = False

    def context_packet(self, body):
        from tools.crucible.context_service import ContextService
        if not isinstance(body, dict) or set(body)-{"id", "query", "max_chars", "previous"}:
            raise NavigationError("Context request accepts only id, query, max_chars and previous")
        identity = body.get("id")
        if not isinstance(identity, str):
            raise NavigationError("Context identity is required")
        with self.lock:
            self.ensure_admission()
            self._context_read = True
            try:
                result = ContextService(self).pack(identity, query=body.get("query", ""),
                                                  max_chars=body.get("max_chars", 16000), previous=body.get("previous"))
                self.policy.stable()
                if self.method_policy:
                    self.method_policy.stable()
                return result
            finally:
                self._context_read = False

    def search_source(self, identity):
        with self.lock:
            if not self._context_read:
                self.ensure_admission()
            source = self.explorer.sources.get(identity)
            if not source:
                raise NavigationError("unknown indexed source")
            if source["area"] in {"method", "evidence"}:
                path = self.taproot / source["path"] if source["area"] == "method" else Path(source["path"])
                if source["area"] == "evidence":
                    row = self.explorer.rows[identity]
                    content = self.receipt_bytes(row)
                else:
                    reader = Reader(self.taproot, policy=self.method_policy)
                    content = reader._bytes(source["path"])
                    if not self._context_read:
                        reader.policy.stable()
                if digest(content) != source["sha256"]:
                    raise NavigationError("indexed source changed; refresh and search again")
            else:
                reader = Reader(self.root, policy=self.policy)
                reader.text(source["path"])
                if reader.inputs[source["path"]] != source["sha256"]:
                    raise NavigationError("indexed source changed; refresh and search again")
                reader.stable()
            return {"id": identity, "text": source["text"], "sha256": source["sha256"], "scope": "Indexed working source; not an offline sealed Pact overlay"}

    def register_source(self, body: dict) -> dict:
        self._protected = self.protection()
        row = {"kind": body.get("kind"), "path": body.get("path")}
        path = self.validate_source(row)
        row["path"] = str(path.absolute())
        def change(state):
            state["sources"] = [r for r in state["sources"] if r["path"].casefold() != row["path"].casefold()]
            state["sources"].append(row)
        result = self.state.update(body.get("revision"), change)
        self.invalidate()
        return result

    def unregister_preview(self, body):
        if not isinstance(body, dict) or set(body) != {"kind", "path", "revision"}:
            raise NavigationError("unregister requires kind, exact saved path and revision")
        if body["kind"] not in {"evidence", "backup"} or not isinstance(body["path"], str):
            raise NavigationError("invalid saved registration identity")
        if any(source_key(r["path"]) == source_key(body["path"]) for r in self.initial_sources):
            raise NavigationError("launch source remains active; remove its argument on a separately authorized relaunch")
        raw, state = self.state.read_state()
        count = sum(r["path"] == body["path"] and r["kind"] == body["kind"] for r in state["sources"])
        if type(body["revision"]) is not int or body["revision"] != state["revision"] or not count:
            raise NavigationError("saved registration changed or is unavailable; refresh")
        return {"request": dict(body), "state_sha256": digest(raw), "removal_count": count,
                "effects": "Remove only this saved selection; preserve notes and files. No payload deletion."}

    def unregister_apply(self, preview):
        if not isinstance(preview, dict) or set(preview) != {"request", "state_sha256", "removal_count", "effects"}:
            raise NavigationError("exact unregister preview required")
        if self.unregister_preview(preview["request"]) != preview:
            raise NavigationError("stale unregister preview; preview again")
        body = preview["request"]
        def change(state):
            selected = lambda r: r["path"] == body["path"] and r["kind"] == body["kind"]
            if sum(selected(r) for r in state["sources"]) != preview["removal_count"]:
                raise NavigationError("registration removal count changed")
            state["sources"] = [r for r in state["sources"] if not selected(r)]
        result = self.state.update(body["revision"], change, expected_sha256=preview["state_sha256"])
        self.invalidate()
        return {"revision": result["revision"], "removed": preview["removal_count"], "effects": preview["effects"]}

    def seed_sources(self):
        """Serve-only persistence of explicitly supplied receipt directories."""
        self._protected = self.protection()
        for row in self.initial_sources:
            self.validate_source(row)
        state = self.state.load()
        additions = [r for r in self.initial_sources if r not in state["sources"]]
        if additions:
            def change(value):
                if len(value["sources"]) + len(additions) > 50:
                    raise NavigationError("local source registry capped at 50 directories")
                value["sources"].extend(additions)
            self.state.update(state["revision"], change)
            self.invalidate()

    def inspect(self, identity: str, snapshot: dict) -> dict:
        if self.ensure_admission():
            raise NavigationError("source selection changed; refresh before inspecting")
        row = next((r for r in self.entities(snapshot["data"]) if r["id"] == identity), None)
        if not row:
            raise NavigationError("unknown workbench identity")
        if identity.startswith("evidence:"):
            data = self.receipt_bytes(row)
            if row.get("sha256") != digest(data):
                raise NavigationError("receipt changed; refresh before inspecting")
            text = data.decode("utf-8-sig")
        elif identity.startswith("method-doc:") and self.taproot:
            data = Reader(self.taproot, policy=self.method_policy)._bytes(row["path"])
            if digest(data) != row["sha256"]:
                raise NavigationError("method source changed; refresh before inspecting")
            text = data.decode("utf-8-sig")
        elif identity == "method:taproot" and self.taproot:
            parts = []
            for observed in row["observed"]:
                data = Reader(self.taproot, policy=self.method_policy)._bytes(observed["path"])
                if digest(data) != observed["sha256"]:
                    raise NavigationError("method source changed; refresh before inspecting")
                parts.append(observed["path"] + "\n\n" + data.decode("utf-8-sig"))
            text = "\n\n".join(parts)
        elif identity.startswith("pact:"):
            text = row["text"]
        elif identity.startswith("script:") or row.get("category") == "tests":
            reader = Reader(self.root, policy=self.policy)
            text = reader.text(row.get("file", row.get("path")))
            if identity.startswith("script:") and reader.inputs[row["path"]] != row["sha256"]:
                raise NavigationError("script changed; refresh before inspecting")
            if row.get("category") == "tests" and reader.inputs[row["file"]] != row.get("working_source_sha256"):
                raise NavigationError("test source changed; refresh before inspecting")
            reader.stable()
        elif row.get("category") == "docs" and not row.get("collection"):
            reader = Reader(self.root, policy=self.policy)
            text = reader.text(row["id"])
            if reader.inputs[row["id"]] != row.get("working_source_sha256"):
                raise NavigationError("document changed; refresh before inspecting")
            reader.stable()
        else:
            text = json.dumps(row, ensure_ascii=False, indent=2)
        self.policy.stable()
        if identity.startswith("method") and self.method_policy:
            self.method_policy.stable()
        return {"id": identity, "text": text, "sha256": digest(text.encode("utf-8")), "scope": "read-only source / receipt inspection"}

    def verify_manifest(self, identity: str, snapshot: dict) -> dict:
        if self.ensure_admission():
            raise NavigationError("source selection changed; refresh before verifying")
        row = next((r for r in snapshot["data"]["evidence"]["items"] if r["id"] == identity), None)
        if not row:
            raise NavigationError("select a known manifest receipt")
        path = Path(row["path"])
        if path.stat().st_size > 4 * 1024 * 1024:
            raise NavigationError("manifest over 4 MiB; use a dedicated verifier")
        data = self.receipt_bytes(row)
        if digest(data) != row.get("sha256"):
            raise NavigationError("manifest changed; refresh first")
        if path.suffix.lower() == ".jsonl":
            entries = [json_object(line) for line in data.decode("utf-8-sig").splitlines() if line.strip()]
            pairs = [(entry.get("backup"), entry.get("sha256")) for entry in entries]
        else:
            obj = json_object(data.decode("utf-8-sig"))
            pairs = list(obj.items())
        if not pairs or len(pairs) > 2000 or any(not isinstance(name, str) or not isinstance(sha, str)
                or not re.fullmatch(r"[a-fA-F0-9]{64}", sha) for name, sha in pairs):
            raise NavigationError("supported manifests: relative-path SHA256 map or backup files.jsonl, at most 2000 entries")
        # Snapshot manifests bind copied bytes beside themselves, never live sources.
        base = path.parent
        if re.fullmatch(r"candidate(?:-[a-zA-Z0-9]+)*-binding\.json", path.name):
            base = path.parent / path.name.removesuffix("-binding.json")
            if not checked_path(base).is_dir():
                raise NavigationError("named candidate binding directory unavailable")
        total, outcomes = 0, []
        for name, expected in pairs:
            relative = structural_name(name)
            target = base / relative
            if not contains(canonical(base), canonical(target)):
                raise NavigationError("manifest target must be relative and inside its receipt directory")
            try:
                checked_path(target)
                total += target.stat().st_size
                if total > 64 * 1024 * 1024:
                    raise NavigationError("verification exceeds 64 MiB; use dedicated snapshot verifier")
                actual = digest(read_external(target, cap=64 * 1024 * 1024))
                outcomes.append({"path": name, "status": "MATCH" if actual == expected.lower() else "MISMATCH"})
            except OSError as exc:
                outcomes.append({"path": name, "status": "UNAVAILABLE", "reason": str(exc)})
        return {"manifest_sha256": row["sha256"], "verification_base": str(base), "files": len(pairs), "bytes": total,
                "status": "MATCH" if all(r["status"] == "MATCH" for r in outcomes) else "FINDINGS", "outcomes": outcomes,
                "scope": "selected copied file bytes only; not authenticity, restore, completeness, acceptance or backup creation"}


def select_view(snapshot: dict, section: str, search="") -> dict:
    """Compact LLM view of the same model; annotations remain explicit opt-in."""
    result = dict(snapshot)
    data = snapshot["data"]
    if section == "all":
        return result
    if section == "overview":
        result["data"] = {"project": data["project"], "worktrees": data["git"]["worktrees"],
                          "tasks": data["tasks"], "counts": {"scripts": len(data["scripts"]["items"]),
                          "tests": len(data["tests"]), "receipts": len(data["evidence"]["items"])},
                          "errors": data["git"]["errors"]}
    elif section == "worktrees":
        result["data"] = data["git"]["worktrees"]
    elif section == "queue":
        result["data"] = {"pending": [row for row in data["tasks"] if row["state"] != "closed"],
                          "history": [row for row in data["tasks"] if row["state"] == "closed"],
                          "owner": "ROADMAP.md#current-build-thread", "dispatch": "Fixed navigation checker only in the UI; no cataloged commands"}
    else:
        result["data"] = data[section]
    if search:
        selected = result["data"]
        if isinstance(selected, list):
            result["data"] = [row for row in selected if search.casefold() in json.dumps(row, ensure_ascii=False).casefold()]
        elif isinstance(selected, dict) and "items" in selected:
            result["data"] = {**selected, "items": [row for row in selected["items"] if search.casefold() in json.dumps(row, ensure_ascii=False).casefold()]}
        else:
            raise NavigationError("search applies to record lists, scripts and evidence")
    return result
