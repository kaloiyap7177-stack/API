# ============================================================
# setup.ps1
# ============================================================

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
$BackendDir  = "$ProjectRoot\backend"
$VenvDir     = "$ProjectRoot\venv"

Write-Host "==================================================" -ForegroundColor Cyan
Write-Host " Django Task Manager - Project Bootstrap" -ForegroundColor Cyan
Write-Host "==================================================" -ForegroundColor Cyan

# 1. Virtual environment
if (-Not (Test-Path "$VenvDir\Scripts\activate.ps1")) {
    Write-Host "[1/5] Creating virtual environment..." -ForegroundColor Yellow
    python -m venv "$VenvDir"
    Write-Host "venv created" -ForegroundColor Green
} else {
    Write-Host "[1/5] Virtual environment already exists - skipping." -ForegroundColor Gray
}

# 2. Activate + install dependencies
Write-Host "[2/5] Installing dependencies..." -ForegroundColor Yellow
& "$VenvDir\Scripts\pip.exe" install -r "$ProjectRoot\requirements.txt" --quiet
Write-Host "Dependencies installed" -ForegroundColor Green

# 3. Migrations
Write-Host "[3/5] Running migrations..." -ForegroundColor Yellow
& "$VenvDir\Scripts\python.exe" "$BackendDir\manage.py" makemigrations accounts
& "$VenvDir\Scripts\python.exe" "$BackendDir\manage.py" makemigrations tasks
& "$VenvDir\Scripts\python.exe" "$BackendDir\manage.py" migrate
Write-Host "Migrations applied" -ForegroundColor Green

# 4. Create superuser
Write-Host "[4/5] Creating default superuser (admin / Admin@1234)..." -ForegroundColor Yellow
$env:DJANGO_SUPERUSER_USERNAME = "admin"
$env:DJANGO_SUPERUSER_EMAIL    = "admin@example.com"
$env:DJANGO_SUPERUSER_PASSWORD = "Admin@1234"
& "$VenvDir\Scripts\python.exe" "$BackendDir\manage.py" createsuperuser --no-input 2>$null
Write-Host "Superuser ready" -ForegroundColor Green

# 5. Summary
Write-Host "[5/5] Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "  Start the dev server:" -ForegroundColor Cyan
Write-Host "    .\venv\Scripts\python.exe backend\manage.py runserver" -ForegroundColor White
Write-Host ""
Write-Host "  Open the frontend:" -ForegroundColor Cyan
Write-Host "    frontend\index.html  (open in browser)" -ForegroundColor White
Write-Host ""
Write-Host "  Swagger docs:" -ForegroundColor Cyan
Write-Host "    http://127.0.0.1:8000/swagger/" -ForegroundColor White
Write-Host "==================================================" -ForegroundColor Cyan
