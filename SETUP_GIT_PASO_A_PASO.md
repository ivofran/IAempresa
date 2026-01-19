# ✅ PASOS PARA INICIALIZAR GIT Y DEPLOYAR EN SERVIDOR

## PASO 1: Instalar Git (Windows)

### Opción A: Instalador Oficial (Recomendado)
1. Descargar: https://git-scm.com/download/win
2. Ejecutar instalador
3. **IMPORTANTE**: Marcar opción "Add Git to PATH"
4. Completar instalación
5. **Reiniciar PowerShell**

### Opción B: Windows Package Manager
```powershell
# En PowerShell como administrador:
winget install Git.Git
```

### Opción C: Chocolatey
```powershell
# Si tienes Chocolatey instalado:
choco install git -y
```

### Verificar Instalación
```powershell
git --version
# Debe mostrar: git version 2.x.x.windows.x
```

---

## PASO 2: Inicializar Repositorio Git Localmente

Después de instalar Git:

```powershell
# 1. Cambiar a directorio del proyecto
cd "c:\Users\Implementador\IA google"

# 2. Crear repositorio
git init

# 3. Configurar usuario (una sola vez)
git config --global user.name "Tu Nombre"
git config --global user.email "tu.email@gmail.com"

# 4. Agregar todos los archivos
git add -A

# 5. Crear commit inicial
git commit -m "Initial: Exanet AI - Sistema completo de búsqueda e IA multimodal con OCR, RAG y procesamiento de documentos"

# 6. Verificar
git log --oneline
```

**Resultado esperado:**
```
1234567 (HEAD -> master) Initial: Exanet AI - Sistema completo...
```

---

## PASO 3: Crear Repositorio Remoto (GitHub)

### 3.1 Crear Cuenta GitHub (si no la tienes)
1. Ir a https://github.com/signup
2. Completar registro
3. Verificar correo

### 3.2 Crear Nuevo Repositorio
1. Ir a https://github.com/new
2. Nombre: `exanet-ai`
3. Descripción: `Sistema de búsqueda e IA multimodal con OCR y RAG`
4. **Seleccionar PRIVATE** (importante para código empresarial)
5. Click en "Create repository"

### 3.3 Conectar Repositorio Remoto
Después de crear el repositorio en GitHub, copiar la URL HTTPS (normalmente: `https://github.com/tuusuario/exanet-ai.git`)

En PowerShell, ejecutar:

```powershell
# Conectar repositorio remoto
git remote add origin https://github.com/tuusuario/exanet-ai.git

# Cambiar rama a main (por defecto GitHub usa main)
git branch -M main

# Hacer push (subir código)
git push -u origin main

# Verificar (opcional)
git remote -v
```

**Resultado esperado:**
```
origin  https://github.com/tuusuario/exanet-ai.git (fetch)
origin  https://github.com/tuusuario/exanet-ai.git (push)
```

---

## PASO 4: Clonar en Servidor Linux

### 4.1 Conectar al Servidor
```bash
# Desde tu máquina local
ssh usuario@tu-servidor.com

# O usar WSL2 si tienes Windows
wsl
```

### 4.2 Preparar Servidor
```bash
# Instalar dependencias del sistema
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3.10 python3.10-venv python3-pip
sudo apt install -y git

# Tesseract (importante para OCR)
sudo apt install -y tesseract-ocr tesseract-ocr-spa

# PostgreSQL (opcional)
sudo apt install -y postgresql postgresql-contrib

# Supervisor (para mantener servicios activos)
sudo apt install -y supervisor nginx
```

### 4.3 Clonar Repositorio
```bash
# Crear directorio
sudo mkdir -p /home/exanet
sudo chown -R $USER:$USER /home/exanet
cd /home/exanet

# Clonar repositorio (si es privado, necesitarás SSH keys o credenciales)
# Opción 1: Con HTTPS
git clone https://github.com/tuusuario/exanet-ai.git
cd exanet-ai

# Opción 2: Con SSH (más seguro)
# Primero, agregar SSH key a GitHub: https://github.com/settings/keys
git clone git@github.com:tuusuario/exanet-ai.git
cd exanet-ai
```

### 4.4 Crear Virtual Environment
```bash
# Crear entorno
python3.10 -m venv venv

# Activar
source venv/bin/activate

# Actualizar pip
pip install --upgrade pip setuptools wheel
```

### 4.5 Instalar Dependencias Python
```bash
# Backend
pip install -r requirements.txt
pip install -r backend/requirements.txt

# Dependencias adicionales
pip install gunicorn  # Para producción
```

