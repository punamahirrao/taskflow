[CmdletBinding()]
param(
    [string]$Image = 'taskflow-backend:local',
    [switch]$Export,
    [string]$OutputDirectory = 'C:\MyProject\tf_docker_images'
)

$ErrorActionPreference = 'Stop'
$backendRoot = Split-Path -Parent $PSScriptRoot
$repositoryRoot = Split-Path -Parent $backendRoot
& docker build --platform linux/amd64 --tag $Image --file (Join-Path $backendRoot 'Dockerfile') $backendRoot
if ($LASTEXITCODE -ne 0) { throw 'Backend Docker build failed.' }
& (Join-Path $backendRoot '.venv\Scripts\python.exe') (Join-Path $repositoryRoot '.github\scripts\smoke_backend_image.py') $Image
if ($LASTEXITCODE -ne 0) { throw 'Backend Docker smoke check failed.' }
if ($Export) {
    New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
    $archive = Join-Path (Resolve-Path -LiteralPath $OutputDirectory).Path ('taskflow-backend-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.tar')
    if (Test-Path -LiteralPath $archive) { throw 'Image archive already exists; choose a different output directory.' }
    & docker image save --output $archive $Image
    if ($LASTEXITCODE -ne 0) { throw 'Backend image export failed.' }
    Write-Host "Backend image archive: $archive"
}
Write-Host "Local backend image ready: $Image. Nothing pushed or deployed."
