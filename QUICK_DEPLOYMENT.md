📋 GUÍA RÁPIDA - Deployar Exanet AI en Servidor
================================================

## 🎯 RESUMEN RÁPIDO (5 pasos)

### 1️⃣ INICIALIZAR GIT LOCALMENTE

**Si tienes Git instalado:**
```powershell
cd "c:\Users\Implementador\IA google"
git init
git add -A
git commit -m "Initial: Exanet AI sistema completo"
```

**Si NO tienes Git instalado:**
- Descargar e instalar Git from https://git-scm.com/download/win
- Luego ejecutar los comandos anteriores

**Alternativa - Usar Git Bash:**
- Click derecho → "Git Bash Here"
- Copiar y pegar comandos anteriores

### 2️⃣ CREAR REPOSITORIO REMOTO (elige uno)

**GitHub (RECOMENDADO):**
1. Ir a https://github.com/new
2. Nombrar repo: `exanet-ai`
3. Marcar PRIVATE
4. Click "Create repository"
5. Copiar URL HTTPS: `https://github.com/tuusuario/exanet-ai.git`

**GitLab:**
1. Ir a https://gitlab.com/projects/new
2. Nombrar repo: `exanet-ai`
3. Marcar PRIVATE
4. Click "Create project"
5. Copiar URL HTTPS

### 3️⃣ PUSH A REPOSITORIO REMOTO

```powershell
cd "c:\Users\Implementador\IA google"

# Conectar repositorio remoto
git remote add origin https://github.com/tuusuario/exanet-ai.git

# Cambiar rama a main
git branch -M main

# Hacer push
git push -u origin main
```

### 4️⃣ CLONAR EN SERVIDOR LINUX

```bash
# En tu servidor Linux/Ubuntu:
sudo mkdir -p /home/exanet
cd /home/exanet

# Clonar repositorio
git clone https://github.com/tuusuario/exanet-ai.git
cd exanet-ai

# Crear virtual environment
python3.10 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
pip install -r backend/requirements.txt
pip install gunicorn supervisor

# Instalar Tesseract (importante para OCR)
sudo apt install -y tesseract-ocr tesseract-ocr-spa
```

### 5️⃣ CONFIGURAR Y EJECUTAR EN SERVIDOR

```bash
# Editar configuración
cp config/.env.example config/.env
nano config/.env
# Completar: GOOGLE_API_KEY, SEARCH_ENGINE_ID, GEMINI_API_KEY (si usas)

# Crear directorios
mkdir -p backend/uploads/{documents,images}
mkdir -p backend/logs frontend/logs

# Usar supervisor para mantener servicios activos
sudo nano /etc/supervisor/conf.d/exanet-backend.conf

# [Copiar contenido del archivo DEPLOYMENT_GUIDE.md sección 3.8]

# Iniciar servicios
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start exanet-backend
sudo supervisorctl start exanet-frontend

# Verificar
sudo supervisorctl status
```

---

## 📚 DOCUMENTACIÓN COMPLETA

Para instrucciones detalladas, ver:
- **DEPLOYMENT_GUIDE.md** - Guía completa paso a paso
- **README.md** - Documentación técnica
- **GUIA_RAPIDA_IMAGENES.md** - Procesamiento de imágenes

---

## 🔧 TROUBLESHOOTING

### Git no está en PATH
```powershell
# Descargar e instalar: https://git-scm.com/download/win
# Luego reiniciar PowerShell
```

### Backend no responde después de push
```bash
# En el servidor:
sudo supervisorctl restart exanet-backend
tail -f /home/exanet/exanet-ai/backend/logs/backend.log
```

### Error: ModuleNotFoundError
```bash
# Reinstalar dependencias
source venv/bin/activate
pip install -r requirements.txt
pip install -r backend/requirements.txt
```

### Tesseract no encontrado
```bash
# En el servidor Linux:
sudo apt install -y tesseract-ocr tesseract-ocr-spa
which tesseract  # Verificar
```

---

## ✅ VERIFICACIÓN FINAL

Después del deployment:

1. **Backend API**: Visita `http://tuservidor:5000/api/health`
   - Debe devolver: `{"status": "ok"}`

2. **Frontend**: Visita `http://tuservidor:8000`
   - Debe cargar la interfaz de chat

3. **Busca un documento**: 
   - Prueba una búsqueda simple
   - Prueba subir una imagen (si tienes)

---

## 🚀 COMANDOS ÚTILES EN SERVIDOR

```bash
# Ver estado de servicios
sudo supervisorctl status

# Restartear backend
sudo supervisorctl restart exanet-backend

# Ver logs en tiempo real
tail -f /home/exanet/exanet-ai/backend/logs/backend.log

# Actualizar código desde Git
cd /home/exanet/exanet-ai
git pull origin main
sudo supervisorctl restart exanet-backend

# Hacer backup de datos
tar -czf backup_$(date +%Y%m%d).tar.gz backend/uploads/

# Ver uso de recursos
watch -n 1 'ps aux | grep python'
```

---

## 📞 SOPORTE

Si encuentras errores:
1. Revisar logs: `tail -f logs/backend.log`
2. Verificar dependencias: `pip list`
3. Verificar puertos: `netstat -tlnp | grep -E '5000|8000'`
4. Revisar DEPLOYMENT_GUIDE.md sección Troubleshooting

---

**Estado del sistema:**
✅ Backend Flask - Puerto 5000
✅ Frontend HTML - Puerto 8000
✅ OCR con Tesseract
✅ Procesamiento de imágenes
✅ RAG/Búsqueda local
✅ Google Search API integrada
✅ Listo para deployment

**Última actualización:** Enero 2024
**Versión:** 1.0
