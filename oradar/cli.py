from __future__ import annotations

import sys

from .colours import C, color
from .constants import APP_NAME, VERSION

def shutil_rmtree(path):
    import shutil
    shutil.rmtree(path, ignore_errors=True)

def _sigint_handler(sig, frame):
    print(color(f"\n\n  [!]  Interrupted — owlsec.org  🦉  {APP_NAME} {VERSION}\n",
                C.ORANGE))
    sys.exit(0)

def _parse_cli():
    import argparse
    ap = argparse.ArgumentParser(
        prog="ORadar",
        description=f"{APP_NAME} {VERSION} — RDP brute-force geographic heatmap "
                    f"from EVTX/CSV logs (owlsec.org)")
    ap.add_argument("--version", action="version", version=f"{APP_NAME} {VERSION}")
    ap.add_argument("--no-color", action="store_true", help="Disable ANSI colour")
    ap.add_argument("--no-geo", action="store_true",
                    help="Offline mode: skip all ip-api.com geolocation lookups")
    ap.add_argument("--self-test", dest="self_test", action="store_true",
                    help="Run offline sandboxed self-test and exit")
    return ap.parse_args()
