# Configurar Gemini API

## Paso 1: Obtener tu API Key de Google Gemini

1. Ve a https://aistudio.google.com/app/apikey
2. Haz click en "Create API Key"
3. Selecciona el proyecto (o crea uno nuevo)
4. Copia la API Key

## Paso 2: Agregar a tu .env

Abre el archivo: `config/.env`

Busca esta línea:
```
GEMINI_API_KEY=
```

Y reemplázala con:
```
GEMINI_API_KEY=tu_api_key_aqui
```

**Ejemplo:**
```
GEMINI_API_KEY=AIzaSyDxxxxxxxxxxxxxxxxxxx
```

## Paso 3: Reiniciar el Backend

En PowerShell, presiona `Ctrl+C` para detener el backend y luego:

```powershell
cd "C:\Users\Implementador\IA google\backend"
py app.py
```

## Paso 4: Probar

En el navegador, sube un archivo y haz una pregunta. Ahora debería usar Gemini AI para responder basándose en el contenido del archivo.

## ¿Por qué Gemini?

- ✅ Gratis (con límite de requests)
- ✅ Lee archivos como contexto
- ✅ Responde basándose en tus documentos
- ✅ Mejor que buscar solo en Google

---

**¿Necesitas ayuda?** Asegúrate de:
1. Tener una cuenta Google
2. Haber creado la API Key correctamente
3. Haber copiado la key exactamente como está
4. Haber reiniciado el backend después de cambiar .env
