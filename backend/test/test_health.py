from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory

from config.health import HealthCheckMiddleware


def test_liveness_works_without_database_or_public_host():
    app = HealthCheckMiddleware(lambda request: HttpResponse("application"))
    with patch("config.health.connection") as database:
        response = app(RequestFactory().get("/healthz", HTTP_HOST="internal-probe"))
    assert response.status_code == 200
    database.cursor.assert_not_called()
    assert response.headers["Cache-Control"] == "no-store"


def test_readiness_failure_does_not_disclose_driver_details():
    app = HealthCheckMiddleware(lambda request: HttpResponse())
    with patch("config.health.connection") as database:
        database.cursor.side_effect = RuntimeError("private-password-and-host")
        response = app(RequestFactory().get("/readyz"))
    assert response.status_code == 503
    assert b"private-password-and-host" not in response.content


def test_readiness_checks_database_without_writing():
    app = HealthCheckMiddleware(lambda request: HttpResponse())
    with patch("config.health.connection") as database:
        response = app(RequestFactory().get("/readyz"))
    assert response.status_code == 200
    database.cursor.return_value.__enter__.return_value.execute.assert_called_once_with("SELECT 1")


def test_health_endpoint_rejects_writes_and_other_paths_reach_application():
    app = HealthCheckMiddleware(lambda request: HttpResponse("application"))
    assert app(RequestFactory().post("/healthz")).status_code == 405
    assert app(RequestFactory().get("/accounts/google/")).content == b"application"
