from __future__ import annotations

import sys

from .cli import _parse_cli
from .colours import C, color
from .interrupt import single_interrupt
from .menu import main_menu
from .selftest import run_self_test
from .settings import _SETTINGS


def main():
    args = _parse_cli()
    _SETTINGS.offline = args.no_geo
    single_interrupt()
    try:
        if args.self_test:
            sys.exit(run_self_test())
        main_menu()
    except KeyboardInterrupt:
        print(color("\n\n  [!]  Interrupted — owlsec.org  🦉\n", C.YELLOW))
        sys.exit(130)
    except EOFError:
        print(color("\n\n  [✔]  Goodbye — owlsec.org  🦉\n", C.GREEN))
        sys.exit(0)
