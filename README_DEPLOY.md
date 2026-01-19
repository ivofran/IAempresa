# 🎥 Sistema de Búsqueda AI con Chat - Google Search + Gemini

Sistema integral de búsqueda empresarial que combina búsqueda local, Google Search API e IA (Gemini) con interfaz chat moderna y mascota GUARDIÁN.

## 🚀 Características

- **Chat inteligente** con IA Gemini integrado
- **Búsqueda unificada**: Archivos locales + Google Search API
- **Carga de documentos**: PDF, Excel, Word, etc. (hasta 50MB)
- **Mascota GUARDIÁN**: Personaje animado tipo cámara de seguridad con 6 estados
- **Interfaz premium**: Diseño minimalista futurista con glassmorphism
- **Historial de búsquedas** por usuario
- **Estadísticas**: Panel de uso y documentos

## 📁 Estructura del Proyecto

```
.
├── backend/                      # Aplicación Flask
│   ├── app.py                    # Servidor principal
│   ├── config.py                 # Configuración
│   ├── models.py                 # Modelos de BD
│   ├── database_service.py       # Operaciones de BD
│   ├── google_search.py          # Integración Google Search
│   ├── gemini_service.py         # Integración Gemini AI
│   ├── image_routes.py           # Rutas para upload de archivos
│   ├── local_store.py            # Almacenamiento local
│   ├── requirements.txt          # Dependencias Python
│   └── uploads/                  # Archivos subidos
│
├── frontend/                     # Aplicación web
│   ├── index.html                # HTML principal
│   ├── script.js                 # Lógica JavaScript
│   ├── styles.css                # Estilos CSS
│   ├── upload-guide.html         # Guía de carga
│   └── img/                      # Imágenes
│
├── database/                     # Base de datos
│   └── schema.sql                # Esquema PostgreSQL
│
├── config/                       # Configuración
│   └── .env.example              # Variables de entorno (plantilla)
│
└── README.md                     # Este archivo
```

## 🔧 Requisitos

- Python 3.8+
- PostgreSQL 12+ (opcional, funciona sin BD)
- Node.js 14+ (opcional, solo si usas build tools)
- API Keys:
  - Google Custom Search API
  - Google Gemini API

## ⚙️ Instalación Local

### 1. Clonar el repositorio

```bash
git clone <tu-url-repo>
cd 'IA google'
```

### 2. Configurar variables de entorno

```bash
cp config/.env.example config/.env
# Editar config/.env con tus credenciales
```

Variables necesarias en `.env`:
```
FLASK_ENV=development
GOOGLE_API_KEY=tu-api-key
GOOGLE_SEARCH_ENGINE_ID=tu-search-engine-id
GEMINI_API_KEY=tu-gemini-key
DATABASE_URL=postgresql://user:pass@localhost:5432/google_search_db
```

### 3. Instalar dependencias Python

```bash
cd backend
pip install -r requirements.txt
```

### 4. Inicializar base de datos (opcional)

```bash
psql -U postgres
CREATE DATABASE google_search_db;
\c google_search_db
\i ../database/schema.sql
\q
```

### 5. Ejecutar los servidores

**Terminal 1 - Backend (Flask)**
```bash
cd backend
python app.py
# Servidor corriendo en http://localhost:5000
```

**Terminal 2 - Frontend**
```bash
cd frontend
python -m http.server 8000
# Acceder a http://localhost:8000
```

## 🚀 Despliegue en Servidor

### Opción 1: Servidor Linux con Gunicorn + Nginx

#### Preparar servidor

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3-pip python3-venv nginx supervisor postgresql

# Crear usuario para la app
sudo useradd -m appuser
sudo su - appuser
```

#### Clonar y configurar aplicación

```bash
git clone <tu-url-repo> ~/IA-google
cd ~/IA-google

# Crear venv
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
cd backend
pip install -r requirements.txt
pip install gunicorn
```

#### Crear archivo de servicio Systemd

```bash
sudo tee /etc/systemd/system/ia-google-backend.service > /dev/null <<EOF
[Unit]
Description=IA Google Backend Service
After=network.target postgresql.service

[Service]
Type=notify
User=appuser
WorkingDirectory=/home/appuser/IA-google/backend
Environment="PATH=/home/appuser/IA-google/venv/bin"
EnvironmentFile=/home/appuser/IA-google/config/.env
ExecStart=/home/appuser/IA-google/venv/bin/gunicorn \
    --workers 4 \
    --worker-class sync \
    --bind 0.0.0.0:5000 \
    --access-logfile /var/log/IA-google/access.log \
    --error-logfile /var/log/IA-google/error.log \
    app:app

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable ia-google-backend
sudo systemctl start ia-google-backend
```

#### Configurar Nginx

```bash
sudo tee /etc/nginx/sites-available/IA-google > /dev/null <<EOF
upstream IA_google_backend {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name tu-dominio.com www.tu-dominio.com;

    # Redirigir HTTP a HTTPS
    return 301 https://\$server_name\$request_uri;
}

