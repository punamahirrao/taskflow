[CmdletBinding()]
param(
    [ValidateNotNullOrEmpty()]
    [string]$Image = 'taskflow-frontend:local',

    [ValidateNotNullOrEmpty()]
    [string]$OutputDirectory = 'C:\MyProject\tf_docker_images'
)

$ErrorActionPreference = 'Stop'

New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
$resolvedOutputDirectory = (Resolve-Path -LiteralPath $OutputDirectory).Path
$archivePath = Join-Path $resolvedOutputDirectory 'taskflow-frontend.tar'
$temporaryPath = Join-Path $resolvedOutputDirectory ".taskflow-frontend-$([guid]::NewGuid().ToString('N')).tar"
$backupPath = $null

if ((Test-Path -LiteralPath $archivePath) -and
    -not (Test-Path -LiteralPath $archivePath -PathType Leaf)) {
    throw "The archive path is not a file: $archivePath"
}

try {
    # Finish the new export before changing the previous archive.
    & docker image save --output $temporaryPath $Image
    if ($LASTEXITCODE -ne 0) {
        throw "Docker image export failed for '$Image' (exit code $LASTEXITCODE)."
    }

    if (Test-Path -LiteralPath $archivePath -PathType Leaf) {
        $timestamp = (Get-Item -LiteralPath $archivePath).LastWriteTimeUtc.ToString('yyyyMMdd-HHmmss-fff')
        $backupPath = Join-Path $resolvedOutputDirectory "taskflow-frontend-$($timestamp)Z.tar"
        if (Test-Path -LiteralPath $backupPath) {
            $backupPath = Join-Path $resolvedOutputDirectory "taskflow-frontend-$($timestamp)Z-$([guid]::NewGuid().ToString('N')).tar"
        }
        Move-Item -LiteralPath $archivePath -Destination $backupPath
    }

    try {
        Move-Item -LiteralPath $temporaryPath -Destination $archivePath
    }
    catch {
        if ($backupPath -and -not (Test-Path -LiteralPath $archivePath)) {
            Move-Item -LiteralPath $backupPath -Destination $archivePath
        }
        throw
    }

    if ($backupPath) {
        Write-Host "Previous image preserved: $backupPath"
    }
    Write-Host "Current image saved: $archivePath"
}
finally {
    if (Test-Path -LiteralPath $temporaryPath -PathType Leaf) {
        Remove-Item -LiteralPath $temporaryPath
    }
}
