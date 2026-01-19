# 🎯 INSTRUCCIONES SIMPLES - PARA EMPEZAR AHORA

## Lo que necesitas saber en 30 segundos

Tu sistema **ya está listo**. Solo necesitas:

1. Haz click en `INICIAR.bat` (en Windows)
2. Espera a que se abran 2 ventanas
3. Se abrirá automáticamente el navegador
4. ¡Listo! Ya puedes usar

---

## ¿Qué es lo que subiste?

Un sistema que permite:
- ✅ Subir archivos (PDF, Word, Excel, etc.)
- ✅ Hacer preguntas sobre esos archivos
- ✅ La IA busca en tus archivos y responde
- ✅ Todo sin necesidad de internet (tu servidor local)

---

## 🚀 Cómo Empezar (Opción 1 - RECOMENDADO)

### En Windows:

1. **Abre el archivo:** `INICIAR.bat` (en la carpeta principal)
   - Espera a ver "✅ SISTEMA INICIADO"
   - Se abrirá el navegador automáticamente

2. **En el navegador:**
   - Verás una interfaz de chat
   - Botón 📎 arriba (para subir archivos)

3. **Sube un archivo:**
   - Haz click en 📎
   - Selecciona un PDF, Word, Excel, etc.
   - Espera a que muestre ✓

4. **Haz una pregunta:**
   - Escribe tu pregunta en el cuadro
   - Presiona ENTER
   - El sistema busca en tu documento

---

## 🚀 Cómo Empezar (Opción 2 - Manual)

### Si INICIAR.bat no funciona:

**Terminal 1:**
```bash
cd backend
python app.py
```
(Verás: "Running on http://localhost:5000")

**Terminal 2:**
```bash
cd frontend
python -m http.server 8000
```
(Verás: "Serving HTTP on 0.0.0.0 port 8000")

**Navegador:**
```
http://localhost:8000
```

---

## 📋 Archivos Soportados

| Tipo | Formatos |
|------|----------|
| **Documentos** | PDF, Word (.doc, .docx) |
| **Hojas de cálculo** | Excel (.xls, .xlsx) |
| **Presentaciones** | PowerPoint (.ppt, .pptx) |
| **Datos** | CSV, JSON, XML |
| **Texto** | TXT, Markdown, LOG |

---

## 🆘 Si Algo No Funciona

### Problema 1: "INICIAR.bat no hace nada"

**Solución:**
```bash
# Abre PowerShell o Command Prompt
# Ve a la carpeta del proyecto
# Ejecuta manualmente:

cd backend
python app.py
```

Si ves error "python no encontrado":
- Abre: https://www.python.org/downloads/
- Descarga e instala Python
- **Importante:** Marca "Add to PATH"
- Reinicia la computadora

### Problema 2: "No puedo subir archivos"

1. Verifica que backend está corriendo (Terminal 1)
2. Verifica que frontend está corriendo (Terminal 2)
3. Intenta recargar la página (F5)
4. Intenta con un archivo más pequeño

### Problema 3: "Sube el archivo pero no lo busca después"

- Espera a que muestre ✓ al lado del archivo
- Luego escribe una pregunta
- Busca con palabras que definitivamente están en el archivo

---

## 📚 Documentación Disponible

Si necesitas más detalles, lee (en este orden):

1. **RESUMEN_FINAL.md** - Qué es y cómo usar
2. **GUIA_USO_ACTUAL.md** - Guía completa
3. **TROUBLESHOOTING.md** - Si algo falla
4. **DIAGRAMA_FLUJO.md** - Cómo funciona por dentro

---

## 💾 Dónde se Guardan los Archivos

Todos tus documentos subidos se guardan en:

```
backend/documents_store.json
```

Este es un archivo de texto JSON que puedes abrir con cualquier editor.

---

## ⚡ Comandos Útiles

### Verificar que Python está instalado:
```bash
python --version
```

### Verificar que los paquetes están instalados:
```bash
python check_dependencies.py
```

### Probar el sistema:
```bash
python test_system.py
```

---

## 🎯 Flujo Rápido de Uso

```
1. Abres INICIAR.bat
              ↓
2. Ves http://localhost:8000 en navegador
              ↓
3. Haces click en 📎
              ↓
4. Seleccionas un archivo (PDF, Excel, etc.)
              ↓
5. Esperas a que termine (verás ✓)
              ↓
6. Escribes tu pregunta y presionas ENTER
              ↓
7. El sistema busca en tu archivo y responde
              ↓
8. ¡Listo!
```

---

## 🔧 Si Todo Funciona Bien

¡Perfecto! Ya puedes:

✅ Subir todos tus documentos  
✅ Hacer preguntas sobre ellos  
✅ Obtener respuestas basadas en tus archivos  
✅ Sin necesidad de internet (todo local)  

---

## ❓ Preguntas Frecuentes

**P: ¿Necesito internet?**  
R: No, todo es local. Solo para búsqueda en Google (opcional).

**P: ¿Qué tan grandes pueden ser los archivos?**  
R: Máximo 10MB por archivo.

**P: ¿Se eliminan los archivos si reinicio?**  
R: No, se guardan en `backend/documents_store.json`.

**P: ¿Puedo usar esto en producción?**  
R: Sí, es completamente funcional. Para más usuarios, agrega una base de datos.

**P: ¿Cómo elimino un archivo?**  
R: Abre `backend/documents_store.json` y elimina manualmente, o espera a que agreguemos interfaz web.

---

## 📞 Próximos Pasos

1. **Ahora:** Ejecuta `INICIAR.bat`
2. **Después:** Sube algunos archivos para probar
3. **Luego:** Lee la documentación si quieres entender más
4. **Finalmente:** Personaliza según tus necesidades

---

**¿Listo?**

👉 **Abre `INICIAR.bat` y ¡empieza ahora!**

---

_¿Necesitas ayuda? Abre TROUBLESHOOTING.md_
