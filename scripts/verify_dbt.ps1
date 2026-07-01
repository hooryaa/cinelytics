# verify_dbt.ps1
# Run this from the repository root in the app venv.
# Requires dbt installed in the active environment and a configured profiles.yml.

Set-StrictMode -Version Latest

Write-Host "Running DBT - deps, run, test, snapshot"
Push-Location dbt
try {
    dbt deps
    dbt run --profiles-dir .
    dbt test --profiles-dir .
    dbt snapshot --profiles-dir .
    Write-Host "DBT run completed successfully"
} catch {
    Write-Error "DBT run failed: $_"
    exit 1
} finally {
    Pop-Location
}
