"""Import settings in isolated processes without loading private local env files."""

import os
from pathlib import Path
import subprocess
import sys

import pytest


def load_profile(profile, database_url, secret_name="SECRET_KEY", extra_env=None):
    env = {
        key: value
        for key, value in os.environ.items()
        if not any(token in key for token in ("SECRET", "DATABASE", "DJANGO", "TASKFLOW", "CLOUD_", "MYSQL_"))
    }
    env.update(
        DJANGO_SETTINGS_MODULE=f"config.settings.{profile}",
        ALLOWED_HOSTS="api.example.test",
    )
    env[secret_name] = "isolated-profile-test-key"
    if database_url:
        env["CLOUD_DATABASE_URL" if profile == "cloud" else "DATABASE_URL"] = database_url
    env.update(extra_env or {})
    code = (
        "import dotenv; dotenv.load_dotenv = lambda *a, **k: None; "
        "import importlib, os; "
        "s = importlib.import_module(os.environ['DJANGO_SETTINGS_MODULE']); "
        "print(s.DATABASES['default']['ENGINE']); "
        f"assert s.SECRET_KEY == os.environ[{secret_name!r}]"
    )
    return subprocess.run(
        [sys.executable, "-B", "-c", code],
        cwd=Path(__file__).resolve().parents[1],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("url", ["", "sqlite:///:memory:"])
def test_production_refuses_missing_or_sqlite_database(url):
    result = load_profile("production", url)
    assert result.returncode != 0
    assert "must be configured" in result.stderr or "requires a MySQL or PostgreSQL" in result.stderr


@pytest.mark.parametrize("scheme,engine", [("postgresql", "postgresql"), ("mysql", "mysql")])
def test_production_accepts_managed_sql(scheme, engine):
    result = load_profile("production", f"{scheme}://user:example@localhost/taskflow")
    assert result.returncode == 0, result.stderr
    assert f"django.db.backends.{engine}" in result.stdout


def test_cloud_uses_dedicated_key_without_requiring_generic_secret_key():
    result = load_profile("cloud", "postgresql://user:example@localhost/taskflow", "CLOUD_SECRET_KEY")
    assert result.returncode == 0, result.stderr
    assert "django.db.backends.postgresql" in result.stdout


def test_cloud_mysql_uses_separate_fields_and_local_ca_file(tmp_path):
    ca = tmp_path / "rds-ca.pem"
    ca.write_text("dummy certificate fixture; no real TLS connection is made")
    result = load_profile("cloud", "", "CLOUD_SECRET_KEY", {
        "CLOUD_MYSQL_HOST": "rds.example.test",
        "CLOUD_MYSQL_DATABASE": "taskflow",
        "CLOUD_MYSQL_USER": "taskflow",
        "CLOUD_MYSQL_PASSWORD": "dummy@password:#with-special-characters",
        "MYSQL_SSL_CA": str(ca),
    })
    assert result.returncode == 0, result.stderr
    assert "django.db.backends.mysql" in result.stdout


@pytest.mark.parametrize("ca", ["", "nonexistent/rds-ca.pem"])
def test_cloud_mysql_rejects_missing_ca_file(ca):
    result = load_profile(
        "cloud", "mysql://user:example@rds.example.test/taskflow", "CLOUD_SECRET_KEY",
        {"MYSQL_SSL_CA": ca},
    )
    assert result.returncode != 0
    assert "MYSQL_SSL_CA" in result.stderr
