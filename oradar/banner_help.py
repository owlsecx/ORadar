from __future__ import annotations

from .colours import C, color
from .constants import APP_NAME, VERSION
from .deps import HAVE_FOLIUM, HAVE_REQUESTS
from .ui import warn

def banner():
    print(color(r"""
   ██████╗ ██████╗  █████╗ ██████╗  █████╗ ██████╗
  ██╔═══██╗██╔══██╗██╔══██╗██╔══██╗██╔══██╗██╔══██╗
  ██║   ██║██████╔╝███████║██║  ██║███████║██████╔╝
  ██║   ██║██╔══██╗██╔══██║██║  ██║██╔══██║██╔══██╗
  ╚██████╔╝██║  ██║██║  ██║██████╔╝██║  ██║██║  ██║
   ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝
""", C.CYAN))
    print(color(f"       RDP Attack Geographic Heatmap  {VERSION}", C.MAGENTA + C.BOLD))
    print(color("   EVTX · CSV · ip-api.com · Folium · SIEM JSON · CSV", C.WHITE))
    print()
    print(color("   Developer : ", C.DIM + C.WHITE) + color("khaled.s.haddad", C.CYAN) +
          color("   |   Website : ", C.DIM + C.WHITE) + color("owlsec.org", C.CYAN))

    missing = []
    if not HAVE_REQUESTS: missing.append("requests")
    if not HAVE_FOLIUM:   missing.append("folium")
    if missing:
        print()
        warn(f"Missing packages — install with:  pip install {' '.join(missing)}")

    print(color("  " + "═" * 62, C.CYAN))
    print()

# ════════════════════════════════════════════════════════════════════════════
#  HELP — FULL PROFESSIONAL PANEL
# ════════════════════════════════════════════════════════════════════════════

