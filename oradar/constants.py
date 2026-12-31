from __future__ import annotations

import re
from ipaddress import ip_network

APP_NAME       = "ORadar"
VERSION        = "2.0.0"
SCHEMA_VERSION = 1
IPAPI_BATCH    = 100

PRIVATE_NETS = [
    ip_network("10.0.0.0/8"),     ip_network("172.16.0.0/12"),
    ip_network("192.168.0.0/16"), ip_network("127.0.0.0/8"),
    ip_network("169.254.0.0/16"), ip_network("100.64.0.0/10"),
    ip_network("::1/128"),        ip_network("fc00::/7"),
    ip_network("fe80::/10"),      ip_network("0.0.0.0/8"),
    ip_network("240.0.0.0/4"),    ip_network("224.0.0.0/4"),
]

RE_EVENT_ID   = re.compile(r"<EventID[^>]*>(\d+)</EventID>")
RE_LOGON_TYPE = re.compile(r"<Data Name=['\"]LogonType['\"]>(\d+)</Data>")
RE_IP_ADDR    = re.compile(r"<Data Name=['\"]IpAddress['\"]>(.*?)</Data>")
RE_TIMESTAMP  = re.compile(r"SystemTime=['\"]([^'\"]+)['\"]")
RE_USERNAME   = re.compile(r"<Data Name=['\"]TargetUserName['\"]>(.*?)</Data>")
RE_WORKSTATION= re.compile(r"<Data Name=['\"]WorkstationName['\"]>(.*?)</Data>")
