from __future__ import annotations

import csv
import os
import tempfile
from collections import Counter
from typing import Dict, List, Optional

from .constants import APP_NAME, SCHEMA_VERSION, VERSION
from .output import atomic_write_json
from .settings import Settings
from .ui import err, now_iso

def generate_report(path: str, source: str, ip_counts: Counter,
                    geo_map: Dict, cfg: Settings,
                    events: Optional[List[Dict]] = None) -> None:
    country_counts: Counter = Counter()
    city_counts:    Counter = Counter()

    for ip, cnt in ip_counts.items():
        g = geo_map.get(ip)
        if g:
            country_counts[g.get("country", "Unknown") or "Unknown"] += int(cnt)
            city    = g.get("city", "")
            country = g.get("country", "")
            if city:
                city_counts[f"{city}, {country}"] += int(cnt)

    attackers_detail = []
    for ip, cnt in ip_counts.most_common(100):
        geo = geo_map.get(ip, {})
        attackers_detail.append({
            "ip":       ip,
            "count":    int(cnt),
            "country":  geo.get("country", ""),
            "city":     geo.get("city", ""),
            "region":   geo.get("region", ""),
            "isp":      geo.get("isp", ""),
            "org":      geo.get("org", ""),
            "as":       geo.get("as", ""),
            "lat":      geo.get("lat"),
            "lon":      geo.get("lon"),
        })

    report = {
        "schema_version":  SCHEMA_VERSION,
        "tool":            APP_NAME,
        "version":         VERSION,
        "generated_utc":   now_iso(),
        "source":          source,
        "settings": {
            "drop_private":    cfg.drop_private,
            "cache_ttl_days":  cfg.cache_ttl_days,
            "timeout":         cfg.timeout,
            "retries":         cfg.retries,
            "backoff_base":    cfg.backoff_base,
            "min_delay":       cfg.min_delay,
            "use_https":       cfg.use_https,
            "max_records":     cfg.max_records,
        },
        "summary": {
            "total_attempts":  int(sum(ip_counts.values())),
            "unique_ips":      int(len(ip_counts)),
            "geolocated_ips":  int(sum(1 for ip in ip_counts if ip in geo_map)),
            "top_countries":   [{"country": c, "count": int(v)}
                                for c, v in country_counts.most_common(30)],
            "top_cities":      [{"city": c, "count": int(v)}
                                for c, v in city_counts.most_common(20)],
        },
        "top_attackers": attackers_detail,
    }

    if events:
        report["event_timeline"] = events[:500]  # cap for readability

    try:
        atomic_write_json(path, report)
    except Exception as ex:
        err(f"Failed to write JSON report: {ex}")

# ════════════════════════════════════════════════════════════════════════════
#  CSV EXPORT
# ════════════════════════════════════════════════════════════════════════════

def export_csv(path: str, ip_counts: Counter, geo_map: Dict) -> None:
    fields = ["ip", "count", "country", "city", "region",
              "isp", "org", "as", "lat", "lon"]
    try:
        d = os.path.dirname(os.path.abspath(path)) or "."
        os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".csv", dir=d)
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for ip, count in ip_counts.most_common():
                geo = geo_map.get(ip, {})
                writer.writerow({
                    "ip":      ip,
                    "count":   count,
                    "country": geo.get("country", ""),
                    "city":    geo.get("city", ""),
                    "region":  geo.get("region", ""),
                    "isp":     geo.get("isp", ""),
                    "org":     geo.get("org", ""),
                    "as":      geo.get("as", ""),
                    "lat":     geo.get("lat", ""),
                    "lon":     geo.get("lon", ""),
                })
        os.replace(tmp, path)
    except Exception as ex:
        err(f"Failed to write CSV: {ex}")
