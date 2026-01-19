#!/usr/bin/env pwsh
# Script para hacer TODO: Git init + commit + push

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  AUTOMATIZANDO TODO - EXANET AI" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Paso 1: Verificar Git
Write-Host "PASO 1: Verificando Git..." -ForegroundColor Yellow
$gitPath = & { $ErrorActionPreference = 'SilentlyContinue'; Get-Command git -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source }

if (-not $gitPath) {
    Write-Host "❌ Git NO está en PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "Solución automática:" -ForegroundColor Yellow
    Write-Host "1. Abre: c:\Users\Implementador\IA google\install_git.bat" -ForegroundColor Gray
    Write-Host "2. Deja que se instale (toma 2-3 minutos)" -ForegroundColor Gray
    Write-Host "3. Reinicia PowerShell" -ForegroundColor Gray
    Write-Host "4. Ejecuta este script nuevamente" -ForegroundColor Gray
    Write-Host ""
    Write-Host "O instala manualmente:" -ForegroundColor Yellow
    Write-Host "https://git-scm.com/download/win (marcar 'Add Git to PATH')" -ForegroundColor Gray
    Write-Host ""
    exit 1
} else {
    Write-Host "✅ Git encontrado: $gitPath" -ForegroundColor Green
}

# Paso 2: Navegar al directorio
Write-Host ""
Write-Host "PASO 2: Navegando al directorio del proyecto..." -ForegroundColor Yellow
$projectDir = "c:\Users\Implementador\IA google"
cd $projectDir
Write-Host "✅ Ubicación: $(Get-Location)" -ForegroundColor Green

# Paso 3: Verificar si ya existe .git
Write-Host ""
Write-Host "PASO 3: Verificando repositorio Git..." -ForegroundColor Yellow
if (Test-Path ".git") {
    Write-Host "✅ Repositorio Git ya existe" -ForegroundColor Green
    $hasRepo = $true
} else {
    Write-Host "⏳ Creando nuevo repositorio Git..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Repositorio inicializado" -ForegroundColor Green
    $hasRepo = $false
}

# Paso 4: Configurar usuario Git (si no está configurado)
Write-Host ""
Write-Host "PASO 4: Configurando usuario Git..." -ForegroundColor Yellow
$globalUserName = & { $ErrorActionPreference = 'SilentlyContinue'; git config --global user.name }

if (-not $globalUserName) {
    Write-Host "⏳ Usuario no configurado. Usando valores por defecto..." -ForegroundColor Yellow
    git config --global user.name "Exanet Developer"
    git config --global user.email "developer@exanet.local"
    Write-Host "✅ Usuario configurado: Exanet Developer" -ForegroundColor Green
} else {
    Write-Host "✅ Usuario ya configurado: $globalUserName" -ForegroundColor Green
}

# Paso 5: Agregar archivos a staging
Write-Host ""
Write-Host "PASO 5: Agregando archivos al repositorio..." -ForegroundColor Yellow
git add -A
$fileCount = & { $ErrorActionPreference = 'SilentlyContinue'; git ls-files | Measure-Object -Line }
Write-Host "✅ Archivos agregados: $($fileCount.Lines)" -ForegroundColor Green

# Paso 6: Verificar si ya existe commit
Write-Host ""
Write-Host "PASO 6: Verificando historial de commits..." -ForegroundColor Yellow
$lastCommit = & { $ErrorActionPreference = 'SilentlyContinue'; git log --oneline -1 2>$null }

if ($lastCommit) {
    Write-Host "✅ Repositorio ya tiene commits" -ForegroundColor Green
    Write-Host "   Último: $lastCommit" -ForegroundColor Gray
    
    # Crear commit adicional si hay cambios
    $status = git status --porcelain
    if ($status) {
        Write-Host "⏳ Creando nuevo commit con cambios..." -ForegroundColor Yellow
        git commit -m "Update: Cambios en Exanet AI - $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
        Write-Host "✅ Commit creado" -ForegroundColor Green
    }
} else {
    Write-Host "⏳ Creando primer commit..." -ForegroundColor Yellow
    git commit -m "Initial commit: Exanet AI - Sistema completo de búsqueda e IA multimodal con OCR, RAG y procesamiento de documentos"
    Write-Host "✅ Primer commit creado" -ForegroundColor Green
}

# Paso 7: Ver log
Write-Host ""
Write-Host "PASO 7: Historial de commits:" -ForegroundColor Yellow
git log --oneline -3
Write-Host ""

# Paso 8: Información de remoto
Write-Host "PASO 8: Estado del repositorio remoto:" -ForegroundColor Yellow
$remote = git remote -v
if ($remote) {
    Write-Host "✅ Repositorio remoto configurado:" -ForegroundColor Green
    Write-Host $remote
} else {
    Write-Host "⚠️  NO hay repositorio remoto configurado" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "PRÓXIMO PASO MANUAL:" -ForegroundColor Magenta
    Write-Host "1. Crear repositorio en GitHub: https://github.com/new" -ForegroundColor Gray
    Write-Host "2. Nombre: exanet-ai" -ForegroundColor Gray
    Write-Host "3. Tipo: PRIVATE" -ForegroundColor Gray
    Write-Host "4. Copiar URL HTTPS" -ForegroundColor Gray
    Write-Host ""
    Write-Host "5. Luego ejecuta:" -ForegroundColor Magenta
    Write-Host "   git remote add origin <TU-URL-AQUI>" -ForegroundColor Gray
    Write-Host "   git branch -M main" -ForegroundColor Gray
    Write-Host "   git push -u origin main" -ForegroundColor Gray
    Write-Host ""
    
    # Preguntar si crear remoto ahora
    $answer = Read-Host "¿Tienes la URL del repositorio remoto? (s/n)"
    if ($answer -eq 's' -or $answer -eq 'S') {
        $remoteUrl = Read-Host "Pega la URL HTTPS del repositorio"
        if ($remoteUrl -and $remoteUrl.StartsWith("https://")) {
            git remote add origin $remoteUrl
            Write-Host "✅ Repositorio remoto agregado" -ForegroundColor Green
            
            Write-Host ""
            Write-Host "PASO 9: Haciendo push al repositorio..." -ForegroundColor Yellow
            git branch -M main
            Write-Host "✅ Rama renombrada a 'main'" -ForegroundColor Green
            
            git push -u origin main
            if ($LASTEXITCODE -eq 0) {
                Write-Host "✅ Push completado exitosamente" -ForegroundColor Green
                Write-Host ""
                Write-Host "🎉 REPOSITORIO LISTO EN GITHUB" -ForegroundColor Cyan
                Write-Host "   URL: $remoteUrl" -ForegroundColor Gray
            } else {
                Write-Host "❌ Error en push. Verifica credenciales." -ForegroundColor Red
            }
        }
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  ✅ PROCESO COMPLETADO" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Estado actual:" -ForegroundColor Green
git status
Write-Host ""
