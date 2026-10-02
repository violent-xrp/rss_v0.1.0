#!/usr/bin/env python
"""Synchronize RSS current baseline metrics across public docs.

This script turns the repo's "one verdict" rule into a mechanical doc gate.
It runs the canonical acceptance runner, optionally runs coverage and rebuilds
the claim matrix. Mixed-ownership archives require explicit baseline regions;
TESTING separates current generated content from declared historical evidence.
Other current-facing targets retain their whole-file rewrite handlers.

Usage:
    python tools/crucible/sync_baseline.py
    python tools/crucible/sync_baseline.py --check
    python tools/crucible/sync_baseline.py --check --require-clean
    python tools/crucible/sync_baseline.py --json
    python tools/crucible/sync_baseline.py --no-cov --no-claim

Clean acceptance is mandatory in every mode. --require-clean remains accepted
for compatibility; it does not enable a weaker default mode.

Exit codes:
    0  docs are synced and the acceptance runner is clean
    1  stale docs, unexplained numeric claims, or invalid proof accounting
    2  acceptance evidence is unsuccessful or unavailable, required coverage
       proof is unavailable, or archive ownership preflight failed

Use the repo venv on Windows:
    .\\.venv\\Scripts\\python.exe tools\\crucible\\sync_baseline.py
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Optional


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
from run_coverage import RuntimeDataPresent, validate_runtime_paths
from tools.crucible.proof_inventory import (
    InventoryError, collect_inventory, compare_matrix_inventory, read_matrix_inventory,
)

CURRENT_DOCS = [
    "README.md",
    "ROADMAP.md",
    "CHANGELOG.md",
    "TRUTH_REGISTER.md",
    "CLAIM_DISCIPLINE.md",
    "THREAT_MODEL.md",
    "CONTRIBUTING.md",
    "docs/TESTING.md",
    "docs/AI_GOVERNANCE_PROJECT_BRIEF.md",
    "docs/index.html",
    "docs/roadmap/ACCEPTANCE_HISTORY.md",
    "docs/roadmap/COVERAGE_TRACKER.md",
]


@dataclass
class Baseline:
    test_functions: int
    assertions: int
    failures: int
    source_modules: int = 0
    coverage_percent: Optional[float] = None
    claim_sections: Optional[int] = None
    claim_tags: Optional[int] = None
    claim_tests: Optional[int] = None
    coverage_modules: dict[str, float] = field(default_factory=dict)

    @property
    def clean(self) -> bool:
        return self.failures == 0

    @property
    def test_triplet(self) -> str:
        return f"{self.test_functions} / {self.assertions} / {self.failures}"

    @property
    def compact_pair(self) -> str:
        return f"{self.test_functions}/{self.assertions}"

    @property
    def compact_triplet(self) -> str:
        return f"{self.test_functions}/{self.assertions}/{self.failures}"

    @property
    def claim_line(self) -> Optional[str]:
        if self.claim_sections is None or self.claim_tags is None or self.claim_tests is None:
            return None
        return (
            f"{self.claim_tags} claims / {self.claim_tests} tests / "
            f"{self.claim_sections} Pact sections"
        )

    @property
    def coverage_text(self) -> Optional[str]:
        if self.coverage_percent is None:
            return None
        return f"{self.coverage_percent:.1f}%"


VERDICT_RE = re.compile(
    r"RSS\s+v[\d.]+\s*-\s*(\d+)\s+test\s+functions,\s+"
    r"(\d+)\s+assertions\s+passed,\s+(\d+)\s+failed(?:,\s+(\d+)\s+ERRORS)?"
)

COVERAGE_TOTAL_RE = re.compile(
    r"^TOTAL\s+\d+\s+\d+\s+(\d+(?:\.\d+)?)%",
    re.MULTILINE,
)

COVERAGE_MODULE_RE = re.compile(
    r"^src[\\/]((?:rss|rss_demo)[\\/].+?\.py)\s+\d+\s+\d+\s+(\d+(?:\.\d+)?)%",
    re.MULTILINE,
)

CLAIM_STDOUT_RE = re.compile(
    r"(\d+)\s+sections,\s+(\d+)\s+claims,\s+(\d+)\s+tests"
)

CLAIM_FILE_RE = re.compile(
    r"(\d+)\s+distinct\s+Pact\s+sections\s+referenced\s+across\s+"
    r"(\d+)\s+claim\s+tags\s+on\s+(\d+)\s+test\s+functions"
)

# Public coverage tracker labels. If a new `src/rss/` module becomes part of
# the public coverage floor, add it here so `docs/roadmap/COVERAGE_TRACKER.md`
# stays mechanically synced instead of becoming a manual table.
COVERAGE_LABELS = {
    "rss/core/config.py": "config.py",
    "rss/core/state_machine.py": "state_machine.py",
    "rss/audit/pact_canon_drift.py": "audit/pact_canon_drift.py",
    "rss/audit/migrate.py": "audit/migrate.py",
    "rss/governance/seats/scribe.py": "scribe.py",
    "rss_demo/reference_pack.py": "reference_pack.py",
    "rss/audit/verify.py": "trace_verify.py",
    "rss/audit/export.py": "trace_export.py",
    "rss/hubs/tecton.py": "tecton.py",
    "rss/governance/seats/cycle.py": "cycle.py",
    "rss/persistence/sqlite.py": "persistence.py",
    "rss/governance/seats/rune.py": "meaning_law.py",
    "rss/hubs/topology.py": "hub_topology.py",
    "rss/governance/seats/seal.py": "seal.py",
    "rss/governance/seats/ward.py": "ward.py",
    "rss/governance/t0.py": "governance/t0.py",
    "rss/governance/seats/scope.py": "scope.py",
    "rss/llm/adapter.py": "llm_adapter.py",
    "rss/audit/log.py": "audit_log.py",
    "rss/core/runtime.py": "runtime.py",
    "rss/governance/seats/oath.py": "oath.py",
    "rss/hubs/pav.py": "pav.py",
    "rss/governance/constitution.py": "constitution.py",
}


# ── Orphan-number guard (KL-18) ────────────────────────────────────────────
# rewrite_common only touches numbers written in its known phrasings; a count
# written any other way ("over 1,600 assertions", a number mid-sentence) went
# stale silently and --check stayed clean. This guard scans the REWRITTEN text
# for numbers adjacent to proof-claim trigger words and flags any that do not
# match a live baseline value. Orphans cannot be auto-fixed (unknown phrasing):
# fix the doc, extend the rewrite patterns, or add an explicit allowlist entry.

# Mixed-ownership archives are rewritten and checked ONLY inside these explicit
# regions. Counts are intentional: one current snapshot, two acceptance blocks.
# Other current-facing documents retain their existing whole-file handlers.
REGION_OWNED_DOCS = {
    "CHANGELOG.md": 1,
    "docs/roadmap/ACCEPTANCE_HISTORY.md": 2,
}
GENERATED_BASELINE_BEGIN = (
    "<!-- BEGIN GENERATED: baseline · owner sync_baseline.py · do not edit by hand -->"
)
GENERATED_BASELINE_END = "<!-- END GENERATED -->"
MIXED_CURRENT_DOC = "docs/TESTING.md"
TESTING_HISTORICAL_IDS = (
    "generator-boundary-results",
    "input-selection-results",
    "input-selection-inherited-baseline",
    "resolver-check-results",
    "claim-argument-results",
    "claim-argument-binding",
    "status-classification-results",
    "status-classification-inherited-binding",
    "reverse-output-results",
    "reverse-output-inherited-binding",
    "proof-support-execution",
    "demo-reference-execution",
)
HISTORICAL_BEGIN_TEMPLATE = (
    "<!-- BEGIN HISTORICAL: {region_id} · owner TESTING.md · do not synchronize -->"
)
HISTORICAL_END_TEMPLATE = "<!-- END HISTORICAL: {region_id} -->"


@dataclass(frozen=True)
class GuideRegions:
    generated: tuple[tuple[int, int], ...]
    historical: tuple[tuple[int, int], ...]


class BaselineRegionError(ValueError):
    """A mixed-ownership archive does not declare a valid write boundary."""


def baseline_regions(relative: str, text: str) -> list[tuple[int, int]]:
    """Validate all delimiters, then return body spans without marker lines."""
    regions: list[tuple[int, int]] = []
    start = None
    offset = 0
    for line_number, line in enumerate(text.splitlines(keepends=True), 1):
        marker = line.strip()
        if offset == 0:
            marker = marker.removeprefix("\ufeff")
        if marker == GENERATED_BASELINE_BEGIN:
            if start is not None:
                raise BaselineRegionError(f"{relative}:{line_number}: nested baseline region")
            start = offset + len(line)
        elif marker == GENERATED_BASELINE_END:
            if start is None:
                raise BaselineRegionError(f"{relative}:{line_number}: unmatched region end")
            if not text[start:offset].strip():
                raise BaselineRegionError(f"{relative}:{line_number}: empty baseline region")
            regions.append((start, offset))
            start = None
        elif re.search(r"<!--\s*(?:BEGIN|END)\s+GENERATED\b", line, re.IGNORECASE):
            raise BaselineRegionError(f"{relative}:{line_number}: malformed generated marker")
        offset += len(line)
    if start is not None:
        raise BaselineRegionError(f"{relative}: unclosed baseline region")
    expected = REGION_OWNED_DOCS[relative]
    if len(regions) != expected:
        raise BaselineRegionError(
            f"{relative}: expected {expected} baseline region(s), found {len(regions)}"
        )
    return regions


def testing_regions(text: str) -> GuideRegions:
    """Validate TESTING's exact ownership declarations outside fenced examples."""
    relative = MIXED_CURRENT_DOC
    generated: list[tuple[int, int]] = []
    historical: list[tuple[int, int]] = []
    seen: set[str] = set()
    active: tuple[str, int] | None = None
    fence: tuple[str, int, int] | None = None
    offset = 0
    begins = {
        HISTORICAL_BEGIN_TEMPLATE.format(region_id=name): name
        for name in TESTING_HISTORICAL_IDS
    }
    ends = {
        HISTORICAL_END_TEMPLATE.format(region_id=name): name
        for name in TESTING_HISTORICAL_IDS
    }
    for line_number, line in enumerate(text.splitlines(keepends=True), 1):
        marker = line.rstrip("\r\n")
        if offset == 0:
            marker = marker.removeprefix("\ufeff")
        if fence is not None:
            char, length, _opening_line = fence
            if re.fullmatch(r" {0,3}" + re.escape(char) + "{" + str(length) + r",}[ \t]*", marker):
                fence = None
            offset += len(line)
            continue
        opening = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", marker)
        if opening:
            delimiter, info = opening.groups()
            if delimiter[0] == "`" and "`" in info:
                raise BaselineRegionError(f"{relative}:{line_number}: malformed code fence")
            fence = (delimiter[0], len(delimiter), line_number)
            offset += len(line)
            continue

        kind = "generated" if marker == GENERATED_BASELINE_BEGIN else begins.get(marker)
        if kind is not None:
            if active is not None:
                raise BaselineRegionError(f"{relative}:{line_number}: nested ownership region")
            if kind in seen:
                raise BaselineRegionError(f"{relative}:{line_number}: duplicate ownership region {kind}")
            seen.add(kind)
            active = (kind, offset + len(line))
        elif marker == GENERATED_BASELINE_END or marker in ends:
            kind = "generated" if marker == GENERATED_BASELINE_END else ends[marker]
            if active is None or active[0] != kind:
                raise BaselineRegionError(f"{relative}:{line_number}: unmatched ownership end {kind}")
            start = active[1]
            if not text[start:offset].strip():
                raise BaselineRegionError(f"{relative}:{line_number}: empty ownership region {kind}")
            (generated if kind == "generated" else historical).append((start, offset))
            active = None
        elif re.search(r"<!--\s*(?:BEGIN|END)\s+(?:GENERATED|HISTORICAL)\b", marker, re.IGNORECASE):
            raise BaselineRegionError(f"{relative}:{line_number}: malformed ownership marker")
        offset += len(line)
    if fence is not None:
        raise BaselineRegionError(f"{relative}:{fence[2]}: unterminated code fence")
    if active is not None:
        raise BaselineRegionError(f"{relative}: unclosed ownership region {active[0]}")
    expected = {"generated", *TESTING_HISTORICAL_IDS}
    if seen != expected:
        missing = ", ".join(sorted(expected - seen))
        raise BaselineRegionError(f"{relative}: missing ownership regions: {missing}")
    return GuideRegions(tuple(generated), tuple(historical))


