#!/bin/bash

# ============================================
# Script para inicializar repositorio Git
# ============================================

echo "🚀 Inicializando repositorio Git..."

# Crear .git si no existe
if [ ! -d ".git" ]; then
    git init
    echo "✓ Repositorio Git inicializado"
else
    echo "✓ Repositorio Git ya existe"
fi

# Configurar usuario (si no está configurado)
if [ -z "$(git config --global user.email)" ]; then
    git config --global user.email "tu-email@ejemplo.com"
    git config --global user.name "Tu Nombre"
    echo "✓ Configuración global de Git completada"
fi

# Agregar archivos
echo "📝 Agregando archivos..."
git add .

# Crear primer commit
echo "💾 Creando primer commit..."
git commit -m "Initial commit: Sistema de búsqueda AI con chat

- Backend Flask con integración Gemini y Google Search API
- Frontend minimalista futurista con mascota GUARDIÁN
- Soporte para carga de documentos (PDF, Excel, Word, etc)
- Chat inteligente con historial por usuario
- Configuración para despliegue en servidor (Docker, Nginx, Gunicorn)

Características implementadas:
✓ Búsqueda unificada (local + Google)
✓ Mascota animada con 6 estados
✓ Upload de archivos hasta 50MB
✓ Integración con IA Gemini
✓ API REST completa
✓ CORS configurado para desarrollo
✓ Estructura lista para producción"

echo ""
echo "✅ Repositorio inicializado correctamente"
echo ""
echo "Próximos pasos:"
echo "1. Agregar remote: git remote add origin https://github.com/tu-usuario/ia-google.git"
echo "2. Cambiar rama a 'main': git branch -M main"
echo "3. Push inicial: git push -u origin main"
echo ""
echo "Para clonar en servidor:"
echo "git clone https://github.com/tu-usuario/ia-google.git"
