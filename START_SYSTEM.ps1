# Script para iniciar el Google Search AI System
# Uso: .\START_SYSTEM.ps1

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Google Search AI - Sistema Iniciando" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar que estamos en el directorio correcto
$backendDir = Join-Path (Get-Location) "backend"
$frontendDir = Join-Path (Get-Location) "frontend"

if (-not (Test-Path $backendDir)) {
    Write-Host "❌ Error: Directorio 'backend' no encontrado" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $frontendDir)) {
    Write-Host "❌ Error: Directorio 'frontend' no encontrado" -ForegroundColor Red
    exit 1
}

# Iniciar Backend
Write-Host "[1/2] Iniciando Backend Flask en puerto 5000..." -ForegroundColor Yellow
$backendPath = Join-Path $backendDir "serve.py"

if (Test-Path $backendPath) {
    Start-Process python -ArgumentList $backendPath -WindowStyle Normal -WorkingDirectory $backendDir -PassThru | Out-Null
    Write-Host "✅ Backend iniciado" -ForegroundColor Green
} else {
    Write-Host "❌ Error: No se encontró backend/serve.py" -ForegroundColor Red
    exit 1
}

# Esperar a que el backend inicie
Start-Sleep -Seconds 2

# Iniciar Frontend
Write-Host "[2/2] Iniciando Frontend HTTP Server en puerto 8000..." -ForegroundColor Yellow
$frontendArgs = @("-m", "http.server", "8000", "--bind", "127.0.0.1", "--directory", $frontendDir)

Start-Process python -ArgumentList $frontendArgs -WindowStyle Normal -PassThru | Out-Null
Write-Host "✅ Frontend iniciado" -ForegroundColor Green

# Mostrar información de acceso
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "✅ Sistema Iniciado Correctamente" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Acceso:" -ForegroundColor Yellow
Write-Host "  Frontend:  🌐 http://localhost:8000" -ForegroundColor Cyan
Write-Host "  Backend:   🔌 http://localhost:5000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Presione Ctrl+C en cualquier ventana para detener el servicio" -ForegroundColor Yellow
Write-Host ""