def read_owned_archive(path: Path) -> str:
    # Strict decoding and untranslated newlines prevent corruption of history
    # that the rewriter does not own (including mixed endings and a UTF-8 BOM).
    with path.open("r", encoding="utf-8", newline="") as stream:
        return stream.read()


def validate_owned_regions() -> None:
    """Refuse invalid archive/guide ownership before proof or writer dispatch."""
    for relative in (*REGION_OWNED_DOCS, MIXED_CURRENT_DOC):
        try:
            text = read_owned_archive(REPO_ROOT / relative)
        except (OSError, UnicodeError) as exc:
            raise BaselineRegionError(f"{relative}: cannot read owned archive: {exc}") from exc
        if relative == MIXED_CURRENT_DOC:
            testing_regions(text)
        else:
            baseline_regions(relative, text)


def write_owned_archive(path: Path, text: str) -> None:
    """Replace one archive only after its complete new bytes have been written."""
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.baseline-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, path.stat().st_mode)
        os.replace(temporary, path)
    finally:
        # This is our unique file, not a sweep of a shared temporary directory.
        # Cleanup errors remain visible; no ignore_errors fallback is used.
        temporary.unlink(missing_ok=True)

# Explicit allowlist: (relative path, substring that must appear in the full
# flagged line). Reserve for INTENTIONAL historical numbers in living docs;
# authored archive text is excluded, while generated archive bodies are checked.
ORPHAN_ALLOWED: tuple = ()  # rc.1 history moved to PHASE_LEDGER by DOCS-02.

