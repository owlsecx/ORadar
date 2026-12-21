<h1 align="center">🦉 ORadar</h1>

<p align="center"><b>RDP Attack Geographic Heatmap & Threat Intel</b><br/>
EVTX / CSV · ip-api geolocation · interactive HTML heatmap · SIEM JSON · CSV</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-OForensics-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center"><a href="https://owlsec.org"><b>owlsec.org</b></a></p>

---

> ⚠️ **AUTHORISED USE ONLY.** Analyse only logs from systems you own or are
> explicitly permitted to assess. Source IPs are geolocated via ip-api.com;
> use `--no-geo` for a fully offline run.

## 📌 Overview

ORadar turns RDP brute-force logs into a map. It parses **Windows Security EVTX**
(Event 4625, LogonType 10) or a simple **CSV**, filters to **public source
IPs**, geolocates them with **ip-api.com** (no key, batched, with a local
cache), and renders an **interactive HTML heatmap** with marker clustering —
plus a **SIEM-ready JSON** report and a flat **CSV** export. It runs as an
interactive console or from the CLI, and ships an offline self-test.

## 💭 Why I built this

A wall of Event 4625 failures tells you that you're being hammered, but not the
shape of it. Pulling the source IPs, dropping the noise, geolocating them and
seeing where on the map the attempts cluster turns a log into intel in one
pass. I wanted one tool that reads the EVTX (or a CSV), geolocates with a free
batched API and a cache, and drops out an interactive heatmap plus a JSON a SIEM
can ingest.

## ✨ Features

- **Inputs** — Windows EVTX (Event 4625 / LogonType 10) or `ip,count` CSV
- **Geo** — ip-api.com batch lookups, no key, with a local cache (TTL)
- **Map** — interactive HTML heatmap, marker clusters, fullscreen, minimap, tile styles
- **Reports** — SIEM-ready JSON and flat CSV export
- **Offline** — `--no-geo` mode and an offline sandboxed self-test
- Interactive console TUI with configurable output, API and map style

## 📥 Install

```bash
git clone https://github.com/owlsecx/ORadar.git
cd ORadar
pip install .           # installs the `ORadar` command + requests/folium
# or: python3 -m oradar
```

Needs **requests** (geolocation) and **folium** (heatmap).

## 🚀 Usage

```bash
ORadar                   # interactive console
ORadar --self-test       # offline sandboxed self-test
ORadar --no-geo          # offline mode: skip all geolocation
ORadar --version
```

## 🗂️ Project layout

A Python package (`oradar/`): `deps`, `constants`, `colours`, `paths`,
`settings`, `ui`, `banner_help`, `output`, `iputil`, `cache`, `parsers`, `geo`,
`heatmap`, `report`, `summary`, `pipeline`, `prompts`, `modules`, `menu`,
`selftest`, `cli` and `entry_point`.

## 📦 Part of OwlSec Toolkit

275+ original security and privacy tools — [owlsec.org](https://owlsec.org).

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU GPL-3.0](LICENSE).
