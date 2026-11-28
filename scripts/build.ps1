# Gera dist\Zerometro.exe (um arquivo só, sem janela de console).
# Uso: powershell -ExecutionPolicy Bypass -File scripts\build.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
# venv local (.venv, ignorado pelo git) com as versões fixadas em requirements.txt: o build sai igual em qualquer dia
$venv = "$root\.venv"
if (-not (Test-Path "$venv\Scripts\python.exe")) {
    & python -m venv $venv
    if ($LASTEXITCODE) { throw "não consegui criar o venv" }
}
$py = "$venv\Scripts\python.exe"
& $py -m pip install --quiet --disable-pip-version-check -r "$root\requirements.txt"
if ($LASTEXITCODE) { throw "pip install falhou" }
# se o app estiver aberto, o exe não pode ser apagado, mas pode ser renomeado
$exe = "$root\dist\Zerometro.exe"
Remove-Item "$exe.old" -ErrorAction SilentlyContinue
if (Test-Path $exe) { try { Remove-Item $exe -ErrorAction Stop } catch { Rename-Item $exe "Zerometro.exe.old" } }
& $py -m PyInstaller --noconfirm --clean --onefile --noconsole --name Zerometro `
    --icon "$root\app\icon\app.ico" `
    --distpath dist --workpath build --specpath build `
    --add-data "$root\app\web;web" `
    --add-data "$root\app\games.json;." `
    app\main.py
if ($LASTEXITCODE) { throw "PyInstaller falhou" }
Write-Host "Pronto: $root\dist\Zerometro.exe"
