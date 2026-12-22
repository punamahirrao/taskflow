"""Choose the default development server port for the active data profile."""

from django.conf import settings
from django.contrib.staticfiles.management.commands.runserver import Command as StaticRunserver


class Command(StaticRunserver):
    def handle(self, *args, **options):
        self.default_port = "8004" if settings.DATA_ENV == "cloud" else "8000"
        return super().handle(*args, **options)
