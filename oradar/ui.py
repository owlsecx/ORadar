from __future__ import annotations

import sys
from datetime import datetime, timezone

from .colours import C, color

def clear():
    if sys.stdout.isatty():
        print("\033[H\033[2J\033[3J", end="", flush=True)

def pause():
    input(color("\n  [↩] Press Enter to continue...", C.YELLOW))

def ok(msg: str):
    print("  " + color("[ ✔ ]", C.GREEN, C.BOLD) + "  " + color(msg, C.WHITE))

def err(msg: str):
    print("  " + color("[ ✘ ]", C.RED, C.BOLD) + "  " + color(msg, C.RED))

def warn(msg: str):
    print("  " + color("[ ! ]", C.ORANGE, C.BOLD) + "  " + color(msg, C.YELLOW))

def nfo(msg: str):
    print("  " + color("[ * ]", C.CYAN) + "  " + color(msg, C.DIM + C.WHITE))

def step(n: int, msg: str):
    print()
    print("  " + color(f"  ▶  STEP {n}", C.BOLD + C.CYAN) +
          color(f"  {msg}", C.WHITE))
    print(color("  " + "─" * 58, C.DIM))

def print_header(title: str):
    w = 62
    print()
    print(color("┌" + "─" * w + "┐", C.CYAN))
    pad = w - len(title) - 4
    print(color("│", C.CYAN) + color("  ◈  " + title + " " * max(pad, 1), C.BOLD + C.CYAN) + color("│", C.CYAN))
    print(color("└" + "─" * w + "┘", C.CYAN))

def section(title: str):
    print()
    print("  " + color("┌─ " + title, C.YELLOW + C.BOLD))

def row(key: str, val, width: int = 26, val_color=None):
    vc  = val_color or C.WHITE
    pad = width - len(str(key))
    print("  " + color("│", C.YELLOW) + "  " +
          color(str(key) + ":" + " " * max(pad, 1), C.CYAN) +
          color(str(val), vc))

def divider(char: str = "─", width: int = 62, c=None):
    print(color("  " + char * width, c or C.DIM))

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ── Progress bar ─────────────────────────────────────────────────────────────

def progress(done: int, total: int, width: int = 32) -> str:
    if total == 0:
        return ""
    pct    = done / total
    filled = int(pct * width)
    bar    = color("█" * filled, C.CYAN) + color("░" * (width - filled), C.DIM)
    eta    = ""
    return f"  {bar}  {color(f'{done}/{total}', C.WHITE)}  {color(f'{pct*100:.1f}%', C.YELLOW)}{eta}"