ORPHAN_PATTERNS = (
    re.compile(
        r"\b(\d[\d,]*)\s+(?:test\s+functions?|assertions?|failures?|"
        r"claim\s+tags?|mapped\s+(?:proof\s+)?claims?|claims\b|"
        r"Pact\s+sections)",
        re.IGNORECASE,
    ),
    re.compile(r"\b(\d[\d,]*)\s+tests\b"),
    re.compile(r"\b(\d{1,3}(?:\.\d+)?)%\s*(?:statement\s+)?coverage\b", re.IGNORECASE),
    re.compile(
        r"<dt>([\d,]+(?:\.\d+)?%?)</dt>\s*<dd>(?:test functions|assertions|"
        r"failures|statement coverage|mapped claims)</dd>"
    ),
)

ORPHAN_THRESHOLD_RE = re.compile(
    r"\b(?:floor|threshold|target|minimum|min|at\s+least|at\s+or\s+above|"
    r"above|below|under)\b|>=|<=",
    re.IGNORECASE,
)


def _orphan_allowed_values(baseline: Baseline) -> tuple[set, set]:
    ints = {
        value for value in (
            baseline.test_functions, baseline.assertions, baseline.failures,
            baseline.claim_tags, baseline.claim_tests, baseline.claim_sections,
            baseline.source_modules,
        ) if value is not None
    }
    floats = set()
    if baseline.coverage_percent is not None:
        floats.add(round(baseline.coverage_percent, 1))
    for value in baseline.coverage_modules.values():
        floats.add(round(value, 1))
    return ints, floats


