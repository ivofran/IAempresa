# 📦 Guía de Despliegue en Servidor

## 🚀 Opción 1: Despliegue con Docker (RECOMENDADO)

### Requisitos
- Docker 20.10+
- Docker Compose 1.29+
- Dominio (opcional, para SSL)

### Pasos de despliegue

#### 1. Preparar servidor
```bash
# Ubuntu/Debian
sudo apt update && sudo apt upgrade -y
sudo apt install -y docker.io docker-compose git

# Agregar usuario actual a grupo docker
sudo usermod -aG docker $USER
newgrp docker
```

#### 2. Clonar repositorio
```bash
cd /home/appuser
git clone https://github.com/tu-usuario/ia-google.git
cd ia-google
```

#### 3. Configurar variables de entorno
```bash
cp config/.env.example config/.env
nano config/.env
# Editar con tus credenciales de API
```

#### 4. Crear certificados SSL (opcional, para HTTPS)
```bash
# Con Let's Encrypt
sudo apt install certbot
sudo certbot certonly --standalone -d tu-dominio.com
# Los certificados se guardarán en /etc/letsencrypt/live/

# Copiar a directorio del proyecto
mkdir -p ssl
sudo cp /etc/letsencrypt/live/tu-dominio.com/fullchain.pem ssl/
sudo cp /etc/letsencrypt/live/tu-dominio.com/privkey.pem ssl/
sudo chown $USER:$USER ssl/*
```

#### 5. Compilar e iniciar contenedores
```bash
docker-compose up -d

# Verificar que todos los contenedores están corriendo
docker-compose ps
```

#### 6. Verificar estado
```bash
# Ver logs del backend
docker-compose logs -f backend

# Ver logs de nginx
docker-compose logs -f nginx

# Probar la aplicación
curl http://localhost
curl http://localhost/api/test
```

### URLs de acceso
- Frontend: http://tu-servidor-ip
- Backend API: http://tu-servidor-ip/api/
- PostgreSQL: localhost:5432

### Comandos útiles

```bash
# Detener todos los contenedores
docker-compose down

# Reiniciar servicios
docker-compose restart

# Ver logs en tiempo real
docker-compose logs -f

# Entrar a la base de datos
docker-compose exec postgres psql -U postgres -d google_search_db

# Backup de base de datos
docker-compose exec postgres pg_dump -U postgres google_search_db > backup.sql

# Restaurar base de datos
docker-compose exec -T postgres psql -U postgres google_search_db < backup.sql

# Ejecutar comando en contenedor
docker-compose exec backend python script.py
```

---

## 🐧 Opción 2: Despliegue Tradicional (Linux)

### Requisitos
- Ubuntu 20.04+ o CentOS 8+
- Python 3.9+
- PostgreSQL 12+
- Nginx 1.18+

### Pasos de despliegue

#### 1. Preparar servidor
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv postgresql postgresql-contrib nginx supervisor curl git
```

#### 2. Crear usuario para la aplicación
```bash
sudo useradd -m -s /bin/bash appuser
sudo su - appuser
```

#### 3. Clonar repositorio
```bash
git clone https://github.com/tu-usuario/ia-google.git
cd ia-google
```

#### 4. Crear entorno virtual
```bash
python3 -m venv venv
source venv/bin/activate
```

#### 5. Instalar dependencias
```bash
cd backend
pip install -r requirements.txt
pip install gunicorn
```

#### 6. Configurar variables de entorno
```bash
cp ../config/.env.example ../config/.env
nano ../config/.env
# Editar con tus credenciales
```

#### 7. Crear base de datos
```bash
sudo -u postgres psql <<EOF
CREATE DATABASE google_search_db;
CREATE USER google_user WITH PASSWORD 'tu-contraseña-segura';
ALTER ROLE google_user SET client_encoding TO 'utf8';
ALTER ROLE google_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE google_user SET default_transaction_deferrable TO on;
ALTER ROLE google_user SET default_transaction_read_committed TO on;
GRANT ALL PRIVILEGES ON DATABASE google_search_db TO google_user;
\c google_search_db
\i ../database/schema.sql
EOF
```

#### 8. Crear archivo de servicio Systemd
```bash
sudo tee /etc/systemd/system/ia-google-backend.service > /dev/null <<'EOF'
[Unit]
Description=IA Google Backend Service
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=notify
User=appuser
WorkingDirectory=/home/appuser/ia-google/backend
ExecStart=/home/appuser/ia-google/venv/bin/gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind 127.0.0.1:5000 \
    --timeout 120 \
    --access-logfile /var/log/ia-google/access.log \
    --error-logfile /var/log/ia-google/error.log \
    app:app

