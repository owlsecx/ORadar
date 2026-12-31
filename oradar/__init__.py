# ORadar — RDP Attack Geographic Heatmap & Threat Intel
# Parses Windows RDP brute-force events (EVTX Event 4625 LogonType=10) or CSV,
# geolocates the public source IPs via ip-api.com, and renders an interactive
# HTML heatmap plus SIEM-ready JSON and CSV exports. Offline-capable with a
# geolocation cache.

__version__ = "2.0.0"
__author__  = "khaled.s.haddad"
__website__ = "owlsec.org"
__license__ = "GPL-3.0"
