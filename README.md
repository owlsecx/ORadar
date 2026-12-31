<h1 align="center">🦉 ORadar</h1>

<p align="center"><b>RDP Attack Geographic Heatmap &amp; Threat Intel</b><br/>
EVTX / CSV · ip-api geolocation · interactive HTML heatmap · SIEM JSON · CSV</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-OForensics-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/ORadar/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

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
- **Map** — interactive HTML heatmap, marker clusters, fullscreen, minimap, five map styles without a key
- **Reports** — SIEM-ready JSON, CSV and a self-contained HTML page with every address (opens offline)
- **Offline** — `--no-geo` mode and an offline sandboxed self-test
- Interactive console TUI with configurable output, API and map style

## ⚙️ Requirements

- **OS:** Linux (Debian / Owl OS / Ubuntu / Kali / Arch)
- **Python:** 3.8+
- **Python packages:** `requests`, `folium`, `python-evtx`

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
`heatmap`, `report`, `page`, `htmlkit`, `interrupt`, `summary`, `pipeline`, `prompts`, `modules`, `menu`,
`selftest`, `cli` and `entry_point`.

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/ORadar/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
