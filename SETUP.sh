#!/bin/bash
# Script para iniciar Google Search AI en Linux/macOS

echo ""
echo "============================================"
echo "     Google Search AI - Inicio Rápido"
echo "============================================"
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 no está instalado"
    echo "Instala Python desde https://www.python.org"
    exit 1
fi

# Verificar PostgreSQL
if ! command -v psql &> /dev/null; then
    echo "[ADVERTENCIA] PostgreSQL no detectado"
    echo "Asegúrate de que PostgreSQL está instalado"
    echo ""
fi

echo "[1] Crear entorno virtual..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "    ✓ Entorno virtual creado"
else
    echo "    ✓ Entorno virtual ya existe"
fi

echo ""
echo "[2] Activar entorno virtual..."
source venv/bin/activate

echo ""
echo "[3] Instalar dependencias..."
pip install -r requirements.txt

echo ""
echo "============================================"
echo "     Configuración Completada"
echo "============================================"
echo ""
echo "PRÓXIMOS PASOS:"
echo ""
echo "1. Abre Terminal 1 y ejecuta:"
echo "   cd backend"
echo "   python app.py"
echo ""
echo "2. En otra Terminal, abre index.html:"
echo "   cd frontend"
echo "   open index.html  # macOS"
echo "   xdg-open index.html  # Linux"
echo ""
echo "3. Luego carga documentos (en Terminal 3):"
echo "   python load_documents.py"
echo ""
echo ""
echo "IMPORTANTE:"
echo "- Asegúrate que PostgreSQL está corriendo"
echo "- Edita config/.env con tus credenciales de Google"
echo ""
