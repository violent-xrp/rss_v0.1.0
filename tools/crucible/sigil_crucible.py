"""Sigil Crucible: navigate existing project owners, tools and declared proofs.

This CLI never launches cataloged commands or loads the RSS runtime. Explicit
edit apply writes one owned document. AGPLv3; see LICENSE/LICENSE_INDEX.md.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).absolute().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.crucible.navigation import NavigationError, Project


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    result.add_argument("--root", type=Path, default=ROOT, help="Project data root; no code is imported from it.")
    result.add_argument("--json", action="store_true", help="Emit the versioned model as JSON.")
    actions = result.add_subparsers(dest="command", required=True)
    from tools.crucible import mailbox_cli
    mailbox_cli.add_parser(actions)
    from tools.crucible import assignment_tree
    assignment_tree.parser(actions)
    actions.add_parser("overview", allow_abbrev=False, help="Show declared navigation counts.")
    listing = actions.add_parser("list", allow_abbrev=False, help="List one derived catalog.")
    listing.add_argument("category", choices=("tasks", "docs", "tools", "requirements", "tests"))
    listing.add_argument("--search", default="", help="Case-insensitive search within records.")
    show = actions.add_parser("show", allow_abbrev=False, help="Inspect one existing identity.")
    show.add_argument("identity")
    context = actions.add_parser("context", allow_abbrev=False, help="Compact task/requirement/test context; no private handoff reads.")
    context.add_argument("identity")
    actions.add_parser("check", allow_abbrev=False, help="Check declared paths, owners and test definitions without executing them.")
    lifecycle = actions.add_parser("lifecycle", allow_abbrev=False, help="Read-only document audit, exact plan and plan freshness verification; no archive apply.")
    lifecycle.add_argument("action", choices=("audit", "plan", "verify"))
    lifecycle.add_argument("--request-file", type=Path, help="Explicit JSON request; required for plan/verify, optional empty audit request.")
    editor = actions.add_parser("edit", allow_abbrev=False, help="Shared bounded queue/documentation operations")
    editor.add_argument("action", choices=("tools", "queue", "preview", "apply", "completion", "receipts", "readiness", "prepare-decision"))
    editor.add_argument("--state-dir", type=Path, help="External receipt directory; separate from worktrees")
    editor.add_argument("--operation", choices=("move", "select", "update", "document", "disposition"))
    for name in ("task", "before", "after", "next-action", "state", "document", "text", "decision-id"):
        editor.add_argument("--" + name)
    editor.add_argument("--request-file", type=Path, help="Explicit JSON request for prepare-decision or preview; nested receipts/dependencies use this")
    editor.add_argument("--preview-file", type=Path, help="Explicit complete JSON preview to apply")
    for name in ("workbench", "serve", "search", "trace", "excerpt", "pack"):
        workbench = actions.add_parser(name, allow_abbrev=False, help={"serve":"Start the loopback-only local UI", "search":"Search selected public source text", "trace":"Inspect declared/static relationships", "excerpt":"Read a bounded section, symbol or line range", "pack":"Assemble bounded source context"}.get(name,"Observe workbench records"))
        workbench.add_argument("--state-dir", type=Path, help="External local-only annotation directory")
        workbench.add_argument("--evidence", action="append", type=Path, default=[], help="Selected external evidence directory; repeatable")
        workbench.add_argument("--backup", action="append", type=Path, default=[], help="Selected backup receipt directory; repeatable")
        workbench.add_argument("--taproot", type=Path, help="Public method repository; read-only")
        workbench.add_argument("--canon-db", type=Path, help="Explicit closed offline kernel database for recorded sealed Pact canon")
        if name == "serve":
            workbench.add_argument("--port", type=int, default=0, help="Loopback port; default chooses an available port")
            workbench.add_argument("--supervised", action="store_true", help=argparse.SUPPRESS)
            workbench.add_argument("--open", action="store_true", help="Open the local workbench in the default browser")
        elif name == "search":
            workbench.add_argument("query", help="Literal terms or quoted phrase; matches on one source line")
            workbench.add_argument("--area", default="")
            workbench.add_argument("--match", choices=("all", "any"), default="all")
        elif name == "trace":
            workbench.add_argument("identity", help="Observed record ID; declared and static relationships")
        elif name in {"pack", "excerpt"}:
            workbench.add_argument("identity", help="Known observed identity")
            workbench.add_argument("--max-chars", type=int, default=16000 if name == "pack" else 6000)
            if name == "pack":
                workbench.add_argument("--query", default="", help="Optional literal source search hints")
                workbench.add_argument("--since", type=Path, help="Explicit previous packet JSON; hash comparison only")
            else:
                workbench.add_argument("--start", type=int, default=1)
                workbench.add_argument("--end", type=int)
                workbench.add_argument("--section", default="", help="Existing Markdown heading anchor")
                workbench.add_argument("--symbol", default="", help="Python definition, e.g. LLMAdapter.call")
        else:
            workbench.add_argument("--include-notes", action="store_true", help="Explicitly include private local annotations")
            workbench.add_argument("--section", choices=("overview", "all", "queue", "git", "worktrees", "scripts", "tests", "evidence", "pact", "docs", "method"), default="overview", help="Compact overview by default; choose one model view")
            workbench.add_argument("--search", default="", help="Search a selected record list")
    return result


def human(envelope: dict) -> str:
    data = envelope["data"]
    lines = ["Sigil Crucible", "Working-file navigation; declarations are not passing results."]
    if isinstance(data, list):
        for row in data:
            description = row.get("title", row.get("statement", row.get("owns", row.get("invocation", row.get("registration", "")))))
            lines.append(f"{row['id']}  {description}")
            if row.get("category") == "operator tool":
                for key in ("inputs", "effects", "invocation", "limits"):
                    lines.append(f"  {key}: {row[key]}")
    elif isinstance(data, dict) and "findings" in data and data.get("operation") != "audit":
        lines.append(f"Navigation check: {data.get('status', 'preview findings')}")
        for row in data["findings"]:
            lines.append(f"{row['level'].upper()} {row['id']}: {row['reason']}")
    else:
        lines.append(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True))
    lines.append("No cataloged tools or tests were executed. No authorization is granted.")
    return "\n".join(lines)


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="strict")
    try:
        if args.command == "assignment":
            from tools.crucible import assignment_tree
            from tools.crucible.workbench import Workbench
            model = Workbench(args.root)
            model.ensure_admission()
            print(json.dumps(assignment_tree.run(model, args), ensure_ascii=False))
            return 0
        if args.command == "mailbox":
            from tools.crucible import mailbox_cli
            return mailbox_cli.run(args)
        if args.command == "lifecycle":
            from tools.crucible.document_lifecycle import DocumentLifecycle
            from tools.crucible.workbench import read_external
            from tools.crucible.navigation import json_object
            if args.request_file:
                request = json_object(read_external(args.request_file, 128 * 1024).decode("utf-8-sig"))
            elif args.action == "audit":
                request = {}
            else:
                raise NavigationError("lifecycle plan/verify require an explicit request file")
            data = DocumentLifecycle(args.root).run(args.action, request)
            result = {"schema_version": 1, "name": "Sigil Crucible", "data": data}
            print(json.dumps(result, ensure_ascii=False, sort_keys=True) if args.json else human(result))
            return int(data["status"] in {"blocked", "incomplete"} or (args.action == "audit" and data["summary"]["error"] > 0))
        if args.command == "edit":
            from tools.crucible.workflow_editor import WorkflowEditor, catalog
            from tools.crucible.workbench import Workbench, read_external
            from tools.crucible.navigation import json_object
            model = Workbench(args.root, state_dir=args.state_dir)
            editor = WorkflowEditor(model.root, model.state)
            options = {key: getattr(args, key) for key in ("operation", "task", "before", "after", "next_action", "state", "document", "text", "decision_id") if getattr(args, key) is not None}
            if args.request_file:
                if options or args.action not in ("preview", "prepare-decision"):
                    raise NavigationError("request file is exclusive to preview or prepare-decision")
                options = json_object(read_external(args.request_file, 128 * 1024).decode("utf-8-sig"))
            if args.action not in ("preview", "prepare-decision") and (set(options) - ({"task"} if args.action == "completion" else set())):
                raise NavigationError("operation fields belong to preview only")
            if args.preview_file and args.action != "apply":
                raise NavigationError("preview file belongs to apply only")
            if args.action == "tools": data = catalog()
            elif args.action == "queue": data = list(Project(model.root).records["tasks"].values())
            elif args.action == "preview": data = editor.preview(options)
            elif args.action == "prepare-decision": data = editor.prepare_decision(options)
            elif args.action == "readiness": data = editor.readiness()
            elif args.action == "completion": data = editor.completion(args.task)
            elif args.action == "receipts": data = editor.receipts()
            else:
                if args.preview_file is None:
                    raise NavigationError("apply requires an explicit preview file")
                preview = json_object(read_external(args.preview_file, 512 * 1024).decode("utf-8-sig"))
                data = editor.apply(preview.get("data", preview))
            result = {"schema_version": 1, "name": "Sigil Crucible", "data": data}
            print(json.dumps(result, ensure_ascii=False, sort_keys=True) if args.json else human(result))
            return 0
        if args.command in {"workbench", "serve", "search", "trace", "excerpt", "pack"}:
            from tools.crucible.workbench import Workbench, select_view
            model = Workbench(args.root, state_dir=args.state_dir, evidence=args.evidence,
                              backups=args.backup, taproot=args.taproot, canon_db=args.canon_db)
            if args.command == "serve":
                from tools.crucible.workbench_server import serve
                return serve(model, args.port, args.open, supervised=args.supervised)
            elif args.command in {"search", "trace", "excerpt", "pack"}:
                snap = model.snapshot()
                if args.command == "search":
                    data = model.search(args.query, args.area, args.match)
                elif args.command == "trace":
                    data = model.trace(args.identity)
                elif args.command == "excerpt":
                    data = model.excerpt(args.identity,start=args.start,end=args.end,section=args.section,symbol=args.symbol,max_chars=args.max_chars)
                else:
                    previous = None
                    if args.since:
                        from tools.crucible.workbench import read_external
                        from tools.crucible.navigation import json_object
                        previous = json_object(read_external(args.since,128*1024).decode("utf-8-sig"))
                        if "data" in previous:previous=previous["data"]
                    data = model.context_packet({"id":args.identity,"query":args.query,"max_chars":args.max_chars,"previous":previous})
                result = {"schema_version": 1, "name": "Sigil Crucible", "observed_at": snap["observed_at"], "data": data}
                print(json.dumps(result, ensure_ascii=False, sort_keys=True) if args.json else human(result))
            else:
                result = select_view(model.snapshot(include_notes=args.include_notes), args.section, args.search)
                print(json.dumps(result, ensure_ascii=False, sort_keys=True) if args.json else human(result))
            return 0
        project = Project(args.root)
        code = 0
        if args.command == "overview":
            suites = [r for r in project.records["tests"].values() if r["registration"] == "standalone_suites"]
            data = {"declared_records": {key: len(rows) for key, rows in project.records.items()},
                    "declared_standalone_methods": sum(len(r["methods"]) for r in suites),
                    "capabilities": ["browse", "search", "inspect", "task context", "static navigation check"],
                    "held": ["command execution", "Git mutation", "acceptance decisions"],
                    "workbench": "Use serve for the local UI or --json workbench for the shared observational model."}
        elif args.command == "list":
            data = [row for _, row in sorted(project.records[args.category].items())
                    if args.search.casefold() in json.dumps(row, ensure_ascii=False).casefold()]
        elif args.command == "show":
            data = project.get(args.identity)
        elif args.command == "context":
            data = project.context(args.identity)
        else:
            findings = project.check()
            code = int(any(row["level"] == "error" for row in findings))
            data = {"status": "findings" if code else "no navigation errors", "findings": findings,
                    "limit": "Not the canonical proof inventory, hygiene gate or semantic review."}
        result = project.envelope(data)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")) if args.json else human(result))
        return code
    except (OSError, ValueError) as exc:
        if args.json:
            print(json.dumps({"schema_version": 1, "name": "Sigil Crucible", "error": str(exc),
                              "execution_enabled": False}, ensure_ascii=False, sort_keys=True))
        else:
            print(f"Sigil Crucible: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
