from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.test import override_settings


@pytest.mark.parametrize(
    ("profile", "address", "expected_port"),
    [("development", None, "8000"), ("cloud", None, "8004"), ("cloud", "8009", "8009")],
)
def test_runserver_port_follows_profile_unless_explicit(profile, address, expected_port):
    with override_settings(DATA_ENV=profile, ALLOWED_HOSTS=["localhost"]):
        with patch("dashboard.management.commands.runserver.Command.run", autospec=True) as run:
            args = [address] if address else []
            call_command("runserver", *args, use_reloader=False)
    assert run.call_args.args[0].port == expected_port
