"""Local development profile pinned to TaskFlow's SQLite database."""

import os

os.environ["TASKFLOW_DATA_ENV"] = "development"

from .development import *  # noqa: F403

DATABASES = {  # noqa: F405
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",  # noqa: F405
        "OPTIONS": {"timeout": 20},
    }
}
