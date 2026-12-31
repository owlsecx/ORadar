from __future__ import annotations

import os
import sys

class C:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    DIM     = "\033[2m"
    ORANGE  = "\033[38;5;208m"
    BRED    = "\033[41m"
    BGREEN  = "\033[42m"
    UNDER   = "\033[4m"

def clr(text, *codes) -> str:
    return "".join(codes) + str(text) + C.RESET

def supports_color() -> bool:
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

_USE_COLOR = supports_color() and not os.environ.get("NO_COLOR") and "--no-color" not in sys.argv

def color(text, *codes) -> str:
    if not _USE_COLOR:
        return str(text)
    return clr(text, *codes)
