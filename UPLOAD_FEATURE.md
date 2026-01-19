# 📤 Funcionalidad de Carga de Archivos

## Características

El sistema ahora permite a los usuarios subir archivos para entrenar la IA. Los archivos son procesados y almacenados en la base de datos para futuras búsquedas.

### Tipos de Archivos Soportados

- **TXT** - Archivos de texto plano
- **MD** - Archivos Markdown
- **CSV** - Hojas de cálculo en CSV
- **PDF** - Documentos PDF
- **DOCX** - Documentos Microsoft Word
- **DOC** - Documentos Word antiguos

### Límites

- **Tamaño máximo**: 10 MB por archivo
- **Archivos simultáneos**: Sin límite
- **Contenido**: Se procesan hasta 100 filas (CSV) o 20 páginas (PDF)

## Cómo Usar

### Desde la Interfaz Web

1. Abre `http://localhost:8000` en tu navegador
2. Haz clic en el botón **📎** (clip) junto al campo de búsqueda
3. Selecciona uno o más archivos
4. Los archivos se subirán automáticamente
5. Verás el progreso y estado de cada archivo

### Pasos del Proceso

1. **Selección**: Abre el diálogo de archivo
2. **Carga**: El archivo se sube al servidor
3. **Procesamiento**: El servidor extrae el texto del archivo
4. **Indexación**: El contenido se almacena en la base de datos
5. **Disponibilidad**: El contenido es inmediatamente buscable

### Estados del Archivo

- 🔄 **Subiendo**: El archivo está siendo cargado
- ✅ **Exitoso**: El archivo fue procesado correctamente
- ❌ **Error**: Hubo un problema al procesar el archivo

## API Endpoints

### POST /api/upload

Sube y procesa un archivo.

**Request:**
```
POST /api/upload
Content-Type: multipart/form-data

file: [archivo a subir]
```

**Response Success (201):**
```json
{
  "success": true,
  "title": "nombre_del_archivo",
  "document_id": 123,
  "content_length": 5000,
  "message": "File uploaded and indexed successfully"
}
```

**Response Error (400/500):**
```json
{
  "error": "Descripción del error"
}
```

## Instalación de Dependencias Adicionales

Para soporte completo de PDF y DOCX, instala:

```bash
pip install PyPDF2 python-docx
```

Si no están instaladas, el sistema seguirá funcionando pero mostrará un mensaje en esos tipos de archivo.

## Búsqueda de Contenido Cargado

Después de cargar archivos, puedes buscar su contenido:

1. Escribe tu consulta en el campo de búsqueda
2. El sistema buscará tanto documentos locales como resultados de Google
3. Los resultados mostrarán la fuente (📚 Documentos Locales o 🌐 Resultados Web)

## Ejemplo de Uso

1. Carga un documento sobre "Machine Learning"
2. Busca "qué es machine learning"
3. Verás resultados de tu documento + resultados de Google

## Gestión de Archivos

Los archivos cargados se pueden:

- ✅ Buscar inmediatamente
- 📊 Ver en estadísticas
- 🔍 Recuperar por ID de documento

## Limitaciones Actuales

- La base de datos (PostgreSQL) debe estar disponible para persistencia
- Sin PostgreSQL, los archivos se procesan pero no se guardan permanentemente
- El sistema fallará silenciosamente si no puede conectar a la BD

## Mejoras Futuras

- [ ] Soporte para más formatos de archivo
- [ ] Procesamiento asincrónico de archivos grandes
- [ ] Previsualización de contenido antes de subir
- [ ] Eliminación de archivos desde la interfaz
- [ ] Carpetas de organización de archivos
- [ ] Control de acceso por usuario