def find_orphan_numbers(text: str, baseline: Baseline) -> list[tuple[int, str]]:
    """Return (line_number, snippet) for numeric proof-claims that do not match
    any live baseline value. Run on REWRITTEN text so numbers the sync already
    maintains are current and anything left mismatched is a true orphan."""
    allowed_ints, allowed_floats = _orphan_allowed_values(baseline)
    orphans: list[tuple[int, str]] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for pattern in ORPHAN_PATTERNS:
            for match in pattern.finditer(line):
                raw = match.group(1).replace(",", "").rstrip("%")
                is_percent = "%" in match.group(0)
                if is_percent and ORPHAN_THRESHOLD_RE.search(line):
                    continue
                try:
                    if is_percent:
                        # Coverage skipped (--no-cov) -> unverifiable, skip.
                        if not allowed_floats:
                            continue
                        matched = round(float(raw), 1) in allowed_floats
                    else:
                        matched = int(raw) in allowed_ints
                except ValueError:
                    continue
                if not matched:
                    orphans.append((line_no, line.strip()))
    return orphans


def run_command(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        args,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
        encoding="utf-8",
        errors="replace",
    )


class AcceptanceEvidenceError(RuntimeError):
    """The acceptance child did not supply one successful, clean stdout verdict."""

    def __init__(self, reason: str, child_exit: int | None):
        super().__init__(reason)
        self.child_exit = child_exit


def parse_acceptance() -> Baseline:
    try:
        result = run_command([sys.executable, "tests/test_all.py"])
    except OSError as exc:
        raise AcceptanceEvidenceError(f"acceptance child launch/read failed: {exc}", None) from exc
    if result.returncode != 0:
        raise AcceptanceEvidenceError(
            f"acceptance child exited {result.returncode}", result.returncode)
    candidates = [line for line in result.stdout.splitlines()
                  if line.startswith("RSS v") and "test functions" in line]
    if len(candidates) != 1:
        raise AcceptanceEvidenceError(
            f"expected exactly one acceptance stdout verdict; found {len(candidates)}", 0)
    match = VERDICT_RE.fullmatch(candidates[0])
    if match is None:
        raise AcceptanceEvidenceError("malformed acceptance stdout verdict", 0)
    if int(match.group(3)) or int(match.group(4) or 0):
        raise AcceptanceEvidenceError("acceptance verdict reports failures or ERRORS", 0)
    return Baseline(
        test_functions=int(match.group(1)),
        assertions=int(match.group(2)),
        failures=int(match.group(3)),
    )


def count_source_modules() -> int:
    """Count tracked rss package modules, excluding package marker files."""
    result = run_command(["git", "ls-files", "src/rss/*.py", "src/rss/**/*.py"])
    if result.returncode != 0:
        raise SystemExit("sync_baseline: could not count tracked src/rss modules")
    return sum(
        1
        for line in result.stdout.splitlines()
        if line.strip() and not line.strip().endswith("__init__.py")
    )


