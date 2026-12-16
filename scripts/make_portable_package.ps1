<#
.SYNOPSIS
    Build a portable zip of the Student Performance project WITHOUT the .venv folder.

.DESCRIPTION
    Copies the project to a temporary staging folder (excluding .venv, caches and local tool settings),
    zips it, and writes the zip NEXT TO the project folder (never inside it). The project itself is only
    read, never changed. On the target computer: unzip, then run scripts\setup_env.bat.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\make_portable_package.ps1
    powershell -ExecutionPolicy Bypass -File scripts\make_portable_package.ps1 -OutputDir D:\Backups
#>
param(
    [string]$OutputDir = ""
)
$ErrorActionPreference = "Stop"

$project = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
if (-not $OutputDir) { $OutputDir = Split-Path $project -Parent }
$stamp = Get-Date -Format "yyyyMMdd_HHmm"
$name = "StudentPerformance_portable_$stamp"
$zip = Join-Path $OutputDir "$name.zip"
$staging = Join-Path ([IO.Path]::GetTempPath()) $name

Write-Host "Project : $project"
Write-Host "Zip     : $zip"

# Excluded: the virtual environment (recreate with scripts\setup_env.bat), caches, local tool settings.
$excludeDirs = @(".venv", "__pycache__", ".ipynb_checkpoints", ".claude", "dist")
if (Test-Path $staging) { Remove-Item $staging -Recurse -Force }
$rc = robocopy $project (Join-Path $staging "Student Performance") /E /XD $excludeDirs /XF *.pyc /NFL /NDL /NJH /NJS /NP
if ($LASTEXITCODE -ge 8) { throw "Copy to the staging folder failed (robocopy exit code $LASTEXITCODE)." }

Compress-Archive -Path (Join-Path $staging "Student Performance") -DestinationPath $zip -Force
$count = (Get-ChildItem $staging -Recurse -File).Count
Remove-Item $staging -Recurse -Force

$sizeMB = [math]::Round((Get-Item $zip).Length / 1MB, 1)
Write-Host "Done    : $count files, $sizeMB MB (no .venv)."
Write-Host "On the other computer: unzip, install Python 3.12, then run scripts\setup_env.bat."
