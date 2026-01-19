@echo off
REM Test script for the document upload and search system
REM Simply run: test_quick.bat

echo.
echo ========================================
echo   PRUEBA RÁPIDA DEL SISTEMA
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python no está instalado o no está en PATH
    pause
    exit /b 1
)

REM Run the test
echo Iniciando pruebas del sistema...
echo.
python test_system.py

echo.
echo ========================================
echo   Presiona cualquier tecla para salir...
echo ========================================
pause
