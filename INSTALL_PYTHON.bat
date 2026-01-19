@echo off
echo.
echo ============================================
echo      INSTALAR PYTHON AUTOMÁTICAMENTE
echo ============================================
echo.
echo Python no está instalado en el sistema.
echo Descargando Python 3.11...
echo.

REM Descargar Python
powershell -Command "(New-Object Net.WebClient).DownloadFile('https://www.python.org/ftp/python/3.11.7/python-3.11.7-amd64.exe', 'python-installer.exe')"

if exist python-installer.exe (
    echo Ejecutando instalador...
    python-installer.exe /quiet PrependPath=1
    del python-installer.exe
    echo.
    echo ✓ Python instalado. Reinicia PowerShell y vuelve a ejecutar SETUP.bat
) else (
    echo Error al descargar Python.
    echo Descarga manualmente desde: https://www.python.org/downloads/
)

pause
