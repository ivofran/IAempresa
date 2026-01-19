@echo off
REM ===========================================================
REM   SCRIPT DE INICIO RÁPIDO - Sistema de Búsqueda
REM ===========================================================

setlocal enabledelayedexpansion

echo.
echo ===================================================
echo   SISTEMA DE BUSQUEDA EN DOCUMENTOS
echo ===================================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python no está instalado o no está en PATH
    echo.
    echo Para instalar Python, ve a: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/4] Verificando dependencias...
python check_dependencies.py
if %errorlevel% neq 0 (
    echo [ERROR] No se pudieron instalar las dependencias
    pause
    exit /b 1
)

echo.
echo [2/4] Iniciando Backend en puerto 5000...
start "Backend" cmd /k "cd backend && python app.py"

echo [3/4] Esperando a que Backend esté listo...
timeout /t 3 /nobreak

echo [4/4] Iniciando Frontend en puerto 8000...
start "Frontend" cmd /k "cd frontend && python -m http.server 8000"

echo.
echo ===================================================
echo   ✅ SISTEMA INICIADO
echo ===================================================
echo.
echo URLs:
echo   Frontend:  http://localhost:8000
echo   Backend:   http://localhost:5000
echo.
echo Abriendo navegador en 3 segundos...
timeout /t 3 /nobreak

REM Abrir navegador
start http://localhost:8000

echo.
echo El sistema está listo.
echo.
echo PRÓXIMOS PASOS:
echo   1. Haz clic en el botón clip para subir archivos
echo   2. Escribe tu pregunta en el cuadro de mensajes
echo   3. El sistema buscará en tus documentos
echo.
pause
