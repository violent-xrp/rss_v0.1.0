#!/usr/bin/env python
"""build_claim_matrix.py — generate docs/claim_matrix.md from split tests.

Reconciles the canonical registry and reviewed requirement catalog using actual
CLAIM and REQUIREMENT comment tokens. The human view maps Pact sections to
registered proof identities; a versioned record also inventories standalone
suites and non-Pact requirements without combining their counts.

Usage:
    python build_claim_matrix.py                 # writes docs/claim_matrix.md
    python build_claim_matrix.py --stdout        # prints to stdout
    python build_claim_matrix.py --floor-only    # verify the fidelity floor only

Fidelity floor (KL-17 hardening): exact identity and requirement-edge checks
establish metadata presence, not claim truth. Registered proofs must contain
an assertion site; standalone method inventory is separate from execution.
Semantic fidelity remains a review responsibility. No gate verifies it.
"""
from __future__ import annotations
import argparse
import ast
import io
import tokenize
import re
import sys
from collections import defaultdict
from datetime import datetime, UTC
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
from tools.crucible.build_input_scope import InputScopeError, configure_utf8_output, tracked_inputs
from tools.crucible.proof_inventory import (
    InventoryError, collect_inventory, render_inventory_block,
)


CLAIM_RE = re.compile(r"^\s*#\s*CLAIM:\s*(.+?)\s*$")
TEST_DEF_RE = re.compile(r"^def\s+(test_\w+)\s*\(\s*\)\s*:", re.MULTILINE)
SECTION_REF_RE = re.compile(r"§[0-9]+(?:\.[0-9]+)*|§[A-Z]-[0-9]+")

# Call names that count as real assertions for the fidelity floor. `check` is
# the acceptance harness's assertion; `raises`/`assertRaises` cover exception
# proofs written without a wrapping check().
ASSERTION_CALL_NAMES = {"check", "raises", "assertRaises"}


def _function_has_assertion(node: ast.FunctionDef) -> bool:
    """True when the test body contains at least one assert/check-style call."""
    for child in ast.walk(node):
        if isinstance(child, ast.Assert):
            return True
        if isinstance(child, ast.Call):
            func = child.func
            name = None
            if isinstance(func, ast.Name):
                name = func.id
            elif isinstance(func, ast.Attribute):
                name = func.attr
            if name in ASSERTION_CALL_NAMES:
                return True
    return False


def verify_floor(test_files: list[Path]) -> list[str]:
    """KL-17 fidelity floor. Returns a list of violation strings (empty = pass).

    Enforced floor:
      1. Every `# CLAIM:` tag cites at least one Pact section reference.
      2. Every `# CLAIM:` tag is attributable to an enclosing test function.
      3. Every test function contains at least one real assertion
         (check(...), assert, raises/assertRaises).
    """
    violations: list[str] = []
    for test_file in test_files:
        src = test_file.read_text(encoding="utf-8")
        rel = test_file.name

        try:
            tree = ast.parse(src)
        except SyntaxError as exc:
            violations.append(f"{rel}: unparseable test module: {exc}")
            continue
        for test_name, body, secs, _desc in extract_claims(src):
            if not secs:
                violations.append(
                    f"{rel}: CLAIM on '{test_name}' cites no Pact section: {body[:80]}"
                )
            if test_name == "(unknown)":
                violations.append(
                    f"{rel}: CLAIM not attributable to a test function: {body[:80]}"
                )

        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                if not _function_has_assertion(node):
                    violations.append(
                        f"{rel}: '{node.name}' contains no assertion call — "
                        f"vacuous test cannot count as proof (KL-17 floor)"
                    )
    return violations


def extract_claims(src: str) -> list[tuple[str, str, list[str], str]]:
    """Extract (test_name, raw_claim_line, [sections], description) tuples."""
    tree = ast.parse(src)
    functions = [node for node in tree.body
                 if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                 and node.name.startswith("test_")]
    results: list[tuple[str, str, list[str], str]] = []
    for token in tokenize.generate_tokens(io.StringIO(src).readline):
        if token.type != tokenize.COMMENT:
            continue
        match = CLAIM_RE.match(token.string)
        if not match:
            continue
        owners = [node for node in functions
                  if node.lineno <= token.start[0] <= node.end_lineno]
        name = owners[0].name if len(owners) == 1 else "(unknown)"
        body = match.group(1)
        sections = SECTION_REF_RE.findall(body)
        description = body.split("\u2014", 1)[1].strip() if "\u2014" in body else body
        results.append((name, body, sections, description))
    return results


def build_matrix(claims: list) -> dict[str, list[tuple[str, str]]]:
    """Invert: for each section, list the tests that prove it."""
    matrix: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for test_name, _body, secs, desc in claims:
        for sec in secs:
            matrix[sec].append((test_name, desc))
    return matrix


