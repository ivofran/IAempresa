Option Explicit
Dim objShell, objFSO, strPath, strCommand
Set objShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

' Cambiar al directorio del proyecto
strPath = "c:\Users\Implementador\IA google"
objShell.CurrentDirectory = strPath

' Mostrar inicio
WScript.Echo ""
WScript.Echo "=========================================="
WScript.Echo "  AUTOMATIZANDO TODO - EXANET AI"
WScript.Echo "=========================================="
WScript.Echo ""

' Paso 1: Intentar usar Git si está disponible
On Error Resume Next
WScript.Echo "PASO 1: Verificando Git..."
strCommand = "git --version"
objShell.Run strCommand, 1, True
If Err.Number <> 0 Then
    WScript.Echo "ADVERTENCIA: Git no está en PATH"
    WScript.Echo ""
    WScript.Echo "Descarga e instala Git desde:"
    WScript.Echo "https://git-scm.com/download/win"
    WScript.Echo ""
    WScript.Echo "Marca 'Add Git to PATH' durante la instalacion"
    WScript.Echo ""
    WScript.Echo "Luego ejecuta este script nuevamente"
    WScript.Echo ""
    WScript.Quit 1
Else
    WScript.Echo "OK - Git encontrado"
End If

' Paso 2: Inicializar Git
WScript.Echo ""
WScript.Echo "PASO 2: Inicializando repositorio Git..."
objShell.Run "git init", 1, True

' Paso 3: Configurar usuario
WScript.Echo ""
WScript.Echo "PASO 3: Configurando usuario Git..."
objShell.Run "git config user.name ""Exanet Developer""", 1, True
objShell.Run "git config user.email ""developer@exanet.local""", 1, True

' Paso 4: Agregar archivos
WScript.Echo ""
WScript.Echo "PASO 4: Agregando archivos..."
objShell.Run "git add -A", 1, True

' Paso 5: Crear commit
WScript.Echo ""
WScript.Echo "PASO 5: Creando commit..."
strCommand = "git commit -m ""Initial commit: Exanet AI - Sistema completo de busqueda e IA multimodal con OCR, RAG y procesamiento de documentos"""
objShell.Run strCommand, 1, True

' Paso 6: Ver log
WScript.Echo ""
WScript.Echo "PASO 6: Historial de commits:"
objShell.Run "git log --oneline -3", 1, True

' Paso 7: Ver estado
WScript.Echo ""
WScript.Echo "PASO 7: Estado actual:"
objShell.Run "git status", 1, True

WScript.Echo ""
WScript.Echo "=========================================="
WScript.Echo "  COMPLETADO"
WScript.Echo "=========================================="
WScript.Echo ""
WScript.Echo "PROXIMO PASO:"
WScript.Echo "1. Crear repositorio en https://github.com/new"
WScript.Echo "2. Nombre: exanet-ai"
WScript.Echo "3. Tipo: PRIVATE"
WScript.Echo "4. Copiar URL HTTPS"
WScript.Echo "5. Ejecutar:"
WScript.Echo "   git remote add origin [TU-URL]"
WScript.Echo "   git branch -M main"
WScript.Echo "   git push -u origin main"
WScript.Echo ""
WScript.Quit 0