### 4.6 Configurar Variables de Entorno
```bash
# Copiar archivo de ejemplo
cp config/.env.example config/.env

# Editar con tus credenciales
nano config/.env

# Agregar:
# GOOGLE_API_KEY=tu-clave-aqui
# SEARCH_ENGINE_ID=tu-id-aqui
# GEMINI_API_KEY=tu-clave-gemini (opcional)
# FLASK_ENV=production
# SECRET_KEY=clave-aleatoria-larga
```

Para generar SECRET_KEY:
```python
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 4.7 Crear Directorios Necesarios
```bash
mkdir -p backend/uploads/{documents,images}
mkdir -p backend/logs
mkdir -p frontend/logs
chmod 755 backend/uploads
```

### 4.8 Configurar Supervisor

Crear archivo `/etc/supervisor/conf.d/exanet-backend.conf`:
```bash
sudo nano /etc/supervisor/conf.d/exanet-backend.conf
```

Contenido:
```ini
[program:exanet-backend]
directory=/home/exanet/exanet-ai/backend
command=/home/exanet/exanet-ai/venv/bin/python start_server.py
user=exanet
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/exanet/exanet-ai/backend/logs/backend.log
environment=PATH="/home/exanet/exanet-ai/venv/bin",FLASK_ENV=production
```

Crear archivo `/etc/supervisor/conf.d/exanet-frontend.conf`:
```bash
sudo nano /etc/supervisor/conf.d/exanet-frontend.conf
```

Contenido:
```ini
[program:exanet-frontend]
directory=/home/exanet/exanet-ai/frontend
command=/home/exanet/exanet-ai/venv/bin/python -m http.server 8000 --bind 0.0.0.0
user=exanet
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/exanet/exanet-ai/frontend/logs/frontend.log
```

### 4.9 Iniciar Servicios
```bash
# Recargar supervisor
sudo supervisorctl reread
sudo supervisorctl update

# Iniciar servicios
sudo supervisorctl start exanet-backend
sudo supervisorctl start exanet-frontend

# Verificar estado
sudo supervisorctl status
```

### 4.10 Configurar Nginx (Opcional)
```bash
sudo nano /etc/nginx/sites-available/exanet
```

Contenido:
```nginx
upstream backend {
    server 127.0.0.1:5000;
}

upstream frontend {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name tu-dominio.com;

    location / {
        proxy_pass http://frontend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        client_max_body_size 50M;
    }
}
```

```bash
# Habilitar
sudo ln -s /etc/nginx/sites-available/exanet /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## PASO 5: Verificar Deployment

```bash
# Verificar servicios
sudo supervisorctl status

# Ver logs
tail -f /home/exanet/exanet-ai/backend/logs/backend.log
tail -f /home/exanet/exanet-ai/frontend/logs/frontend.log

# Probar API
curl http://localhost:5000/api/health

# Verificar desde navegador
# Frontend: http://tu-servidor:8000
# API: http://tu-servidor:5000/api/health
```

---

## ACTUALIZAR CÓDIGO DESPUÉS DE CAMBIOS

Cuando hagas cambios en tu máquina local:

```powershell
# Local (Windows)
cd "c:\Users\Implementador\IA google"
git add -A
git commit -m "Descripcion de cambios"
git push origin main
```

En el servidor:

```bash
cd /home/exanet/exanet-ai
git pull origin main
sudo supervisorctl restart exanet-backend exanet-frontend
```

---

## TROUBLESHOOTING

### Git no reconocido después de instalar
- Reiniciar PowerShell completamente
- Si persiste, reinstalar Git seleccionando "Add to PATH"

### Error "Permission denied" en servidor
```bash
sudo chown -R exanet:exanet /home/exanet/exanet-ai
sudo chmod 755 /home/exanet/exanet-ai
```

### Backend no responde
```bash
sudo supervisorctl restart exanet-backend
tail -f /home/exanet/exanet-ai/backend/logs/backend.log
```

### Tesseract not found
```bash
sudo apt install -y tesseract-ocr
which tesseract  # Verificar
```

---

## REFERENCIAS ÚTILES

- Git Docs: https://git-scm.com/doc
- GitHub Docs: https://docs.github.com
- Python Docs: https://docs.python.org/3/
- Flask Docs: https://flask.palletsprojects.com/
- Supervisor Docs: http://supervisord.org/

---

**Última actualización:** Enero 2024
**Versión:** 1.0

¡Listo para deployment! Si tienes dudas, revisar la sección TROUBLESHOOTING.
