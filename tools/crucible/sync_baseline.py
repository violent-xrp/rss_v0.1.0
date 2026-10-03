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
import threading
import time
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


class ChildSupervisionError(OSError):
    """Job-object child ownership failed; primary failure plus secondary shutdown notes."""

    def __init__(self, primary: str, secondary: list[str] | None = None):
        self.primary = primary
        self.secondary = list(secondary or [])
        parts = [primary, *self.secondary]
        super().__init__("; ".join(parts))


def _platform_supports_job_ownership() -> bool:
    """True only on Windows. Monkeypatchable for off-platform unit tests."""
    return os.name == "nt"


# Lazily resolved Windows bindings (L2). Must stay None until a Windows run_command path loads them.
_WINAPI = None


def _windows_apis_loaded() -> bool:
    return _WINAPI is not None


def _load_winapi():
    """Resolve kernel32/ctypes WinDLL bindings. Call only after platform gate."""
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    class SECURITY_ATTRIBUTES(ctypes.Structure):
        _fields_ = [
            ("nLength", wintypes.DWORD),
            ("lpSecurityDescriptor", wintypes.LPVOID),
            ("bInheritHandle", wintypes.BOOL),
        ]

    class STARTUPINFOW(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD),
            ("lpReserved", wintypes.LPWSTR),
            ("lpDesktop", wintypes.LPWSTR),
            ("lpTitle", wintypes.LPWSTR),
            ("dwX", wintypes.DWORD),
            ("dwY", wintypes.DWORD),
            ("dwXSize", wintypes.DWORD),
            ("dwYSize", wintypes.DWORD),
            ("dwXCountChars", wintypes.DWORD),
            ("dwYCountChars", wintypes.DWORD),
            ("dwFillAttribute", wintypes.DWORD),
            ("dwFlags", wintypes.DWORD),
            ("wShowWindow", wintypes.WORD),
            ("cbReserved2", wintypes.WORD),
            ("lpReserved2", ctypes.POINTER(ctypes.c_byte)),
            ("hStdInput", wintypes.HANDLE),
            ("hStdOutput", wintypes.HANDLE),
            ("hStdError", wintypes.HANDLE),
        ]

    class STARTUPINFOEXW(ctypes.Structure):
        _fields_ = [
            ("StartupInfo", STARTUPINFOW),
            ("lpAttributeList", wintypes.LPVOID),
        ]

    class PROCESS_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("hProcess", wintypes.HANDLE),
            ("hThread", wintypes.HANDLE),
            ("dwProcessId", wintypes.DWORD),
            ("dwThreadId", wintypes.DWORD),
        ]

    class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_int64),
            ("PerJobUserTimeLimit", ctypes.c_int64),
            ("LimitFlags", wintypes.DWORD),
            ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t),
            ("ActiveProcessLimit", wintypes.DWORD),
            ("Affinity", ctypes.c_size_t),
            ("PriorityClass", wintypes.DWORD),
            ("SchedulingClass", wintypes.DWORD),
        ]

    class IO_COUNTERS(ctypes.Structure):
        _fields_ = [
            ("ReadOperationCount", ctypes.c_uint64),
            ("WriteOperationCount", ctypes.c_uint64),
            ("OtherOperationCount", ctypes.c_uint64),
            ("ReadTransferCount", ctypes.c_uint64),
            ("WriteTransferCount", ctypes.c_uint64),
            ("OtherTransferCount", ctypes.c_uint64),
        ]

    class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
            ("IoInfo", IO_COUNTERS),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    def _cfg(fn, restype, *argtypes):
        fn.restype = restype
        fn.argtypes = list(argtypes)
        return fn

    api = {
        "ctypes": ctypes,
        "wintypes": wintypes,
        "kernel32": kernel32,
        "SECURITY_ATTRIBUTES": SECURITY_ATTRIBUTES,
        "STARTUPINFOEXW": STARTUPINFOEXW,
        "PROCESS_INFORMATION": PROCESS_INFORMATION,
        "JOBOBJECT_EXTENDED_LIMIT_INFORMATION": JOBOBJECT_EXTENDED_LIMIT_INFORMATION,
        "CREATE_SUSPENDED": 0x00000004,
        "EXTENDED_STARTUPINFO_PRESENT": 0x00080000,
        "STARTF_USESTDHANDLES": 0x00000100,
        "PROC_THREAD_ATTRIBUTE_HANDLE_LIST": 0x00020002,
        "JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE": 0x00002000,
        "JobObjectExtendedLimitInformation": 9,
        "JobObjectBasicProcessIdList": 3,
        "JobObjectBasicLimitInformation": 2,
        "HANDLE_FLAG_INHERIT": 0x00000001,
        "INFINITE": 0xFFFFFFFF,
        "STILL_ACTIVE": 259,
        "WAIT_OBJECT_0": 0,
        "WAIT_FAILED": 0xFFFFFFFF,
        "WAIT_TIMEOUT": 0x00000102,
        "ERROR_BROKEN_PIPE": 109,
        "ERROR_MORE_DATA": 234,
        "ERROR_ACCESS_DENIED": 5,
        "ERROR_INSUFFICIENT_BUFFER": 122,
        "GENERIC_READ": 0x80000000,
        "FILE_SHARE_READ": 0x00000001,
        "FILE_SHARE_WRITE": 0x00000002,
        "OPEN_EXISTING": 3,
        "INVALID_HANDLE_VALUE": wintypes.HANDLE(-1).value,
    }
    _cfg(kernel32.CreateJobObjectW, wintypes.HANDLE, wintypes.LPVOID, wintypes.LPCWSTR)
    _cfg(
        kernel32.SetInformationJobObject,
        wintypes.BOOL,
        wintypes.HANDLE,
        ctypes.c_int,
        wintypes.LPVOID,
        wintypes.DWORD,
    )
    _cfg(
        kernel32.QueryInformationJobObject,
        wintypes.BOOL,
        wintypes.HANDLE,
        ctypes.c_int,
        wintypes.LPVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    )
    _cfg(kernel32.AssignProcessToJobObject, wintypes.BOOL, wintypes.HANDLE, wintypes.HANDLE)
    _cfg(
        kernel32.IsProcessInJob,
        wintypes.BOOL,
        wintypes.HANDLE,
        wintypes.HANDLE,
        ctypes.POINTER(wintypes.BOOL),
    )
    _cfg(kernel32.TerminateJobObject, wintypes.BOOL, wintypes.HANDLE, wintypes.UINT)
    _cfg(kernel32.TerminateProcess, wintypes.BOOL, wintypes.HANDLE, wintypes.UINT)
    _cfg(
        kernel32.CreatePipe,
        wintypes.BOOL,
        ctypes.POINTER(wintypes.HANDLE),
        ctypes.POINTER(wintypes.HANDLE),
        ctypes.POINTER(SECURITY_ATTRIBUTES),
        wintypes.DWORD,
    )
    _cfg(
        kernel32.SetHandleInformation,
        wintypes.BOOL,
        wintypes.HANDLE,
        wintypes.DWORD,
        wintypes.DWORD,
    )
    _cfg(
        kernel32.CreateFileW,
        wintypes.HANDLE,
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.POINTER(SECURITY_ATTRIBUTES),
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    )
    _cfg(
        kernel32.CreateProcessW,
        wintypes.BOOL,
        wintypes.LPCWSTR,
        wintypes.LPWSTR,
        wintypes.LPVOID,
        wintypes.LPVOID,
        wintypes.BOOL,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.LPCWSTR,
        ctypes.POINTER(STARTUPINFOEXW),
        ctypes.POINTER(PROCESS_INFORMATION),
    )
    _cfg(kernel32.ResumeThread, wintypes.DWORD, wintypes.HANDLE)
    _cfg(kernel32.WaitForSingleObject, wintypes.DWORD, wintypes.HANDLE, wintypes.DWORD)
    _cfg(
        kernel32.GetExitCodeProcess,
        wintypes.BOOL,
        wintypes.HANDLE,
        ctypes.POINTER(wintypes.DWORD),
    )
    _cfg(kernel32.CloseHandle, wintypes.BOOL, wintypes.HANDLE)
    _cfg(
        kernel32.ReadFile,
        wintypes.BOOL,
        wintypes.HANDLE,
        wintypes.LPVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPVOID,
    )
    _cfg(
        kernel32.InitializeProcThreadAttributeList,
        wintypes.BOOL,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.POINTER(ctypes.c_size_t),
    )
    _cfg(
        kernel32.UpdateProcThreadAttribute,
        wintypes.BOOL,
        wintypes.LPVOID,
        wintypes.DWORD,
        ctypes.c_size_t,
        wintypes.LPVOID,
        ctypes.c_size_t,
        wintypes.LPVOID,
        wintypes.LPVOID,
    )
    _cfg(kernel32.DeleteProcThreadAttributeList, None, wintypes.LPVOID)
    return api


