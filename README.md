# Google Search AI - Sistema de Búsqueda Inteligente

Sistema completo de búsqueda integrada con Google Search API, base de datos PostgreSQL e interfaz web tipo chat para que los usuarios de tu empresa busquen archivos y documentos.

## 🚀 Características

- **Búsqueda Dual**: Búsqueda local en base de datos PostgreSQL + Google Search API
- **Interfaz Chat**: Interfaz web moderna y responsiva tipo chat
- **📤 Carga de Archivos**: Los usuarios pueden subir archivos para entrenar la IA
- **Historial de Búsquedas**: Registro automático de búsquedas por usuario
- **API REST**: Backend robusto en Python con Flask
- **Base de Datos**: PostgreSQL con soporte para búsqueda de texto completo
- **Escalable**: Arquitectura modular y fácil de extender

## 📋 Requisitos Previos

- Python 3.8+
- PostgreSQL 12+
- Clave API de Google Custom Search
- Motor de búsqueda personalizado de Google (Custom Search Engine ID)

## 🔧 Instalación

### 1. Configurar Base de Datos PostgreSQL

```bash
# Crear base de datos
createdb google_search_db

# Ejecutar script de esquema
psql -U postgres -d google_search_db -f database/schema.sql
```

### 2. Configurar Variables de Entorno

Copia el archivo de ejemplo y edítalo:

```bash
cp config/.env.example config/.env
```

Edita `config/.env` con tus credenciales:

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=google_search_db
DB_USER=postgres
DB_PASSWORD=tu_contraseña

GOOGLE_API_KEY=tu_api_key_de_google
GOOGLE_SEARCH_ENGINE_ID=tu_search_engine_id

FLASK_ENV=development
SECRET_KEY=tu_clave_secreta_aqui
```

### 3. Obtener Credenciales de Google

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto
3. Habilita la API "Custom Search API"
4. Crea credenciales (API Key)
5. Ve a [Google Custom Search](https://cse.google.com/cse/)
6. Crea un motor de búsqueda personalizado y obtén el ID

### 4. Instalar Dependencias Python

```bash
python -m venv venv

# Activar entorno virtual
# En Windows:
venv\Scripts\activate
# En macOS/Linux:
source venv/bin/activate

# Instalar paquetes
pip install -r requirements.txt
```

## ▶️ Ejecutar Aplicación

### Backend (Terminal 1):

```bash
cd backend
python app.py
```

El servidor se ejecutará en `http://localhost:5000`

### Frontend (Terminal 2):

Abre el archivo `frontend/index.html` en tu navegador:

```bash
# Opción 1: Abrirlo directamente
# frontend/index.html

# Opción 2: Usar un servidor web local
cd frontend
python -m http.server 8000
# Luego ve a http://localhost:8000
```

## 📡 API Endpoints

### Búsqueda Unificada

```bash
POST /api/search
Content-Type: application/json

{
  "query": "termino de búsqueda",
  "user_id": "usuario123"
}

Response:
{
  "query": "termino de búsqueda",
  "local_results": [...],
  "google_results": [...],
  "total_results": 15,
  "user_id": "usuario123"
}
```

### 📤 Carga de Archivos (NUEVO)

```bash
POST /api/upload
Content-Type: multipart/form-data

file: [archivo a subir]

Response:
{
  "success": true,
  "title": "nombre_archivo",
  "document_id": 123,
  "content_length": 5000,
  "message": "File uploaded and indexed successfully"
}
```

**Archivos soportados**: `.txt`, `.pdf`, `.doc`, `.docx`, `.csv`, `.md`  
**Tamaño máximo**: 10 MB

### Documentos

```bash
# Listar todos
GET /api/documents?limit=20&offset=0

# Agregar documento
POST /api/documents
{
  "title": "Titulo del documento",
  "content": "Contenido del documento",
  "file_path": "/path/to/file",
  "source_type": "web"
}

# Obtener específico
GET /api/documents/<id>

# Actualizar
PUT /api/documents/<id>
{
  "title": "Nuevo titulo",
  "content": "Nuevo contenido"
}

# Eliminar
DELETE /api/documents/<id>
```

### Historial de Búsquedas

```bash
GET /api/search-history/<user_id>?limit=50
```

### Estadísticas

```bash
GET /api/stats

Response:
{
  "total_documents": 42,
  "google_search_enabled": true
}
```

### Health Check

```bash
GET /api/health
```

## 🗂️ Estructura del Proyecto

```
IA google/
├── backend/
│   ├── app.py                 # Aplicación Flask principal
│   ├── config.py             # Configuración
│   ├── models.py             # Modelos SQLAlchemy
│   ├── database_service.py   # Operaciones de BD
│   └── google_search.py      # Integración de Google Search
├── frontend/
│   ├── index.html            # Interfaz web
│   ├── styles.css            # Estilos
│   └── script.js             # Lógica del cliente
├── database/
│   └── schema.sql            # Esquema PostgreSQL
├── config/
│   └── .env.example          # Variables de entorno
└── requirements.txt          # Dependencias Python
```

## 🔍 Características de la Interfaz Web

- **Chat Moderno**: Interfaz tipo chat para búsquedas
- **Historial**: Muestra búsquedas recientes en la barra lateral
- **Resultados Duales**: Muestra resultados locales y de Google por separado
- **Configuración**: Permite cambiar API URL, ID de usuario y opciones
- **Responsive**: Funciona en desktop y móvil
- **Estado en Tiempo Real**: Carga de documento contador

## 📊 Importar Documentos

Opción 1: Usar la API REST

```bash
curl -X POST http://localhost:5000/api/documents \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Mi Documento",
    "content": "Contenido del documento...",
    "file_path": "/documentos/archivo.pdf",
    "source_type": "pdf"
  }'
```

Opción 2: Script Python

```python
import requests

documents = [
    {"title": "Doc 1", "content": "Contenido 1", "source_type": "file"},
    {"title": "Doc 2", "content": "Contenido 2", "source_type": "web"},
]

for doc in documents:
    requests.post("http://localhost:5000/api/documents", json=doc)
```

## 🛠️ Desarrollo y Extensiones

### Agregar Búsqueda de Texto Completo

El schema ya incluye la extensión `pg_trgm`. Para activar búsqueda completa:

```sql
CREATE INDEX idx_documents_content_gin ON documents USING gin (content gin_trgm_ops);
```

### Conectar a Diferentes Tipos de Archivos

Modifica `database_service.py` para procesar:
- PDFs (usa `PyPDF2`)
- Word (usa `python-docx`)
- Excel (usa `openpyxl`)

### Autenticación de Usuarios

Agrega a `app.py`:

```python
from flask_login import LoginManager, UserMixin
# ... configurar autenticación
```

## 📝 Troubleshooting

### Error de Conexión a BD

```
Error: could not connect to server
```

**Solución**: Verifica que PostgreSQL está corriendo y las credenciales en `.env` son correctas.

### Error de API de Google

```
403 Forbidden - Invalid API key
```

**Solución**: Verifica tu `GOOGLE_API_KEY` y `GOOGLE_SEARCH_ENGINE_ID` en `.env`.

### Frontend no carga resultados

**Solución**: Asegúrate que CORS está habilitado y el servidor backend está corriendo en el puerto correcto.

## 🚀 Deployment

### Producción con Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend:app
```

### Docker (Próximamente)

Se proporcionará `Dockerfile` para containerizar la aplicación.

## 📄 Licencia

Proyecto interno para uso empresarial.

## 👥 Soporte

Para preguntas o problemas, contacta al equipo de desarrollo.