def parse_coverage() -> tuple[Optional[float], dict[str, float]]:
    result = run_command([sys.executable, "run_coverage.py"])
    if result.returncode != 0:
        print(
            f"sync_baseline: coverage launcher failed with exit code {result.returncode}; "
            "coverage proof unavailable", file=sys.stderr,
        )
        return None, {}
    output = f"{result.stdout}\n{result.stderr}"
    total_match = COVERAGE_TOTAL_RE.search(output)
    if not total_match:
        print(
            "sync_baseline: coverage TOTAL line not found; coverage proof unavailable",
            file=sys.stderr,
        )
        return None, {}

    modules: dict[str, float] = {}
    for path_raw, percent_raw in COVERAGE_MODULE_RE.findall(output):
        normalized = path_raw.replace("\\", "/")
        label = COVERAGE_LABELS.get(normalized)
        if label:
            modules[label] = float(percent_raw)
    return float(total_match.group(1)), modules


def read_claim_inventory() -> dict:
    """Read the matrix's versioned record; legacy summaries are not evidence."""
    matrix_path = REPO_ROOT / "docs" / "claim_matrix.md"
    return read_matrix_inventory(matrix_path.read_text(encoding="utf-8"))


def parse_claim_matrix_from_file() -> tuple[int, int, int]:
    """Compatibility count view, derived only from a validated machine record."""
    summary = read_claim_inventory()["summary"]
    return summary["pact_sections"], summary["pact_tags"], summary["pact_tagged_registered_proofs"]


def rebuild_claim_matrix() -> tuple[int, int, int]:
    script = REPO_ROOT / "tools" / "crucible" / "build_claim_matrix.py"
    if not script.exists():
        raise InventoryError("tools/crucible/build_claim_matrix.py is missing; no matrix fallback")

    result = run_command([sys.executable, str(script)])
    output = f"{result.stdout}\n{result.stderr}"
    if result.returncode != 0:
        tail = "\n".join(output.splitlines()[-20:])
        raise InventoryError(f"claim matrix rebuild failed (exit {result.returncode}): {tail}")
    return parse_claim_matrix_from_file()


def rewrite_common(text: str, baseline: Baseline) -> str:
    out = text

    out = re.sub(
        r"RSS v0\.1\.0 - \d+ test functions, \d+ assertions passed, \d+ failed",
        (
            f"RSS v0.1.0 - {baseline.test_functions} test functions, "
            f"{baseline.assertions} assertions passed, {baseline.failures} failed"
        ),
        out,
    )

    out = re.sub(
        r"\b\d+ test functions / \d+ assertions / \d+ failures\b",
        (
            f"{baseline.test_functions} test functions / "
            f"{baseline.assertions} assertions / {baseline.failures} failures"
        ),
        out,
    )

    out = re.sub(
        r"\b\d+ test functions, \d+ assertions, \d+ failures\b",
        (
            f"{baseline.test_functions} test functions, "
            f"{baseline.assertions} assertions, {baseline.failures} failures"
        ),
        out,
    )

    out = re.sub(
        r"\b\d+ tests, \d+ assertions, and\b",
        f"{baseline.test_functions} tests, {baseline.assertions} assertions, and",
        out,
    )

    if baseline.source_modules:
        out = re.sub(
            r"\*\*\d+ (source modules|kernel modules)",
            lambda match: f"**{baseline.source_modules} {match.group(1)}",
            out,
        )

    out = re.sub(
        r"\bcurrent \d+/\d+ baseline\b",
        f"current {baseline.compact_pair} baseline",
        out,
        flags=re.IGNORECASE,
    )

    out = re.sub(
        r"\bto the \d+/\d+ baseline\b",
        f"to the {baseline.compact_pair} baseline",
        out,
    )

    out = re.sub(
        r"(Current synced public numbers:\n- \*\*)\d+ / \d+ / \d+(\*\*)",
        rf"\g<1>{baseline.test_triplet}\2",
        out,
    )

    if baseline.claim_line:
        out = re.sub(
            r"\b\d+ claims / \d+ tests / \d+ Pact sections\b",
            baseline.claim_line,
            out,
        )
        out = re.sub(
            r"\b\d+ claims mapped to \d+ tests across \d+ Pact sections\b",
            (
                f"{baseline.claim_tags} claims mapped to "
                f"{baseline.claim_tests} tests across "
                f"{baseline.claim_sections} Pact sections"
            ),
            out,
        )
        out = re.sub(
            r"\b\d+ mapped proof claims across \d+ Pact sections\b",
            (
                f"{baseline.claim_tags} mapped proof claims across "
                f"{baseline.claim_sections} Pact sections"
            ),
            out,
        )

    if baseline.coverage_text:
        out = re.sub(
            r"^(\*\*Verified baseline:\*\* \d+ test functions, \d+ assertions, "
            r"\d+ failures, )\d{1,3}(?:\.\d+)?%( coverage\.)",
            rf"\g<1>{baseline.coverage_text}\2",
            out,
            flags=re.MULTILINE,
        )
        out = re.sub(
            r"^(\*\*Current coverage / traceability:\*\* \*\*)"
            r"\d{1,3}(?:\.\d+)?%( statement coverage)",
            rf"\g<1>{baseline.coverage_text}\2",
            out,
            flags=re.MULTILINE,
        )
        out = re.sub(
            r"^(- \*\*)\d{1,3}(?:\.\d+)?%( statement coverage\*\*)",
            rf"\g<1>{baseline.coverage_text}\2",
            out,
            flags=re.MULTILINE,
        )
        out = re.sub(
            r"^(- )\d{1,3}(?:\.\d+)?%( statement coverage)$",
            rf"\g<1>{baseline.coverage_text}\2",
            out,
            flags=re.MULTILINE,
        )
        out = re.sub(
            r"^(- \*\*)\d{1,3}(?:\.\d+)?%(\*\* coverage)",
            rf"\g<1>{baseline.coverage_text}\2",
            out,
            flags=re.MULTILINE,
        )

    return out


