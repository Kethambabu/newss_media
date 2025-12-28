# Restart Server Script
# This script stops any running server, clears cache, and restarts the server

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "RESTARTING NEWS API SERVER" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Step 1: Stop any running uvicorn processes
Write-Host "`n[1/4] Stopping any running server processes..." -ForegroundColor Yellow
$processes = Get-Process | Where-Object {$_.ProcessName -like "*uvicorn*" -or $_.CommandLine -like "*uvicorn*"}
if ($processes) {
    $processes | Stop-Process -Force
    Write-Host "   Stopped running processes" -ForegroundColor Green
} else {
    Write-Host "   No running processes found" -ForegroundColor Gray
}

# Step 2: Clear Python cache
Write-Host "`n[2/4] Clearing Python cache..." -ForegroundColor Yellow
$cacheDirs = Get-ChildItem -Path . -Recurse -Filter "__pycache__" -ErrorAction SilentlyContinue
$pycFiles = Get-ChildItem -Path . -Recurse -Filter "*.pyc" -ErrorAction SilentlyContinue

if ($cacheDirs -or $pycFiles) {
    $cacheDirs | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    $pycFiles | Remove-Item -Force -ErrorAction SilentlyContinue
    Write-Host "   Cache cleared" -ForegroundColor Green
} else {
    Write-Host "   No cache found" -ForegroundColor Gray
}

# Step 3: Verify routes file exists
Write-Host "`n[3/4] Verifying routes file..." -ForegroundColor Yellow
$routesFile = "app\api\routes\news.py"
if (Test-Path $routesFile) {
    Write-Host "   Routes file found: $routesFile" -ForegroundColor Green
    
    # Check for route definitions
    $content = Get-Content $routesFile -Raw
    $routeCount = ([regex]::Matches($content, '@router\.get')).Count
    Write-Host "   Found $routeCount route definitions" -ForegroundColor Green
} else {
    Write-Host "   WARNING: Routes file not found!" -ForegroundColor Red
    exit 1
}

# Step 4: Start server
Write-Host "`n[4/4] Starting server..." -ForegroundColor Yellow
Write-Host "   Command: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000" -ForegroundColor Cyan
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "SERVER STARTING..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C to stop the server`n" -ForegroundColor Yellow

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

