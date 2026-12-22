"""Static collection only. Never use these settings to run the application."""

from .base import *  # noqa: F403

DATABASES = {"default": {"ENGINE": "django.db.backends.dummy"}}
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