def rewrite_coverage_tracker(text: str, baseline: Baseline) -> str:
    out = text
    for label, percent in baseline.coverage_modules.items():
        out = re.sub(
            rf"^({re.escape(label)}\s+)\d{{1,3}}(?:\.\d+)?%",
            rf"\g<1>{percent:.1f}%",
            out,
            flags=re.MULTILINE,
        )
    if baseline.coverage_text:
        out = re.sub(
            r"^(TOTAL\s+)\d{1,3}(?:\.\d+)?%",
            rf"\g<1>{baseline.coverage_text}",
            out,
            flags=re.MULTILINE,
        )
    return out


def rewrite_site_index(text: str, baseline: Baseline) -> str:
    out = text

    replacements = {
        "test functions": str(baseline.test_functions),
        "assertions": str(baseline.assertions),
        "failures": str(baseline.failures),
        "statement coverage": baseline.coverage_text,
        "mapped claims": str(baseline.claim_tags) if baseline.claim_tags is not None else None,
    }
    for label, value in replacements.items():
        if value is None:
            continue
        out = re.sub(
            rf"(<dt>)[^<]+(</dt>\s*<dd>{re.escape(label)}</dd>)",
            rf"\g<1>{value}\2",
            out,
        )

    out = out.replace('href="claim_matrix.html"', 'href="claim_matrix.md"')
    return out


DEFAULT_DOC_HANDLERS = (rewrite_common,)
DOC_HANDLERS = {
    "docs/index.html": (
        rewrite_common,
        rewrite_site_index,
    ),
    "docs/roadmap/COVERAGE_TRACKER.md": (
        rewrite_common,
        rewrite_coverage_tracker,
    ),
}


def rewrite_text(path: Path, text: str, baseline: Baseline) -> str:
    relative = path.relative_to(REPO_ROOT).as_posix()
    if relative in REGION_OWNED_DOCS or relative == MIXED_CURRENT_DOC:
        # Validate the entire structure before assembling any replacement.
        regions = (testing_regions(text).generated if relative == MIXED_CURRENT_DOC
                   else baseline_regions(relative, text))
        parts: list[str] = []
        cursor = 0
        for start, end in regions:
            parts.append(text[cursor:start])
            body = text[start:end]
            lines = body.splitlines(keepends=True)
            endings = [re.search(r"(\r\n|\r|\n)?$", line).group(0) for line in lines]
            normalized = "".join(
                line[:-len(eol)] + "\n" if eol else line
                for line, eol in zip(lines, endings)
            )
            updated = rewrite_common(normalized, baseline).splitlines(keepends=True)
            if len(updated) != len(lines):
                raise BaselineRegionError(f"{relative}: baseline rewrite changed line structure")
            parts.append("".join(
                line.removesuffix("\n") + eol for line, eol in zip(updated, endings)
            ))
            cursor = end
        parts.append(text[cursor:])
        return "".join(parts)
    out = text
    for handler in DOC_HANDLERS.get(relative, DEFAULT_DOC_HANDLERS):
        out = handler(out, baseline)
    return out


@dataclass
class PreparedDocument:
    path: Path
    rewritten: str | None
    owned: bool
    result: dict[str, object]