Environment="PATH=/home/appuser/ia-google/venv/bin"
EnvironmentFile=/home/appuser/ia-google/config/.env

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo mkdir -p /var/log/ia-google
sudo chown appuser:appuser /var/log/ia-google
```

#### 9. Habilitar servicio
```bash
sudo systemctl daemon-reload
sudo systemctl enable ia-google-backend
sudo systemctl start ia-google-backend
sudo systemctl status ia-google-backend
```

#### 10. Configurar Nginx como reverse proxy
```bash
sudo tee /etc/nginx/sites-available/ia-google > /dev/null <<'EOF'
upstream ia_google_backend {
    server 127.0.0.1:5000;
    keepalive 32;
}

server {
    listen 80;
    server_name tu-dominio.com www.tu-dominio.com;
    
    # Redirigir HTTP a HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name tu-dominio.com www.tu-dominio.com;

    ssl_certificate /etc/letsencrypt/live/tu-dominio.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tu-dominio.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    gzip on;
    gzip_types text/plain text/css text/javascript application/json application/javascript;

    root /home/appuser/ia-google/frontend;
    index index.html;

    # Frontend
    location / {
        try_files $uri $uri/ /index.html;
    }

    # API
    location /api/ {
        proxy_pass http://ia_google_backend;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
        proxy_connect_timeout 120s;
    }

    # Logs
    access_log /var/log/nginx/ia-google_access.log;
    error_log /var/log/nginx/ia-google_error.log;
}
EOF

sudo ln -s /etc/nginx/sites-available/ia-google /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

#### 11. Instalar certificado SSL
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d tu-dominio.com -d www.tu-dominio.com
```

#### 12. Verificar estado
```bash
# Ver estado del servicio
sudo systemctl status ia-google-backend

# Ver logs
sudo tail -f /var/log/ia-google/error.log
sudo tail -f /var/log/ia-google/access.log

# Probar la aplicación
curl https://tu-dominio.com
curl https://tu-dominio.com/api/test
```

---

## 🔄 Actualizaciones

### Con Docker
```bash
cd /home/appuser/ia-google

# Actualizar código
git pull origin main

# Reconstruir imágenes
docker-compose build

# Reiniciar servicios
docker-compose up -d
```

### Tradicional
```bash
cd /home/appuser/ia-google

# Actualizar código
git pull origin main

# Activar venv
source venv/bin/activate

# Actualizar dependencias
cd backend
pip install -r requirements.txt

# Reiniciar servicio
sudo systemctl restart ia-google-backend
```

---

## 📊 Monitoreo

### Docker
```bash
# Recursos del contenedor
docker stats

# Logs en tiempo real
docker-compose logs -f --tail=100
```

### Tradicional
```bash
# Estado del servicio
sudo systemctl status ia-google-backend

# Monitorar logs
sudo journalctl -u ia-google-backend -f

# Uso de recursos del servicio Python
ps aux | grep gunicorn
```

---

## 🔐 Seguridad

### Configurar Firewall
```bash
sudo ufw enable
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw status
```

### Backup automático de BD
```bash
# Crear script de backup
sudo tee /usr/local/bin/backup-ia-google.sh > /dev/null <<'EOF'
#!/bin/bash
BACKUP_DIR="/home/appuser/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# Con Docker
docker-compose exec -T postgres pg_dump -U postgres google_search_db > $BACKUP_DIR/db_$TIMESTAMP.sql

# O Tradicional
# pg_dump -U postgres google_search_db > $BACKUP_DIR/db_$TIMESTAMP.sql

# Guardar últimos 7 días
find $BACKUP_DIR -name "db_*.sql" -mtime +7 -delete

echo "Backup completado: $BACKUP_DIR/db_$TIMESTAMP.sql"
EOF

sudo chmod +x /usr/local/bin/backup-ia-google.sh

# Agregar a crontab (ejecutar diariamente a las 2 AM)
sudo crontab -e
# Agregar: 0 2 * * * /usr/local/bin/backup-ia-google.sh
```

---

## 🆘 Troubleshooting

### Backend no responde
```bash
# Docker
docker-compose logs backend | tail -50

# Tradicional
sudo journalctl -u ia-google-backend -n 50
```

### Errores de base de datos
```bash
# Verificar conexión
docker-compose exec postgres pg_isready -U postgres

# O
psql -U postgres -h localhost -c "SELECT 1"
```

### Certificado SSL vencido
```bash
# Renovar automáticamente
sudo certbot renew

# O manual
sudo certbot renew --force-renewal
sudo systemctl reload nginx
```

---

## 📞 Soporte

Para problemas adicionales, consulta:
- [Documentación de Flask](https://flask.palletsprojects.com/)
- [Documentación de Nginx](https://nginx.org/en/docs/)
- [Documentación de Docker](https://docs.docker.com/)
- [Documentación de PostgreSQL](https://www.postgresql.org/docs/)
