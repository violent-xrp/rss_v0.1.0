"""Working-file navigation for Sigil Crucible; no kernel imports or execution.

Licensed under AGPLv3; see LICENSE/LICENSE_INDEX.md.
ROADMAP, the control-surface map, TESTING and the proof catalog remain owners.
This reader is not canonical proof accounting, acceptance or authorization.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
from urllib.parse import unquote, urlsplit
from tools.crucible.public_inputs import (NavigationError, NotAdmitted, relative_path,
                                         checked_path, resolve_policy)


class Reader:
    """Bound regular-file reads; reject links and changing input bytes.

    Checks are not an OS sandbox or protection against hostile concurrent races.
    No private handoffs, generated scripts or runtime state are loaded.
    """

    def __init__(self, root: Path, *, policy=None):
        self.root = Path(root).absolute()
        self.policy = policy if policy is not None else resolve_policy(self.root)
        self.inputs: dict[str, str] = {}
        self.cache: dict[str, str] = {}

    def path(self, name: str) -> Path:
        name = self.policy.admit(name)
        target = self.root / name
        for path in [self.root, *(self.root.joinpath(*PurePosixPath(name).parts[:i])
                                  for i in range(1, len(PurePosixPath(name).parts) + 1))]:
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode) or (
                    getattr(info, "st_file_attributes", 0)
                    & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024)):
                raise NavigationError(f"linked/reparse input refused: {name}")
        return target

    def _bytes(self, name: str) -> bytes:
        path = self.path(name)
        info = path.stat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > 4 * 1024 * 1024:
            raise NavigationError(f"non-regular or oversized input: {name}")
        data = path.read_bytes()
        if len(data) > 4 * 1024 * 1024:
            raise NavigationError(f"oversized input: {name}")
        return data

    def text(self, name: str) -> str:
        if name not in self.cache:
            data = self._bytes(name)
            self.inputs[name] = hashlib.sha256(data).hexdigest()
            self.cache[name] = data.decode("utf-8-sig")
        return self.cache[name]

    def stable(self) -> None:
        for name, digest in self.inputs.items():
            if hashlib.sha256(self._bytes(name)).hexdigest() != digest:
                raise NavigationError(f"input changed during read: {name}")


def cells(line: str) -> list[str]:
    """Split Markdown cells, respecting escaped pipes and inline code spans."""
    line = line.strip()
    if not line.startswith("|") or not line.endswith("|"):
        raise NavigationError("expected pipe-delimited Markdown row")
    result, current, code, i = [], [], 0, 1
    while i < len(line) - 1:
        char = line[i]
        if char == "\\" and i + 1 < len(line) - 1 and line[i + 1] == "|":
            current.append("|")
            i += 2
            continue
        if char == "`":
            end = i
            while end < len(line) and line[end] == "`":
                end += 1
            count = end - i
            if not code:
                code = count
            elif code == count:
                code = 0
            current.append(line[i:end])
            i = end
            continue
        if char == "|" and not code:
            result.append("".join(current).strip())
            current = []
        else:
            current.append(char)
        i += 1
    if code:
        raise NavigationError("unclosed inline code in Markdown row")
    return [*result, "".join(current).strip()]


def table(text: str, header: list[str]) -> list[list[str]]:
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines)
              if line.strip().startswith("|") and cells(line) == header]
    if len(starts) != 1:
        raise NavigationError(f"expected one owner table: {header[0]}")
    start = starts[0]
    if start + 1 >= len(lines):
        raise NavigationError("missing table separator")
    separator = cells(lines[start + 1])
    if len(separator) != len(header) or not all(re.fullmatch(r":?-{3,}:?", x) for x in separator):
        raise NavigationError("malformed table separator")
    rows = []
    for line in lines[start + 2:]:
        if not line.strip().startswith("|"):
            break
        row = cells(line)
        if len(row) != len(header):
            raise NavigationError(f"wrong owner table column count: {row[0]}")
        rows.append(row)
    return rows


def plain(value: str) -> str:
    return value.strip().strip("`*")


def json_object(text: str) -> dict:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise NavigationError(f"duplicate JSON key: {key}")
            result[key] = value
        return result
    value = json.loads(text, object_pairs_hook=unique)
    if not isinstance(value, dict):
        raise NavigationError("expected catalog object")
    return value


def owner_reference(value: str) -> tuple[str, str]:
    file, _, anchor = value.partition("#")
    return relative_path(file), anchor


def links(text: str) -> list[str]:
    return re.findall(r"\[[^\]]*\]\(<?([^\s)>]+)>?\)", text)


def heading_ids(text: str) -> set[str]:
    result, occurrences = set(), {}
    for title in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M):
        base = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        count = occurrences.get(base, 0)
        result.add(base if count == 0 else f"{base}-{count}")
        occurrences[base] = count + 1
    result.update(re.findall(r'<a\s+id="([^"]+)"', text))
    return result


def without_fences(text: str) -> str:
    """Omit fenced examples so example IDs/links do not become live records."""
    result, fence = [], None
    for line in text.splitlines():
        marker = re.match(r"^\s{0,3}(`{3,}|~{3,})", line)
        if marker and fence is None:
            fence = marker[1]
            result.append("")
        elif fence and re.match(r"^\s{0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*$", line):
            fence = None
            result.append("")
        elif fence is None:
            result.append(line)
        else:
            result.append("")
    return "\n".join(result)


class Project:
    """One derived model shared by human and JSON command-line views."""

    def __init__(self, root: Path, *, reader=None):
        self.reader = reader if reader is not None else Reader(root)
        self.records: dict[str, dict[str, dict]] = {
            key: {} for key in ("tasks", "docs", "tools", "requirements", "tests")}
        self._load()
        self.reader.stable()

    def add(self, category: str, identity: str, **fields) -> None:
        if not isinstance(identity, str) or not identity or identity in self.records[category]:
            raise NavigationError(f"missing or duplicate {category} identity: {identity}")
        self.records[category][identity] = {"id": identity, "category": category, **fields}

    def _load(self) -> None:
        task_source = "ROADMAP.md"
        for row in table(self.reader.text(task_source), [
                "Workstream", "Task ID", "Work", "State", "Evidence", "Next action", "Detail owner"]):
            stream, identity, work, state, evidence, action, owner = row
            self.add("tasks", plain(identity), workstream=stream, title=work,
                     state=plain(state), evidence=plain(evidence), next_action=action,
                     owner=owner, references=list(dict.fromkeys(links(action + " " + owner))),
                     source=task_source + "#current-build-thread")
        from tools.crucible.rolling_queue import attach
        attach(self.reader, self.records["tasks"])
        doc_source = "docs/PROJECT_CONTROL_SURFACE.md"
        for row in table(self.reader.text(doc_source), ["Surface", "Owns", "Must Not Own", "Maintenance Rule"]):
            for name in re.findall(r"`([^`]+)`", row[0]):
                identity = relative_path(name.rstrip("/"))
                self.add("docs", identity, owns=row[1], excludes=row[2],
                         maintenance=row[3], collection=name.endswith("/"),
                         source=doc_source + "#public-control-surfaces")
        tool_source = "docs/TESTING.md"
        for row in table(self.reader.text(tool_source), [
                "Entrypoint", "Invocation and modes", "Effects, outputs and exit/cleanup limits"]):
            identity = relative_path(plain(row[0]))
            self.add("tools", identity, invocation=row[1], effects=row[2],
                     execution_enabled=False, source=tool_source + "#build-03-command-and-effect-inventory")
        catalog_source = "tests/proof_requirements.json"
        catalog = json_object(self.reader.text(catalog_source))
        if catalog.get("schema_version") != 1:
            raise NavigationError("unsupported proof catalog schema")
        for key in ("requirements", "registered", "standalone_suites"):
            if not isinstance(catalog.get(key), dict):
                raise NavigationError(f"missing catalog group: {key}")
        for identity, row in catalog["requirements"].items():
            if (not isinstance(row, dict)
                    or set(row) != {"kind", "component_scope", "owner", "statement"}
                    or not isinstance(row["component_scope"], list)
                    or not all(isinstance(x, str) and x for x in row["component_scope"])
                    or not all(isinstance(row.get(k), str) and row[k]
                                                  for k in ("kind", "owner", "statement"))):
                raise NavigationError(f"malformed requirement: {identity}")
            owner_reference(row["owner"])
            self.add("requirements", identity, **row, source=catalog_source)
        for group in ("registered", "standalone_suites"):
            for identity, row in catalog[group].items():
                expected_keys = {"requirements", "methods" if group == "standalone_suites" else "pact_claims"}
                if not isinstance(row, dict) or set(row) != expected_keys or "::" not in identity:
                    raise NavigationError(f"malformed test identity: {identity}")
                file, name = identity.split("::", 1)
                relative_path(file)
                if not name.isidentifier():
                    raise NavigationError(f"malformed proof name: {identity}")
                reqs = row.get("requirements")
                if (not isinstance(reqs, list) or any(not isinstance(x, str) for x in reqs)
                        or len(set(reqs)) != len(reqs)):
                    raise NavigationError(f"malformed test requirement edges: {identity}")
                if group == "standalone_suites":
                    methods = row.get("methods")
                    if (not isinstance(methods, list) or not methods
                            or any(not isinstance(x, str) or not x.isidentifier() for x in methods)
                            or len(set(methods)) != len(methods)):
                        raise NavigationError(f"malformed standalone methods: {identity}")
                self.add("tests", identity, **row, file=file, name=name,
                         registration=group, source=catalog_source)

    def envelope(self, data) -> dict:
        self.reader.stable()
        self.reader.policy.stable()
        return {"schema_version": 1, "name": "Sigil Crucible",
                "scope": "working-file navigation; declared catalog; no gate execution",
                "execution_enabled": False, "data": data,
                "inputs": dict(sorted(self.reader.inputs.items()))}

    def get(self, identity: str) -> dict:
        matches = [rows[identity] for rows in self.records.values() if identity in rows]
        if len(matches) != 1:
            raise NavigationError(f"unknown or ambiguous identity: {identity}")
        row = dict(matches[0])
        source_file = (row["file"] if row["category"] == "tests" else row["id"]
                       if row["category"] in {"tools", "docs"} and not row.get("collection") else None)
        if source_file:
            self.reader.text(source_file)
            row["working_source_sha256"] = self.reader.inputs[source_file]
        return row

    def context(self, identity: str) -> dict:
        task = self.records["tasks"].get(identity)
        if task is None:
            raise NavigationError(f"unknown task: {identity}")
        reqs = [r for r in self.records["requirements"].values() if r["id"].startswith(identity + "::")]
        req_ids = {r["id"] for r in reqs}
        tests = [r for r in self.records["tests"].values() if req_ids.intersection(r["requirements"])]
        refs = list(dict.fromkeys(task["references"] + [r["owner"] for r in reqs]))
        concise_task = {key: task[key] for key in ("id", "title", "state", "evidence", "next_action", "source")}
        concise_requirements = [{key: row[key] for key in ("id", "kind", "owner", "statement")} for row in reqs]
        concise_tests = [{"id": row["id"], "registration": row["registration"],
                          "requirements": row["requirements"],
                          **({"declared_method_count": len(row["methods"])} if "methods" in row else {})}
                         for row in tests]
        return {"task": concise_task, "requirements": concise_requirements, "tests": concise_tests,
                "owner_references": refs,
                "details": "Use show ID for complete owner/catalog fields and working source hashes.",
                "relationship_scope": "task links and matching requirement namespace; not a complete dependency graph",
                "results": "Not loaded. Follow the owners for execution evidence and disposition."}

    def documents(self) -> list[dict]:
        """Bound public Markdown navigation, using paths as document identities.

        Explicit Document ID/ID metadata is displayed when present, not assigned.
        Hidden/private paths and directory links are never followed.
        """
        names = {name for name in self.reader.policy.names if name.endswith(".md")
                 and ("/" not in name or name.startswith("docs/"))}
        if len(names) > 200:
            raise NavigationError("document selection exceeds 200 Markdown files")
        rows, total = [], 0
        for name in sorted(names):
            try:
                path = self.reader.path(name)
                if not stat.S_ISREG(path.stat().st_mode):
                    raise NotAdmitted("discovered document is not a regular file")
                text = self.reader.text(name)
            except (FileNotFoundError, NotAdmitted) as exc:
                rows.append({"id": name, "path": name, "category": "docs", "title": name,
                             "source_error": str(exc), "document_ids": [], "source": name})
                continue
            total += len(text.encode("utf-8"))
            if total > 16 * 1024 * 1024:
                raise NavigationError("document selection exceeds 16 MiB")
            visible = without_fences(text)
            metadata = re.findall(r"^(?:Document ID|document_id|ID):\s*([^\n]+?)\s*$", visible, re.M)
            status = re.search(r"^Status:\s*(.+?)\s*$", visible, re.M | re.I)
            owner = self.records["docs"].get(name, {})
            rows.append({**owner, "id": name, "category": "docs", "path": name,
                         "title": next(iter(re.findall(r"^#\s+(.+?)\s*$", visible, re.M)), name),
                         "document_ids": metadata, "status": status[1] if status else "Not declared",
                         "ownership": "Mapped owner" if owner else "Supporting document; no owner claim inferred",
                         "headings": sorted(heading_ids(visible)), "line_count": len(text.splitlines()),
                         "working_source_sha256": self.reader.inputs[name], "source": name})
        self.reader.stable()
        return rows

    def document_findings(self) -> list[dict]:
        findings, explicit_ids = [], {}
        def report(level, name, line, reason):
            findings.append({"level": level, "id": name, "line": line, "reason": reason})
        for doc in self.documents():
            name = doc["id"]
            if "source_error" in doc:
                report("warning", name, None, doc["source_error"])
                continue
            text = without_fences(self.reader.text(name))
            for identity in doc["document_ids"]:
                if identity in explicit_ids:
                    report("error", name, None, f"duplicate explicit document ID {identity}: {explicit_ids[identity]}")
                explicit_ids[identity] = name
            anchors = re.findall(r'<a\s+id="([^"]+)"', text)
            for anchor in set(anchors):
                if anchors.count(anchor) > 1:
                    report("error", name, None, f"duplicate explicit anchor: {anchor}")
            # Inline links and reference definitions; remote destinations are not fetched.
            for number, line in enumerate(text.splitlines(), 1):
                destinations = links(line) + re.findall(r"^\s{0,3}\[[^\]]+\]:\s*<?([^\s>]+)>?", line)
                for destination in destinations:
                    parsed = urlsplit(destination)
                    if parsed.scheme or parsed.netloc:
                        continue
                    target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(parsed.path))) if parsed.path else name
                    try:
                        if target == ".gitignore":
                            # A known public control file may be linked, but is not read.
                            info = (self.reader.root / target).lstat()
                            if (not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0)
                                    & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024)):
                                raise NavigationError("linked/nonregular .gitignore refused")
                            continue
                        target = relative_path(target)
                        path = self.reader.path(target)
                        if parsed.fragment:
                            if path.suffix.lower() not in {".md", ".html"}:
                                continue
                            target_text = self.reader.text(target)
                            ids = heading_ids(without_fences(target_text)) if path.suffix.lower() == ".md" else set(re.findall(r'\bid=["\']([^"\']+)["\']', target_text))
                            fragment = unquote(parsed.fragment)
                            line_anchor = re.fullmatch(r"L([1-9][0-9]*)(?:-L([1-9][0-9]*))?", fragment)
                            valid_line = bool(line_anchor and int(line_anchor[1]) <= int(line_anchor[2] or line_anchor[1]) <= len(target_text.splitlines()))
                            if fragment not in ids and not valid_line:
                                report("error", name, number, f"broken anchor: {destination}")
                        if path.suffix.lower() == ".md":
                            target_text = self.reader.text(target)
                            if re.search(r"^Status:\s*(Retired|Superseded|Archived)\s*$", without_fences(target_text), re.M | re.I):
                                report("warning", name, number, f"reference to retired document: {destination}")
                    except (OSError, ValueError) as exc:
                        report("error", name, number, f"unavailable local link {destination}: {exc}")
        self.reader.stable()
        return findings

    def check(self) -> list[dict]:
        findings = []
        def finding(level, identity, reason):
            findings.append({"level": level, "id": identity, "reason": reason})
        def reference(identity, value):
            try:
                file, anchor = owner_reference(value)
                text = self.reader.text(file)
                if anchor and anchor not in heading_ids(text):
                    finding("error", identity, f"missing owner anchor: {value}")
                if re.search(r"^Status:\s*(Retired|Superseded|Archived)\s*$", text, re.M | re.I):
                    finding("warning", identity, f"reference to retired document: {value}")
            except (OSError, ValueError) as exc:
                finding("error", identity, f"unavailable reference {value}: {exc}")
        from tools.crucible.rolling_queue import verify_summary
        try:
            verify_summary(self.reader.text("ROADMAP.md"), self.records["tasks"])
        except NavigationError as exc:
            finding("error", "ROADMAP.md", str(exc))
        for row in self.records["tasks"].values():
            if not row["owner"].strip() or not links(row["owner"]):
                finding("error", row["id"], "task has no linked detail owner")
            if row["state"] == "closed":
                finding("info", row["id"], "closed task retained in queue; disposition is human-owned")
            if row["evidence"] == "checkpointed" and "uncheckpointed" in row["next_action"]:
                finding("warning", row["id"], "checkpointed evidence describes an earlier slice; the next action includes uncheckpointed work")
            if row["state"] not in {"active", "paused", "blocked", "closed"}:
                finding("error", row["id"], "unknown task state")
            for value in row["references"]:
                if not re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", value) and not value.startswith("#"):
                    reference(row["id"], value)
        for row in self.records["requirements"].values():
            reference(row["id"], row["owner"])
        for kind in ("docs", "tools"):
            for row in self.records[kind].values():
                try:
                    path = self.reader.path(row["id"])
                    if not (path.is_dir() if row.get("collection") else path.is_file()):
                        finding("error", row["id"], "owner-map path has wrong file type")
                except (OSError, ValueError) as exc:
                    finding("error", row["id"], f"unavailable catalog path: {exc}")
        modules = {}
        for row in self.records["tests"].values():
            for requirement in row["requirements"]:
                if requirement not in self.records["requirements"]:
                    finding("error", row["id"], f"unknown requirement: {requirement}")
            try:
                if row["file"] not in modules:
                    modules[row["file"]] = ast.parse(self.reader.text(row["file"]), filename=row["file"])
                tree = modules[row["file"]]
                expected = ast.ClassDef if row["registration"] == "standalone_suites" else ast.FunctionDef
                nodes = [n for n in tree.body if isinstance(n, expected) and n.name == row["name"]]
                if len(nodes) != 1:
                    finding("error", row["id"], "missing or duplicate declared test definition")
                elif expected is ast.ClassDef:
                    actual = [n.name for n in nodes[0].body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
                    if sorted(actual) != sorted(row["methods"]):
                        finding("error", row["id"], "standalone methods differ from declared catalog")
            except (OSError, ValueError, SyntaxError) as exc:
                finding("error", row["id"], f"unreadable test source: {exc}")
        self.reader.stable()
        from tools.crucible import decision_records
        roadmap = self.reader.text("ROADMAP.md")
        has_structured = any(marker in roadmap for marker in (decision_records.DEPENDENCY_START, decision_records.DEPENDENCY_END))
        try:
            has_structured = has_structured or any(marker in self.reader.text(decision_records.HISTORY) for marker in (decision_records.RECEIPT_START, decision_records.RECEIPT_END))
        except (FileNotFoundError, NotAdmitted):
            pass  # Legacy navigation-only fixtures need no decision-history owner.
        if has_structured:
            try:
                status = decision_records.check(self.reader, self.records["tasks"])
                for row in status["tasks"]:
                    if row["reasons"] and row["state"] != "closed":
                        finding("info", row["id"], "; ".join(row["reasons"]))
                for row in status["receipts"]:
                    if row["current_binding"] != "matches":
                        finding("warning", row["id"], "recorded decision source binding changed; historical receipt retained")
            except (OSError, ValueError) as exc:
                finding("error", "decision-dependencies", str(exc))
        return findings + self.document_findings()
