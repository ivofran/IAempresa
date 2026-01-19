@echo off
REM Script para iniciar el sistema completo
REM Backend + Frontend

echo ==========================================
echo Iniciando Google Search AI System
echo ==========================================
echo.

REM Iniciar backend
echo [1/2] Iniciando Backend en puerto 5000...
start "Backend Flask Server" py serve.py

REM Esperar a que el backend inicie
timeout /t 2 /nobreak

REM Iniciar frontend  
echo [2/2] Iniciando Frontend en puerto 8000...
start "Frontend HTTP Server" py -m http.server 8000 --bind 127.0.0.1 --directory frontend

echo.
echo ==========================================
echo ✅ Sistema iniciado
echo ==========================================
echo.
echo Frontend:  http://localhost:8000
echo Backend:   http://localhost:5000
echo.
echo Presione Ctrl+C en cualquier ventana para detener
echo.
pause
