"""Read-only connection check, invoked explicitly by the developer."""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connections


class Command(BaseCommand):
    help = "Check the cloud MySQL connection and confirm TLS without changing data."

    def handle(self, *args, **options):
        if settings.DATA_ENV != "cloud":
            raise CommandError("Use the cloud profile: backend/run-cloud-profile.ps1 -CheckConnection.")
        connection = connections["default"]
        if connection.vendor != "mysql":
            raise CommandError("This check requires the cloud MySQL backend.")
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT DATABASE()")
                database = cursor.fetchone()[0]
                cursor.execute("SHOW SESSION STATUS LIKE 'Ssl_cipher'")
                tls_row = cursor.fetchone()
        except Exception as exc:
            # Driver messages can contain connection details. Keep credentials private.
            raise CommandError(
                "Cloud MySQL connection failed. Check the endpoint, credentials, CA file, "
                "and network access (security group/VPN). "
                f"Error type: {type(exc).__name__}."
            ) from None
        finally:
            connection.close()
        if not database:
            raise CommandError("Connected, but no database was selected. Set CLOUD_MYSQL_DATABASE.")
        if not tls_row or not tls_row[1]:
            raise CommandError("The MySQL session is not using TLS. Check MYSQL_SSL_CA.")
        self.stdout.write(self.style.SUCCESS("Cloud MySQL connection verified; TLS is active. No data changed."))
