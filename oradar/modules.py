from __future__ import annotations

import json
import os
from collections import Counter
from typing import Dict

from .banner_help import banner
from .cache import cache_get, cache_stats, load_cache
from .colours import C, color
from .heatmap import _TILE_CHOICES
from .output import atomic_write_json
from .pipeline import run_pipeline
from .prompts import _prompt, _prompt_bool, _prompt_float, _prompt_int, _prompt_path
from .report import export_csv
from .settings import _SETTINGS
from .ui import clear, err, nfo, ok, print_header, row, section, warn

def module_from_evtx():
    clear(); banner()
    print_header("Scan from EVTX File")
    warn("For authorized log analysis only — your own systems.")
    print()

    path = _prompt_path("Path to .evtx file")
    if not path or not os.path.isfile(path):
        err("File not found.")
        return

    cfg              = _SETTINGS
    cfg.drop_private = _prompt_bool("Drop private/local IPs?", True)
    cfg.max_records  = _prompt_int("Max records (0 = all)", 0)
    print()
    run_pipeline("evtx", path, cfg)


def module_from_csv():
    clear(); banner()
    print_header("Scan from CSV File")
    warn("For authorized log analysis only — your own data.")
    print()

    path = _prompt_path("Path to CSV file")
    if not path or not os.path.isfile(path):
        err("File not found.")
        return

    cfg              = _SETTINGS
    cfg.drop_private = _prompt_bool("Drop private/local IPs?", True)
    print()
    run_pipeline("csv", path, cfg)


def module_view_report():
    clear(); banner()
    print_header("Last JSON Report")
    print()

    path = _SETTINGS.report_json

    # Let user specify a different report path
    alt = _prompt_path(f"Report path", path)
    if alt and alt != path:
        path = alt

    if not os.path.exists(path):
        nfo(f"No report found at: {path}")
        return

    try:
        with open(path, "r", encoding="utf-8") as f:
            report = json.load(f)
        if not isinstance(report, dict) or report.get("tool") != "ORadar":
            raise ValueError("not a report of ORadar")
    except Exception as ex:
        err(f"Failed to load report: {ex}")
        return

    section("Metadata")
    row("Tool",       report.get("tool", "?"))
    row("Version",    report.get("version", "?"))
    row("Generated",  report.get("generated_utc", "?")[:19])
    row("Source",     report.get("source", "?")[:56])

    summ = report.get("summary", {})
    section("Summary")
    row("Total attempts",  f"{summ.get('total_attempts', 0):,}", val_color=C.RED)
    row("Unique IPs",      f"{summ.get('unique_ips', 0):,}",     val_color=C.YELLOW)
    row("Geolocated IPs",  f"{summ.get('geolocated_ips', 0):,}", val_color=C.GREEN)

    countries = summ.get("top_countries", [])
    if countries:
        section("Top Countries")
        max_c = max((c["count"] for c in countries), default=1)
        for c in countries[:10]:
            bar_w = int((c["count"] / max_c) * 22)
            bar   = color("█" * bar_w, C.RED) + color("░" * (22 - bar_w), C.DIM)
            print("  " + color("│", C.YELLOW) + "  " +
                  color(c["country"].ljust(24), C.WHITE) +
                  bar + color(f"  {c['count']:,}", C.YELLOW))

    attackers = report.get("top_attackers", [])
    if attackers:
        section("Top Attackers")
        for a in attackers[:12]:
            loc = f"{a.get('city','')}, {a.get('country','')}" if a.get('country') else "—"
            row(a["ip"], f"{a['count']:,}  {loc[:28]}", val_color=C.RED)


def module_export_csv():
    clear(); banner()
    print_header("Re-export CSV from Last Report")
    print()

    json_path = _SETTINGS.report_json
    alt       = _prompt_path("JSON report path", json_path)
    if alt:
        json_path = alt

    if not os.path.exists(json_path):
        err(f"Report not found: {json_path}")
        return

    try:
        with open(json_path, "r", encoding="utf-8") as f:
            report = json.load(f)
        if not isinstance(report, dict) or report.get("tool") != "ORadar":
            raise ValueError("not a report of ORadar")
    except Exception as ex:
        err(f"Cannot load report: {ex}")
        return

    out_csv = _prompt_path("Output CSV path", _SETTINGS.report_csv)
    if not out_csv:
        out_csv = _SETTINGS.report_csv

    ip_counts: Counter = Counter()
    geo_map:   Dict    = {}

    for a in report.get("top_attackers", []):
        ip = a.get("ip", "")
        if ip:
            ip_counts[ip] = a.get("count", 0)
            geo_map[ip]   = {
                "country": a.get("country", ""),
                "city":    a.get("city", ""),
                "region":  a.get("region", ""),
                "isp":     a.get("isp", ""),
                "org":     a.get("org", ""),
                "as":      a.get("as", ""),
                "lat":     a.get("lat"),
                "lon":     a.get("lon"),
            }

    if not ip_counts:
        err("There are no addresses in this report.")
        return
    if export_csv(out_csv, ip_counts, geo_map):
        ok(f"CSV exported  →  {out_csv}")


