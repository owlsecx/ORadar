from __future__ import annotations

from collections import Counter
from html import escape
from typing import Dict, List

from .constants import APP_NAME, VERSION
from .deps import Fullscreen, HAVE_FOLIUM, HeatMap, MarkerCluster, MiniMap, folium
from .output import atomic_write_text
from .settings import Settings
from .ui import err, nfo, now_iso, warn

# styles that need no key (CartoDB asks for one, Stamen was shut down)
_TILE_CHOICES = {
    "1": ("dark",                    "Dark (default — best for heatmaps)"),
    "2": ("Esri.WorldGrayCanvas",    "Light / Minimal"),
    "3": ("OpenStreetMap",           "OpenStreetMap Standard"),
    "4": ("OpenTopoMap",             "Terrain / Topographic"),
    "5": ("Esri.WorldImagery",       "Satellite"),
}

def _build_popup(info: Dict, ips: List[str], cnt: int) -> str:
    ip_list = escape(", ".join(ips[:6]))
    info = {k: escape(str(v)) for k, v in info.items()}
    return (
        f"<div style='font-family:Consolas,monospace;font-size:12px;'>"
        f"<b style='color:#e74c3c;'>{info.get('city','')}, "
        f"{info.get('country','')}</b><br>"
        f"<b>Region:</b> {info.get('region','')}<br>"
        f"<b>ISP:</b> {info.get('isp','')}<br>"
        f"<b>Org:</b> {info.get('org','')}<br>"
        f"<b>AS:</b> {info.get('as','')}<br>"
        f"<hr style='border-color:#333;margin:4px 0;'>"
        f"<b>Attempts:</b> <span style='color:#e74c3c;'>{cnt:,}</span><br>"
        f"<b>Top IPs:</b> {ip_list}"
        f"</div>"
    )

