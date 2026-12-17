$ErrorActionPreference = "Stop"
$env:TASKFLOW_DATA_ENV = "development"
$env:DJANGO_SETTINGS_MODULE = "config.settings.local_sqlite"
& "$PSScriptRoot\.venv\Scripts\python.exe" "$PSScriptRoot\manage.py" runserver 127.0.0.1:8000
