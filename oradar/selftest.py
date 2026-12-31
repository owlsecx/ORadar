from __future__ import annotations

from pathlib import Path

from .banner_help import banner
from .cli import shutil_rmtree
from .iputil import is_valid_public_ip
from .parsers import parse_csv
from .settings import Settings
from .ui import divider, err, ok, print_header

def run_self_test() -> int:
    """Validate parsing + summary fully offline in a /tmp sandbox. No network."""
    import tempfile
    banner()
    print_header("ORadar Self-Test  (offline / sandboxed)")
    passed = failed = 0
    def check(name, cond):
        nonlocal passed, failed
        if cond: passed += 1; ok(name)
        else:    failed += 1; err(name)

    sandbox = Path(tempfile.mkdtemp(prefix="oradar_selftest_"))
    csv_path = sandbox / "synthetic_rdp.csv"
    csv_path.write_text(
        "ip,count\n"
        "8.8.8.8,5\n"          # public
        "1.1.1.1,12\n"         # public
        "192.168.1.50,99\n"    # private -> dropped
        "203.0.113.7,3\n",     # public (TEST-NET-3 is routable-format)
        encoding="utf-8")

    cfg = Settings()
    cfg.drop_private = True
    try:
        counts, _ = parse_csv(str(csv_path), cfg)
        check("CSV parsed, public IPs kept", "8.8.8.8" in counts and "1.1.1.1" in counts)
        check("Private IP dropped", "192.168.1.50" not in counts)
        check("Attempt counts aggregated", counts.get("1.1.1.1") == 12)
        check("is_valid_public_ip rejects private",
              is_valid_public_ip("10.0.0.1", drop_private=True) is False)
        check("is_valid_public_ip accepts public",
              is_valid_public_ip("8.8.8.8", drop_private=True) is True)
    finally:
        try: shutil_rmtree(sandbox)
        except Exception: pass

    print(); divider()
    if failed == 0:
        ok(f"ALL {passed} CHECKS PASSED — offline pipeline healthy.")
        return 0
    err(f"{failed} FAILED, {passed} passed.")
    return 1
