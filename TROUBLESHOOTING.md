# 🔧 SOLUCIÓN DE PROBLEMAS

## 🆘 Problemas Comunes y Soluciones

### Error 1: "Connection refused" en Backend

**Síntoma:** Ves en la consola del backend algo como:
```
Traceback: ConnectionRefusedError: [WinError 10061]
```

**Causa:** El puerto 5000 está siendo usado por otra aplicación o hay conflicto.

**Soluciones:**

1. **Cierra otras instancias:**
   ```bash
   # Windows
   netstat -ano | findstr :5000
   taskkill /PID <PID> /F
   ```

2. **Cambia el puerto en config.py:**
   ```python
   # backend/config.py
   SERVER_PORT = 5001  # Usa 5001 en lugar de 5000
   ```
   Luego actualiza en script.js:
   ```javascript
   const API_URL = 'http://localhost:5001';
   ```

3. **Reinicia el backend:**
   ```bash
   cd backend
   python app.py
   ```

---

### Error 2: "Frontend Cannot Connect to Backend"

**Síntoma:** En el navegador ves errores como:
```
Failed to fetch http://localhost:5000/api/search
```

**Causa:** El backend no está corriendo o CORS está mal configurado.

**Soluciones:**

1. **Verifica que backend está corriendo:**
   - Abre otra terminal
   - Ejecuta: `python -c "import requests; print(requests.get('http://localhost:5000/api/health').json())"`
   - Si funciona, el backend está bien
   - Si falla, inicia el backend

2. **Verifica CORS:**
   ```python
   # backend/app.py línea 30
   CORS(app, resources={r"/api/*": {"origins": "*"}})
   ```
   Si ves `#` al inicio, descomenta la línea.

3. **Limpia caché del navegador:**
   - Presiona `Ctrl+Shift+Del`
   - Selecciona "Cookies and cached files"
   - Haz click "Clear"

---

### Error 3: "File Upload Fails with HTTP 400"

**Síntoma:**
```
❌ Error al procesar "archivo.pdf": HTTP 400
```

**Causa:** El archivo no es compatible o el FileProcessor no pudo procesar.

**Soluciones:**

1. **Verifica el formato:**
   Abre `backend/file_processor.py` y mira `ALLOWED_EXTENSIONS`:
   ```python
   ALLOWED_EXTENSIONS = {
       'txt', 'pdf', 'doc', 'docx', 'csv',
       'md', 'xls', 'xlsx', 'ppt', 'pptx',
       'log', 'json', 'xml', 'html', 'htm'
   }
   ```

2. **Intenta con un archivo más simple:**
   - Crea un archivo `.txt` simple
   - Sube ese primero para verificar

3. **Revisa logs del backend:**
   En la terminal del backend, busca líneas con `ERROR` o `File processing error`
   Esto te dirá exactamente qué salió mal.

4. **Verifica permisos:**
   - El backend debe poder escribir en `backend/documents_store.json`
   - Verifica que no está protegido contra escritura

---

### Error 4: "File Upload HTTP 500"

**Síntoma:**
```
❌ Error al procesar "archivo.xlsx": HTTP 500
```

**Causa:** Error interno del servidor al procesar el archivo.

**Soluciones:**

1. **Revisa los logs del backend:**
   Busca en la terminal del backend una línea como:
   ```
   ERROR:__main__:Upload error: [Descripción del error]
   ```

2. **Problemas comunes por tipo de archivo:**

   **PDF:** Archivo corrupto o encriptado
   - Intenta abrir el PDF en Adobe Reader
   - Si no se abre, está corrupto
   - Solución: Convierte a PDF válido

   **Excel:** Versión no soportada o archivo corrupto
   - Archivo muy grande: intenta reducir el tamaño
   - Versión muy antigua: abre y guarda en Excel moderno
   - Múltiples hojas: Excel solo lee primera

   **Word:** Documento corrupto
   - Abre en Word y guarda como nuevo archivo
   - Intenta con .docx en lugar de .doc

3. **Test con archivo de prueba:**
   ```bash
   cd backend
   python -c "from file_processor import FileProcessor; FileProcessor.process_file('test.txt')"
   ```

---

### Error 5: "La búsqueda no muestra mis documentos"

**Síntoma:** Subes un archivo, vuelves a subir, pero cuando buscas no lo encuentras.

**Soluciones:**

1. **Verifica que el archivo se guardó:**
   - Abre `backend/documents_store.json` con un editor de texto
   - Debe contener un array JSON `[{...}, {...}]`
   - Si está vacío `[]`, los documentos no se guardaron

2. **Verifica que buscas con palabras correctas:**
   - El sistema busca exacto en minúsculas
   - Si el documento contiene "Python" pero buscas "python", encontrará
   - Pero si contiene "test123" y buscas "test", encontrará

3. **Revisa logs del backend:**
   Cuando haces search, deberías ver en logs:
   ```
   INFO:__main__:Search: Found X local results
   ```

