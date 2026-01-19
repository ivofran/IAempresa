@echo off
REM Script para hacer TODO automaticamente

setlocal enabledelayedexpansion

cls
echo.
echo =========================================
echo  AUTOMATIZANDO TODO - EXANET AI
echo =========================================
echo.

REM Paso 1: Verificar Git
echo PASO 1: Verificando Git...
where git >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ADVERTENCIA: Git NO esta en PATH
    echo.
    echo Por favor instala Git desde:
    echo https://git-scm.com/download/win
    echo.
    echo Importante: Marca "Add Git to PATH" durante la instalacion
    echo.
    echo Despues reinicia PowerShell y ejecuta este script nuevamente.
    echo.
    pause
    exit /b 1
) else (
    echo OK - Git encontrado
)

REM Paso 2: Navegar al directorio
echo.
echo PASO 2: Navegando al directorio...
cd /d "c:\Users\Implementador\IA google"
if errorlevel 1 (
    echo ERROR: No se puede acceder al directorio
    pause
    exit /b 1
)
echo OK - Ubicacion: %CD%

REM Paso 3: Inicializar Git si no existe
echo.
echo PASO 3: Inicializando repositorio Git...
if not exist ".git" (
    git init
    echo OK - Repositorio creado
) else (
    echo OK - Repositorio ya existe
)

REM Paso 4: Configurar usuario
echo.
echo PASO 4: Configurando usuario Git...
git config user.name "Exanet Developer"
git config user.email "developer@exanet.local"
echo OK - Usuario configurado

REM Paso 5: Agregar archivos
echo.
echo PASO 5: Agregando archivos...
git add -A
echo OK - Archivos agregados

REM Paso 6: Crear commit
echo.
echo PASO 6: Creando commit...
git commit -m "Initial commit: Exanet AI - Sistema completo de busqueda e IA multimodal con OCR, RAG y procesamiento de documentos"
if errorlevel 1 (
    echo NOTA: Quizas ya existe commit anterior
)
echo OK - Commit completado

REM Paso 7: Ver log
echo.
echo PASO 7: Historial de commits:
git log --oneline -3
echo.

REM Paso 8: Ver remoto
echo PASO 8: Estado del repositorio:
git remote -v >nul 2>&1
if %errorlevel% equ 0 (
    echo OK - Remoto configurado
    git remote -v
) else (
    echo NOTA: No hay remoto configurado aun
    echo.
    echo PROXIMO PASO: 
    echo 1. Crear repositorio en https://github.com/new
    echo 2. Nombre: exanet-ai
    echo 3. Tipo: PRIVATE
    echo 4. Copiar URL HTTPS
    echo 5. Ejecutar:
    echo    git remote add origin [TU-URL]
    echo    git branch -M main
    echo    git push -u origin main
    echo.
)

REM Mostrar estado final
echo.
echo =========================================
echo  COMPLETADO
echo =========================================
echo.
echo git status:
git status

pause
