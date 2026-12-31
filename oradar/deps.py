from __future__ import annotations

# ── Optional dependencies ────────────────────────────────────────────────────
try:
    import requests
    HAVE_REQUESTS = True
except ImportError:
    HAVE_REQUESTS = False
    requests = None

try:
    import folium
    from folium.plugins import HeatMap, MarkerCluster, Fullscreen, MiniMap
    HAVE_FOLIUM = True
except ImportError:
    HAVE_FOLIUM = False
    folium = None
    HeatMap = MarkerCluster = Fullscreen = MiniMap = None
