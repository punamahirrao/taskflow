"""Minimal probes before HTTPS redirects and Host validation; no private data."""

from django.db import connection
from django.http import HttpResponseNotAllowed, JsonResponse


class HealthCheckMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path not in {"/healthz", "/readyz"}:
            return self.get_response(request)
        if request.method not in {"GET", "HEAD"}:
            return HttpResponseNotAllowed(["GET", "HEAD"])
        if request.path == "/readyz":
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT 1")
                    cursor.fetchone()
            except Exception:
                return JsonResponse({"status": "unavailable"}, status=503)
        response = JsonResponse({"status": "ok"})
        response["Cache-Control"] = "no-store"
        return response
