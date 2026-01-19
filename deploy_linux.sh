#!/bin/bash
# Script para iniciar Exanet AI en servidor Linux/Ubuntu

echo ""
echo "========================================="
echo "  EXANET AI - DEPLOYMENT EN SERVIDOR"
echo "========================================="
echo ""

# Variables
PROJECT_DIR="/home/exanet/exanet-ai"
USER="exanet"
PORT_BACKEND=5000
PORT_FRONTEND=8000

echo "1. Activando virtual environment..."
source $PROJECT_DIR/venv/bin/activate

echo "2. Instalando dependencias..."
pip install -r $PROJECT_DIR/requirements.txt > /dev/null
pip install -r $PROJECT_DIR/backend/requirements.txt > /dev/null

echo "3. Configurando variables de entorno..."
if [ ! -f "$PROJECT_DIR/config/.env" ]; then
    cp $PROJECT_DIR/config/.env.example $PROJECT_DIR/config/.env
    echo "⚠  IMPORTANTE: Editar $PROJECT_DIR/config/.env con tus credenciales"
fi

echo "4. Iniciando Backend (puerto $PORT_BACKEND)..."
cd $PROJECT_DIR/backend
nohup python start_server.py > $PROJECT_DIR/backend/logs/backend.log 2>&1 &
BACKEND_PID=$!

echo "5. Iniciando Frontend (puerto $PORT_FRONTEND)..."
cd $PROJECT_DIR/frontend
nohup python -m http.server $PORT_FRONTEND --bind 0.0.0.0 > $PROJECT_DIR/frontend/logs/frontend.log 2>&1 &
FRONTEND_PID=$!

echo ""
echo "========================================="
echo "✓ SERVIDORES INICIADOS CON EXITO"
echo "========================================="
echo ""
echo "Backend  PID: $BACKEND_PID - http://localhost:$PORT_BACKEND"
echo "Frontend PID: $FRONTEND_PID - http://localhost:$PORT_FRONTEND"
echo ""
echo "Logs:"
echo "  Backend:  $PROJECT_DIR/backend/logs/backend.log"
echo "  Frontend: $PROJECT_DIR/frontend/logs/frontend.log"
echo ""
echo "Para detener los servidores:"
echo "  kill $BACKEND_PID $FRONTEND_PID"
echo ""
