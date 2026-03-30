<# 
  ZIGMAR Platform — Quick Start Script (Windows PowerShell)
  Run from the zigmar-platform root directory.
  Usage: .\start.ps1
#>

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  ZIGMAR Aircraft Inspection Platform" -ForegroundColor Cyan
Write-Host "  Starting all services..." -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

$ROOT = $PSScriptRoot

# 1. Start Backend
Write-Host "[1/3] Starting Backend (FastAPI)..." -ForegroundColor Yellow
$null = Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "cd '$ROOT\backend'; .\venv\Scripts\Activate.ps1; uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
) -PassThru

Start-Sleep -Seconds 3

# 2. Start Frontend
Write-Host "[2/3] Starting Frontend (React)..." -ForegroundColor Yellow
$null = Start-Process powershell -ArgumentList @(
    "-NoExit", "-Command",
    "cd '$ROOT\frontend'; npm run dev"
) -PassThru

Start-Sleep -Seconds 2

# 3. Check Ollama
Write-Host "[3/3] Checking Ollama..." -ForegroundColor Yellow
$ollamaRunning = $false
try {
    $response = Invoke-WebRequest -Uri "http://localhost:11434" -TimeoutSec 3 -ErrorAction SilentlyContinue
    if ($response.StatusCode -eq 200) {
        $ollamaRunning = $true
    }
} catch {}

if (-not $ollamaRunning) {
    Write-Host "  Ollama not running. Starting..." -ForegroundColor Gray
    Start-Process powershell -ArgumentList @("-NoExit", "-Command", "ollama serve")
    Start-Sleep -Seconds 3
}

Write-Host ""
Write-Host "============================================" -ForegroundColor Green
Write-Host "  All services started!" -ForegroundColor Green
Write-Host "" 
Write-Host "  Dashboard:  http://localhost:3000" -ForegroundColor White
Write-Host "  API Docs:   http://localhost:8000/docs" -ForegroundColor White
Write-Host "" 
Write-Host "  Login:      admin / zigmar2024" -ForegroundColor White
Write-Host "============================================" -ForegroundColor Green
