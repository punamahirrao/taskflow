"""Local development profile backed by MySQL."""

import os

os.environ["TASKFLOW_DATA_ENV"] = "local_mysql"

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F403

DEBUG = True

if not DATABASE_URL:
    raise ImproperlyConfigured(
        "Set LOCAL_MYSQL_DATABASE_URL in backend/.env.local_mysql."
    )
if DATABASES["default"]["ENGINE"] != "django.db.backends.mysql":  # noqa: F405
    raise ImproperlyConfigured("LOCAL_MYSQL_DATABASE_URL must use the mysql:// scheme.")
