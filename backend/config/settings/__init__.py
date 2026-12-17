"""Backward-compatible development entry point for config.settings."""

import os

# Importing the package for an explicit profile must not initialize base settings.
if os.environ.get("DJANGO_SETTINGS_MODULE") in (None, __name__):
    from .development import *  # noqa: F403
