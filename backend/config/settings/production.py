"""Hardened production settings; all deployment secrets come from environment."""

import os

from .base import *  # noqa: F403

DEBUG = False
MIDDLEWARE = list(MIDDLEWARE)  # noqa: F405
MIDDLEWARE.insert(
    MIDDLEWARE.index("django.middleware.security.SecurityMiddleware") + 1,
    "whitenoise.middleware.WhiteNoiseMiddleware",
)
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
SECRET_KEY = os.environ.get(f"{DATA_ENV.upper()}_SECRET_KEY") or os.environ.get(  # noqa: F405
    "SECRET_KEY", ""
)
ALLOWED_HOSTS = [
    host.strip() for host in os.environ["ALLOWED_HOSTS"].split(",") if host.strip()
]
if not SECRET_KEY.strip():
    raise RuntimeError("SECRET_KEY must not be empty in production.")
if not ALLOWED_HOSTS:
    raise RuntimeError(
        "ALLOWED_HOSTS must contain at least one hostname in production."
    )
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL must be configured for production.")
if DATABASES["default"]["ENGINE"] not in {  # noqa: F405
    "django.db.backends.mysql",
    "django.db.backends.postgresql",
}:
    raise RuntimeError("Production requires a MySQL or PostgreSQL database.")

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",")
    if origin.strip()
]
SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "true").lower() == "true"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", "31536000"))
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
