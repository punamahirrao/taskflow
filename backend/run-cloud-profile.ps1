param([switch]$CheckConnection)

$ErrorActionPreference = "Stop"
$env:TASKFLOW_DATA_ENV = "cloud"
$env:DJANGO_SETTINGS_MODULE = "config.settings.cloud"
# This profile runs on the developer machine against the configured cloud DB.
$env:ALLOWED_HOSTS = "localhost,127.0.0.1"
$env:CORS_ALLOWED_ORIGINS = "http://localhost:5174,http://127.0.0.1:5174"
$env:CSRF_TRUSTED_ORIGINS = "http://localhost:5174,http://127.0.0.1:5174"
$env:SECURE_SSL_REDIRECT = "false"
$env:SECURE_HSTS_SECONDS = "0"
$env:TASKFLOW_TRUST_HTTPS_PROXY = "false"
if ($CheckConnection) {
    & "$PSScriptRoot\.venv\Scripts\python.exe" "$PSScriptRoot\manage.py" check_cloud_database
    exit $LASTEXITCODE
}
Write-Host "Cloud API: http://127.0.0.1:8004 (database settings from backend/.env.cloud)"
& "$PSScriptRoot\.venv\Scripts\python.exe" "$PSScriptRoot\manage.py" runserver 127.0.0.1:8004
exit $LASTEXITCODE
