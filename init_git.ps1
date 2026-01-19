# Script PowerShell para inicializar Git repositorio en Windows

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  INICIALIZANDO REPOSITORIO GIT" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Verificar si Git esta instalado
$gitPath = where.exe git 2>$null
if (-not $gitPath) {
    Write-Host "ADVERTENCIA: Git NO esta en PATH" -ForegroundColor Red
    Write-Host ""
    Write-Host "Descargar Git desde:" -ForegroundColor Yellow
    Write-Host "  https://git-scm.com/download/win"
    Write-Host ""
    Write-Host "Despues de instalar, selecciona:" -ForegroundColor Yellow
    Write-Host "  - 'Add Git to PATH' durante la instalacion"
    Write-Host "  - Reinicia PowerShell"
    Write-Host ""
} else {
    Write-Host "Git detectado: $gitPath" -ForegroundColor Green
}

# Verificar si ya existe .git
if (Test-Path ".git") {
    Write-Host "Repositorio Git ya existe" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "Creando .gitignore..." -ForegroundColor Yellow
    
    # Crear .gitignore
    New-Item -Path ".gitignore" -ItemType File -Force | Out-Null
    Write-Host "Agregando archivos..." -ForegroundColor Yellow
    
    # Comando alternativo sin Try/Catch
    &git init 2>$null
    &git add -A 2>$null
    &git commit -m "Initial: Exanet AI sistema completo" 2>$null
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Commit creado exitosamente" -ForegroundColor Green
    } else {
        Write-Host "Revisar que Git este en PATH" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "  PASO SIGUIENTE: CREAR REPO REMOTO" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. GitHub: https://github.com/new" -ForegroundColor Yellow
Write-Host "2. GitLab: https://gitlab.com/projects/new" -ForegroundColor Yellow
Write-Host ""
Write-Host "Luego ejecuta:" -ForegroundColor Green
Write-Host "  git remote add origin <URL>" -ForegroundColor Gray
Write-Host "  git branch -M main" -ForegroundColor Gray
Write-Host "  git push -u origin main" -ForegroundColor Gray
Write-Host ""
