param(
    [string]$Python,
    [switch]$Force
)
$ErrorActionPreference = 'Stop'
# One-time setup: a private virtual environment in runtime\venv with the server's Python packages.
# Needs network once (pip). Nothing is installed system-wide and no system setting is touched.
$root = $PSScriptRoot
$venv = Join-Path $root 'runtime/venv'
$venvPy = Join-Path $venv 'Scripts/python.exe'

if ($Force -and (Test-Path -LiteralPath (Join-Path $root 'runtime'))) {
    Remove-Item -LiteralPath (Join-Path $root 'runtime') -Recurse -Force
}

if (!(Test-Path -LiteralPath $venvPy -PathType Leaf)) {
    $base = if ($Python) { $Python } else { (Get-Command python -ErrorAction SilentlyContinue).Source }
    if (-not $base) { throw 'Python 3.12 or newer was not found. Install it from python.org (or winget: Python.Python.3.12) and run this again.' }
    & $base -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 1)"
    if ($LASTEXITCODE -ne 0) { throw "$base is older than Python 3.12." }
    Write-Host "creating $venv"
    & $base -m venv $venv
    if ($LASTEXITCODE -ne 0) { throw "python -m venv failed for $base" }
}

Write-Host 'installing requirements.txt into the private environment'
& $venvPy -m pip install --disable-pip-version-check --upgrade pip
if ($LASTEXITCODE -ne 0) { throw 'pip upgrade failed (no network?)' }
& $venvPy -m pip install --disable-pip-version-check -r (Join-Path $root 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'pip install failed' }

& $venvPy -c "import numpy, jinja2, regex, yaml, tqdm, PIL, pypdf, psutil; print('python packages ok')"
if ($LASTEXITCODE -ne 0) { throw 'the installed packages do not import' }
Write-Host ''
Write-Host 'ready: run .\start.ps1'
