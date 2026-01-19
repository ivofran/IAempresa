# 🚀 Sistema de Búsqueda en Documentos - Guía Rápida

## ¿Qué cambió?

Hemos actualizado completamente el sistema para que **funcione sin necesidad de PostgreSQL**. Ahora los documentos se guardan en un almacén JSON local.

## 📋 Cómo funciona ahora

### 1. **Subir Archivos** 
- Haz clic en el botón 📎 (clip) en la interfaz
- Selecciona los archivos que quieras subir (PDF, Excel, Word, imágenes de texto, etc.)
- Los archivos se procesarán automáticamente y se guardarán

### 2. **Buscar en tus Documentos**
- Escribe tu búsqueda en el cuadro de mensajes
- El sistema buscará PRIMERO en los documentos que subiste
- Luego también mostrará resultados de Google si lo necesita

### 3. **Cómo responde la IA**
- Cuando preguntes algo, busca en tus documentos subidos
- Si encuentra información relevante, te muestra un fragmento (snippet)
- Si no encuentra nada, intenta buscar en Google

## 🔧 Comandos para Usar

### 1. **Iniciar el Backend** (debe estar corriendo)
```bash
cd backend
python app.py
```

### 2. **Iniciar el Frontend** (en otra terminal)
```bash
cd frontend
python -m http.server 8000
```

### 3. **Probar el Sistema**
```bash
python test_system.py
```

Este script verificará:
- ✅ Que el backend está corriendo
- ✅ Las estadísticas del sistema
- ✅ Sube un archivo de prueba
- ✅ Busca en los documentos
- ✅ Busca en Google

## 📁 Archivos Guardados

Tus documentos se guardan en: **`backend/documents_store.json`**

Este es un archivo JSON que contiene:
- ID del documento
- Título
- Contenido extraído
- Tipo de archivo
- Fecha de creación

## 🆘 Solución de Problemas

### Error: "Backend is not responding"
```bash
# Verifica que el backend está en puerto 5000
cd backend
python app.py
```

### Error: "Failed to upload file"
1. Verifica que el backend esté corriendo
2. Revisa la consola del backend para ver el error específico
3. Intenta con un archivo más pequeño primero

### El archivo se sube pero no aparece en búsquedas
1. Espera a que termine de procesar (ver estado en la UI)
2. Revisa que el contenido fue extraído correctamente
3. Busca por palabras que definitivamente están en el documento

## 📊 Formatos de Archivo Soportados

✅ **Documentos de texto:**
- TXT (texto plano)
- MD (Markdown)
- LOG (archivos de registro)
- PDF (documentos PDF)

✅ **Office/Suite:**
- DOCX (Word)
- DOC (Word antiguo)
- XLSX (Excel)
- XLS (Excel antiguo)
- PPTX (PowerPoint)
- PPT (PowerPoint antiguo)

✅ **Datos/Código:**
- CSV (archivos separados por comas)
- JSON (datos estructurados)
- XML (markup)
- HTML (páginas web)

## 💡 Consejos

1. **Para mejor búsqueda:** Usa palabras clave específicas
2. **Documentos grandes:** Se procesan hasta las primeras 20 páginas de PDF, 100 filas de Excel
3. **Actualización en tiempo real:** Cuando subes un archivo, se indexa automáticamente

## 📈 Próximas Mejoras

- [ ] Búsqueda con filtros por fecha
- [ ] Búsqueda por relevancia mejorada
- [ ] Resaltado de palabras clave en resultados
- [ ] Interfaz para editar/eliminar documentos

---

**¿Preguntas?** Revisa los logs del backend o el archivo STATUS.txt
