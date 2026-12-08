"""Read-only document maintenance audit, plan and verification. AGPLv3.

No archive writer, kernel imports, generators, hooks, history rotation or task closure.
Declarations and completeness attestations are not authenticated approval.
"""
from __future__ import annotations

from copy import deepcopy
import difflib
import hashlib
import json
from pathlib import PurePosixPath
import re

from tools.crucible.navigation import NavigationError, Project, Reader, owner_reference
from tools.crucible.context_service import sections
from tools.crucible import decision_records as decisions

SOURCES = ("docs/SIGIL_CRUCIBLE.md", "docs/TESTING.md")
CURRENT = {*SOURCES, "ROADMAP.md", "docs/PROJECT_CONTROL_SURFACE.md",
           "docs/BUILD_DISCIPLINE.md", "docs/DOCUMENT_LIFECYCLE.md",
           "docs/DATA_LIFECYCLE.md", "docs/DOCS_INDEX.md"}
GENERATED = {"docs/claim_matrix.md", "docs/pact_code_map.md",
             "docs/PROJECT_STATUS.md", "docs/roadmap/COVERAGE_TRACKER.md"}
HISTORICAL = {decisions.HISTORY, "docs/roadmap/PHASE_LEDGER.md"}
LIMITS = {"documents": 500, "findings": 500, "pending_bindings": 50,
          "manifest_paths": 5000, "diff_characters": 512000,
          "output_bytes": 2 * 1024 * 1024}
