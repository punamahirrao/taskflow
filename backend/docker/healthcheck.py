"""Probe this container only. /readyz additionally checks the configured DB."""

import sys
from urllib.request import urlopen

path = sys.argv[1] if len(sys.argv) > 1 else "/healthz"
if path not in {"/healthz", "/readyz"}:
    raise SystemExit("Unsupported health-check path")
try:
    with urlopen(f"http://127.0.0.1:8004{path}", timeout=5) as response:
        raise SystemExit(0 if response.status == 200 else 1)
except Exception:
    raise SystemExit(1)
