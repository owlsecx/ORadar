from __future__ import annotations

import os
import sys

def is_frozen() -> bool:
    return getattr(sys, "frozen", False)

def base_dir() -> str:
    return os.path.dirname(sys.executable if is_frozen() else os.path.abspath(__file__))

def abs_path(name: str) -> str:
    return os.path.join(base_dir(), name)