4. **Limpia y reinicia:**
   ```bash
   # Elimina documentos previos
   cd backend
   rm documents_store.json  (en Windows: del documents_store.json)
   
   # Reinicia backend
   python app.py
   
   # Sube un archivo nuevo
   # Busca inmediatamente
   ```

---

### Error 6: "Python no está instalado"

**Síntoma:**
```
'python' is not recognized as an internal or external command
```

**Solución:**

1. **Instala Python:**
   - Ve a https://www.python.org/downloads/
   - Descarga versión 3.9 o superior
   - **IMPORTANTE:** Marca la opción "Add Python to PATH"
   - Haz click en "Install Now"

2. **Verifica instalación:**
   ```bash
   python --version
   pip --version
   ```

3. **Si sigue sin funcionar:**
   - Cierra todas las terminales
   - Reinicia tu computadora
   - Intenta nuevamente

---

### Error 7: "Module not found: Flask"

**Síntoma:**
```
ModuleNotFoundError: No module named 'flask'
```

**Solución:**

1. **Instala paquetes:**
   ```bash
   python check_dependencies.py
   ```
   O manualmente:
   ```bash
   python -m pip install Flask Flask-CORS SQLAlchemy PyPDF2 python-docx openpyxl python-pptx xlrd
   ```

2. **Verifica instalación:**
   ```bash
   python -c "import flask; print(flask.__version__)"
   ```

---

### Error 8: "CORS Origin Error"

**Síntoma:**
```
Access to XMLHttpRequest at 'http://localhost:5000/api/search' 
from origin 'http://localhost:8000' has been blocked by CORS policy
```

**Solución:**

1. **Verifica CORS está habilitado en app.py:**
   ```python
   from flask_cors import CORS
   CORS(app, resources={r"/api/*": {"origins": "*"}})
   ```

2. **Si sigue sin funcionar:**
   - Cierra el backend
   - Cierra el frontend
   - Inicia ambos nuevamente

3. **Como último recurso:**
   En `backend/config.py`, agrega:
   ```python
   ALLOWED_ORIGINS = ["*"]
   ```

---

### Error 9: "El navegador muestra página en blanco"

**Síntoma:** Cuando abres http://localhost:8000, ves una página en blanco.

**Soluciones:**

1. **Verifica que frontend está corriendo:**
   ```bash
   cd frontend
   python -m http.server 8000
   ```

2. **Verifica que index.html existe:**
   ```bash
   ls -la frontend/index.html  (Mac/Linux)
   dir frontend/index.html     (Windows)
   ```

3. **Abre consola del navegador:**
   - Presiona F12
   - Mira la pestaña "Console"
   - Si hay errores en rojo, cópialo y busca la solución

4. **Intenta con otro puerto:**
   ```bash
   cd frontend
   python -m http.server 9000
   # Luego abre http://localhost:9000
   ```

---

### Error 10: "Archivo se sube pero desaparece después"

**Síntoma:** Subes un archivo, lo ves procesar, pero al recargar la página o después de reiniciar, no está.

**Causa:** El archivo se guardó en memoria pero no en disco.

**Soluciones:**

1. **Verifica el archivo se guardó:**
   ```bash
   # Windows
   dir backend/documents_store.json
   
   # Mac/Linux
   ls -la backend/documents_store.json
   ```

2. **Si el archivo existe pero está vacío:**
   - Puede ser un problema de permisos
   - Verifica que tienes permisos de escritura en `backend/`

3. **Solución temporal:**
   ```python
   # backend/local_store.py
   # Agrega debug al método save_documents()
   
   @staticmethod
   def save_documents(documents):
       print(f"DEBUG: Saving {len(documents)} documents to {LocalDocumentStore.STORE_FILE}")
       print(f"DEBUG: Full path: {os.path.abspath(LocalDocumentStore.STORE_FILE)}")
       # ... resto del código
   ```
   Luego revisa los logs del backend.

---

## 📊 Checklist de Diagnóstico

Cuando algo no funciona, sigue este checklist:

```
☐ ¿Python está instalado? python --version
☐ ¿Dependencias instaladas? python check_dependencies.py
☐ ¿Backend corriendo? http://localhost:5000/api/health
☐ ¿Frontend corriendo? http://localhost:8000 muestra página
☐ ¿CORS habilitado? Revisa app.py línea 30
☐ ¿JSON storage existe? backend/documents_store.json
☐ ¿Archivo de prueba sube? Intenta con test.txt
☐ ¿Logs muestran éxito? Busca "[OK]" o "✓" en consola
```

## 🆘 Soporte Adicional

Si después de estos pasos sigue sin funcionar:

1. **Copia los logs:**
   - Terminal backend: selecciona todo y copia
   - Terminal frontend: selecciona todo y copia

2. **Copia información del sistema:**
   ```bash
   python --version
   pip list
   ```

3. **Revisa archivo de errores:**
   ```bash
   cat documents_store.json  (Mac/Linux)
   type documents_store.json (Windows)
   ```

4. **Contacta soporte con:**
   - Los logs copiados
   - Versión de Python
   - Versión de Windows/Mac
   - Los pasos exactos que hiciste antes del error
