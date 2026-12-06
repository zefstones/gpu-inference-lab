param(
    [string]$Model,
    [int]$Port = 18246,
    [string]$Python,
    [string]$CudaBin,
    [int]$RamStopMib = 3072,
    [int]$GpuTempC = 80,
    [switch]$NoGuard,
    [switch]$Check
)
$ErrorActionPreference = 'Stop'
# Start the Qwen4 engine from this folder. One physical pack, seven profiles, one server on 127.0.0.1.
#   .\start.ps1                       pack from models\ (or -Model / $env:QWEN4_PACK), port 18246
#   .\start.ps1 -Model D:\Qwen4\Qwen4-35B-A3B-UD-Q4_K_XL-v3.basalt -Port 18246
#   .\start.ps1 -Check                print the guard's view of the machine and exit
# The engine is started under guard.py: free RAM, commit charge and GPU temperature are watched, and the engine is
# stopped instead of letting Windows thrash. Ctrl+C stops it.
$root = $PSScriptRoot

function Find-Python {
    $candidates = @()
    if ($Python) { $candidates += $Python }
    $candidates += (Join-Path $root 'runtime/venv/Scripts/python.exe')
    $onPath = Get-Command python -ErrorAction SilentlyContinue
    if ($onPath) { $candidates += $onPath.Source }
    foreach ($candidate in $candidates) {
        if ($candidate -and (Test-Path -LiteralPath $candidate -PathType Leaf)) { return (Resolve-Path -LiteralPath $candidate).Path }
    }
    throw "Python not found. Install Python 3.12 or newer, or run .\setup.ps1 once (see DEPENDENCIES.md)."
}

$py = Find-Python
& $py -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 12) else 1)"
if ($LASTEXITCODE -ne 0) { throw "Python 3.12 or newer is required; $py is older." }
& $py -c "import numpy, jinja2, regex, yaml, tqdm, PIL, pypdf, psutil"
if ($LASTEXITCODE -ne 0) { throw "Python packages are missing for $py. Run .\setup.ps1 once (it needs network)." }

if ($Check) {
    & $py -B (Join-Path $root 'guard.py') --ram-stop-mib $RamStopMib --gpu-temp-c $GpuTempC --check
    exit $LASTEXITCODE
}

$engine = Join-Path $root 'bin/basalt.exe'
if (!(Test-Path -LiteralPath $engine -PathType Leaf)) { throw "bin\basalt.exe is missing; the archive was not extracted whole." }

# CUDA's cuBLAS is loaded from the driver-side toolkit; add it for this process only, never to the system PATH.
if (-not $CudaBin) {
    $cudaRoot = 'C:/Program Files/NVIDIA GPU Computing Toolkit/CUDA'
    if (Test-Path -LiteralPath $cudaRoot) {
        $found = Get-ChildItem -LiteralPath $cudaRoot -Directory -Filter 'v13*' | Sort-Object Name -Descending | Select-Object -First 1
        if ($found) { $CudaBin = Join-Path $found.FullName 'bin' }
    }
}
if ($CudaBin) {
    if (!(Test-Path -LiteralPath (Join-Path $CudaBin 'cublas64_13.dll'))) {
        throw "cublas64_13.dll was not found in $CudaBin. Install CUDA 13.0 or pass -CudaBin (see DEPENDENCIES.md)."
    }
    $env:PATH = $CudaBin + [IO.Path]::PathSeparator + $env:PATH
} else {
    Write-Warning 'CUDA 13 was not found under Program Files; the engine needs cublas64_13.dll. See DEPENDENCIES.md.'
}

# The pack: -Model, then $env:QWEN4_PACK, then the first .basalt in models\.
if (-not $Model) { $Model = $env:QWEN4_PACK }
if (-not $Model) {
    $folder = Join-Path $root 'models'
    if (Test-Path -LiteralPath $folder) {
        $first = Get-ChildItem -LiteralPath $folder -Filter '*.basalt' -File | Sort-Object Name | Select-Object -First 1
        if ($first) { $Model = $first.FullName }
    }
}
if (-not $Model) { throw "No model pack. Download it from Hugging Face into models\, or pass -Model <path to .basalt>." }
$pack = (Resolve-Path -LiteralPath $Model).Path
$size = (Get-Item -LiteralPath $pack).Length
if ($size -lt 30GB) { Write-Warning ("pack is {0:N0} bytes; the published one is 38 071 502 743 bytes" -f $size) }

# The config is a template: the pack path, the port and this folder's absolute paths are filled in here.
$runtime = Join-Path $root 'runtime'
New-Item -ItemType Directory -Path $runtime -Force | Out-Null
$cfg = Get-Content -Raw -LiteralPath (Join-Path $root 'router.json') | ConvertFrom-Json
$cfg.server.port = $Port
$absolute = { param($value) if ($value -and -not [IO.Path]::IsPathRooted($value)) { Join-Path $root $value } else { $value } }
$cfg.engine.'expert-profile' = & $absolute $cfg.engine.'expert-profile'

# The server identifies a model by its file name, so seven profiles need seven names for one pack. Hardlinks keep it
# one file on disk (NTFS, same volume as runtime\). No copy of 38 GB is ever made.
$links = Join-Path $runtime 'models'
New-Item -ItemType Directory -Path $links -Force | Out-Null
foreach ($entry in $cfg.models) {
    $link = Join-Path $links ($entry.alias + '.basalt')
    if (Test-Path -LiteralPath $link) { Remove-Item -LiteralPath $link -Force }
    try {
        New-Item -ItemType HardLink -Path $link -Target $pack -ErrorAction Stop | Out-Null
    } catch {
        throw "Cannot hardlink $pack into runtime\models ($($_.Exception.Message)). Keep the pack on the same drive as this folder, or put it in models\ here."
    }
    $entry.model = $link
    $profile = $entry.PSObject.Properties['expert-profile']
    if ($profile) { $profile.Value = & $absolute $profile.Value }
    $cache = $entry.PSObject.Properties['conversation-cache-dir']
    if ($cache) {
        $cache.Value = & $absolute $cache.Value
        New-Item -ItemType Directory -Path $cache.Value -Force | Out-Null
    }
}
$config = Join-Path $runtime 'router.active.json'
# No BOM: the server reads this file as plain UTF-8 JSON, and Windows PowerShell's utf8 encoding adds one.
[IO.File]::WriteAllText($config, ($cfg | ConvertTo-Json -Depth 12), (New-Object System.Text.UTF8Encoding($false)))

Write-Host ''
Write-Host "engine   $engine"
Write-Host "pack     $pack"
Write-Host "config   $config"
Write-Host "server   http://127.0.0.1:$Port/v1"
Write-Host "profiles $($cfg.models.alias -join ', ')"
Write-Host "guard    ram stop $RamStopMib MiB, GPU $GpuTempC C$(if ($NoGuard) { ' (disabled)' } else { '' })"
Write-Host ''

$serveArgs = @('serve', '--config', $config, '--python', $py)
if ($NoGuard) {
    & $engine @serveArgs
    exit $LASTEXITCODE
}
& $py -B (Join-Path $root 'guard.py') --ram-stop-mib $RamStopMib --gpu-temp-c $GpuTempC -- $engine @serveArgs
exit $LASTEXITCODE