def _get_winapi():
    global _WINAPI
    if _WINAPI is None:
        _WINAPI = _load_winapi()
    return _WINAPI


def _close_handle(api, handle) -> None:
    if handle:
        api["kernel32"].CloseHandle(handle)


def query_job_process_id_list(h_job, capacity: int = 4) -> tuple[bool, int, list[int]]:
    """Complete (grown-buffer) JobObjectBasicProcessIdList query.

    Returns (complete, number_of_assigned_processes, pid_list).
    complete is True only when NumberOfAssignedProcesses == NumberOfProcessIdsInList
    (no truncation). Idle proof requires complete and assigned == 0.
    """
    api = _get_winapi()
    ctypes = api["ctypes"]
    wintypes = api["wintypes"]
    kernel32 = api["kernel32"]
    cap = max(1, int(capacity))
    while True:
        class _PidList(ctypes.Structure):
            _fields_ = [
                ("NumberOfAssignedProcesses", wintypes.DWORD),
                ("NumberOfProcessIdsInList", wintypes.DWORD),
                ("ProcessIdList", ctypes.c_size_t * cap),
            ]

        buf = _PidList()
        retlen = wintypes.DWORD(0)
        ok = kernel32.QueryInformationJobObject(
            h_job,
            api["JobObjectBasicProcessIdList"],
            ctypes.byref(buf),
            ctypes.sizeof(buf),
            ctypes.byref(retlen),
        )
        err = ctypes.get_last_error()
        assigned = int(buf.NumberOfAssignedProcesses)
        in_list = int(buf.NumberOfProcessIdsInList)
        if ok and assigned == in_list:
            pids = [int(buf.ProcessIdList[i]) for i in range(in_list)]
            return True, assigned, pids
        if ok and assigned > in_list:
            cap = max(assigned + 1, cap * 2)
            continue
        if not ok and err == api["ERROR_MORE_DATA"]:
            need = assigned + 1 if assigned else cap * 2
            cap = max(cap * 2, need)
            continue
        if not ok:
            raise OSError(
                f"QueryInformationJobObject(JobObjectBasicProcessIdList) failed: {err}"
            )
        cap = max(cap * 2, assigned + 1)
        if cap > 65536:
            return False, assigned, [int(buf.ProcessIdList[i]) for i in range(in_list)]


