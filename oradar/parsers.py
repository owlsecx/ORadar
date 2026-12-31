from __future__ import annotations

import csv
from collections import Counter
from html import unescape
from typing import Dict, List, Tuple

from .colours import C
from .constants import RE_EVENT_ID, RE_IP_ADDR, RE_LOGON_TYPE, RE_TIMESTAMP, RE_USERNAME, RE_WORKSTATION
from .iputil import is_valid_public_ip
from .settings import Settings
from .ui import nfo, row, section, warn

def parse_evtx(evtx_file: str, cfg: Settings) -> Tuple[Counter, List[Dict]]:
    """Parse EVTX — returns (ip_counts, events list with timestamps)."""
    try:
        import Evtx.Evtx as evtx_lib
    except ImportError:
        raise ValueError("python-evtx is not installed (pip install python-evtx)")

    ip_counts     = Counter()
    events: List[Dict] = []
    total_records = 0
    matched       = 0
    parse_errors  = 0
    network_logon = 0

    nfo(f"Parsing EVTX: {evtx_file}")

    try:
        with evtx_lib.Evtx(evtx_file) as log:
            for record in log.records():
                if cfg.max_records and total_records >= cfg.max_records:
                    warn(f"Max records limit reached ({cfg.max_records}).")
                    break
                total_records += 1
                try:
                    xml = record.xml()

                    m_eid = RE_EVENT_ID.search(xml)
                    if not m_eid or m_eid.group(1) != "4625":
                        continue
                    m_lt = RE_LOGON_TYPE.search(xml)
                    if m_lt and m_lt.group(1) == "3":
                        network_logon += 1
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
                        user = unescape(m_u.group(1).strip())

                    ws = ""
                    m_ws = RE_WORKSTATION.search(xml)
                    if m_ws:
                        ws = unescape(m_ws.group(1).strip())

                    events.append({"ip": ip, "ts": ts, "user": user, "workstation": ws})

                except Exception:
                    parse_errors += 1
                    continue
    except Exception as ex:
        raise ValueError(f"not a readable EVTX file: {ex or type(ex).__name__}")

    section("EVTX Parse Results")
    row("Records scanned",    total_records)
    row("Parse errors",       parse_errors,   val_color=C.ORANGE if parse_errors else C.DIM)
    row("RDP failures",       matched,        val_color=C.RED if matched else C.DIM)
    row("Unique source IPs",  len(ip_counts), val_color=C.YELLOW)
    if network_logon:
        row("Not counted",    f"{network_logon} failed network logons (type 3)", val_color=C.ORANGE)
        nfo("Windows logs RDP with Network Level Authentication as type 3, the same as")
        nfo("failed file-share logons: the type alone cannot tell them apart.")

    return ip_counts, events


def parse_csv(csv_file: str, cfg: Settings) -> Tuple[Counter, List[Dict]]:
    """Parse CSV — returns (ip_counts, empty events list)."""
    ip_counts     = Counter()
    bad_rows      = 0
    total_rows    = 0

    try:
        with open(csv_file, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
            text = f.read()
    except OSError as ex:
        raise ValueError(f"cannot read the CSV file: {ex.strerror or ex}")
    lines = text.splitlines()
    first = next((s for s in lines if s.strip()), "")
    rows  = list(csv.reader(lines, delimiter=max(",;\t", key=first.count)))
    rows  = [[c.strip() for c in r] for r in rows if any(c.strip() for c in r)]
    if not rows:
        raise ValueError("the file is empty")

    head = [c.lower().replace(" ", "_") for c in rows[0]]
    ip_col = next((head.index(n) for n in ("ip", "source_ip", "ipaddress", "ip_address", "sourceip", "src_ip") if n in head), None)
    if ip_col is None:
        # no header: the first column with an address is the address
        ip_col = next((i for i, c in enumerate(rows[0]) if is_valid_public_ip(c, drop_private=False)), None)
        if ip_col is None:
            raise ValueError("no column with IP addresses (ip, source_ip, IpAddress, SourceIP)")
        count_col = ip_col + 1
    else:
        count_col = next((head.index(n) for n in ("count", "hits", "attempts") if n in head), None)
        rows = rows[1:]

    for r in rows:
        total_rows += 1
        ip = r[ip_col] if ip_col < len(r) else ""
        value = r[count_col] if count_col is not None and count_col < len(r) else ""
        count = max(int(value), 1) if value.isdigit() else 1
        if is_valid_public_ip(ip, drop_private=cfg.drop_private):
            ip_counts[ip] += count
        else:
            bad_rows += 1

    section("CSV Parse Results")
    row("Rows processed",  total_rows)
    row("Bad/private rows",bad_rows,              val_color=C.DIM)
    row("Total attempts",  sum(ip_counts.values()),val_color=C.RED)
    row("Unique IPs",      len(ip_counts),         val_color=C.YELLOW)

    return ip_counts, []
