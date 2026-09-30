#!/usr/bin/env python
"""Generate docs/pact_code_map.md from source references to Pact sections.

This is the reverse traceability surface to docs/claim_matrix.md:
claim_matrix maps Pact sections to tests, while pact_code_map maps code source
references back to Pact sections.

Usage:
    python tools/crucible/build_pact_code_map.py
    python tools/crucible/build_pact_code_map.py --stdout
    python tools/crucible/build_pact_code_map.py --check
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import stat
import tempfile
from collections import defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
from tools.crucible.build_input_scope import InputScopeError, configure_utf8_output, tracked_inputs


SECTION_SIGN = "\N{SECTION SIGN}"
CODE_REF_RE = re.compile(
    rf"(?:Section|{re.escape(SECTION_SIGN)})\s*([0-9]+(?:\.[0-9]+)*)",
    re.IGNORECASE,
)
HEADING_PREFIX_RE = re.compile(r"^#+\s*")
HEADING_SECTION_RE = re.compile(
    rf"(?:Section\s+|{re.escape(SECTION_SIGN)})?([0-9]+(?:\.[0-9]+)*)(?=$|[^0-9.])",
    re.IGNORECASE,
)


def extract_heading_section(line: str) -> str | None:
    """Return the Pact section id from a markdown heading line, if present."""
    if not line.lstrip().startswith("#"):
        return None
    text = HEADING_PREFIX_RE.sub("", line.strip())
    # Pact headings vary: plain, bold, and "THE PACT - SECTION X" forms.
    text = text.replace("*", "").replace("`", "").strip()
    match = HEADING_SECTION_RE.search(text)
    if match:
        return match.group(1)
    return None


def extract_code_refs(
    src_dir: Path, files: list[Path] | None = None
) -> dict[str, list[tuple[str, int]]]:
    """Parse selected files; omitted files retains the low-level fixture API.

    Only build() enforces repository input selection. This helper is not a gate.
    """
    refs: dict[str, list[tuple[str, int]]] = defaultdict(list)
    repo_root = src_dir.parent.parent

    for py_file in sorted(src_dir.rglob("*.py") if files is None else files):
        if py_file.name == "__init__.py":
            continue
        rel_path = py_file.relative_to(repo_root).as_posix()
        try:
            lines = py_file.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            lines = py_file.read_text(encoding="utf-8", errors="replace").splitlines()
        for line_number, line in enumerate(lines, start=1):
            for match in CODE_REF_RE.finditer(line):
                refs[match.group(1)].append((rel_path, line_number))

    return dict(refs)


def extract_pact_sections(
    pact_dir: Path, files: list[Path] | None = None
) -> dict[str, str]:
    """Parse headings; the optional low-level directory API is fixture-only."""
    sections: dict[str, str] = {}
    repo_root = pact_dir.parent

    for md_file in sorted(pact_dir.glob("pact_section*.md") if files is None else files):
        rel_path = md_file.relative_to(repo_root).as_posix()
        content = md_file.read_text(encoding="utf-8")
        for line in content.splitlines():
            section = extract_heading_section(line)
            if section:
                sections[section] = rel_path

    return sections


def section_sort_key(section: str) -> tuple[int, tuple[int, ...], str]:
    parts: list[int] = []
    for part in section.split("."):
        try:
            parts.append(int(part))
        except ValueError:
            parts.append(0)
    return (0, tuple(parts), section)


def render_markdown(
    pact_sections: dict[str, str],
    code_refs: dict[str, list[tuple[str, int]]],
    all_code_files: set[str],
) -> str:
    matched_sections = sorted(
        set(pact_sections).intersection(code_refs),
        key=section_sort_key,
    )
    orphan_refs = sorted(
        set(code_refs).difference(pact_sections),
        key=section_sort_key,
    )
    unreferenced_sections = sorted(
        set(pact_sections).difference(code_refs),
        key=section_sort_key,
    )
    referenced_files = {path for refs in code_refs.values() for path, _line in refs}
    unreferenced_files = sorted(all_code_files.difference(referenced_files))

    lines: list[str] = [
        "# RSS Reverse Pact-Code Map",
        "",
        "_Auto-generated from `src/rss/**/*.py` and `pact/pact_section*.md`._",
        "",
        "This document maps code source references back to the Pact sections they cite.",
        "Regenerate with `python tools/crucible/build_pact_code_map.py`.",
        "Check freshness with `python tools/crucible/build_pact_code_map.py --check`.",
        "",
        "## Code to Pact Mappings",
        "",
    ]

    if matched_sections:
        for section in matched_sections:
            lines.append(f"### {SECTION_SIGN}{section} -> {pact_sections[section]}")
            for path, line_number in code_refs[section]:
                lines.append(f"- `{path}:{line_number}`")
            lines.append("")
    else:
        lines.append("_No code references match current Pact section headings._")
        lines.append("")

    lines.extend([
        "---",
        "",
        "## Code References Without Matching Pact Section",
        "",
        "These references exist in `src/rss/` but do not match a current Pact heading.",
        "",
    ])
    if orphan_refs:
        for section in orphan_refs:
            lines.append(f"### {SECTION_SIGN}{section}")
            for path, line_number in code_refs[section]:
                lines.append(f"- `{path}:{line_number}`")
            lines.append("")
    else:
        lines.append("_No orphan code references found._")
        lines.append("")

    lines.extend([
        "---",
        "",
        "## Pact Sections Without Code References",
        "",
        "These Pact sections have no explicit source reference in `src/rss/`.",
        "",
    ])
    if unreferenced_sections:
        for section in unreferenced_sections:
            lines.append(f"- {SECTION_SIGN}{section} (`{pact_sections[section]}`)")
    else:
        lines.append("_All Pact sections have at least one source reference._")
    lines.append("")

    lines.extend([
        "---",
        "",
        "## Code Modules Without Pact References",
        "",
        "These `src/rss/` modules contain no explicit Pact section reference.",
        "",
    ])
    if unreferenced_files:
        for file_path in unreferenced_files:
            lines.append(f"- `{file_path}`")
    else:
        lines.append("_All code modules reference at least one Pact section._")
    lines.append("")

    lines.extend([
        "## Summary",
        f"- **Total Pact Sections:** {len(pact_sections)}",
        f"- **Pact Sections with Code Refs:** {len(matched_sections)}",
        f"- **Pact Sections without Code Refs:** {len(unreferenced_sections)}",
        f"- **Code References without Matching Pact Section:** {len(orphan_refs)}",
        f"- **Code Modules without Pact Refs:** {len(unreferenced_files)}",
        "",
    ])

    return "\n".join(lines)


def build(repo_root: Path) -> str:
    repo_root = Path(os.path.abspath(repo_root))
    src_dir = repo_root / "src" / "rss"
    pact_dir = repo_root / "pact"
    files = tracked_inputs(
        repo_root,
        lambda p: (p.parts[:2] == ("src", "rss") and p.suffix == ".py"
                   and p.name != "__init__.py")
        or (len(p.parts) == 2 and p.parts[0] == "pact"
            and p.match("pact_section*.md")),
    )
    code_files = [p for p in files if p.is_relative_to(src_dir)]
    pact_files = [p for p in files if p.is_relative_to(pact_dir)]
    if not code_files or not pact_files:
        raise InputScopeError("missing tracked source or Pact inputs")
    code_refs = extract_code_refs(src_dir, code_files)
    pact_sections = extract_pact_sections(pact_dir, pact_files)
    all_code_files = {
        path.relative_to(repo_root).as_posix()
        for path in code_files
    }
    return render_markdown(pact_sections, code_refs, all_code_files)


def _publish_text(out_path: Path, markdown: str) -> None:
    """Publish complete UTF-8 text at replace; retain the destination on failure.

    Newline translation matches Path.write_text. Existing permission bits are
    copied; ACLs, symlink identity, concurrent writers and crash durability are
    not preserved guarantees. A new file keeps mkstemp's restrictive mode.
    """
    descriptor, name = tempfile.mkstemp(
        prefix=f".{out_path.name}.pact-code-map-", dir=out_path.parent,
    )
    temporary = Path(name)
    primary = None
    try:
        stream = os.fdopen(descriptor, "w", encoding="utf-8", newline=None)
        descriptor = None  # The stream now owns the descriptor.
        try:
            stream.write(markdown)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException as exc:
            primary = exc
            raise
        finally:
            try:
                stream.close()
            except BaseException as exc:
                if primary is None:
                    raise
                primary.add_note(f"Temporary stream close failed for {temporary}: {exc}")
        try:
            mode = stat.S_IMODE(out_path.stat().st_mode)
        except FileNotFoundError:
            pass
        else:
            os.chmod(temporary, mode)
        os.replace(temporary, out_path)  # Publication commit point.
        temporary = None
    except BaseException as exc:
        primary = exc
        raise
    finally:
        if descriptor is not None:
            try:
                os.close(descriptor)
            except BaseException as exc:
                if primary is None:
                    raise
                primary.add_note(f"Temporary descriptor close failed: {exc}")
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except BaseException as exc:
                if primary is None:
                    raise
                primary.add_note(f"Temporary cleanup failed; retained path {temporary}: {exc}")


def main(argv: list[str] | None = None) -> int:
    configure_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--stdout", action="store_true", help="Print the generated map.")
    parser.add_argument("--check", action="store_true", help="Fail if docs/pact_code_map.md is stale.")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[2]
    out_path = repo_root / "docs" / "pact_code_map.md"

    try:
        markdown = build(repo_root)
    except (InputScopeError, OSError, UnicodeError) as exc:
        print(f"build_pact_code_map: {exc}", file=sys.stderr)
        return 1

    if args.stdout:
        print(markdown)
        return 0

    if args.check:
        try:
            if not out_path.exists():
                print("build_pact_code_map: docs/pact_code_map.md is missing", file=sys.stderr)
                return 1
            current = out_path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            print(f"build_pact_code_map: {exc}", file=sys.stderr)
            return 1
        if current != markdown:
            print(
                "build_pact_code_map: docs/pact_code_map.md is stale; "
                "run python tools/crucible/build_pact_code_map.py",
                file=sys.stderr,
            )
            return 1
        print("[pact-code-map] docs/pact_code_map.md is current")
        return 0

    try:
        _publish_text(out_path, markdown)
    except (OSError, UnicodeError) as exc:
        print(f"build_pact_code_map: {exc}", file=sys.stderr)
        for note in getattr(exc, "__notes__", ()):
            print(f"build_pact_code_map: {note}", file=sys.stderr)
        return 1
    print(f"[pact-code-map] wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
