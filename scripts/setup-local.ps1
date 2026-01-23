# Setup local development environment for Scalpel MCP Tool
# Reads endpoint from config.yaml and sets environment variable

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$configPath = Join-Path $repoRoot "config.yaml"

if (-not (Test-Path $configPath)) {
    Write-Error "config.yaml not found. Copy config.example.yaml to config.yaml and configure."
    exit 1
}

# Parse YAML (simple approach - look for endpoint line)
$configContent = Get-Content $configPath -Raw
$endpointMatch = [regex]::Match($configContent, 'endpoint:\s*"([^"]+)"')

if (-not $endpointMatch.Success) {
    Write-Error "Could not find endpoint in config.yaml"
    exit 1
}

$endpoint = $endpointMatch.Groups[1].Value
$env:AZURE_AI_FOUNDRY_ENDPOINT = $endpoint

Write-Host "AZURE_AI_FOUNDRY_ENDPOINT set to: $endpoint"
Write-Host ""
Write-Host "To start the function locally:"
Write-Host "  cd function"
Write-Host "  func start"
