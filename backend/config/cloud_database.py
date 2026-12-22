"""Build cloud connection configuration without exposing credentials in messages."""

from collections.abc import Mapping
from urllib.parse import quote

from django.core.exceptions import ImproperlyConfigured


def cloud_database_url(env: Mapping[str, str]) -> str:
    """Accept an existing URL or separate MySQL fields with an unencoded password."""
    explicit_url = env.get("CLOUD_DATABASE_URL", "").strip()
    if explicit_url:
        return explicit_url

    fields = ("CLOUD_MYSQL_HOST", "CLOUD_MYSQL_DATABASE", "CLOUD_MYSQL_USER", "CLOUD_MYSQL_PASSWORD")
    missing = [field for field in fields if not env.get(field, "").strip()]
    if missing:
        raise ImproperlyConfigured(
            "Configure backend/.env.cloud: set CLOUD_DATABASE_URL or fill "
            + ", ".join(missing)
            + "."
        )

    host = env["CLOUD_MYSQL_HOST"].strip()
    if any(char in host for char in "/:@?#") or any(char.isspace() for char in host):
        raise ImproperlyConfigured(
            "CLOUD_MYSQL_HOST must be the database hostname without a scheme, port, or path."
        )
    try:
        port = int(env.get("CLOUD_MYSQL_PORT", "3306").strip() or "3306")
    except ValueError:
        raise ImproperlyConfigured("CLOUD_MYSQL_PORT must be a number from 1 to 65535.") from None
    if not 1 <= port <= 65535:
        raise ImproperlyConfigured("CLOUD_MYSQL_PORT must be a number from 1 to 65535.")

    user = quote(env["CLOUD_MYSQL_USER"].strip(), safe="")
    password = quote(env["CLOUD_MYSQL_PASSWORD"], safe="")
    database = quote(env["CLOUD_MYSQL_DATABASE"].strip(), safe="")
    return f"mysql://{user}:{password}@{host}:{port}/{database}"