def job_membership_idle(h_job) -> bool:
    """True only when a complete grown-buffer PID list reports NumberOfAssignedProcesses == 0."""
    complete, assigned, _pids = query_job_process_id_list(h_job)
    return complete and assigned == 0


def _wait_job_idle(api, h_job) -> None:
    """Poll complete PID-list queries at 50ms cadence until idle. Never WaitForSingleObject(hJob)."""
    while True:
        if job_membership_idle(h_job):
            return
        time.sleep(0.050)


def _observe_process_exit(api, h_process, secondary: list[str]) -> bool:
    """Observe exit on retained process handle. Request != observation."""
    ctypes = api["ctypes"]
    wintypes = api["wintypes"]
    kernel32 = api["kernel32"]
    wait = kernel32.WaitForSingleObject(h_process, api["INFINITE"])
    if wait != api["WAIT_OBJECT_0"]:
        secondary.append(f"shutdown_unconfirmed: WaitForSingleObject(hProcess)={wait}")
        return False
    code = wintypes.DWORD(0)
    if not kernel32.GetExitCodeProcess(h_process, ctypes.byref(code)):
        secondary.append(
            f"shutdown_unconfirmed: GetExitCodeProcess failed: {ctypes.get_last_error()}"
        )
        return False
    if code.value == api["STILL_ACTIVE"]:
        secondary.append("shutdown_unconfirmed: exit code STILL_ACTIVE (259)")
        return False
    return True