def prepare_sync_one(relative: str, baseline: Baseline, check: bool) -> PreparedDocument:
    """Read, validate and plan one document without publishing any bytes."""
    path = REPO_ROOT / relative
    owned = relative in REGION_OWNED_DOCS or relative == MIXED_CURRENT_DOC
    if not owned and not path.exists():
        return PreparedDocument(path, None, False,
                                {"file": relative, "changed": False, "status": "missing", "orphans": []})

    original = read_owned_archive(path) if owned else path.read_text(encoding="utf-8", errors="replace")
    rewritten = rewrite_text(path, original, baseline)
    changed = rewritten != original

    # KL-18 orphan-number guard — scan the rewritten text so anything the
    # sync maintains is already current; leftovers are true orphans.
    orphans: list[str] = []
    scan_text = rewritten
    if relative == MIXED_CURRENT_DOC:
        # Authored guidance stays visible to the guard. Only explicitly dated
        # historical bodies are excluded; their line separators stay intact.
        not_line_break = r"[^\r\n\v\f\x1c-\x1e\x85\u2028\u2029]"
        parts: list[str] = []
        cursor = 0
        for start, end in testing_regions(rewritten).historical:
            parts.extend((rewritten[cursor:start], re.sub(not_line_break, "", rewritten[start:end])))
            cursor = end
        parts.append(rewritten[cursor:])
        scan_text = "".join(parts)
    elif owned:
        # Preserve every separator recognized by str.splitlines(), which the
        # orphan checker also uses, including authored Unicode line separators.
        not_line_break = r"[^\r\n\v\f\x1c-\x1e\x85\u2028\u2029]"
        parts: list[str] = []
        cursor = 0
        for start, end in baseline_regions(relative, rewritten):
            parts.extend((re.sub(not_line_break, "", rewritten[cursor:start]), rewritten[start:end]))
            cursor = end
        parts.append(re.sub(not_line_break, "", rewritten[cursor:]))
        scan_text = "".join(parts)
    for line_no, snippet in find_orphan_numbers(scan_text, baseline):
        if any(relative == allowed_file and allowed_sub in snippet
               for allowed_file, allowed_sub in ORPHAN_ALLOWED):
            continue
        orphans.append(f"{relative}:{line_no}: {snippet}")

    result = {
        "file": relative,
        "changed": changed,
        "status": "stale" if changed and check else "planned" if changed else "ok",
        "orphans": orphans,
    }
    return PreparedDocument(path, rewritten, owned, result)


def publish_prepared(document: PreparedDocument) -> None:
    """Publish a validated plan; this is one-file publication, not a transaction."""
    if not document.result["changed"]:
        return
    if document.result["orphans"]:
        raise BaselineRegionError(f"{document.result['file']}: unexplained numeric claims block publication")
    if document.owned:
        write_owned_archive(document.path, document.rewritten)
    else:
        document.path.write_text(document.rewritten, encoding="utf-8")
    document.result["status"] = "updated"


