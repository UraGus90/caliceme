# Gera dist\CaliceMe.exe em um ambiente isolado (.venv)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location $PSScriptRoot
$python = '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { python -m venv .venv }
& $python -m pip install --quiet -r requirements.txt pyinstaller
& $python -m PyInstaller --noconfirm --clean --onefile --windowed --name CaliceMe `
    --icon "$PSScriptRoot\caliceme\recursos\caliceme.ico" `
    --add-data "$PSScriptRoot\caliceme\recursos;caliceme\recursos" `
    --exclude-module tkinter --specpath build CaliceMe.pyw
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Get-Item dist\CaliceMe.exe
