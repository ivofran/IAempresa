# 🚀 INICIO RÁPIDO

## ¿Cómo iniciar el sistema en 30 segundos?

### Paso 1: Ejecutar el script de inicio
Doble clic en: **`START_SYSTEM.ps1`**

(Si te pide permiso, di "Sí a todo")

### Paso 2: Esperar a que se abran 2 ventanas

- ✅ Una con el backend (Flask)
- ✅ Una con el frontend (HTTP Server)

### Paso 3: Abrir navegador

Abre tu navegador y ve a: **http://localhost:8000**

### Paso 4: ¡Usar!

- 📤 Carga documentos usando el botón "Upload"
- 🔍 Escribe tu búsqueda en el chat
- 📊 Mira los resultados aparecer

---

## 🛠️ Si algo no funciona

### Error: "Windows protegió tu PC"
Haz clic en "Más información" → "Ejecutar de todas formas"

### Error: Puerto 5000/8000 en uso
Abre PowerShell como Administrador y ejecuta:
```powershell
netstat -ano | findstr ":5000"
taskkill /PID <el-numero> /F
```

### Error: Python no encontrado
Instala Python desde python.org

---

## 📞 Ayuda Rápida

| Problema | Solución |
|----------|----------|
| Frontend no carga | ¿Está el backend corriendo? Escucha "Press CTRL+C to quit" |
| "Failed to fetch" | Espera 3 segundos, recarga el navegador |
| Puerto ocupado | Cierra otras aplicaciones usando ese puerto |
| ImportError | Ejecuta: `pip install -r requirements.txt` |

---

## 🎯 Próximos pasos

1. Carga tus documentos
2. Haz búsquedas
3. Explora los resultados del RAG System

¡Eso es todo! 🎉

---

**Sistema completamente funcional y listo para usar**
