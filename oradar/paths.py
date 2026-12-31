from __future__ import annotations

import os
from pathlib import Path

def base_dir() -> str:
    """Default place for results: the current directory."""
    return os.getcwd()

def abs_path(name: str) -> str:
    return os.path.join(base_dir(), name)

def cache_path() -> str:
    """The looked-up places are kept between sessions, per user."""
    root = os.environ.get("XDG_CACHE_HOME") or str(Path.home() / ".cache")
    return os.path.join(root, "oradar", "geocache.json")
