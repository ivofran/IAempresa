# 🖼️ MÓDULO DE PROCESAMIENTO DE IMÁGENES

## Descripción General

Sistema completo de procesamiento multimodal de imágenes para extraer datos, generar documentos y automatizar procesos documentales.

**Características:**
- ✅ OCR (Reconocimiento Óptico de Caracteres) con Tesseract
- ✅ Extracción de tablas y estructuras
- ✅ Extracción de números, montos y cantidades
- ✅ Generación de Excel, Word, PDF
- ✅ Procesamiento en lote (hasta 5 imágenes)
- ✅ Integración con RAG System para indexación

---

## 🏗️ Arquitectura

```
image_processor/
├── ocr_engine.py          # Extracción de texto
├── table_extractor.py     # Extracción de tablas y datos estructurados
├── document_generator.py  # Generación de documentos
└── batch_processor.py     # Procesamiento de múltiples imágenes

image_routes.py            # API endpoints
```

---

## 🚀 Instalación

Las dependencias ya están instaladas:

```bash
pip install pytesseract pillow openpyxl python-docx reportlab pandas
```

**Nota:** Tesseract OCR requiere binarios adicionales en Windows:
- Descargar desde: https://github.com/UB-Mannheim/tesseract/wiki
- Instalar en ruta por defecto o configurar `PYTESSERACT_PATH`

---

## 📋 API Endpoints

### 1. Upload Imagen
```http
POST /api/image/upload
Content-Type: multipart/form-data

file: <image_file>
```

**Response:**
```json
{
  "status": "success",
  "filename": "20240114_160504_invoice.jpg",
  "filepath": "uploads/images/20240114_160504_invoice.jpg",
  "file_size": 256000
}
```

---

### 2. Procesar Imagen
```http
POST /api/image/process
Content-Type: application/json

{
  "filepath": "uploads/images/invoice.jpg"
}
```

**Response:**
```json
{
  "status": "success",
  "filename": "invoice.jpg",
  "text": "FACTURA #001\nFecha: 2024-01-14...",
  "lines": ["FACTURA #001", "Fecha: 2024-01-14", ...],
  "paragraphs": ["FACTURA #001\nFecha: 2024-01-14", ...],
  "confidence": 92.5,
  "image_size": {"width": 1200, "height": 1600},
  "table_detected": true,
  "tables": [["Descripción", "Cantidad"], ["Producto A", "5"]],
  "numbers": [
    {"type": "currency", "value": "$650"},
    {"type": "quantity", "value": "5"}
  ],
  "key_values": {
    "Fecha": "2024-01-14",
    "Cliente": "Juan Pérez"
  },
  "word_count": 156
}
```

---

### 3. Generar Excel
```http
POST /api/image/generate-excel
Content-Type: application/json

{
  "data": {
    "text": "FACTURA #001...",
    "tables": [["Col1", "Col2"], ["Val1", "Val2"]]
  },
  "title": "Factura #001"
}
```

**Response:** Archivo Excel descargable

---

### 4. Generar PDF
```http
POST /api/image/generate-pdf
Content-Type: application/json

{
  "data": {
    "text": "FACTURA #001...",
    "tables": [["Col1", "Col2"], ["Val1", "Val2"]]
  },
  "title": "Factura #001"
}
```

**Response:** Archivo PDF descargable

---

### 5. Procesar Lote
```http
POST /api/image/batch-process
Content-Type: application/json

{
  "filepaths": [
    "uploads/images/factura_1.jpg",
    "uploads/images/factura_2.jpg"
  ],
  "output_format": "excel"
}
```

**Response:**
```json
{
  "status": "success",
  "total_images": 2,
  "processed_images": 2,
  "individual_results": [...],
  "consolidated_data": {
    "text_blocks": [...],
    "tables": [...],
    "numbers": [...]
  },
  "report_generated": true,
  "report_path": "uploads/images/batch_report_20240114_160504.xlsx",
  "summary": {
    "total_images": 2,
    "total_characters": 5420,
    "total_tables_detected": 2,
    "total_numbers_extracted": 8,
    "average_confidence": 89.5
  }
}
```

---

### 6. Estado del Procesador
```http
GET /api/image/status
```

**Response:**
```json
{
  "status": "active",
  "ocr_engine": "Tesseract",
  "supported_formats": ["jpg", "jpeg", "png", "gif", "bmp", "tiff"],
  "max_file_size_mb": 10,
  "max_batch_size": 5,
  "features": [
    "Text extraction (OCR)",
    "Table detection and extraction",
    "Number and amount extraction",
    "Key-value pair extraction",
    "Excel generation",
    "Word generation",
    "PDF generation",
    "Batch processing"
  ]
}
```

---

## 💻 Ejemplos de Uso en Python

