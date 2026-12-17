#!/usr/bin/env python
"""Compatibility entry point for Crucible coverage. Keep existing CLI and imports."""
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from tools.crucible import coverage_runner

if __name__ == "__main__":
    raise SystemExit(coverage_runner.main())

# Existing callers patch launcher settings. Share one module and one set of guards.
sys.modules[__name__] = coverage_runner
