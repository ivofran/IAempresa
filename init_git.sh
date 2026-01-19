#!/bin/bash
# Script para inicializar repositorio Git en Windows
# Ejecutar con: Git Bash

cd "$(dirname "$0")"

echo ""
echo "========================================="
echo "  INICIALIZANDO REPOSITORIO GIT"
echo "========================================="
echo ""

# Verificar si ya existe .git
if [ -d ".git" ]; then
    echo "✓ Repositorio Git ya existe"
    echo ""
    echo "Estado actual:"
    git status
else
    echo "Creando repositorio Git..."
    
    # Inicializar
    git init
    echo "✓ Repositorio inicializado"
    
    # Crear .gitignore
    echo "Creando .gitignore..."
    cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
pip-wheel-metadata/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual environments
venv/
ENV/
env/
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo
*~
.DS_Store
.env
.env.local

# Project specific
backend/uploads/*
!backend/uploads/.gitkeep
backend/__pycache__/
backend/*.pyc
frontend/logs/*
!frontend/logs/.gitkeep
backend/logs/*
!backend/logs/.gitkeep

# Database
*.db
*.sqlite
*.sqlite3

# Test results
.coverage
.pytest_cache/
htmlcov/

# Dependencies (si estás usando venv)
.venv/
venv/
EOF
    echo "✓ .gitignore creado"
    
    # Agregar archivos
    echo "Agregando archivos al repositorio..."
    git add -A
    echo "✓ Archivos agregados"
    
    # Configurar usuario (si no está configurado)
    if ! git config user.name > /dev/null; then
        echo ""
        echo "Configurar usuario Git:"
        read -p "Nombre: " GIT_NAME
        read -p "Email: " GIT_EMAIL
        git config user.name "$GIT_NAME"
        git config user.email "$GIT_EMAIL"
    fi
    
    # Crear commit
    echo "Creando commit inicial..."
    git commit -m "Initial commit: Exanet AI - Sistema completo de búsqueda e IA multimodal con OCR, RAG y procesamiento de documentos"
    echo "✓ Commit creado"
fi

echo ""
echo "========================================="
echo "  REPOSITORIO GIT LISTO"
echo "========================================="
echo ""
echo "Próximos pasos:"
echo ""
echo "1. Crear repositorio remoto (GitHub, GitLab, etc.)"
echo ""
echo "2. Conectar repositorio remoto:"
echo "   git remote add origin <URL-DEL-REPOSITORIO>"
echo ""
echo "3. Hacer push:"
echo "   git branch -M main"
echo "   git push -u origin main"
echo ""
echo "Ver estado: git status"
echo "Ver log: git log --oneline"
echo ""
