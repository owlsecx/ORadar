from __future__ import annotations

import logging

from .constants import APP_NAME
from .paths import abs_path, base_dir, cache_path

class Settings:
    def __init__(self):
        self.drop_private:   bool  = True
        self.cache_ttl_days: int   = 30
        self.timeout:        float = 10.0
        self.retries:        int   = 3
        self.backoff_base:   float = 1.0
        self.min_delay:      float = 1.4
        self.use_https:      bool  = False
        self.max_records:    int   = 0
        self.top_n:          int   = 25
        self.map_tiles:      str   = "dark"
        # Output paths — chosen by user at runtime
        self.output_dir:     str   = base_dir()
        self.output_html:    str   = abs_path("oradar_map.html")
        self.report_json:    str   = abs_path("oradar_report.json")
        self.report_csv:     str   = abs_path("oradar_report.csv")
        self.report_html:    str   = abs_path("oradar_report.html")
        self.cache_json:     str   = cache_path()
        self.offline:        bool  = False      # --no-geo

_SETTINGS = Settings()

# ════════════════════════════════════════════════════════════════════════════
#  LOGGING
# ════════════════════════════════════════════════════════════════════════════

logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
)
log = logging.getLogger(APP_NAME)
