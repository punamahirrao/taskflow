"""Exercise the production image locally with dummy credentials, never RDS."""

import json
from pathlib import Path
import secrets
import subprocess
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True).strip()


def request(base, path, data=None):
    req = Request(base + path, data=data, headers={
        "Origin": "http://localhost:5174", "Content-Type": "application/json",
    })
    try:
        response = urlopen(req, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        return response.status, response.read(), response.headers


def smoke(image):
    name = "taskflow-backend-smoke-" + secrets.token_hex(5)
    environment = {
        "CLOUD_SECRET_KEY": secrets.token_urlsafe(48),
        "CLOUD_DATABASE_URL": "mysql://smoke:dummy@127.0.0.1:9/smoke",
        "ALLOWED_HOSTS": "localhost,127.0.0.1",
        "GOOGLE_CLIENT_ID": "smoke-only",
        "CORS_ALLOWED_ORIGINS": "http://localhost:5174",
        "SECURE_SSL_REDIRECT": "false",
        "SECURE_HSTS_SECONDS": "0",
        "WEB_CONCURRENCY": "1",
    }
    args = ["run", "--detach", "--name", name, "--publish", "127.0.0.1::8004"]
    for key, value in environment.items():
        args += ["--env", f"{key}={value}"]
    try:
        docker(*args, image)
        ports = json.loads(docker("inspect", "--format", "{{json .NetworkSettings.Ports}}", name))
        base = "http://127.0.0.1:" + ports["8004/tcp"][0]["HostPort"]
        for attempt in range(30):
            try:
                if request(base, "/healthz")[0] == 200:
                    break
            except (URLError, TimeoutError, ConnectionError):
                pass
            if attempt == 29:
                raise RuntimeError("Backend did not start in time")
            time.sleep(1)

        code, body, _ = request(base, "/healthz")
        if code != 200 or json.loads(body) != {"status": "ok"}:
            raise RuntimeError("Liveness endpoint failed")
        code, body, headers = request(base, "/accounts/google/", b"{}")
        if code != 400 or "credential" not in json.loads(body):
            raise RuntimeError("Google endpoint did not validate the request")
        if headers.get("Access-Control-Allow-Origin") != "http://localhost:5174":
            raise RuntimeError("CORS response did not allow the configured frontend")
        code, body, _ = request(base, "/static/admin/css/base.css")
        if code != 200 or not body:
            raise RuntimeError("Collected Django static files are unavailable")
        if request(base, "/readyz")[0] != 503:
            raise RuntimeError("Readiness must fail for the intentionally unavailable dummy database")
        docker("exec", name, "python", "/app/docker/healthcheck.py")
        inspection = """
import os
from pathlib import Path
assert os.getuid() != 0, 'Image must run as non-root'
root = Path('/app')
bad = [str(p.relative_to(root)) for p in root.rglob('*')
       if p.is_file() and (p.name.startswith('.env') or '.sqlite' in p.name
                          or p.name.endswith(('.db', '.key', '.tar')))]
assert not bad, 'Local/private files found in image: ' + ', '.join(bad)
assert not (root / 'backups').exists()
assert not (root / '.venv').exists()
assert (root / 'certs/global-bundle.pem').is_file()
"""
        docker("exec", name, "python", "-c", inspection)
        print("Backend image passed: health, API, CORS, static files, readiness failure, non-root, and private-file exclusion.")
        print("Only dummy database credentials were used; no AWS database connection was attempted.")
    except Exception:
        try:
            print(docker("logs", name), file=sys.stderr)
        except subprocess.CalledProcessError:
            pass
        raise
    finally:
        subprocess.run(["docker", "rm", "--force", name], check=False, capture_output=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python smoke_backend_image.py IMAGE_TAG")
    smoke(sys.argv[1])
