from __future__ import annotations

from ipaddress import ip_address
from typing import List

from .constants import PRIVATE_NETS

def is_valid_public_ip(ip_str: str, drop_private: bool = True) -> bool:
    ip_str = (ip_str or "").strip()
    if not ip_str or ip_str in ("-", "::1", "127.0.0.1", "-", "N/A", "n/a"):
        return False
    try:
        ip_obj = ip_address(ip_str)
    except ValueError:
        return False
    if ip_obj.is_multicast or ip_obj.is_reserved:
        return False
    if drop_private:
        for net in PRIVATE_NETS:
            try:
                if ip_obj in net:
                    return False
            except Exception:
                continue
    return True

def chunk_list(items: List, size: int):
    for i in range(0, len(items), size):
        yield items[i: i + size]
