from io import StringIO
from unittest.mock import MagicMock, patch

import dj_database_url
import pytest
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command
from django.core.management.base import CommandError

from config.cloud_database import cloud_database_url


def mysql_env(**changes):
    return {
        "CLOUD_MYSQL_HOST": "rds.example.test",
        "CLOUD_MYSQL_DATABASE": "taskflow",
        "CLOUD_MYSQL_USER": "taskflow",
        "CLOUD_MYSQL_PASSWORD": "dummy@pass:/?#% with spaces",
        **changes,
    }


def test_separate_fields_round_trip_special_password_characters():
    env = mysql_env()
    config = dj_database_url.parse(cloud_database_url(env))
    assert config["ENGINE"] == "django.db.backends.mysql"
    assert config["PASSWORD"] == env["CLOUD_MYSQL_PASSWORD"]
    assert config["HOST"] == "rds.example.test"
    assert config["PORT"] == 3306
    assert config["NAME"] == "taskflow"


def test_existing_url_takes_precedence():
    url = "mysql://user:example@rds.example.test:3306/taskflow"
    assert cloud_database_url({"CLOUD_DATABASE_URL": url}) == url


@pytest.mark.parametrize("port", ["not-a-number", "0", "65536"])
def test_invalid_port_fails_without_exposing_password(port):
    env = mysql_env(CLOUD_MYSQL_PORT=port)
    with pytest.raises(ImproperlyConfigured) as error:
        cloud_database_url(env)
    assert "CLOUD_MYSQL_PORT" in str(error.value)
    assert env["CLOUD_MYSQL_PASSWORD"] not in str(error.value)


def test_partial_configuration_reports_missing_field_names():
    with pytest.raises(ImproperlyConfigured, match="CLOUD_MYSQL_PASSWORD"):
        cloud_database_url(mysql_env(CLOUD_MYSQL_PASSWORD=""))


def test_endpoint_is_a_hostname_without_url_parts():
    with pytest.raises(ImproperlyConfigured, match="hostname"):
        cloud_database_url(mysql_env(CLOUD_MYSQL_HOST="mysql://rds.example.test:3306"))


def test_connection_check_refuses_local_sqlite(settings):
    settings.DATA_ENV = "development"
    with pytest.raises(CommandError, match="cloud profile"):
        call_command("check_cloud_database")


def fake_cloud_check(settings, rows):
    settings.DATA_ENV = "cloud"
    connection = MagicMock(vendor="mysql")
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.side_effect = rows
    return connection, cursor


def test_read_only_check_confirms_tls_and_closes_connection(settings):
    connection, cursor = fake_cloud_check(settings, [("taskflow",), ("Ssl_cipher", "TLS_AES_256_GCM_SHA384")])
    output = StringIO()
    with patch("dashboard.management.commands.check_cloud_database.connections", {"default": connection}):
        call_command("check_cloud_database", stdout=output)
    assert "TLS is active" in output.getvalue()
    assert [call.args[0] for call in cursor.execute.call_args_list] == [
        "SELECT DATABASE()", "SHOW SESSION STATUS LIKE 'Ssl_cipher'"
    ]
    connection.close.assert_called_once()


def test_connection_check_rejects_unencrypted_session(settings):
    connection, _ = fake_cloud_check(settings, [("taskflow",), ("Ssl_cipher", "")])
    with patch("dashboard.management.commands.check_cloud_database.connections", {"default": connection}):
        with pytest.raises(CommandError, match="not using TLS"):
            call_command("check_cloud_database")


def test_driver_error_does_not_disclose_credentials(settings):
    connection, _ = fake_cloud_check(settings, [])
    connection.cursor.side_effect = RuntimeError("dummy-password-must-not-be-printed")
    with patch("dashboard.management.commands.check_cloud_database.connections", {"default": connection}):
        with pytest.raises(CommandError) as error:
            call_command("check_cloud_database")
    assert "dummy-password-must-not-be-printed" not in str(error.value)
    connection.close.assert_called_once()
