"""Local workbench launcher. Restart only after the child's explicit restart exit."""
from pathlib import Path
import subprocess
import sys

RESTART = 73


def supervise(args, run=subprocess.run):
    command = [sys.executable, "-I", "-B", str(Path(__file__).with_name("sigil_crucible.py")),
               "serve", "--supervised", "--port", "52911", *args]
    if any(a == "--open" or a == "--supervised" for a in args):
        raise ValueError("The supervisor owns browser launch and restart.")
    if "--reuse-window" in command:
        command.remove("--reuse-window")
        result = run(command)
    else:
        result = run(command + ["--open"])
    while result.returncode == RESTART:
        result = run(command)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(supervise(sys.argv[1:]))
