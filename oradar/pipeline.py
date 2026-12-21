from __future__ import annotations

from .cache import cache_stats, load_cache
from .colours import C
from .geo import geolocate_ips
from .heatmap import generate_heatmap
from .output import atomic_write_json, choose_output_directory
from .parsers import parse_csv, parse_evtx
from .paths import abs_path, base_dir
from .report import export_csv, generate_report
from .settings import Settings
from .summary import print_summary
from .ui import nfo, ok, row, step, warn

def run_pipeline(source_type: str, source_path: str, cfg: Settings):
    # ── Step 0: Choose output directory ──────────────────────────
    step(0, "Choose Output Directory")
    if not choose_output_directory(cfg):
        warn("Output directory not set — using script directory.")
        cfg.output_dir  = base_dir()
        cfg.output_html = abs_path("oradar_map.html")
        cfg.report_json = abs_path("oradar_report.json")
        cfg.report_csv  = abs_path("oradar_report.csv")

    # ── Step 1: Parse ─────────────────────────────────────────────
    step(1, "Parsing Input File")
    if source_type == "evtx":
        ip_counts, events = parse_evtx(source_path, cfg)
    else:
        ip_counts, events = parse_csv(source_path, cfg)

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
    except Exception as ex:
        warn(f"Cache save failed: {ex}")

    # ── Step 5: JSON Report ───────────────────────────────────────
    step(5, "Writing JSON Report")
    source_label = f"{'EVTX' if source_type == 'evtx' else 'CSV'}: {source_path}"
    generate_report(cfg.report_json, source_label, ip_counts, geo_map, cfg, events)
    ok(f"JSON report  →  {cfg.report_json}")

    # ── Step 6: CSV Export ────────────────────────────────────────
    step(6, "Writing CSV Export")
    export_csv(cfg.report_csv, ip_counts, geo_map)
    ok(f"CSV export   →  {cfg.report_csv}")

    # ── Step 7: HTML Map ──────────────────────────────────────────
    step(7, "Generating Interactive Map")
    built = generate_heatmap(ip_counts, geo_map, cfg.output_html, cfg)
    if built:
        ok(f"HTML heatmap →  {cfg.output_html}")
        nfo("Open in any browser — no server required.")
    else:
        warn("Map generation skipped (no geo data or folium missing).")

    # ── Step 8: Summary ───────────────────────────────────────────
    step(8, "Summary")
    print_summary(ip_counts, geo_map, cfg)
