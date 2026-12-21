from __future__ import annotations

import signal
import sys

from . import colours as _colours
from . import geo as _geo
from .colours import C, color
from .cli import _parse_cli, _sigint_handler
from .menu import main_menu
from .selftest import run_self_test
from .ui import err


def main():
    signal.signal(signal.SIGINT, _sigint_handler)
    _args = _parse_cli()
    if _args.no_color:
        _colours._USE_COLOR = False
    if getattr(_args, "no_geo", False):
        _geo._OFFLINE = True
    try:
        if _args.self_test:
            sys.exit(run_self_test())
        main_menu()
    except KeyboardInterrupt:
        print(color(f"\n\n  [✔]  Terminated — owlsec.org  🦉\n", C.YELLOW))
    except SystemExit as e:
        code = str(e)
        if code not in ("0", "1", ""):
            err(str(e))
        sys.exit(int(code) if code.isdigit() else 1)
    except EOFError:
        print(color("\n\n  [✔]  Goodbye — owlsec.org  🦉\n",
                    C.GREEN, C.BOLD))
        sys.exit(0)
    except Exception as e:
        print(color(f"\n  [✘]  Fatal error: {e}", C.RED))
        import traceback
        traceback.print_exc()
        sys.exit(1)
