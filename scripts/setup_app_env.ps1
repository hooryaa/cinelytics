#!/usr/bin/env pwsh
# Creates a Python 3.11 virtual environment and installs the app dependencies.
param(
    [string]$VenvPath = '.venv-app',
    [string]$RequirementsFile = 'requirements-app.txt'
)

if (-Not (Test-Path $VenvPath)) {
    py -3.11 -m venv $VenvPath
}

$activate = Join-Path $VenvPath 'Scripts\Activate.ps1'
Write-Output "Activating virtual environment: $VenvPath"
. $activate
python -m pip install --upgrade pip
pip install -r $RequirementsFile
Write-Output "App environment ready. Activate with: .\$VenvPath\Scripts\Activate.ps1"
