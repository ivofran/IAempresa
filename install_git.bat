@echo off
REM Script para descargar e instalar Git automaticamente en Windows

echo.
echo =========================================
echo  INSTALANDO GIT AUTOMATICAMENTE
echo =========================================
echo.

REM Descargar instalador de Git
echo Descargando Git...
powershell -Command "(New-Object System.Net.ServicePointManager).SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; (New-Object System.Net.WebClient).DownloadFile('https://github.com/git-for-windows/git/releases/download/v2.43.0.windows.1/Git-2.43.0-64-bit.exe', 'Git-2.43.0-64-bit.exe')"

if exist Git-2.43.0-64-bit.exe (
    echo.
    echo Ejecutando instalador de Git...
    echo Se abrira una ventana de instalacion
    echo IMPORTANTE: Selecciona "Add Git to PATH" durante la instalacion
    echo.
    timeout /t 3
    
    REM Ejecutar instalador
    Git-2.43.0-64-bit.exe /SILENT /NORESTART /NOCANCEL /SP- /COMPONENTS="icons,ext\reg\shellhere,ext\reg\guihere,assoc,assoc_sh"
    
    REM Esperar a que termine
    timeout /t 10
    
    REM Limpiar
    del Git-2.43.0-64-bit.exe
    
    echo.
    echo Git instalado exitosamente
    echo.
) else (
    echo Error descargando Git. Intenta descargar manualmente desde:
    echo https://git-scm.com/download/win
    pause
)