def _observe_process_exit_nonblocking(api, h_process, secondary: list[str]) -> bool:
    """Non-blocking exit check after a failed terminate request. Never waits INFINITE."""
    ctypes = api["ctypes"]
    wintypes = api["wintypes"]
    kernel32 = api["kernel32"]
    wait = kernel32.WaitForSingleObject(h_process, 0)
    code = wintypes.DWORD(0)
    if wait == api["WAIT_OBJECT_0"]:
        if not kernel32.GetExitCodeProcess(h_process, ctypes.byref(code)):
            secondary.append(
                f"shutdown_unconfirmed: GetExitCodeProcess failed: {ctypes.get_last_error()}"
            )
            return False
        if code.value == api["STILL_ACTIVE"]:
            secondary.append("shutdown_unconfirmed: exit code STILL_ACTIVE (259)")
            return False
        return True
    if kernel32.GetExitCodeProcess(h_process, ctypes.byref(code)):
        if code.value == api["STILL_ACTIVE"]:
            secondary.append("shutdown_unconfirmed: exit code STILL_ACTIVE (259)")
            return False
        return True
    if wait == api["WAIT_TIMEOUT"]:
        secondary.append("shutdown_unconfirmed: WaitForSingleObject(hProcess)=WAIT_TIMEOUT")
        return False
    secondary.append(f"shutdown_unconfirmed: WaitForSingleObject(hProcess)={wait}")
    return False


def _request_terminate_job(api, h_job, secondary: list[str]) -> bool:
    """Request TerminateJobObject. A FALSE return is a failed termination request."""
    if api["kernel32"].TerminateJobObject(h_job, 1):
        return True
    err = api["ctypes"].get_last_error()
    secondary.append(f"TerminateJobObject failed: {err}")
    return False


def _shutdown_after_job_terminate(api, h_job, h_process, secondary: list[str]) -> bool:
    """Confirm direct exit and job idle; L1 does not guarantee bounded shutdown.

    Returns True only when both observations succeed. False means unconfirmed.
    Job-query OSError on this failure path is secondary only (primary preserved).
    """
    if _request_terminate_job(api, h_job, secondary):
        observed = _observe_process_exit(api, h_process, secondary)
        if observed:
            try:
                _wait_job_idle(api, h_job)
            except OSError as exc:
                secondary.append(f"shutdown_unconfirmed: job-query secondary: {exc}")
                return False
        return observed
    observed = _observe_process_exit_nonblocking(api, h_process, secondary)
    try:
        idle = job_membership_idle(h_job)
    except OSError as exc:
        secondary.append(f"shutdown_unconfirmed: job-query secondary: {exc}")
        return False
    if not idle:
        secondary.append("shutdown_unconfirmed: job membership is not confirmed idle")
    return observed and idle


def _request_terminate_process(api, h_process, secondary: list[str]) -> None:
    ctypes = api["ctypes"]
    kernel32 = api["kernel32"]
    if kernel32.TerminateProcess(h_process, 1):
        return
    err = ctypes.get_last_error()
    if err == api["ERROR_ACCESS_DENIED"]:
        # C2: ACCESS_DENIED is not already-exited. Caller observes via _observe_process_exit.
        return
    secondary.append(f"TerminateProcess failed: {err}")


