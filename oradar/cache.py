from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, Tuple

from .constants import SCHEMA_VERSION
from .ui import now_iso

def load_cache(path: str) -> Dict:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and isinstance(data.get("items"), dict):
                return data
        except Exception:
            pass
    return {"schema_version": SCHEMA_VERSION, "updated": "", "items": {}}

def cache_get(cache: Dict, ip: str, ttl_days: int) -> Optional[Dict]:
    item = cache.get("items", {}).get(ip)
    if not isinstance(item, dict):
        return None
    ts = item.get("ts", "")
    try:
        if ts.endswith("Z"):
            ts = ts[:-1] + "+00:00"
        dt = datetime.fromisoformat(ts)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
    except Exception:
        return None
    if datetime.now(timezone.utc) - dt > timedelta(days=ttl_days):
        return None
    return item.get("geo")

def cache_set(cache: Dict, ip: str, geo: Dict) -> None:
    cache.setdefault("items", {})[ip] = {"ts": now_iso(), "geo": geo}
    cache["updated"] = now_iso()

def cache_stats(cache: Dict, ttl_days: int) -> Tuple[int, int]:
    """Returns (valid_count, expired_count)."""
    valid = expired = 0
    for ip, item in cache.get("items", {}).items():
        if cache_get(cache, ip, ttl_days) is not None:
            valid += 1
        else:
            expired += 1
    return valid, expired
