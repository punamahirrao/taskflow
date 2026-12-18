"""AWS deployment profile using the configured managed SQL database."""

import os

os.environ["TASKFLOW_DATA_ENV"] = "cloud"

from django.core.exceptions import ImproperlyConfigured

from .production import *  # noqa: F403

SECRET_KEY = os.environ.get("CLOUD_SECRET_KEY", "").strip()
if not SECRET_KEY:
    raise ImproperlyConfigured(
        "Set CLOUD_SECRET_KEY in the environment or backend/.env.cloud."
    )

if os.environ.get("TASKFLOW_TRUST_HTTPS_PROXY") == "true":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

if DATABASES["default"]["ENGINE"] not in {  # noqa: F405
    "django.db.backends.mysql",
    "django.db.backends.postgresql",
}:
    raise ImproperlyConfigured(
        "CLOUD_DATABASE_URL must use a MySQL or PostgreSQL database URL."
    )

if DATABASES["default"]["ENGINE"] == "django.db.backends.mysql":  # noqa: F405
    mysql_ssl_ca = os.environ.get("MYSQL_SSL_CA", "").strip()
    if not mysql_ssl_ca:
        raise ImproperlyConfigured(
            "Set MYSQL_SSL_CA to the AWS RDS CA bundle when using cloud MySQL."
        )
    DATABASES["default"].setdefault("OPTIONS", {})["ssl"] = {  # noqa: F405
        "ca": mysql_ssl_ca
    }
    DATABASES["default"]["OPTIONS"]["ssl_mode"] = "VERIFY_IDENTITY"  # noqa: F405
