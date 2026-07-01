#!/usr/bin/env pwsh
# Creates a separate Python 3.11 virtual environment for Airflow and its pinned dependencies.
param(
    [string]$VenvPath = '.venv-airflow',
    [string]$RequirementsFile = 'requirements-airflow.txt'
)

if (-Not (Test-Path $VenvPath)) {
    py -3.11 -m venv $VenvPath
}

$activate = Join-Path $VenvPath 'Scripts\Activate.ps1'
Write-Output "Activating Airflow virtual environment: $VenvPath"
. $activate
python -m pip install --upgrade pip
pip install -r $RequirementsFile
Write-Output "Airflow environment ready. Activate with: .\$VenvPath\Scripts\Activate.ps1"
