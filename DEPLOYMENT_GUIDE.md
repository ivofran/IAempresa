# 🚀 GUÍA DE DEPLOYMENT - Exanet AI

## Paso 1: Preparar el Repositorio Git Localmente

```bash
# Si no has iniciado Git:
cd "c:\Users\Implementador\IA google"

# Inicializar repositorio
git init

# Agregar todos los archivos
git add -A

# Crear primer commit
git commit -m "Initial commit: Exanet AI - Sistema completo de búsqueda e IA multimodal"
```

Si Git no está en el PATH de Windows, usa Git Bash que viene con Git:
- Click derecho en la carpeta → "Git Bash Here"
- Ejecuta los comandos anteriores

## Paso 2: Crear Repositorio Remoto

### Opción A: GitHub
1. Ir a https://github.com/new
2. Crear repositorio privado (recomendado para código empresarial)
3. Copiar URL: `https://github.com/tuusuario/exanet-ai.git`
4. Ejecutar:
```bash
git remote add origin https://github.com/tuusuario/exanet-ai.git
git branch -M main
git push -u origin main
```

### Opción B: GitLab
1. Ir a https://gitlab.com/projects/new
2. Crear repositorio privado
3. Copiar URL
4. Ejecutar:
```bash
git remote add origin https://gitlab.com/tuusuario/exanet-ai.git
git branch -M main
git push -u origin main
```

### Opción C: Servidor Git Privado (Gitea, Gitolite)
1. Contactar administrador del servidor
2. Obtener URL remota
3. Ejecutar:
```bash
git remote add origin <tu-url-remota>
git push -u origin main
```

## Paso 3: Desplegar en Linux/Ubuntu Server

### 3.1 Clonar el Repositorio

```bash
# En tu servidor Linux
sudo mkdir -p /home/exanet
cd /home/exanet

# Clonar (requiere acceso al repositorio)
git clone https://github.com/tuusuario/exanet-ai.git
cd exanet-ai
```

### 3.2 Instalar Dependencias del Sistema

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Python y pip
sudo apt install -y python3.10 python3.10-venv python3-pip

# Tesseract OCR (necesario para procesamiento de imágenes)
sudo apt install -y tesseract-ocr tesseract-ocr-spa

# PostgreSQL (opcional pero recomendado para producción)
sudo apt install -y postgresql postgresql-contrib

# Supervisor (para mantener servicios activos)
sudo apt install -y supervisor

# Nginx (servidor web/proxy reverso, opcional)
sudo apt install -y nginx
```

### 3.3 Crear Virtual Environment

```bash
cd /home/exanet/exanet-ai

# Crear entorno virtual
python3.10 -m venv venv

# Activar entorno
source venv/bin/activate

# Actualizar pip
pip install --upgrade pip setuptools wheel
```

### 3.4 Instalar Dependencias Python

```bash
# Backend
pip install -r requirements.txt
pip install -r backend/requirements.txt

# Dependencia adicional para producción
pip install gunicorn  # WSGI server
pip install python-dotenv
```

### 3.5 Configurar Variables de Entorno

```bash
# Copiar y editar archivo de configuración
cp config/.env.example config/.env
nano config/.env

# Editar y añadir:
# GOOGLE_API_KEY=tu-api-key
# SEARCH_ENGINE_ID=tu-search-engine-id
# GEMINI_API_KEY=tu-gemini-key (opcional)
# FLASK_ENV=production
# SECRET_KEY=tu-secret-key-generado-aleatoriamente
```

Para generar SECRET_KEY:
```python
python3 -c "import secrets; print(secrets.token_hex(32))"
```

### 3.6 Crear Directorios Necesarios

```bash
# Directorio para uploads
mkdir -p backend/uploads/documents
mkdir -p backend/uploads/images
mkdir -p backend/logs
mkdir -p frontend/logs

# Permisos
chmod 755 backend/uploads
chmod 755 backend/uploads/documents
chmod 755 backend/uploads/images
```

### 3.7 Configurar PostgreSQL (Opcional)

```bash
# Crear base de datos
sudo -u postgres psql