NOTE = "Read-only declarations; no archival operation, approval or task completion."

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def strict(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise NavigationError("invalid lifecycle fields: expected " + ", ".join(sorted(keys)))

def bounded_text(value, label, limit=1000):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or "\x00" in value:
        raise NavigationError("invalid lifecycle " + label)
    return value.strip()

def hash_value(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value):
        raise NavigationError("invalid lifecycle SHA256")
    return value

def role(name):
    if name in GENERATED:
        return "Generated"
    if name in HISTORICAL:
        return "Dated evidence"
    if name in CURRENT:
        return "Current surface"
    if name in {"README.md", "THREAT_MODEL.md"} or name.startswith(("pact/", "LICENSE/")):
        return "Canon"
    return "Unclassified; requires owner review"

class DocumentLifecycle:
    """A new admitted reader per operation; no state directory or write methods."""
    def __init__(self, root):
        self.root = root

    def _finish(self, reader, result):
        reader.stable()
        reader.policy.stable()
        result["inputs"] = dict(sorted(reader.inputs.items()))
        result["limits"] = dict(LIMITS)
        result["apply_available"] = False
        result["scope"] = NOTE
        if len(canonical(result).encode("utf-8")) > LIMITS["output_bytes"]:
            raise NavigationError("lifecycle output exceeds 2 MiB; narrow scope")
        return result

    def audit(self, request):
        strict(request, ())
        reader = Reader(self.root)
        project = Project(self.root, reader=reader)
        documents = project.documents()
        if len(documents) > LIMITS["documents"]:
            raise NavigationError("lifecycle inventory exceeds 500 documents")
        findings = project.check()
        inventory = []
        for doc in documents:
            name = doc["path"]
            if "source_error" in doc:
                inventory.append({"path": name, "role": role(name), "source_error": doc["source_error"]})
                continue
            text = reader.text(name)
            hints = [s["id"] for s in sections(text) if re.search(r"\b\d{4}-\d{2}-\d{2}\b", s["title"])]
            inventory.append({"path": name, "role": role(name), "title": doc["title"],
                              "document_ids": doc["document_ids"], "status": doc["status"],
                              "ownership": doc["ownership"], "line_count": doc["line_count"],
                              "sha256": reader.inputs[name], "dated_heading_hints": hints[:50],
                              "omitted_heading_hints": max(0, len(hints)-50),
                              "interpretation": "Date hints and size do not establish archival eligibility."})
            if role(name) == "Current surface" and doc["line_count"] > 1500:
                findings.append({"level": "warning", "id": name,
                                 "reason": "Large current surface; review mixed rule/evidence content. No move inferred."})
            if name in HISTORICAL and doc["line_count"] > 1500:
                findings.append({"level": "info", "id": name,
                                 "reason": "Ledger threshold reached; rotation needs a separate reviewed reader Design."})
        omitted = max(0, len(findings)-LIMITS["findings"])
        missing = any("source_error" in d for d in inventory)
        return self._finish(reader, {
            "schema_version": 1, "operation": "audit",
            "status": "incomplete" if omitted or missing else "observed",
            "inventory": inventory, "findings": findings[:LIMITS["findings"]],
            "omitted_findings": omitted,
            "summary": {level: sum(f["level"] == level for f in findings) for level in ("error", "warning", "info")},
            "archive_status": "No eligibility inferred; pending bindings may protect all candidate owner documents.",
            "historical_text_discovery": "Deferred required pre-apply slice; arbitrary .txt is not indexed by this Build."
        })

    @staticmethod
    def _span(reader, name, anchor):
        from tools.crucible.public_inputs import relative_path
        name = relative_path(name)
        raw = reader._bytes(name)
        text = reader.text(name)
        if sha(raw) != reader.inputs[name]:
            raise NavigationError("source changed while selecting lifecycle section")
        rows = sections(text)
        selected = next((row for row in rows if row["id"] == anchor), None)
        if selected is None:
            raise NavigationError("unknown lifecycle heading section")
        lines = text.splitlines(keepends=True)
        bom = 3 if raw.startswith(b"\xef\xbb\xbf") else 0
        start = bom + len("".join(lines[:selected["start"]-1]).encode("utf-8"))
        end = bom + len("".join(lines[:selected["end"]]).encode("utf-8"))
        return raw, selected, {"start": start, "end": end,
                              "start_line": selected["start"], "end_line": selected["end"]}, rows

    @staticmethod
    def _inventory(value):
        strict(value, ("complete", "bindings"))
        if type(value["complete"]) is not bool or not isinstance(value["bindings"], list) or len(value["bindings"]) > LIMITS["pending_bindings"]:
            raise NavigationError("invalid pending binding inventory")
        total, names = 0, set()
        identifiers = set()
        from tools.crucible.public_inputs import relative_path
        for binding in value["bindings"]:
            strict(binding, ("id", "files", "sha256"))
            identifier = bounded_text(binding["id"], "binding ID", 100)
            if identifier in identifiers:
                raise NavigationError("duplicate pending binding ID")
            identifiers.add(identifier)
            files = binding["files"]
            if not isinstance(files, dict) or not files:
                raise NavigationError("empty pending binding manifest")
            seen = set()
            for name, digest in files.items():
                # Only this known public control file is a dot-path exception.
                if name != ".gitignore":
                    relative_path(name)
                hash_value(digest)
                if name.casefold() in seen:
                    raise NavigationError("duplicate case-alias pending binding path")
                seen.add(name.casefold())
                names.add(name)
                total += 1
                if total > LIMITS["manifest_paths"]:
                    raise NavigationError("pending binding inventory exceeds 5000 paths")
            if sha(canonical(files).encode("utf-8")) != hash_value(binding["sha256"]):
                raise NavigationError("pending binding manifest digest mismatch")
        return names

    @staticmethod
    def _attestation(reader, value, label, blockers):
        strict(value, ("landed", "reference", "sha256"))
        if type(value["landed"]) is not bool:
            raise NavigationError("invalid landed declaration")
        if not value["landed"]:
            blockers.append(label + " is not declared landed")
        ref = bounded_text(value["reference"], "landing reference", 300)
        name, anchor = owner_reference(ref)
        if not anchor:
            raise NavigationError("landing declaration requires a bounded public heading")
        observed = decisions.reference(reader, ref)
        if observed["sha256"] != hash_value(value["sha256"]):
            raise NavigationError("stale landing declaration binding")
        return observed

    def plan(self, request):
        strict(request, ("schema_version", "source", "section", "source_sha256", "task",
                         "reason", "landed_disposition", "generator_relocation", "pending_inventory"))
        if type(request["schema_version"]) is not int or request["schema_version"] != 1:
            raise NavigationError("unsupported lifecycle request schema")
        from tools.crucible.public_inputs import relative_path
        name = relative_path(request["source"])
        section = bounded_text(request["section"], "section", 200)
        reason = bounded_text(request["reason"], "reason")
        hash_value(request["source_sha256"])
        protected = self._inventory(request["pending_inventory"])
        reader = Reader(self.root)
        # Pending manifests must use canonical public Git file names, not aliases
        # or ignored/missing paths. Membership checks do not read their bodies.
        for pending_name in protected:
            if pending_name != ".gitignore":
                reader.policy.admit(pending_name)
                if pending_name not in reader.policy.names:
                    raise NavigationError("pending binding is not an admitted public file")
        protected = {pending_name.casefold() for pending_name in protected}
        project = Project(self.root, reader=reader)
        task = bounded_text(request["task"], "task ID", 100)
        if task != request["task"] or task not in project.records["tasks"]:
            raise NavigationError("unknown lifecycle task ID")
        # Exclusions precede attempted source selection, including history as a source.
        if name not in SOURCES:
            raise NavigationError("first lifecycle plan source must be SIGIL_CRUCIBLE or TESTING; history/generated/canon are excluded")
        raw, selected, span, headings = self._span(reader, name, section)
        if sha(raw) != request["source_sha256"]:
            raise NavigationError("stale lifecycle source binding")
        payload = raw[span["start"]:span["end"]]
        blockers = []
        if not request["pending_inventory"]["complete"]:
            blockers.append("Pending binding inventory is incomplete; absence of out-of-band bindings cannot be inferred.")
        if name.casefold() in protected:
            blockers.append("Whole-file pending candidate/review binding protects this source.")
        history = decisions.receipts(reader, project.records["tasks"])  # All records; malformed history refuses.
        for row in history:
            if name.casefold() in {p.casefold() for p in row["candidate"]["files"]}:
                blockers.append("Receipt " + row["id"] + " binds this candidate file; preserve its bytes.")
            for entry in (row["review"], *row["evidence"]):
                ref_name, ref_anchor = owner_reference(entry["reference"])
                if ref_name.casefold() != name.casefold():
                    continue
                if not ref_anchor:
                    blockers.append("Receipt " + row["id"] + " references this whole source.")
                    continue
                _, _, ref_span, _ = self._span(reader, name, ref_anchor)
                if span["start"] < ref_span["end"] and ref_span["start"] < span["end"]:
                    blockers.append("Receipt " + row["id"] + " references this section span.")
        if any(row["start"] > selected["start"] and row["start"] <= selected["end"] for row in headings):
            blockers.append("First plan requires a leaf heading; child anchors must not disappear.")
        if re.search(rb'<a\s+id\s*=|^(?:Document ID|document_id|ID):', payload, re.M | re.I):
            blockers.append("Explicit identity inside selected payload needs a separate routing Design.")
        if decisions.RECEIPT_START.encode() in payload or decisions.RECEIPT_END.encode() in payload:
            blockers.append("Structured decision payload is excluded.")
        landing = self._attestation(reader, request["landed_disposition"], "Originating evidence", blockers)
        relocation = self._attestation(reader, request["generator_relocation"], "Generator relocation", blockers)
        payload_hash = sha(payload)
        directory = "docs/roadmap/archive/" + payload_hash
        destinations = {"payload": directory + "/record.txt", "metadata": directory + "/record.json"}
        # Refuse even ignored destinations or symlinks, not only Git-admitted entries.
        from tools.crucible.public_inputs import checked_path
        if checked_path(reader.root / directory).exists():
            blockers.append("Archive destination already exists; collision/recovery requires separate authority.")
        newline = b"\r\n" if b"\r\n" in payload else b"\n"
        header = payload.splitlines(keepends=True)[0]
        target = PurePosixPath("roadmap/archive/" + payload_hash + "/record.txt")
        pointer = ("Historical evidence: [preserved original record](" + str(target) + ").").encode("utf-8")
        replacement = header.rstrip(b"\r\n") + newline + newline + pointer + newline
        after = raw[:span["start"]] + replacement + raw[span["end"]:]
        metadata = {"schema_version": 1, "original_path": name, "original_anchor": section,
                    "original_span": span, "source_before_sha256": sha(raw),
                    "payload_sha256": payload_hash, "payload_bytes": len(payload),
                    "task": request["task"], "reason": reason,
                    "disposition": landing, "generator_relocation": relocation,
                    "original_relative_link_base": str(PurePosixPath(name).parent)}
        diff = "".join(difflib.unified_diff(raw.decode("utf-8-sig").splitlines(True),
                       after.decode("utf-8-sig").splitlines(True), fromfile=name, tofile=name))
        if len(diff) > LIMITS["diff_characters"]:
            raise NavigationError("lifecycle diff exceeds limit; narrow section")
        result = self._finish(reader, {
            "schema_version": 1, "operation": "plan", "request": deepcopy(request),
            "status": "blocked" if blockers else "proposed",
            "blockers": list(dict.fromkeys(blockers)), "source": name, "section": section,
            "before_sha256": sha(raw), "after_sha256": sha(after), "span": span,
            "destinations": destinations, "payload_sha256": payload_hash,
            "payload_bytes": len(payload), "metadata": metadata, "diff": diff,
            "unperformed_steps": ["archive text discovery", "archive event append", "copy/verify payload",
                                 "update routes", "source extraction", "recovery journal"],
            "authority": "Caller declarations are unverified; this plan is not archival permission."
        })
        result["plan_sha256"] = sha(canonical(result).encode("utf-8"))
        return result

    def verify(self, request):
        strict(request, ("plan",))
        plan = request["plan"]
        if not isinstance(plan, dict) or "request" not in plan or "plan_sha256" not in plan:
            raise NavigationError("complete lifecycle plan required")
        digest = hash_value(plan["plan_sha256"])
        unsigned = {k: v for k, v in plan.items() if k != "plan_sha256"}
        if sha(canonical(unsigned).encode("utf-8")) != digest:
            raise NavigationError("tampered lifecycle plan binding")
        current = self.plan(plan["request"])
        if current != plan:
            raise NavigationError("lifecycle plan inputs or declarations changed; refresh first")
        return {"schema_version": 1, "operation": "verify", "status": current["status"],
                "binding_status": "current", "plan_sha256": digest,
                "blockers": current["blockers"], "inputs": current["inputs"],
                "archive_verified": False, "apply_available": False,
                "scope": "Read-only plan freshness verification; no archived bytes or completed moves are credited."}

    def run(self, operation, request):
        if operation not in ("audit", "plan", "verify"):
            raise NavigationError("Only lifecycle audit/plan/verify are available; no apply")
        return getattr(self, operation)(request)
