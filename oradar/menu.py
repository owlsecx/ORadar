from __future__ import annotations

import sys

from .banner_help import banner, show_help
from .colours import C, color
from .constants import APP_NAME, VERSION
from .modules import module_clear_cache, module_export_csv, module_from_csv, module_from_evtx, module_settings, module_view_report
from .ui import clear, err, now_str, pause

def main_menu():
    while True:
        clear()
        banner()

        print(color(f"  {now_str()}", C.DIM))
        print()

        items = [
            ("1", "From EVTX File",     "Parse Windows Security log — Event 4625", C.GREEN),
            ("2", "From CSV File",      "Parse ip,count CSV data",                 C.GREEN),
            ("3", "View Last Report",   "Inspect saved JSON report",                C.CYAN),
            ("4", "Export CSV",         "Re-export report as flat CSV",             C.CYAN),
            ("5", "Clear Geo Cache",    "Remove expired/all cache entries",         C.YELLOW),
            ("6", "Settings",           "Configure API, output, map style",         C.YELLOW),
        ]

        for num, name, desc, clr_code in items:
            print("  " + color(f"[{num}]", clr_code, C.BOLD) + "  " +
                  color(f"{name:<22}", C.WHITE) +
                  color("─  " + desc, C.DIM))

        print()
        print("  " + color("[H]", C.MAGENTA, C.BOLD) +
              "  " + color(f"{'Help':<22}", C.WHITE) +
              color("─  Full reference, formats, API notes", C.DIM))
        print("  " + color("[0]", C.RED, C.BOLD) +
              "  " + color("Exit", C.WHITE))
        print()
        print(color("  " + "═" * 62, C.CYAN))

        try:
            choice = input(color("\n  [»] Select option: ", C.YELLOW)).strip().upper()
        except EOFError:
            print(color(f"\n  [✔]  Goodbye — owlsec.org  🦉  {APP_NAME} {VERSION}\n",
                        C.GREEN, C.BOLD))
            sys.exit(0)

        if choice == "0":
            print(color(f"\n  [✔]  Goodbye — owlsec.org  🦉  {APP_NAME} {VERSION}\n",
                        C.GREEN, C.BOLD))
            sys.exit(0)
        elif choice == "H":
            clear(); banner(); show_help(); pause()
        elif choice == "1":
            module_from_evtx();   pause()
        elif choice == "2":
            module_from_csv();    pause()
        elif choice == "3":
            module_view_report(); pause()
        elif choice == "4":
            module_export_csv();  pause()
        elif choice == "5":
            module_clear_cache(); pause()
        elif choice == "6":
            module_settings();    pause()
        else:
            err("Invalid option — press [H] for help.")
            pause()
