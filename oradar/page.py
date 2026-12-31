from __future__ import annotations

from collections import Counter
from typing import Dict, List

from .constants import APP_NAME, VERSION
from .htmlkit import html_bars, html_page, html_search, html_table, html_tiles
from .ui import now_iso


def attack_page(source: str, ip_counts: Counter, geo_map: Dict, events: List[Dict]) -> str:
    """All attacking addresses as a self-contained page without a map (the map
    needs the internet); every text is escaped."""
    countries: Counter = Counter()
    for ip, count in ip_counts.items():
        countries[geo_map.get(ip, {}).get("country") or "unknown"] += count
    body = html_tiles([("Failed logons", f"{sum(ip_counts.values()):,}", ""), ("Addresses", f"{len(ip_counts):,}", ""),
                       ("With a place", str(sum(ip in geo_map for ip in ip_counts)), ""), ("Countries", str(len(countries - Counter(unknown=10**12))), "")])
    if geo_map:
        body += html_bars("Failed logons by country", countries.most_common(15))
    body += html_bars("Most active addresses", ip_counts.most_common(15))
    keys = ("country", "region", "city", "isp", "org", "as")
    body += "<h2>Addresses</h2>" + html_search("Filter by address, country, provider…") + html_table(
        ["Address", "Failed logons", "Country", "Region", "City", "Provider", "Organisation", "AS"],
        [[ip, count, *(geo_map.get(ip, {}).get(k) or "" for k in keys)] for ip, count in ip_counts.most_common()], True)
    if events:
        users = Counter(e["user"] or "(empty)" for e in events)
        body += html_bars("User names tried", users.most_common(20))
        shown = sorted(events, key=lambda e: e["ts"])[:5000]
        title = f"Events (first {len(shown):,} of {len(events):,})" if len(events) > len(shown) else "Events"
        body += f"<h2>{title}</h2>" + html_table(["Time (UTC)", "Address", "User", "Workstation"], [[e["ts"], e["ip"], e["user"], e["workstation"]] for e in shown], True)
    return html_page(APP_NAME, VERSION, "khaled.s.haddad · owlsec.org", "RDP attack sources",
                     [("Source", source), ("Time (UTC)", now_iso()[:19].replace("T", " "))], body)
