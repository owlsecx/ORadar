from __future__ import annotations

from .cache import cache_stats, load_cache
from .colours import C
from .geo import geolocate_ips
from .heatmap import generate_heatmap
from .output import atomic_write_json, choose_output_directory
from .parsers import parse_csv, parse_evtx
from .report import export_csv, generate_page, generate_report
from .settings import Settings
from .summary import print_summary
from .ui import err, nfo, ok, row, step, warn

def run_pipeline(source_type: str, source_path: str, cfg: Settings):
    # ── Step 0: Choose output directory ──────────────────────────
    step(0, "Choose Output Directory")
    if not choose_output_directory(cfg):
        warn("Nothing done: no output directory.")
        return

    # ── Step 1: Parse ─────────────────────────────────────────────
    step(1, "Parsing Input File")
    try:
        ip_counts, events = (parse_evtx if source_type == "evtx" else parse_csv)(source_path, cfg)
    except ValueError as ex:
        err(str(ex))
        return

    if not ip_counts:
        warn("No attack data found — check input file and filters.")
        return

    # ── Step 2: Geo cache ─────────────────────────────────────────
    step(2, "Loading Geo Cache")
    cache    = load_cache(cfg.cache_json)
    v, exp   = cache_stats(cache, cfg.cache_ttl_days)
    row("Valid cache entries",   v,   val_color=C.GREEN)
    row("Expired cache entries", exp, val_color=C.DIM)

    # ── Step 3: Geolocate ─────────────────────────────────────────
    step(3, "Geolocating IPs")
    geo_map = geolocate_ips(ip_counts, cache, cfg)

    # ── Step 4: Save cache ────────────────────────────────────────
    step(4, "Saving Geo Cache")
    try:
        atomic_write_json(cfg.cache_json, cache)
        ok(f"Cache saved  →  {cfg.cache_json}")
    except OSError as ex:
        warn(f"Cache save failed: {ex}")

    # ── Step 5: JSON Report ───────────────────────────────────────
    step(5, "Writing JSON and HTML Report")
    source_label = f"{'EVTX' if source_type == 'evtx' else 'CSV'}: {source_path}"
    if generate_report(cfg.report_json, source_label, ip_counts, geo_map, cfg, events):
        ok(f"JSON report  →  {cfg.report_json}")
    if generate_page(cfg.report_html, source_label, ip_counts, geo_map, events):
        ok(f"HTML report  →  {cfg.report_html}")

    # ── Step 6: CSV Export ────────────────────────────────────────
    step(6, "Writing CSV Export")
    if export_csv(cfg.report_csv, ip_counts, geo_map):
        ok(f"CSV export   →  {cfg.report_csv}")

    # ── Step 7: HTML Map ──────────────────────────────────────────
    step(7, "Generating Interactive Map")
    built = generate_heatmap(ip_counts, geo_map, cfg.output_html, cfg)
    if built:
        ok(f"HTML heatmap →  {cfg.output_html}")
        nfo("Open in any browser; the map background is loaded from the internet.")
    else:
        warn("Map generation skipped (no geo data or folium missing).")

    # ── Step 8: Summary ───────────────────────────────────────────
    step(8, "Summary")
    print_summary(ip_counts, geo_map, cfg)
