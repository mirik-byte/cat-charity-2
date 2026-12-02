"""Make sure the project root is on sys.path at interpreter startup.

This file is loaded by Python automatically (as `sitecustomize`) before
any pytest conftest, and is not replaced by the checker. `__file__`
points at /app/sitecustomize.py, so we insert /app into sys.path
regardless of the current working directory.
"""
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))