from __future__ import annotations

from collections import Counter
from typing import Dict

from .colours import C, color
from .settings import Settings
from .ui import print_header, row, section

def print_summary(ip_counts: Counter, geo_map: Dict, cfg: Settings):
    country_counts: Counter = Counter()
    city_counts:    Counter = Counter()

    for ip, cnt in ip_counts.items():
        g = geo_map.get(ip)
        if g:
            c = g.get("country", "Unknown") or "Unknown"
            country_counts[c] += int(cnt)
            city = g.get("city", "")
            if city:
                city_counts[f"{city}, {c}"] += int(cnt)

    print_header("Scan Summary")

    section("Statistics")
    row("Total attempts",  f"{int(sum(ip_counts.values())):,}", val_color=C.RED)
    row("Unique IPs",      f"{len(ip_counts):,}",               val_color=C.YELLOW)
    row("Geolocated IPs",  f"{len([i for i in ip_counts if i in geo_map]):,}",
        val_color=C.GREEN)

    if country_counts:
        section("Top Countries")
        max_c = max(country_counts.values())
        for country, cnt in country_counts.most_common(10):
            bar_w = int((cnt / max_c) * 24)
            bar   = color("█" * bar_w, C.RED) + color("░" * (24 - bar_w), C.DIM)
            print("  " + color("│", C.YELLOW) + "  " +
                  color(country.ljust(24), C.WHITE) +
                  bar + color(f"  {cnt:,}", C.YELLOW))

    if city_counts:
        section("Top Cities")
        max_c = max(city_counts.values())
        for city, cnt in city_counts.most_common(8):
            bar_w = int((cnt / max_c) * 24)
            bar   = color("█" * bar_w, C.ORANGE) + color("░" * (24 - bar_w), C.DIM)
            print("  " + color("│", C.YELLOW) + "  " +
                  color(city[:24].ljust(24), C.WHITE) +
                  bar + color(f"  {cnt:,}", C.YELLOW))

    section("Top Attackers")
    for ip, cnt in ip_counts.most_common(12):
        geo = geo_map.get(ip)
        loc = f"{geo.get('city','')}, {geo.get('country','')}" if geo else "—"
        isp = f"  [{geo.get('isp','')}]" if geo else ""
        print("  " + color("│", C.YELLOW) + "  " +
              color(ip.ljust(18), C.CYAN) +
              color(f"{cnt:>7,}", C.RED) + "  " +
              color(loc[:26], C.DIM) +
              color(isp[:28], C.DIM))

    section("Output Files")
    if geo_map:
        row("HTML Map",     cfg.output_html)
    row("JSON Report",  cfg.report_json)
    row("HTML Report",  cfg.report_html)
    row("CSV Export",   cfg.report_csv)
    row("Geo Cache",    cfg.cache_json)
    print()
