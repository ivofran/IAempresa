# Script para iniciar ambos servidores
Write-Host "======================================" -ForegroundColor Green
Write-Host "INICIANDO PROYECTO GOOGLE SEARCH AI" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""

# Obtener la ruta del proyecto
$projectPath = Split-Path -Parent $MyInvocation.MyCommand.Path

# Iniciar Backend en nueva ventana
Write-Host "[1/2] Iniciando Backend Flask en puerto 5000..." -ForegroundColor Yellow
$backendPath = Join-Path $projectPath "backend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$backendPath'; py app.py" -WindowStyle Normal

Start-Sleep -Seconds 3

# Iniciar Frontend en nueva ventana
Write-Host "[2/2] Iniciando Frontend HTTP en puerto 8000..." -ForegroundColor Yellow
$frontendPath = Join-Path $projectPath "frontend"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$frontendPath'; py -m http.server 8000" -WindowStyle Normal

Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host "✓ SERVICIOS INICIADOS" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backend:  http://localhost:5000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:8000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Presiona cualquier tecla para cerrar..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
