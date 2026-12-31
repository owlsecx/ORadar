from __future__ import annotations

import time
from collections import Counter
from typing import Dict, List, Optional

from .cache import cache_get, cache_set
from .colours import C
from .constants import APP_NAME, IPAPI_BATCH, VERSION
from .deps import HAVE_REQUESTS, requests
from .iputil import chunk_list
from .settings import Settings
from .ui import err, nfo, ok, progress, row, section, warn

def _make_session() -> "requests.Session":
    s = requests.Session()
    s.headers.update({"User-Agent": f"{APP_NAME}/{VERSION} (+https://owlsec.org)"})
    return s

def _post_with_retries(session, url: str, body: List, cfg: Settings):
    last_err = None
    for attempt in range(cfg.retries + 1):
        try:
            r = session.post(url, json=body, timeout=cfg.timeout)
            if r.status_code == 200:
                return r
            if r.status_code == 429:
                wait = r.headers.get("Retry-After") or r.headers.get("X-Ttl") or "60"
                retry_after = min(int(wait), 120) if wait.isdigit() else 60
                last_err = "rate limited"
                warn(f"Rate limited — waiting {retry_after}s ...")
                time.sleep(retry_after)
                continue
            last_err = f"HTTP {r.status_code}"
        except requests.exceptions.Timeout:
            last_err = "Timeout"
        except requests.exceptions.ConnectionError as e:
            last_err = f"Connection error: {e}"
        except Exception as e:
            last_err = str(e)

        if attempt < cfg.retries:
            time.sleep(min(cfg.backoff_base * (2 ** attempt), 60))

    raise RuntimeError(last_err or "Request failed after retries")

def _batch_lookup(session, ips: List[str], cfg: Settings) -> Optional[List[Dict]]:
    """The answers, or None when the service cannot be reached."""
    scheme = "https" if cfg.use_https else "http"
    fields = "status,message,country,regionName,city,lat,lon,isp,org,as,query"
    url    = f"{scheme}://ip-api.com/batch?fields={fields}"
    body   = [{"query": ip} for ip in ips]
    try:
        r    = _post_with_retries(session, url, body, cfg)
        data = r.json()
        return data if isinstance(data, list) else []
    except Exception:
        if cfg.use_https:
            # Fallback to HTTP
            try:
                url2 = url.replace("https://", "http://")
                r    = _post_with_retries(session, url2, body, cfg)
                data = r.json()
                return data if isinstance(data, list) else []
            except Exception:
                pass
        return None

def geolocate_ips(ip_counts: Counter, cache: Dict,
                  cfg: Settings) -> Dict[str, Dict]:
    if cfg.offline:
        warn("Offline mode (--no-geo): only places from the cache are used.")
        return {ip: g for ip in ip_counts if (g := cache_get(cache, ip, cfg.cache_ttl_days))}
    if not HAVE_REQUESTS:
        err("requests not installed — skipping geolocation.")
        nfo("Install:  pip install requests")
        return {}

    ips       = list(ip_counts.keys())
    results: Dict[str, Dict] = {}
    to_lookup: List[str]     = []

    for ip in ips:
        cached = cache_get(cache, ip, cfg.cache_ttl_days)
        if cached:
            results[ip] = cached
        else:
            to_lookup.append(ip)

    section("Geolocation")
    row("Cache hits", len(results),   val_color=C.GREEN)
    row("To look up", len(to_lookup), val_color=C.YELLOW)
    print()

    if not to_lookup:
        return results

    session  = _make_session()
    batches  = list(chunk_list(to_lookup, IPAPI_BATCH))
    total_b  = len(batches)

    for b_idx, batch in enumerate(batches, 1):
        data = _batch_lookup(session, batch, cfg)
        if data is None:
            print()
            warn("ip-api.com cannot be reached — the remaining addresses have no place.")
            break

        for item in data:
            try:
                if not isinstance(item, dict):
                    continue
                ip = (item.get("query") or "").strip()
                if not ip or item.get("status") != "success":
                    continue
                geo = {
                    "ip":      ip,
                    "lat":     item.get("lat"),
                    "lon":     item.get("lon"),
                    "country": item.get("country", ""),
                    "region":  item.get("regionName", ""),
                    "city":    item.get("city", ""),
                    "isp":     item.get("isp", ""),
                    "org":     item.get("org", ""),
                    "as":      item.get("as", ""),
                }
                if geo["lat"] is None or geo["lon"] is None:
                    continue
                results[ip] = geo
                cache_set(cache, ip, geo)
            except Exception:
                continue

        print(f"\r{progress(b_idx, total_b)}  ", end="", flush=True)

        if b_idx < total_b and cfg.min_delay > 0:
            time.sleep(cfg.min_delay)

    print()
    ok(f"Geolocated  {len(results)}/{len(ips)} IPs  "
       f"({len(ips) - len(results)} without a place)")
    return results
