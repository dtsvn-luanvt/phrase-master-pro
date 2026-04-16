$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

$env:QT_QPA_PLATFORM = "offscreen"
python .\tools\generate_windows_icon.py

python -m PyInstaller --noconfirm --clean --distpath .\dist\onefile --workpath .\build\onefile phrase_master_pro.spec

$distRoot = Join-Path $projectRoot "dist\\onefile"
$exePath = Join-Path $distRoot "PhraseMasterPro.exe"

if (Test-Path (Join-Path $projectRoot "progress.json")) {
    Copy-Item -LiteralPath (Join-Path $projectRoot "progress.json") -Destination (Join-Path $distRoot "progress.json") -Force
}

Write-Host ""
Write-Host "Build complete:"
Write-Host "  $exePath"