def module_clear_cache():
    clear(); banner()
    print_header("Clear Geo Cache")
    print()

    path = _SETTINGS.cache_json
    alt  = _prompt_path("Cache file path", path)
    if alt:
        path = alt

    if not os.path.exists(path):
        nfo("No cache file found.")
        return

    cache        = load_cache(path)
    valid, expired = cache_stats(cache, _SETTINGS.cache_ttl_days)

    section("Cache Statistics")
    row("Total entries",    valid + expired)
    row("Valid entries",    valid,   val_color=C.GREEN)
    row("Expired entries",  expired, val_color=C.ORANGE)
    print()

    mode = input(color(
        "  [»] Clear  [1] Expired only  [2] All  [0] Cancel: ",
        C.YELLOW)).strip()

    if mode == "1":
        # Remove expired
        to_del = []
        for ip, item in cache.get("items", {}).items():
            if cache_get(cache, ip, _SETTINGS.cache_ttl_days) is None:
                to_del.append(ip)
        for ip in to_del:
            del cache["items"][ip]
        atomic_write_json(path, cache)
        ok(f"Removed {len(to_del)} expired entries.")
    elif mode == "2":
        if _prompt_bool("Delete ALL cache entries?", False):
            cache["items"] = {}
            atomic_write_json(path, cache)
            ok("Cache cleared.")
    else:
        nfo("Cancelled.")


def module_settings():
    clear(); banner()
    print_header("Settings")
    print()

    cfg = _SETTINGS

    section("Network & API")
    row("Use HTTPS",       cfg.use_https)
    row("HTTP timeout",    f"{cfg.timeout}s")
    row("Retries",         cfg.retries)
    row("Backoff base",    f"{cfg.backoff_base}s")
    row("Batch delay",     f"{cfg.min_delay}s")

    section("Parsing")
    row("Drop private IPs", cfg.drop_private)
    row("Max EVTX records", cfg.max_records if cfg.max_records else "unlimited")
    row("Top-N markers",    cfg.top_n)

    section("Cache & Output")
    row("Geo cache TTL",   f"{cfg.cache_ttl_days} days")
    row("Map tile style",  cfg.map_tiles)
    row("Output directory",cfg.output_dir)
    row("HTML map",        cfg.output_html)
    row("JSON report",     cfg.report_json)
    row("HTML report",     cfg.report_html)
    row("CSV export",      cfg.report_csv)
    row("Geo cache",       cfg.cache_json)

    print()
    if not _prompt_bool("Edit settings?", False):
        return

    section("Edit — Network & API")
    cfg.use_https    = _prompt_bool("Use HTTPS for ip-api.com?",  cfg.use_https)
    cfg.timeout      = _prompt_float("HTTP timeout (s)",          cfg.timeout)
    cfg.retries      = _prompt_int("Retries per batch",           cfg.retries)
    cfg.backoff_base = _prompt_float("Backoff base (s)",          cfg.backoff_base)
    cfg.min_delay    = _prompt_float("Batch delay (s)",           cfg.min_delay)

    section("Edit — Parsing")
    cfg.drop_private = _prompt_bool("Drop private IPs?",          cfg.drop_private)
    cfg.max_records  = _prompt_int("Max EVTX records (0=all)",    cfg.max_records)
    cfg.top_n        = _prompt_int("Top-N circle markers on map", cfg.top_n)

    section("Edit — Cache & Output")
    cfg.cache_ttl_days = _prompt_int("Cache TTL (days)",          cfg.cache_ttl_days)

    print()
    print(color("  Map tile options:", C.YELLOW))
    for k, (tile, desc) in _TILE_CHOICES.items():
        print(f"  {color('['+k+']', C.CYAN)}  {desc}")
    tile_choice = _prompt("Tile style [1-5]", next((k for k, v in _TILE_CHOICES.items() if v[0] == cfg.map_tiles), "1"))
    if tile_choice in _TILE_CHOICES:
        cfg.map_tiles = _TILE_CHOICES[tile_choice][0]

    cfg.cache_json   = _prompt_path("Geo cache path",             cfg.cache_json)
    print()
    ok("Settings updated for this session.")