def sync_one(relative: str, baseline: Baseline, check: bool) -> dict[str, object]:
    """Compatibility single-document route; validate before its publication."""
    document = prepare_sync_one(relative, baseline, check)
    if not check and not document.result["orphans"]:
        publish_prepared(document)
    elif document.result["orphans"] and not check:
        document.result["status"] = "blocked"
    return document.result


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Do not write; exit 1 if docs are stale.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable summary after the human summary.")
    parser.add_argument("--no-cov", action="store_true", help="Skip run_coverage.py.")
    parser.add_argument("--no-claim", action="store_true", help="Skip tools/crucible/build_claim_matrix.py.")
    parser.add_argument(
        "--require-clean",
        action="store_true",
        help="Compatibility flag: clean acceptance is mandatory in every mode.",
    )
    args = parser.parse_args(argv)

    try:
        validate_owned_regions()
    except (BaselineRegionError, OSError, UnicodeError) as exc:
        print(f"sync_baseline: archive ownership preflight failed: {exc}", file=sys.stderr)
        return 2

    try:
        validate_runtime_paths(REPO_ROOT)
    except RuntimeDataPresent as exc:
        print(f"sync_baseline: {exc}", file=sys.stderr)
        return 2

    def accounting_failure(exc: Exception, baseline: Baseline | None = None,
                           inventory: dict | None = None) -> int:
        print(f"sync_baseline: proof accounting failed: {exc}", file=sys.stderr)
        payload = {
            "baseline": asdict(baseline) if baseline is not None else None,
            "proof_inventory": inventory,
            "accounting_error": str(exc), "results": [], "check": args.check,
            "stale_or_changed": None, "claim_matrix_skipped": args.no_claim,
        }
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        return 1

    try:
        inventory = collect_inventory(REPO_ROOT)
    except (InventoryError, OSError, UnicodeError) as exc:
        return accounting_failure(exc)

    print("=" * 60)
    print("RSS sync_baseline")
    print("=" * 60)

    print("[1/3] Running canonical acceptance runner...")
    try:
        baseline = parse_acceptance()
    except AcceptanceEvidenceError as exc:
        print(f"sync_baseline: {exc}", file=sys.stderr)
        if args.json:
            print(json.dumps({
                "acceptance_error": {"reason": str(exc), "child_exit": exc.child_exit},
                "baseline": None, "proof_inventory": inventory, "results": [],
                "stale_or_changed": None, "check": args.check,
                "claim_matrix_skipped": args.no_claim,
            }, indent=2, sort_keys=True))
        return 2
    print(
        f"      {baseline.test_functions} test functions, "
        f"{baseline.assertions} assertions, {baseline.failures} failures"
    )
    if baseline.test_functions != inventory["summary"]["registered_functions"]:
        return accounting_failure(
            InventoryError("executed acceptance function count does not match the registered inventory"),
            baseline, inventory,
        )
    baseline.source_modules = count_source_modules()
    print(f"      {baseline.source_modules} tracked src/rss modules")

    if args.no_cov:
        print("[2/3] Coverage skipped")
    else:
        print("[2/3] Running coverage...")
        baseline.coverage_percent, baseline.coverage_modules = parse_coverage()
        if baseline.coverage_text:
            print(f"      {baseline.coverage_text} statement coverage")
        else:
            print()
            print(
                "RESULT: coverage proof unavailable; install requirements-dev "
                "or pass --no-cov to skip coverage explicitly."
            )
            payload = {
                "baseline": asdict(baseline),
                "proof_inventory": inventory,
                "results": [],
                "check": args.check,
                "stale_or_changed": None,
                "coverage_unavailable": True,
            }
            if args.json:
                print(json.dumps(payload, indent=2, sort_keys=True))
            return 2

    try:
        live_inventory = collect_inventory(REPO_ROOT)
        differences = compare_matrix_inventory(inventory, live_inventory)
        if differences:
            raise InventoryError("proof inventory changed during measurement: " + "; ".join(differences))
        if args.no_claim:
            print("[3/3] Claim matrix skipped (inventory and acceptance still validated)")
            sections, claims, tests = None, None, None
        else:
            if args.check:
                print("[3/3] Claim matrix validated (check mode)")
            else:
                print("[3/3] Rebuilding claim matrix...")
                rebuild_claim_matrix()
            record = read_claim_inventory()
            differences = compare_matrix_inventory(record, live_inventory)
            if differences:
                raise InventoryError("claim matrix inventory is stale: " + "; ".join(differences))
            summary = record["summary"]
            sections = summary["pact_sections"]
            claims = summary["pact_tags"]
            tests = summary["pact_tagged_registered_proofs"]
    except (InventoryError, OSError, UnicodeError) as exc:
        return accounting_failure(exc, baseline, inventory)
    baseline.claim_sections = sections
    baseline.claim_tags = claims
    baseline.claim_tests = tests
    if baseline.claim_line:
        print(f"      {baseline.claim_line}")

    print()
    print("Checking docs:" if args.check else "Synchronizing docs:")
    try:
        prepared = [prepare_sync_one(relative, baseline, args.check) for relative in CURRENT_DOCS]
    except (BaselineRegionError, OSError, UnicodeError) as exc:
        print(f"sync_baseline: document preparation failed: {exc}", file=sys.stderr)
        if args.json:
            print(json.dumps({"baseline": asdict(baseline), "proof_inventory": inventory,
                              "results": [], "check": args.check, "stale_or_changed": None,
                              "document_error": str(exc)}, indent=2, sort_keys=True))
        return 2
    results = [document.result for document in prepared]
    stale = any(result["changed"] for result in results)
    all_orphans = [line for result in results for line in result.get("orphans", [])]
    if not args.check and not all_orphans:
        # All owners have been prepared and checked before the first write.
        # A later filesystem failure is not a multi-document rollback.
        for document in prepared:
            publish_prepared(document)
    elif all_orphans and not args.check:
        for result in results:
            if result["changed"]:
                result["status"] = "blocked"
    for result in results:
        marker = result["status"].upper()
        print(f"  [{marker:7}] {result['file']}")

    if all_orphans:
        print()
        print("ORPHAN numeric claims (do not match live baseline; fix the doc,")
        print("extend the rewrite patterns, or allowlist intentionally):")
        for line in all_orphans:
            print(f"  [ORPHAN ] {line}")

    print()
    if args.check:
        print("RESULT: stale docs found." if stale or all_orphans else "RESULT: docs are synced.")
    elif all_orphans:
        print("RESULT: publication blocked by unexplained numeric claims; no current doc updates written.")
    else:
        print("RESULT: docs updated." if stale else "RESULT: no doc changes needed.")

    payload = {
        "baseline": asdict(baseline),
        "proof_inventory": inventory,
        "results": results,
        "check": args.check,
        "stale_or_changed": stale,
        "orphans": all_orphans,
        "claim_matrix_skipped": args.no_claim,
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))

    if all_orphans:
        return 1
    if args.check and stale:
        return 1
    if not baseline.clean:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
