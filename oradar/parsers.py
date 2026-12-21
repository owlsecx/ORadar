from __future__ import annotations

import csv
from collections import Counter
from typing import Dict, List, Tuple

from .colours import C
from .constants import RE_EVENT_ID, RE_IP_ADDR, RE_LOGON_TYPE, RE_TIMESTAMP, RE_USERNAME, RE_WORKSTATION
from .iputil import is_valid_public_ip
from .settings import Settings
from .ui import err, nfo, row, section, warn

def parse_evtx(evtx_file: str, cfg: Settings) -> Tuple[Counter, List[Dict]]:
    """Parse EVTX — returns (ip_counts, events list with timestamps)."""
    try:
        import Evtx.Evtx as evtx_lib
    except ImportError:
        err("python-evtx not installed.")
        nfo("Install:  pip install python-evtx")
        raise SystemExit(1)

    ip_counts     = Counter()
    events: List[Dict] = []
    total_records = 0
    matched       = 0
    parse_errors  = 0

    nfo(f"Parsing EVTX: {evtx_file}")

    try:
        with evtx_lib.Evtx(evtx_file) as log:
            for record in log.records():
                try:
                    xml           = record.xml()
                    total_records += 1

                    m_eid = RE_EVENT_ID.search(xml)
                    if not m_eid or m_eid.group(1) != "4625":
                        continue
                    m_lt = RE_LOGON_TYPE.search(xml)
                    if not m_lt or m_lt.group(1) != "10":
                        continue
                    m_ip = RE_IP_ADDR.search(xml)
                    if not m_ip:
                        continue

                    ip = (m_ip.group(1) or "").strip()
                    if not is_valid_public_ip(ip, drop_private=cfg.drop_private):
                        continue

                    ip_counts[ip] += 1
                    matched       += 1

                    # Enrich event metadata
                    ts  = ""
                    m_ts = RE_TIMESTAMP.search(xml)
                    if m_ts:
                        ts = m_ts.group(1)[:19].replace("T", " ")

                    user = ""
                    m_u = RE_USERNAME.search(xml)
                    if m_u:
                        user = m_u.group(1).strip()

                    ws = ""
                    m_ws = RE_WORKSTATION.search(xml)
                    if m_ws:
                        ws = m_ws.group(1).strip()

                    events.append({"ip": ip, "ts": ts, "user": user, "workstation": ws})

                    if cfg.max_records and total_records >= cfg.max_records:
                        warn(f"Max records limit reached ({cfg.max_records}).")
                        break

                except Exception:
                    parse_errors += 1
                    if cfg.max_records and total_records >= cfg.max_records:
                        break
                    continue
    except Exception as ex:
        err(f"Failed to open EVTX file: {ex}")
        raise SystemExit(1)

    section("EVTX Parse Results")
    row("Records scanned",    total_records)
    row("Parse errors",       parse_errors,   val_color=C.ORANGE if parse_errors else C.DIM)
    row("RDP failures",       matched,        val_color=C.RED if matched else C.DIM)
    row("Unique source IPs",  len(ip_counts), val_color=C.YELLOW)

    return ip_counts, events


def parse_csv(csv_file: str, cfg: Settings) -> Tuple[Counter, List[Dict]]:
    """Parse CSV — returns (ip_counts, empty events list)."""
    ip_counts     = Counter()
    bad_rows      = 0
    total_rows    = 0

    try:
        with open(csv_file, "r", encoding="utf-8", errors="ignore") as f:
            reader = csv.DictReader(f)
            for r in reader:
                total_rows += 1
                ip = (
                    r.get("ip") or r.get("source_ip") or
                    r.get("IpAddress") or r.get("SourceIP") or ""
                ).strip()

                if not ip:
                    bad_rows += 1
                    continue

                try:
                    count = int(r.get("count") or r.get("Count") or r.get("hits") or 1)
                    count = max(count, 1)
                except (ValueError, TypeError):
                    count = 1

                if is_valid_public_ip(ip, drop_private=cfg.drop_private):
                    ip_counts[ip] += count
                else:
                    bad_rows += 1

    except Exception as ex:
        err(f"Failed to read CSV: {ex}")
        raise SystemExit(1)

    section("CSV Parse Results")
    row("Rows processed",  total_rows)
    row("Bad/private rows",bad_rows,              val_color=C.DIM)
    row("Total attempts",  sum(ip_counts.values()),val_color=C.RED)
    row("Unique IPs",      len(ip_counts),         val_color=C.YELLOW)

    return ip_counts, []
