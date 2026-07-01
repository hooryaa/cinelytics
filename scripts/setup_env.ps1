$envFile = Join-Path $PSScriptRoot '..\.env'
if (-Not (Test-Path $envFile)) {
    Copy-Item (Join-Path $PSScriptRoot '..\.env.example') $envFile
    Write-Host "Created .env from .env.example. Please update the file with your API keys and passwords."
} else {
    Write-Host '.env already exists. Please verify it contains your API keys and credentials.'
}
