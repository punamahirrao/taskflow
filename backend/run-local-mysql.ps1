$ErrorActionPreference = "Stop"
$env:TASKFLOW_DATA_ENV = "local_mysql"
$env:DJANGO_SETTINGS_MODULE = "config.settings.local_mysql"
& "$PSScriptRoot\.venv\Scripts\python.exe" "$PSScriptRoot\manage.py" runserver 127.0.0.1:8003
exit $LASTEXITCODE
