# 🖼️ Guía Rápida: Procesamiento de Imágenes

## ¿Qué es nuevo?

Ahora puedes cargar imágenes (JPG, PNG, GIF, BMP, TIFF) y el sistema:
- ✅ Extrae automáticamente texto (OCR)
- ✅ Detecta y analiza tablas
- ✅ Genera Excel, Word y PDF con los datos
- ✅ Procesa hasta 5 imágenes a la vez

---

## 📋 Pasos para usar

### 1. **Abre el chat** 
   - Ve a: http://localhost:8000

### 2. **Carga imágenes**
   - Haz clic en el botón **🖼️** (imagen)
   - Selecciona 1 a 5 imágenes
   - El sistema procesará automáticamente

### 3. **Revisa los resultados**
   - El texto extraído aparecerá en el chat
   - Verás si se detectaron tablas
   - Puedes ver el porcentaje de confianza (OCR)

### 4. **Descarga resultados**
   - Haz clic en: **📊 Excel**, **📝 Word** o **📄 PDF**
   - Los archivos se descargarán automáticamente

---

## 💡 Casos de uso

| Tipo de Imagen | Resultado |
|---|---|
| Facturas/Recibos | Extrae datos, montos, fechas |
| Tablas/Gráficos | Convierte a Excel |
| Documentos escaneados | OCR + búsqueda |
| Formularios | Campos y valores |
| Capturas de pantalla | Texto completo |

---

## ⚙️ Configuración técnica

**Backend:** http://localhost:5000
- Endpoint: `/api/image/upload` - Cargar imágenes
- Endpoint: `/api/image/process` - Procesar (OCR)
- Endpoint: `/api/image/generate-excel` - Descargar Excel
- Endpoint: `/api/image/generate-word` - Descargar Word
- Endpoint: `/api/image/generate-pdf` - Descargar PDF

**Límites:**
- Máximo 5 imágenes por lote
- Máximo 10MB por archivo
- Formatos: JPG, PNG, GIF, BMP, TIFF

---

## 🔍 Ejemplo de flujo

```
Usuario → Clic en 🖼️ → Selecciona imágenes
                    ↓
Sistema → OCR (Tesseract) → Extrae texto
                    ↓
Sistema → Detecta tablas → Estructura datos
                    ↓
Usuario → Ve resultados → Elige descargar
                    ↓
Sistema → Genera documento → Descarga
```

---

## 🐛 Solución de problemas

### "No puedo cargar imágenes"
- ✓ Verifica que el servidor backend está activo (http://localhost:5000)
- ✓ Comprueba que los formatos son JPG, PNG, GIF, BMP o TIFF
- ✓ Abre la consola (F12) y busca errores

### "OCR no extrae bien el texto"
- ✓ Las imágenes muy oscuras o borrosas tienen menos precisión
- ✓ Intenta con mejor iluminación o resolución
- ✓ Verifica que Tesseract está instalado

### "Error al descargar documento"
- ✓ Asegúrate de haber procesado al menos una imagen
- ✓ Intenta otra vez o recarga la página
- ✓ Revisa los permisos de la carpeta uploads/

---

## 📞 Soporte

Si necesitas ayuda:
1. Verifica que ambos servidores están activos
   - Backend: `http://localhost:5000`
   - Frontend: `http://localhost:8000`
2. Revisa la consola del navegador (F12 → Console)
3. Verifica los logs del backend

**Comandos útiles:**
```bash
# Iniciar backend
cd backend
py serve.py

# Iniciar frontend
cd frontend
py -m http.server 8000 --bind 127.0.0.1

# Ver logs
Get-EventLog -LogName Application | Select-Object -Last 10
```

---

**¡Listo para empezar!** 🚀

