from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from .colours import C, color
from .settings import Settings
from .ui import err, ok, print_header, warn

def choose_output_directory(cfg: Settings) -> bool:
    """
    Interactive wizard that lets the user pick where all output files go.
    Returns True if the user confirmed a valid directory.
    """
    print_header("Choose Output Location")
    print()
    print(color("  Where should ORadar save the results?", C.WHITE))
    print()

    options = [
        ("1", "Reports directory",
         str(Path.home() / "oradar_reports")),
        ("2", "Current working directory",
         os.getcwd()),
        ("3", "Home directory  (~)",
         str(Path.home())),
        ("4", "Desktop  (~/Desktop)",
         str(Path.home() / "Desktop")),
        ("5", "Custom path  — I'll type it myself",
         None),
    ]

    for num, label, path in options:
        note = color(f"  → {path}", C.DIM) if path else ""
        print("  " + color(f"[{num}]", C.CYAN) + "  " +
              color(label, C.WHITE) + note)

    print()
    choice = input(color("  [»] Select [1-5]: ", C.YELLOW)).strip()

    out_dir: Optional[str] = None

    if choice == "1":
        out_dir = str(Path.home() / "oradar_reports")
    elif choice == "2":
        out_dir = os.getcwd()
    elif choice == "3":
        out_dir = str(Path.home())
    elif choice == "4":
        desk = Path.home() / "Desktop"
        out_dir = str(desk)
    elif choice == "5":
        raw = input(color("  [»] Enter full path: ", C.YELLOW)).strip()
        out_dir = os.path.expanduser(raw.strip("'\"")) if raw else None
    else:
        warn("Invalid selection — using the current directory.")
        out_dir = os.getcwd()

    if not out_dir:
        err("No directory specified.")
        return False

    # Optionally create a dated sub-folder
    print()
    sub = input(color(
        "  [»] Create dated sub-folder? e.g. oradar_2026-05-04  [Y/n]: ",
        C.YELLOW)).strip().lower()
    if sub in ("", "y", "yes"):
        dated = "oradar_" + datetime.now().strftime("%Y-%m-%d_%H%M%S")
        out_dir = os.path.join(out_dir, dated)

    try:
        os.makedirs(out_dir, exist_ok=True)
    except Exception as ex:
        err(f"Cannot create directory: {ex}")
        return False

    cfg.output_dir  = out_dir
    cfg.output_html = os.path.join(out_dir, "oradar_map.html")
    cfg.report_json = os.path.join(out_dir, "oradar_report.json")
    cfg.report_csv  = os.path.join(out_dir, "oradar_report.csv")
    cfg.report_html = os.path.join(out_dir, "oradar_report.html")

    print()
    ok(f"Output directory set to:")
    print(color(f"  {out_dir}", C.CYAN))
    print()
    return True

# ════════════════════════════════════════════════════════════════════════════
#  ATOMIC I/O
# ════════════════════════════════════════════════════════════════════════════

def atomic_write_text(path: str, content: str) -> None:
    d = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".txt", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except Exception:
        try: os.remove(tmp)
        except Exception: pass
        raise

def atomic_write_json(path: str, obj: Any) -> None:
    d = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2, ensure_ascii=False)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except Exception:
        try: os.remove(tmp)
        except Exception: pass
        raise