server {
    listen 443 ssl http2;
    server_name tu-dominio.com www.tu-dominio.com;

    # Certificados SSL (usar Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/tu-dominio.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tu-dominio.com/privkey.pem;

    # Compresión
    gzip on;
    gzip_types text/plain text/css text/javascript application/json application/javascript;

    # Frontend estático
    location / {
        root /home/appuser/IA-google/frontend;
        try_files \$uri \$uri/ /index.html;
    }

    # API Backend
    location /api/ {
        proxy_pass http://IA_google_backend;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 60s;
        proxy_connect_timeout 60s;
    }

    # Logs
    access_log /var/log/nginx/IA-google_access.log;
    error_log /var/log/nginx/IA-google_error.log;
}
EOF

sudo ln -s /etc/nginx/sites-available/IA-google /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

#### Instalar certificado SSL (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d tu-dominio.com -d www.tu-dominio.com
```

### Opción 2: Docker

#### Crear Dockerfile

```dockerfile
# Backend
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn
COPY backend/ .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

#### Crear docker-compose.yml

```yaml
version: '3.8'
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: google_search_db
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database/schema.sql:/docker-entrypoint-initdb.d/schema.sql
    ports:
      - "5432:5432"

  backend:
    build: ./backend
    environment:
      FLASK_ENV: production
      DATABASE_URL: postgresql://postgres:${DB_PASSWORD}@postgres:5432/google_search_db
      GOOGLE_API_KEY: ${GOOGLE_API_KEY}
      GOOGLE_SEARCH_ENGINE_ID: ${GOOGLE_SEARCH_ENGINE_ID}
      GEMINI_API_KEY: ${GEMINI_API_KEY}
    depends_on:
      - postgres
    ports:
      - "5000:5000"
    volumes:
      - ./backend/uploads:/app/uploads

  frontend:
    image: nginx:alpine
    volumes:
      - ./frontend:/usr/share/nginx/html
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    ports:
      - "80:80"
    depends_on:
      - backend
```

#### Desplegar

```bash
docker-compose up -d
```

## 📊 Variables de Entorno Requeridas

```bash
# Flask
FLASK_ENV=production
SECRET_KEY=tu-clave-secreta

# Google APIs
GOOGLE_API_KEY=AIzaSy...
GOOGLE_SEARCH_ENGINE_ID=1234567890abc

# Gemini AI
GEMINI_API_KEY=AIzaSy...

# Base de datos
DATABASE_URL=postgresql://user:pass@localhost:5432/google_search_db

# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=5000
```

## 📝 Endpoints API

### Búsqueda y Chat
- `POST /api/search` - Búsqueda unificada
- `POST /api/chat` - Chat con IA

### Gestión de Documentos
- `POST /api/image/upload` - Subir archivo
- `POST /api/image/process` - Procesar archivo
- `GET /api/documents` - Listar documentos
- `DELETE /api/documents/<id>` - Eliminar documento

### Historial y Estadísticas
- `GET /api/search-history/<user_id>` - Historial de búsquedas
- `GET /api/stats` - Estadísticas generales

## 🔒 Seguridad

- CORS configurado para producción
- Rate limiting en endpoints
- Validación de archivos subidos
- Contraseñas en variables de entorno
- SSL/TLS en producción

## 📝 Logs

Backend:
```bash
tail -f /var/log/IA-google/error.log
tail -f /var/log/IA-google/access.log
```

Systemd:
```bash
sudo journalctl -u ia-google-backend -f
```

## 🐛 Troubleshooting

### Backend no inicia
```bash
python backend/app.py
# Ver errores en consola
```

### Conexión a BD fallida
```bash
# Verificar si PostgreSQL está corriendo
psql -U postgres -c "SELECT 1;"
```

### Puerto ocupado
```bash
# Cambiar puerto en config.py o usar variable de entorno
SERVER_PORT=5001
```

### Errores de CORS
```python
# Verificar frontend/script.js
const API_URL = 'http://localhost:5000'; // Desarrollo
const API_URL = 'https://tu-dominio.com'; // Producción
```

## 📚 Documentación Adicional

- [Google Custom Search API](https://developers.google.com/custom-search/v1/overview)
- [Google Gemini API](https://ai.google.dev/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Nginx Documentation](https://nginx.org/en/docs/)

## 📄 Licencia

[Tu licencia aquí]

## 👤 Autor

Desarrollado por [Tu nombre/empresa]

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## ⚡ Stack Tecnológico

**Backend:**
- Python 3.11
- Flask
- SQLAlchemy
- PostgreSQL
- Google Custom Search API
- Google Gemini API

**Frontend:**
- HTML5
- CSS3 (Glassmorphism)
- Vanilla JavaScript
- No frameworks (lightweight)

**DevOps:**
- Docker
- Nginx
- Gunicorn
- Systemd
- Let's Encrypt SSL

---

**Última actualización:** Enero 2026
