@echo off
REM Script para iniciar el servidor Frontend en Windows

cd /d "c:\Users\Implementador\IA google\frontend"

echo.
echo ========================================
echo  INICIANDO SERVIDOR FRONTEND
echo ========================================
echo.
echo Escuchando en: http://127.0.0.1:8000
echo Presiona Ctrl+C para detener
echo.

python -m http.server 8000 --bind 127.0.0.1
