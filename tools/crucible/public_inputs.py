"""Shared bounded public-source admission. AGPLv3; no runtime imports.

Git eligibility and observed bytes are cooperative checks, not an OS sandbox.
Receipt copies use structural names separately from public-source eligibility.
"""
from __future__ import annotations

import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import stat
import subprocess
import tempfile


class NavigationError(ValueError):
    """Required navigation data cannot be read without guessing."""


class NotAdmitted(NavigationError):
    """Source is absent from the captured public admission set."""


def structural_name(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise NavigationError("relative path required")
    parts = value.split("/")
    windows = PureWindowsPath(value)
    if (value.startswith("/") or windows.drive or windows.root or "\\" in value
            or ":" in value or any(ord(c) < 32 or c in '<>"|?*' for c in value)
            or any(p in {"", ".", ".."} or p.endswith((".", " ")) for p in parts)
            or any(re.fullmatch(r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³])",
                                p.split(".", 1)[0], re.I) for p in parts)):
        raise NavigationError(f"invalid relative path: {value}")
    return PurePosixPath(value).as_posix()


def relative_path(value: str) -> str:
    name = structural_name(value)
    if any(p.startswith(".") or p.rstrip(". ").casefold() == "local" for p in name.split("/")):
        raise NotAdmitted(f"private project-relative path refused: {value}")
    return name


def checked_path(path: Path) -> Path:
    path = Path(os.path.abspath(path))
    for part in reversed([path, *path.parents]):
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
            raise NavigationError(f"linked/reparse path refused: {part}")
    return path


def canonical(path: Path) -> str:
    path = checked_path(path)
    # Missing/prunable worktrees still contribute to the protection set.
    return os.path.normcase(str(path.resolve(strict=path.exists())))


def contains(base: str, target: str) -> bool:
    try:
        return os.path.commonpath([base, target]) == base
    except ValueError:
        return False


class GitObserver:
    """Fixed read-only commands with timeouts and bounded returned output."""
    def __init__(self, executable=None):
        self.executable = executable or shutil.which("git")

    def read(self, root: Path, operation: str) -> str:
        commands = {
            "root": ["rev-parse", "--show-toplevel"],
            "ignored": ["ls-files", "--cached", "--ignored", "--exclude-standard", "-z"],
            "worktrees": ["worktree", "list", "--porcelain"],
            "status": ["status", "--porcelain=v1", "-z", "--untracked-files=no"],
            "untracked": ["ls-files", "--others", "--exclude-standard", "-z"],
            "files": ["ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            "head": ["rev-parse", "HEAD"],
            "branch": ["symbolic-ref", "--quiet", "--short", "HEAD"],
            "upstream": ["rev-list", "--left-right", "--count", "HEAD...@{upstream}"],
            "history": ["log", "--exclude=refs/codex/*", "--all", "--date-order", "--max-count=80", "--format=%H%x1f%P%x1f%D%x1f%cI%x1f%s"],
            "graph": ["log", "--exclude=refs/codex/*", "--all", "--graph", "--max-count=80", "--oneline", "--decorate=short"],
        }
        if operation not in commands or not self.executable:
            raise NavigationError("Git unavailable or operation not supported")
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1")
        argv = [self.executable, "--no-pager", "--no-optional-locks", "-c", "core.fsmonitor=false",
                "-c", "core.untrackedCache=false", "-c", "core.quotePath=false", "-C", str(root), *commands[operation]]
        with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as errors:
            child = subprocess.Popen(argv, stdout=output, stderr=errors, stdin=subprocess.DEVNULL,
                                     env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            try:
                code = child.wait(timeout=6)
            except subprocess.TimeoutExpired:
                child.kill()
                try:
                    child.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    raise NavigationError(f"Git {operation} timed out; direct-child cleanup not confirmed") from None
                raise NavigationError(f"Git {operation} timed out") from None
            output.seek(0)
            data = output.read(2 * 1024 * 1024 + 1)
            errors.seek(0)
            error = errors.read(2048).decode("utf-8", "replace")
        if code or len(data) > 2 * 1024 * 1024:
            raise NavigationError(f"Git {operation} unavailable ({code}): {error.strip()}")
        return data.decode("utf-8", "strict")


class PublicInputs:
    """One initial Git batch, reused by readers; one explicit final recheck."""
    def __init__(self, root: Path, observer=None):
        self.root = checked_path(root)
        self.observer = observer or GitObserver()
        self.names = self._observe()
        self.ancestors = {parent.as_posix() for n in self.names
                          for parent in PurePosixPath(n).parents if parent.as_posix() != "."}

    def _observe(self):
        observed_root = self.observer.read(self.root, "root").strip()
        if not observed_root or canonical(Path(observed_root)) != canonical(self.root):
            raise NavigationError("public admission requires the exact Git worktree root")
        files = set(filter(None, self.observer.read(self.root, "files").split("\0")))
        ignored = set(filter(None, self.observer.read(self.root, "ignored").split("\0")))
        if len(files) > 5000 or len(ignored) > 5000:
            raise NavigationError("public admission exceeds 5000 paths")
        names = set()
        for name in files - ignored:
            try:
                names.add(relative_path(name))
            except NavigationError:
                continue
        return frozenset(names)

    def admit(self, name: str):
        name = relative_path(name)
        if name not in self.names and name not in self.ancestors:
            raise NotAdmitted(f"source not admitted by Git public policy: {name}")
        return name

    def stable(self):
        if self._observe() != self.names:
            raise NavigationError("public admission changed during operation; refresh")


def resolve_policy(root: Path, observer=None):
    return PublicInputs(root, observer)
