$ErrorActionPreference = "Stop"

$pythonPath = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw "Missing .venv. Install the project requirements into .venv first."
}

& $pythonPath -m pip install --upgrade pyinstaller
if ($LASTEXITCODE -ne 0) { throw "Could not install PyInstaller." }

& $pythonPath -m PyInstaller `
    --clean `
    --noconfirm `
    --onefile `
    --console `
    --name PlayerokStudio `
    --distpath (Join-Path $PSScriptRoot "dist") `
    --workpath (Join-Path $PSScriptRoot "build\pyinstaller") `
    --add-data "web\index.html;web" `
    --add-data "web\app.css;web" `
    --add-data "web\preferences.css;web" `
    --add-data "web\app.js;web" `
    --hidden-import bot.main `
    --hidden-import web.server `
    launcher.py

if ($LASTEXITCODE -ne 0) { throw "Playerok Studio build failed." }
Write-Host "Built: $PSScriptRoot\dist\PlayerokStudio.exe"
