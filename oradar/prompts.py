from __future__ import annotations

from .colours import C, color

def _prompt(label: str, default: str = "") -> str:
    hint = f" [{default}]" if default else ""
    val  = input(color(f"  [»] {label}{hint}: ", C.YELLOW)).strip()
    return val if val else default

def _prompt_int(label: str, default: int) -> int:
    raw = _prompt(label, str(default))
    try:    return max(0, int(raw))
    except: return default

def _prompt_float(label: str, default: float) -> float:
    raw = _prompt(label, str(default))
    try:    return max(0.0, float(raw))
    except: return default

def _prompt_bool(label: str, default: bool = False) -> bool:
    d   = "Y/n" if default else "y/N"
    raw = input(color(f"  [»] {label} [{d}]: ", C.YELLOW)).strip().lower()
    if not raw: return default
    return raw in ("y", "yes", "1", "true")