def _pipe_reader(api, handle, bucket: list[bytes], errors: list[str]) -> None:
    ctypes = api["ctypes"]
    wintypes = api["wintypes"]
    kernel32 = api["kernel32"]
    chunks: list[bytes] = []
    try:
        while True:
            buf = ctypes.create_string_buffer(4096)
            nread = wintypes.DWORD(0)
            ok = kernel32.ReadFile(handle, buf, 4096, ctypes.byref(nread), None)
            if not ok:
                err = ctypes.get_last_error()
                if err == api["ERROR_BROKEN_PIPE"]:
                    break
                errors.append(f"reader error: ReadFile failed: {err}")
                break
            if nread.value == 0:
                break
            chunks.append(buf.raw[: nread.value])
        bucket.append(b"".join(chunks))
    except OSError as exc:
        errors.append(f"reader error: {exc}")


def _run_command_windows(args: list[str]) -> subprocess.CompletedProcess[str]:
    api = _get_winapi()
    ctypes = api["ctypes"]
    wintypes = api["wintypes"]
    kernel32 = api["kernel32"]

    h_job = None
    h_nul = None
    out_r = out_w = err_r = err_w = None
    attr_buf = None
    pi = None
    readers: list[threading.Thread] = []
    out_bucket: list[bytes] = []
    err_bucket: list[bytes] = []
    reader_errors: list[str] = []
    secondary: list[str] = []

    def raise_sup(primary: str) -> None:
        raise ChildSupervisionError(primary, secondary + reader_errors)

    try:
        h_job = kernel32.CreateJobObjectW(None, None)
        if not h_job:
            raise_sup(f"CreateJobObjectW failed: {ctypes.get_last_error()}")

        ext = api["JOBOBJECT_EXTENDED_LIMIT_INFORMATION"]()
        ext.BasicLimitInformation.LimitFlags = api["JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE"]
        if not kernel32.SetInformationJobObject(
            h_job,
            api["JobObjectExtendedLimitInformation"],
            ctypes.byref(ext),
            ctypes.sizeof(ext),
        ):
            raise_sup(
                f"SetInformationJobObject(KILL_ON_JOB_CLOSE) failed: {ctypes.get_last_error()}"
            )

        sa = api["SECURITY_ATTRIBUTES"]()
        sa.nLength = ctypes.sizeof(sa)
        sa.bInheritHandle = True

        out_r_h = wintypes.HANDLE()
        out_w_h = wintypes.HANDLE()
        err_r_h = wintypes.HANDLE()
        err_w_h = wintypes.HANDLE()
        if not kernel32.CreatePipe(
            ctypes.byref(out_r_h), ctypes.byref(out_w_h), ctypes.byref(sa), 0
        ):
            raise_sup(f"CreatePipe(stdout) failed: {ctypes.get_last_error()}")
        out_r, out_w = out_r_h.value, out_w_h.value
        if not kernel32.CreatePipe(
            ctypes.byref(err_r_h), ctypes.byref(err_w_h), ctypes.byref(sa), 0
        ):
            raise_sup(f"CreatePipe(stderr) failed: {ctypes.get_last_error()}")
        err_r, err_w = err_r_h.value, err_w_h.value
        if not kernel32.SetHandleInformation(out_r, api["HANDLE_FLAG_INHERIT"], 0):
            raise_sup(
                f"SetHandleInformation(stdout read) failed: {ctypes.get_last_error()}"
            )
        if not kernel32.SetHandleInformation(err_r, api["HANDLE_FLAG_INHERIT"], 0):
            raise_sup(
                f"SetHandleInformation(stderr read) failed: {ctypes.get_last_error()}"
            )

        h_nul = kernel32.CreateFileW(
            r"\\.\NUL",
            api["GENERIC_READ"],
            api["FILE_SHARE_READ"] | api["FILE_SHARE_WRITE"],
            ctypes.byref(sa),
            api["OPEN_EXISTING"],
            0,
            None,
        )
        if (not h_nul) or h_nul == api["INVALID_HANDLE_VALUE"]:
            raise_sup(f"CreateFileW(NUL) failed: {ctypes.get_last_error()}")

        size = ctypes.c_size_t(0)
        kernel32.InitializeProcThreadAttributeList(None, 1, 0, ctypes.byref(size))
        attr_buf = (ctypes.c_byte * size.value)()
        if not kernel32.InitializeProcThreadAttributeList(
            attr_buf, 1, 0, ctypes.byref(size)
        ):
            raise_sup(
                f"InitializeProcThreadAttributeList failed: {ctypes.get_last_error()}"
            )
        handle_list = (wintypes.HANDLE * 3)(h_nul, out_w, err_w)
        if not kernel32.UpdateProcThreadAttribute(
            attr_buf,
            0,
            api["PROC_THREAD_ATTRIBUTE_HANDLE_LIST"],
            handle_list,
            ctypes.sizeof(handle_list),
            None,
            None,
        ):
            raise_sup(
                f"UpdateProcThreadAttribute(HANDLE_LIST) failed: {ctypes.get_last_error()}"
            )

        sie = api["STARTUPINFOEXW"]()
        sie.StartupInfo.cb = ctypes.sizeof(sie)
        sie.StartupInfo.dwFlags = api["STARTF_USESTDHANDLES"]
        sie.StartupInfo.hStdInput = h_nul
        sie.StartupInfo.hStdOutput = out_w
        sie.StartupInfo.hStdError = err_w
        sie.lpAttributeList = ctypes.cast(attr_buf, wintypes.LPVOID)

        pi = api["PROCESS_INFORMATION"]()
        cmdline = subprocess.list2cmdline(list(args))
        cmdline_buf = ctypes.create_unicode_buffer(cmdline)
        creation = api["CREATE_SUSPENDED"] | api["EXTENDED_STARTUPINFO_PRESENT"]
        if not kernel32.CreateProcessW(
            None,
            cmdline_buf,
            None,
            None,
            True,
            creation,
            None,
            str(REPO_ROOT),
            ctypes.byref(sie),
            ctypes.byref(pi),
        ):
            raise_sup(f"CreateProcessW failed: {ctypes.get_last_error()}")

        # Close parent copies of child-side write handles promptly, before assign/resume.
        _close_handle(api, out_w)
        out_w = None
        _close_handle(api, err_w)
        err_w = None
        _close_handle(api, h_nul)
        h_nul = None

        t_out = threading.Thread(
            target=_pipe_reader, args=(api, out_r, out_bucket, reader_errors), daemon=True
        )
        t_err = threading.Thread(
            target=_pipe_reader, args=(api, err_r, err_bucket, reader_errors), daemon=True
        )
        readers = [t_out, t_err]
        t_out.start()
        t_err.start()

        if not kernel32.AssignProcessToJobObject(h_job, pi.hProcess):
            err = ctypes.get_last_error()
            # Assign-fail: process NOT in job. TerminateProcess only (not TerminateJobObject).
            _request_terminate_process(api, pi.hProcess, secondary)
            _observe_process_exit(api, pi.hProcess, secondary)
            raise_sup(f"AssignProcessToJobObject failed: {err}")

        in_job = wintypes.BOOL(False)
        if not kernel32.IsProcessInJob(pi.hProcess, h_job, ctypes.byref(in_job)):
            err = ctypes.get_last_error()
            confirmed = _shutdown_after_job_terminate(api, h_job, pi.hProcess, secondary)
            if not confirmed:
                # Unconfirmed: close hJob (KILL_ON_JOB_CLOSE) before reader joins.
                _close_handle(api, h_job)
                h_job = None
            raise_sup(f"IsProcessInJob failed: {err}")
        if not in_job.value:
            confirmed = _shutdown_after_job_terminate(api, h_job, pi.hProcess, secondary)
            if not confirmed:
                _close_handle(api, h_job)
                h_job = None
            raise_sup("IsProcessInJob returned FALSE after AssignProcessToJobObject")

        if kernel32.ResumeThread(pi.hThread) == 0xFFFFFFFF:
            err = ctypes.get_last_error()
            confirmed = _shutdown_after_job_terminate(api, h_job, pi.hProcess, secondary)
            if not confirmed:
                _close_handle(api, h_job)
                h_job = None
            raise_sup(f"ResumeThread failed: {err}")
        _close_handle(api, pi.hThread)
        pi.hThread = None

        if not _observe_process_exit(api, pi.hProcess, secondary):
            _close_handle(api, h_job)
            h_job = None
            raise_sup("direct child exit observation failed")
        try:
            _wait_job_idle(api, h_job)
        except OSError as exc:
            secondary.append(f"shutdown_unconfirmed: job-query secondary: {exc}")
            # Unknown live writers: trigger kill-on-close before reader joins.
            _close_handle(api, h_job)
            h_job = None
            raise_sup("job idle observation failed")

        for t in readers:
            t.join()
        readers = []

        if reader_errors:
            raise_sup("pipe reader failure")

        stdout = (out_bucket[0] if out_bucket else b"").decode("utf-8", errors="replace")
        stderr = (err_bucket[0] if err_bucket else b"").decode("utf-8", errors="replace")
        # Preserve subprocess.run(text=True) universal-newline compatibility.
        stdout = stdout.replace("\r\n", "\n").replace("\r", "\n")
        stderr = stderr.replace("\r\n", "\n").replace("\r", "\n")
        code = wintypes.DWORD(0)
        kernel32.GetExitCodeProcess(pi.hProcess, ctypes.byref(code))
        return subprocess.CompletedProcess(list(args), int(code.value), stdout, stderr)
    finally:
        # C3: parent child-side write ends closed before join so EOF is reachable on every path.
        for h in (out_w, err_w):
            if h:
                _close_handle(api, h)
        out_w = None
        err_w = None
        for t in readers:
            t.join()
        if pi is not None:
            if getattr(pi, "hThread", None):
                _close_handle(api, pi.hThread)
                pi.hThread = None
            if getattr(pi, "hProcess", None):
                _close_handle(api, pi.hProcess)
                pi.hProcess = None
        if attr_buf is not None:
            try:
                kernel32.DeleteProcThreadAttributeList(attr_buf)
            except Exception:
                pass
        for h in (out_w, err_w, h_nul, out_r, err_r):
            if h:
                _close_handle(api, h)
        if h_job:
            _close_handle(api, h_job)


