"""Container settings. Runtime secrets are supplied by ECS, never baked in."""

import os

bind = "0.0.0.0:8004"
workers = int(os.environ.get("WEB_CONCURRENCY", "2"))
timeout = 60
graceful_timeout = 30
keepalive = 5
accesslog = "-"
errorlog = "-"
# Do not log query strings, cookies, or Authorization headers.
access_log_format = '%(h)s %(m)s %(U)s %(s)s %(L)s'
capture_output = True