### Ejemplo 1: Procesar una imagen
```python
from image_processor import OCREngine, TableExtractor

ocr = OCREngine()
result = ocr.extract_structured_text('invoice.jpg')

print(f"Texto: {result['text'][:200]}")
print(f"Confianza: {result['confidence']}%")
```

### Ejemplo 2: Extraer tablas
```python
from image_processor import TableExtractor

extractor = TableExtractor()
text = "Descripción  Cantidad  Precio\nProducto A   5         $100"

# Detectar estructura
structure = extractor.detect_table_structure(text)
print(f"Tabla detectada: {structure['has_table_structure']}")

# Extraer tabla
table = extractor.extract_table_from_text(text)
print(table)  # [['Descripción', 'Cantidad', 'Precio'], ['Producto A', '5', '$100']]

# Convertir a DataFrame
df = extractor.to_dataframe(table)
print(df)
```

### Ejemplo 3: Generar documentos
```python
from image_processor import DocumentGenerator

data = {
    'text': 'Contenido extraído...',
    'tables': [['Col1', 'Col2'], ['Val1', 'Val2']]
}

gen = DocumentGenerator()

# Excel
gen.create_excel(data, 'output.xlsx', 'Mi Documento')

# Word
gen.create_word(data, 'output.docx', 'Mi Documento')

# PDF
gen.create_pdf(data, 'output.pdf', 'Mi Documento')
```

### Ejemplo 4: Procesamiento en lote
```python
from image_processor import BatchProcessor

processor = BatchProcessor(max_images=5)

# Procesar múltiples imágenes
result = processor.process_batch([
    'factura_1.jpg',
    'factura_2.jpg',
    'tabla.jpg'
])

print(f"Procesadas: {result['processed_images']}")

# Generar reporte consolidado
processor.generate_consolidated_report(
    output_format='excel',
    output_path='consolidated_report.xlsx'
)
```

---

## 🔧 Configuración

### Variables de Entorno (en `.env`)

```bash
# Tesseract OCR
PYTESSERACT_PATH=/usr/bin/tesseract  # Linux/Mac
PYTESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe  # Windows

# Límites
MAX_IMAGE_SIZE=10485760  # 10MB en bytes
MAX_BATCH_IMAGES=5
```

### Directorios

```
uploads/
└── images/           # Imágenes cargadas
    └── output/       # Documentos generados
```

---

## 📊 Casos de Uso

### 1. Procesar Facturas
```
1. Usuario carga factura (JPG/PNG)
2. Sistema extrae texto, tabla, totales
3. Genera Excel con estructura
4. Indexa en RAG System
```

### 2. Extraer Datos de Tablas
```
1. Fotografía de tabla en papel
2. OCR extrae datos
3. Genera Excel con datos ordenados
4. Disponible para análisis
```

### 3. Procesar Documentos Escaneados
```
1. Carga PDF/imagen de documento
2. OCR extrae contenido
3. Genera Word editable
4. Búsqueda en RAG
```

### 4. Lote de Facturas
```
1. Carga 5 facturas
2. Procesa todas automáticamente
3. Genera reporte consolidado
4. Indexa todo en RAG
```

---

## 🎯 Limitaciones y Consideraciones

| Aspecto | Límite |
|---------|--------|
| **Tamaño máximo por imagen** | 10 MB |
| **Imágenes por lote** | 5 |
| **Formatos soportados** | JPG, PNG, GIF, BMP, TIFF |
| **Calidad OCR** | Mejor con imágenes 150+ DPI |
| **Idiomas** | Español, Inglés, + (configurable) |

---

## 🔍 Troubleshooting

### Error: "pytesseract.TesseractNotFoundError"
**Solución:** Instalar Tesseract OCR binaries desde:
https://github.com/UB-Mannheim/tesseract/wiki

### Error: "No suitable image format"
**Solución:** Asegurar que la imagen es JPG, PNG, GIF, BMP o TIFF válida

### Error: "File exceeds size limit"
**Solución:** Reducir tamaño de imagen (usar ImageMagick o similar)

### Baja confianza en OCR
**Solución:** 
- Mejorar calidad de imagen (mayor DPI)
- Asegurar buena iluminación
- Corregir ángulo de la imagen

---

## 📈 Mejoras Futuras

- [ ] Soporte para múltiples idiomas configurables
- [ ] Detección y corrección automática de ángulo
- [ ] Segmentación inteligente de regiones
- [ ] Validación de datos extraídos
- [ ] Interfaz web mejorada para preview
- [ ] Caché de resultados
- [ ] Machine Learning para clasificación de documentos
- [ ] Integración con OCR basado en IA (Google Vision, Azure)

---

## 📞 Soporte

Para problemas o preguntas, consultar:
- `EXAMPLE_IMAGE_PROCESSING.py` - Ejemplos completos
- Documentación de las clases individuales
- Logs en backend

---

**Versión:** 1.0
**Última actualización:** 2026-01-14
**Estado:** ✅ Producción