def run_command(args: list[str]) -> subprocess.CompletedProcess[str]:
    """Run argv under Windows Job Object ownership (CREATE_SUSPENDED -> assign -> resume).

    Module-count git ls-files stays on this helper. Off Windows: refuse with
    ChildSupervisionError (ownership unavailable). No silent unsupervised fallback.
    """
    if not _platform_supports_job_ownership():
        raise ChildSupervisionError("ownership unavailable on this platform")
    return _run_command_windows(args)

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
    try:
        result = run_command(["git", "ls-files", "src/rss/*.py", "src/rss/**/*.py"])
    except OSError as exc:
        raise SystemExit(
            f"sync_baseline: could not count tracked src/rss modules: {exc}"
        ) from exc
    if result.returncode != 0:
        streams = f"{result.stdout}\n{result.stderr}".strip()
        raise SystemExit(
            f"sync_baseline: could not count tracked src/rss modules "
            f"(exit {result.returncode}): {streams}"
        )
    return sum(
        1
        for line in result.stdout.splitlines()
        if line.strip() and not line.strip().endswith("__init__.py")
    )


def parse_coverage() -> tuple[Optional[float], dict[str, float]]:
    try:
        result = run_command([sys.executable, "run_coverage.py"])
    except OSError as exc:
        print(f"sync_baseline: coverage ownership/launch failed: {exc}", file=sys.stderr)
        return None, {}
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
