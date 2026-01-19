@echo off
REM Script para iniciar Google Search AI

echo.
echo ============================================
echo     Google Search AI - Inicio Rápido
echo ============================================
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python no está instalado o no está en PATH
    echo Instala Python desde https://www.python.org
    pause
    exit /b 1
)

REM Verificar PostgreSQL
psql --version >nul 2>&1
if errorlevel 1 (
    echo [ADVERTENCIA] PostgreSQL no detectado
    echo Asegúrate de que PostgreSQL está instalado
    echo.
)

echo [1] Crear entorno virtual...
if not exist "venv" (
    python -m venv venv
    echo     ✓ Entorno virtual creado
) else (
    echo     ✓ Entorno virtual ya existe
)

echo.
echo [2] Activar entorno virtual...
call venv\Scripts\activate.bat

echo.
echo [3] Instalar dependencias...
pip install -r requirements.txt

echo.
echo ============================================
echo     Configuración Completada
echo ============================================
echo.
echo PRÓXIMOS PASOS:
echo.
echo 1. Abre Terminal 1 y ejecuta:
echo    cd backend
echo    python app.py
echo.
echo 2. En otra Terminal, abre index.html:
echo    cd frontend
echo    start index.html
echo.
echo 3. Luego carga documentos (en Terminal 3):
echo    python load_documents.py
echo.
echo.
echo IMPORTANTE:
echo - Asegúrate que PostgreSQL está corriendo
echo - Edita config\.env con tus credenciales de Google
echo.
pause