# En la consola PostgreSQL:
CREATE DATABASE exanet_db;
CREATE USER exanet WITH PASSWORD 'tu-contraseña-segura';
GRANT ALL PRIVILEGES ON DATABASE exanet_db TO exanet;
\q

# Ejecutar schema
psql -U exanet -d exanet_db < database/schema.sql
```

### 3.8 Configurar Supervisor para Backend

```bash
# Crear archivo de configuración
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

```bash
# Recargar supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start exanet-backend
```

### 3.9 Configurar Supervisor para Frontend

```bash
# Crear archivo de configuración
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

```bash
# Recargar supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start exanet-frontend
```

### 3.10 Configurar Nginx (Opcional pero Recomendado)

```bash
# Crear configuración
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
    server_name tudominio.com www.tudominio.com;

    # Redireccionar HTTP a HTTPS (opcional)
    # return 301 https://$server_name$request_uri;

    # Frontend
    location / {
        proxy_pass http://frontend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # API Backend
    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Para uploads grandes
        client_max_body_size 50M;
    }
}
```

```bash
# Habilitar el sitio
sudo ln -s /etc/nginx/sites-available/exanet /etc/nginx/sites-enabled/
sudo nginx -t  # Verificar configuración
sudo systemctl restart nginx
```

## Paso 4: Configurar SSL/TLS (HTTPS)

```bash
# Instalar Certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtener certificado
sudo certbot --nginx -d tudominio.com -d www.tudominio.com

# Auto-renovación (se configura automáticamente)
sudo systemctl status certbot.timer
```

## Paso 5: Verificar Servicios

```bash
# Estado de supervisor
sudo supervisorctl status

# Logs
tail -f /home/exanet/exanet-ai/backend/logs/backend.log
tail -f /home/exanet/exanet-ai/frontend/logs/frontend.log

# Verificar puertos
sudo netstat -tlnp | grep -E '5000|8000|80|443'
```

## Paso 6: Verificación Final

1. **Backend**: Visita `http://tuservidor:5000/api/health` o desde tu proxy `http://tudominio.com/api/health`
2. **Frontend**: Accede a `http://tudominio.com`
3. **Busca un documento** para verificar que todo funciona

## Troubleshooting

### Backend no responde
```bash
sudo supervisorctl restart exanet-backend
tail -f /home/exanet/exanet-ai/backend/logs/backend.log
```

### Permiso denegado en uploads
```bash
sudo chown -R exanet:exanet /home/exanet/exanet-ai/backend/uploads
sudo chmod 755 /home/exanet/exanet-ai/backend/uploads
```

### Tesseract no encontrado
```bash
# Verificar instalación
which tesseract
tesseract --version

# Si no está instalado:
sudo apt install -y tesseract-ocr
```

### Problemas de base de datos
```bash
# Verificar PostgreSQL
sudo systemctl status postgresql

# Ver logs
tail -f /var/log/postgresql/postgresql-*.log
```

## Mantenimiento

### Backup de datos
```bash
# Backup de base de datos
sudo -u postgres pg_dump exanet_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Backup de uploads
tar -czf uploads_backup_$(date +%Y%m%d_%H%M%S).tar.gz backend/uploads/
```

### Actualizar código
```bash
cd /home/exanet/exanet-ai
git pull origin main
sudo supervisorctl restart exanet-backend exanet-frontend
```

### Monitoreo
```bash
# Ver CPU/memoria
watch -n 1 'ps aux | grep -E "[p]ython|[s]uperviso"'

# Ver conexiones activas
watch -n 1 'netstat -tlnp | grep -E "5000|8000"'
```

## Soporte y Documentación

- Documentación técnica: `/home/exanet/exanet-ai/README.md`
- API endpoints: Consulta `backend/app.py`
- Procesamiento de imágenes: `/home/exanet/exanet-ai/GUIA_RAPIDA_IMAGENES.md`

---

**Última actualización**: 2024
**Versión**: 1.0
