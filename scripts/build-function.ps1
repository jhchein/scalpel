# Build script for Azure Functions deployment
# Copies scalpel package into function/ for deployment

$ErrorActionPreference = "Stop"

Write-Host "Preparing function app for deployment..."

# Get script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$repoRoot = Split-Path -Parent $scriptDir
$functionDir = Join-Path $repoRoot "function"
$srcDir = Join-Path $repoRoot "src"
$scalpelSrc = Join-Path $srcDir "scalpel"
$scalpelDest = Join-Path $functionDir "scalpel"

# Clean existing copy
if (Test-Path $scalpelDest) {
    Write-Host "Removing existing scalpel copy..."
    Remove-Item -Recurse -Force $scalpelDest
}

# Copy scalpel package
Write-Host "Copying scalpel package to function/..."
Copy-Item -Recurse $scalpelSrc $scalpelDest

# Remove __pycache__ directories
Get-ChildItem -Recurse -Directory -Name "__pycache__" -Path $scalpelDest | ForEach-Object {
    $cachePath = Join-Path $scalpelDest $_
    if (Test-Path $cachePath) {
        Remove-Item -Recurse -Force $cachePath
    }
}

Write-Host "Build complete. Ready for 'azd deploy'."