def generate_heatmap(ip_counts: Counter, geo_map: Dict,
                     output_html: str, cfg: Settings) -> bool:
    if not HAVE_FOLIUM:
        err("folium not installed — cannot render map.")
        nfo("Install:  pip install folium")
        return False

    coord_counter: Counter   = Counter()
    coord_details: Dict      = {}

    for ip, count in ip_counts.items():
        geo = geo_map.get(ip)
        if not geo:
            continue
        lat, lon = geo.get("lat"), geo.get("lon")
        if lat is None or lon is None:
            continue
        coord = (float(lat), float(lon))
        coord_counter[coord] += int(count)
        if coord not in coord_details:
            coord_details[coord] = {
                "country": geo.get("country", ""),
                "city":    geo.get("city", ""),
                "region":  geo.get("region", ""),
                "isp":     geo.get("isp", ""),
                "org":     geo.get("org", ""),
                "as":      geo.get("as", ""),
                "ips":     [],
            }
        coord_details[coord]["ips"].append(ip)

    if not coord_counter:
        warn("No geolocation data — map cannot be generated.")
        return False

    lats = [c[0] for c in coord_counter]
    lons = [c[1] for c in coord_counter]
    avg_lat = sum(lats) / len(lats)
    avg_lon = sum(lons) / len(lons)

    m = folium.Map(
        location=[avg_lat, avg_lon],
        zoom_start=3,
        tiles="OpenStreetMap" if cfg.map_tiles == "dark" else cfg.map_tiles,
    )
    if cfg.map_tiles == "dark":
        m.get_root().header.add_child(folium.Element(
            "<style>.leaflet-tile-pane{filter:invert(1) hue-rotate(180deg) brightness(.85) contrast(.9)}</style>"))

    # ── Controls ────────────────────────────────────────────────
    Fullscreen(position="topright").add_to(m)
    MiniMap(toggle_display=True, position="bottomleft").add_to(m)

    # ── Heat layer ──────────────────────────────────────────────
    max_cnt = max(coord_counter.values()) if coord_counter else 1
    heat_data = [
        [c[0], c[1], cnt / max_cnt]
        for c, cnt in coord_counter.items()
    ]
    HeatMap(
        heat_data,
        radius=18,
        blur=24,
        min_opacity=0.25,
        gradient={"0.4": "#1a237e", "0.65": "#f57f17", "1.0": "#b71c1c"},
    ).add_to(m)

    # ── Circle markers — top N ──────────────────────────────────
    top_coords = sorted(coord_counter.items(), key=lambda x: x[1], reverse=True)[:cfg.top_n]
    cluster    = MarkerCluster(name="Attack Clusters").add_to(m)

    for coord, cnt in top_coords:
        info = coord_details.get(coord, {})
        ips  = list(dict.fromkeys(info.get("ips", [])))
        popup_html = _build_popup(info, ips, cnt)
        radius = min(8 + int(cnt) // 30, 40)

        folium.CircleMarker(
            location=coord,
            radius=radius,
            color="#e74c3c",
            fill=True,
            fill_color="#e74c3c",
            fill_opacity=0.70,
            weight=1.5,
            popup=folium.Popup(popup_html, max_width=380),
            tooltip=escape(f"{info.get('city','')}, {info.get('country','')} — {cnt:,} attempts"),
        ).add_to(cluster)

    # ── Top attackers overlay table ─────────────────────────────
    top_rows = "".join(
        f"<tr>"
        f"<td style='padding:2px 8px;color:#00e5ff;font-family:Consolas,monospace;'>{escape(ip)}</td>"
        f"<td style='padding:2px 8px;text-align:right;color:#ef5350;'>{cnt:,}</td>"
        f"<td style='padding:2px 8px;color:#78909c;font-size:10px;'>"
        f"{escape(str(geo_map.get(ip, {}).get('country', '—')))}</td>"
        f"</tr>"
        for ip, cnt in ip_counts.most_common(cfg.top_n)
    )

    table_html = f"""
    <div id="oradar-panel" style="
        position:fixed; top:12px; left:12px; z-index:9999;
        background:rgba(10,10,20,0.90);
        color:#cfd8dc;
        padding:14px 16px;
        border-radius:10px;
        border:1px solid rgba(0,229,255,0.25);
        font-family:Consolas,monospace;
        font-size:12px;
        max-width:400px;
        max-height:460px;
        overflow-y:auto;
        box-shadow:0 4px 30px rgba(0,0,0,0.7);
    ">
      <div style="
          display:flex;justify-content:space-between;align-items:center;
          font-size:13px;font-weight:bold;margin-bottom:10px;
          color:#00e5ff;border-bottom:1px solid rgba(0,229,255,0.2);
          padding-bottom:8px;
      ">
        <span>🦉 {APP_NAME} {VERSION} — Top Attackers</span>
        <span style="cursor:pointer;color:#78909c;"
              onclick="this.closest('#oradar-panel').style.display='none';">✕</span>
      </div>
      <div style="font-size:10px;color:#546e7a;margin-bottom:8px;">
        Event 4625 / LogonType=10 (RDP) · owlsec.org
      </div>
      <table style="width:100%;border-collapse:collapse;">
        <thead>
          <tr style="font-size:10px;color:#546e7a;">
            <th style="text-align:left;padding:2px 8px;">IP Address</th>
            <th style="text-align:right;padding:2px 8px;">Attempts</th>
            <th style="text-align:left;padding:2px 8px;">Country</th>
          </tr>
        </thead>
        <tbody>{top_rows}</tbody>
      </table>
      <div style="margin-top:10px;font-size:10px;color:#37474f;">
        Generated: {now_iso()[:19].replace("T", " ")} UTC
      </div>
    </div>
    """
    m.get_root().html.add_child(folium.Element(table_html))

    # ── Layer control ────────────────────────────────────────────
    folium.LayerControl(collapsed=False).add_to(m)

    try:
        atomic_write_text(output_html, m.get_root().render())
    except OSError as ex:
        err(f"Failed to write HTML map: {ex}")
        return False

    return True
