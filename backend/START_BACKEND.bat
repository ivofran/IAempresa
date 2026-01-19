@echo off
REM Script para iniciar el servidor Backend en Windows

cd /d "c:\Users\Implementador\IA google\backend"

echo.
echo ========================================
echo  INICIANDO SERVIDOR BACKEND
echo ========================================
echo.
echo Escuchando en: http://127.0.0.1:5000
echo Presiona Ctrl+C para detener
echo.

python start_server.py