def section_sort_key(sec: str) -> tuple:
    """Sort Pact sections numerically: §0.2 < §0.2.1 < §1.0, etc."""
    body = sec.lstrip("§")
    if body.startswith(("E-", "F-", "A-", "B-", "C-", "D-")):
        # Phase-prefixed section: sort these after numeric ones
        return (99, body)
    parts = []
    for p in body.split("."):
        try:
            parts.append(int(p))
        except ValueError:
            parts.append(0)
    return (0, tuple(parts))


def render_markdown(matrix: dict, total_tests: int, total_claims: int) -> str:
    lines: list[str] = []
    now = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines.append("# RSS Claim Traceability Matrix")
    lines.append("")
    lines.append(f"_Auto-generated from the canonical proof registry and reviewed requirements on {now}_")
    lines.append("")
    lines.append(
        "This document maps Pact sections to the test functions that prove them. "
        "Each entry cites a `# CLAIM:` tag in the test source. Regenerate with "
        "`python tools/crucible/build_claim_matrix.py`."
    )
    lines.append("")
    lines.append(
        "**Boundary:** the gate reconciles registered identities and expected "
        "Pact/non-Pact requirement edges, with a non-vacuity floor for registered "
        "proofs. Standalone methods are inventoried separately. It does not — and cannot — "
        "verify that a test body semantically proves the clause it cites. "
        "Claim fidelity is a review responsibility."
    )
    lines.append("")
    lines.append(f"**Coverage:** {len(matrix)} distinct Pact sections referenced across "
                 f"{total_claims} claim tags on {total_tests} test functions.")
    lines.append("Here, test functions means Pact-tagged registered proofs, not all registered proofs.")
    lines.append("")
    lines.append("---")
    lines.append("")

    for sec in sorted(matrix.keys(), key=section_sort_key):
        entries = matrix[sec]
        lines.append(f"## {sec}")
        lines.append("")
        for test_name, desc in entries:
            lines.append(f"- `{test_name}` — {desc}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(
        "**Protocol:** reconcile each registered proof with the reviewed "
        "requirement catalog. Use an actual `# CLAIM:` tag for a Pact clause, "
        "or `# REQUIREMENT:` for an owned non-Pact requirement. Neither "
        "counts nor metadata prove semantic fidelity."
    )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    configure_utf8_output()
    parser = argparse.ArgumentParser(
        prog="build_claim_matrix.py",
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        allow_abbrev=False,
    )
    parser.add_argument("--stdout", action="store_true", help="print the matrix instead of writing it")
    parser.add_argument("--floor-only", action="store_true", help="verify the fidelity floor without rendering")
    args = parser.parse_args()
    repo_root = Path(__file__).resolve().parents[2]
    try:
        inventory = collect_inventory(repo_root, selector=tracked_inputs)
    except (InputScopeError, InventoryError, OSError, UnicodeError) as exc:
        print(f"[claim-matrix] ACCOUNTING FAILED: {exc}", file=sys.stderr)
        return 1
    test_files = sorted({
        repo_root / entry["identity"].split("::", 1)[0]
        for entry in inventory["registered"]
    })
    floor_violations = verify_floor(test_files)
    if floor_violations:
        print("[claim-matrix] FIDELITY FLOOR FAILED:", file=sys.stderr)
        for violation in floor_violations:
            print(f"  - {violation}", file=sys.stderr)
        return 1
    if args.floor_only:
        print(f"[claim-matrix] fidelity floor passed across {len(test_files)} modules")
        return 0

    claims = []
    for entry in inventory["registered"]:
        for sections, description in zip(entry["pact_claims"], entry["claim_descriptions"]):
            claims.append((entry["identity"], "", sections, description))
    matrix = build_matrix(claims)
    summary = inventory["summary"]
    total_tests = summary["pact_tagged_registered_proofs"]
    md = render_markdown(matrix, total_tests, summary["pact_tags"])
    md += "\n**Proof inventory:** " + (
        f'{summary["registered_functions"]} registered functions; '
        f'{summary["architecture_only_proofs"]} architecture-only; '
        f'{summary["mixed_proofs"]} mixed; '
        f'{summary["standalone_suites"]} standalone suites / '
        f'{summary["standalone_methods"]} standalone methods.\n\n'
    )
    md += render_inventory_block(inventory) + "\n"

    if args.stdout:
        print(md)
        return 0

    out_path = repo_root / "docs" / "claim_matrix.md"
    out_path.write_text(md, encoding="utf-8")
    print(f"[claim-matrix] wrote {out_path}")
    print(f"[claim-matrix] {len(matrix)} sections, {len(claims)} claims, "
          f"{total_tests} tests")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
