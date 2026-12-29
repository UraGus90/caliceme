# Gera dist\CaliceMe.exe em um ambiente isolado (.venv)
# Os módulos de rede ficam de fora: não são usados, e o OpenSSL 1.1 do
# Python 3.10 tem licença incompatível com a GPL.
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location $PSScriptRoot
$python = '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { python -m venv .venv }
& $python -m pip install --quiet -r requirements.txt pyinstaller
& $python -m PyInstaller --noconfirm --clean --onefile --windowed --name CaliceMe `
    --icon "$PSScriptRoot\caliceme\recursos\caliceme.ico" `
    --add-data "$PSScriptRoot\caliceme\recursos;caliceme\recursos" `
    --add-data "$PSScriptRoot\LICENSE;." `
    --add-data "$PSScriptRoot\LICENCAS-TERCEIROS.txt;." `
    --exclude-module tkinter --exclude-module ssl --exclude-module _ssl `
    --exclude-module _hashlib --exclude-module PySide6.QtNetwork `
    --specpath build CaliceMe.pyw
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Get-Item dist\CaliceMe.exe