def show_help():
    W = 72   # inner width

    def hline(left="╠", mid="═", right="╣"):
        print(color(left + mid * W + right, C.CYAN))

    def hbox(text, clr_code=None, align="left"):
        t = str(text)
        if align == "center":
            pad_l = (W - len(t)) // 2
            pad_r = W - len(t) - pad_l
            inner = " " * pad_l + t + " " * pad_r
        else:
            inner = " " + t + " " * max(W - len(t) - 1, 0)
        c = clr_code or C.WHITE
        print(color("║", C.CYAN) + color(inner, c) + color("║", C.CYAN))

    def hblank():
        hbox("")

    print()
    print(color("╔" + "═" * W + "╗", C.CYAN))
    hbox(f"  ◈  {APP_NAME} {VERSION}  —  Help & Reference", C.BOLD + C.CYAN)
    hbox(f"  owlsec.org  |  khaled.s.haddad  |  2026", C.DIM + C.WHITE)
    hline()

    # ── DESCRIPTION ─────────────────────────────────────────────
    hbox("  DESCRIPTION", C.YELLOW + C.BOLD)
    hblank()
    hbox("  ORadar parses Windows Security EVTX logs or CSV files for")
    hbox("  RDP brute-force source IPs (Event 4625 / LogonType=10),")
    hbox("  geolocates them via ip-api.com, and produces:")
    hbox("    •  Interactive HTML heatmap  (Folium, needs the internet to open)")
    hbox("    •  Self-contained HTML report (every address, opens offline)")
    hbox("    •  SIEM-ready JSON report    (schema-versioned)")
    hbox("    •  Flat CSV export           (for SIEM / spreadsheet import)")
    hbox("    •  Persistent geo-cache      (avoids redundant API calls)")
    hblank()
    hline()

    # ── MENU OPTIONS ─────────────────────────────────────────────
    hbox("  MENU OPTIONS", C.YELLOW + C.BOLD)
    hblank()
    opts = [
        ("[1]", "From EVTX File",    "Parse Windows Security .evtx — Event 4625 / LogonType=10"),
        ("[2]", "From CSV File",     "ip,count columns  (also accepts source_ip, IpAddress)"),
        ("[3]", "View Last Report",  "Pretty-print the last saved JSON report in-terminal"),
        ("[4]", "Export CSV",        "Re-export the last JSON report as a flat CSV file"),
        ("[5]", "Clear Geo Cache",   "Purge expired or all cached geolocation entries"),
        ("[6]", "Settings",          "Configure API, cache TTL, output paths, map style"),
        ("[H]", "Help",              "This screen"),
        ("[0]", "Exit",              "Quit ORadar"),
    ]
    for num, name, desc in opts:
        line = f"  {num}  {name:<22}  {desc}"
        hbox(line, C.WHITE)
    hblank()
    hline()

    # ── INPUT FORMATS ────────────────────────────────────────────
    hbox("  INPUT FORMATS", C.YELLOW + C.BOLD)
    hblank()
    hbox("  EVTX  ─  Windows Security Event Log (.evtx)")
    hbox("           Filters: EventID = 4625  AND  LogonType = 10  (RDP)")
    hbox("           Extracts: source IP, timestamp, username, workstation")
    hblank()
    hbox("  CSV   ─  Any CSV with one of these IP column names:")
    hbox("           ip  |  source_ip  |  IpAddress  |  SourceIP")
    hbox("           Optional count column: count  |  Count  |  hits")
    hbox("           Missing count defaults to 1 attempt per row")
    hbox("           Without a header: address first, then the count")
    hblank()
    hline()

    # ── OUTPUT FILES ─────────────────────────────────────────────
    hbox("  OUTPUT FILES  (directory chosen by you at scan time)", C.YELLOW + C.BOLD)
    hblank()
    hbox("  oradar_map.html       Interactive Folium heatmap")
    hbox("                         • Heat layer (intensity by attempts)")
    hbox("                         • Circle markers — top-N locations")
    hbox("                         • Cluster layer for dense regions")
    hbox("                         • Top-attackers overlay table")
    hbox("                         • Fullscreen + MiniMap controls")
    hblank()
    hbox("  oradar_report.json    SIEM-ready JSON summary")
    hbox("                         • Schema-versioned envelope")
    hbox("                         • Full metadata + settings snapshot")
    hbox("                         • Top countries + top attackers")
    hblank()
    hbox("  oradar_report.csv     Flat CSV — one row per unique IP")
    hbox("                         • ip, count, country, city, region,")
    hbox("                           isp, org, lat, lon, as")
    hblank()
    hbox("  oradar_report.html    The same as one self-contained page")
    hblank()
    hbox("  ~/.cache/oradar/geocache.json   Persistent geolocation cache")
    hbox("                         • TTL-based expiry (default 30 days)")
    hbox("                         • Survives sessions — reuse on re-scan")
    hblank()
    hline()

    # ── GEO API ──────────────────────────────────────────────────
    hbox("  GEOLOCATION API  —  ip-api.com", C.YELLOW + C.BOLD)
    hblank()
    hbox("  • Free tier — no API key required")
    hbox("  • Batch requests: up to 100 IPs per POST")
    hbox("  • Fields: country, region, city, lat, lon, isp, org, AS")
    hbox("  • HTTP fallback if HTTPS fails (configurable)")
    hbox("  • Polite inter-batch delay (default 1.4 s)")
    hbox("  • Exponential backoff on failure (configurable)")
    hbox("  • Rate limit: 45 req/min on free plan → adjust min_delay")
    hblank()
    hline()

    # ── REQUIREMENTS ─────────────────────────────────────────────
    hbox("  REQUIREMENTS", C.YELLOW + C.BOLD)
    hblank()
    hbox("  Python  ≥ 3.8")
    hbox("  pip install requests folium")
    hbox("  pip install python-evtx      # only needed for EVTX parsing")
    hblank()
    hline()
    hbox("  COMMAND LINE", C.YELLOW + C.BOLD)
    hblank()
    hbox("  --no-geo     nothing is sent; only places from the cache")
    hbox("  --self-test  offline check      --no-color  no colours")
    hbox("  --version    show the version   --help      short help")
    hblank()
    hline()

    # ── TIPS ─────────────────────────────────────────────────────
    hbox("  TIPS & BEST PRACTICES", C.YELLOW + C.BOLD)
    hblank()
    hbox("  • Run as a non-root user — no elevated privileges required")
    hbox("  • For large EVTX files, set Max Records to test a subset first")
    hbox("  • Cache TTL of 30 days is safe for threat-intel accuracy")
    hbox("  • Use 'Clear Geo Cache' if IPs have shifted providers")
    hbox("  • The CSV export is ready for ingestion into Splunk / ELK")
    hbox("  • Open the HTML map in any modern browser — no server needed")
    hblank()
    print(color("╚" + "═" * W + "╝", C.CYAN))
    print()
