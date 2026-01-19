# 🚀 Crear Repositorio Git

## Paso 1: Instalar Git

### Windows
1. Descargar desde: https://git-scm.com/download/win
2. Ejecutar el instalador
3. Usar configuración por defecto
4. Reiniciar PowerShell/CMD

Verificar:
```powershell
git --version
```

### Mac
```bash
brew install git
```

### Linux (Ubuntu/Debian)
```bash
sudo apt install git
```

---

## Paso 2: Configurar Git Localmente

```bash
cd 'c:\Users\Implementador\IA google'

# Configurar usuario global (una sola vez)
git config --global user.name "Tu Nombre"
git config --global user.email "tu-email@ejemplo.com"

# Ver configuración
git config --global --list
```

---

## Paso 3: Inicializar Repositorio

```bash
cd 'c:\Users\Implementador\IA google'

# Inicializar repo
git init

# Ver estado
git status
```

---

## Paso 4: Crear primer commit

```bash
# Agregar todos los archivos
git add .

# Hacer commit
git commit -m "Initial commit: Sistema de búsqueda AI con mascota GUARDIÁN

- Backend Flask con integración Gemini y Google Search
- Frontend minimalista futurista con mascota GUARDIÁN animado
- Soporte para carga de documentos (PDF, Excel, Word, etc)
- Chat inteligente con historial por usuario
- Configuración para despliegue en servidor (Docker, Nginx)

Características:
✓ Búsqueda unificada (local + Google)
✓ Mascota con 6 estados (normal, alerta, pensando, error, durmiendo, celebrando)
✓ Upload de archivos hasta 50MB
✓ Integración con IA Gemini
✓ API REST completa con CORS
✓ Docker compose para despliegue rápido
✓ Nginx como reverse proxy
✓ PostgreSQL para persistencia"

# Ver logs
git log
```

---

## Paso 5: Crear Repositorio Remoto (GitHub)

### En GitHub.com:
1. Ir a https://github.com/new
2. Nombre: `ia-google` (o el que prefieras)
3. Descripción: "Sistema inteligente de búsqueda con chat y mascota GUARDIÁN"
4. Seleccionar **Private** (privado, recomendado)
5. NO inicializar con README (ya tenemos uno)
6. Hacer clic en "Create repository"

### Copiar la URL del repositorio

Verás algo como: `https://github.com/tu-usuario/ia-google.git`

---

## Paso 6: Conectar Repositorio Remoto

```bash
cd 'c:\Users\Implementador\IA google'

# Agregar remoto (reemplazar con tu URL)
git remote add origin https://github.com/tu-usuario/ia-google.git

# Cambiar rama a 'main' (GitHub usa main por defecto)
git branch -M main

# Verificar remoto
git remote -v
```

---

## Paso 7: Push Inicial

```bash
# Subir al repositorio remoto
git push -u origin main

# Próximos pushes (más simple)
git push
```

---

## Flujo de Trabajo Diario

### Guardar cambios
```bash
# Ver cambios
git status

# Agregar archivos específicos
git add backend/app.py
git add frontend/script.js

# O agregar todos
git add .

# Hacer commit
git commit -m "Descripción corta de los cambios"

# Subir a remoto
git push
```

### Crear rama para nueva funcionalidad
```bash
# Crear rama
git checkout -b feature/nueva-funcionalidad

# Hacer cambios y commits...
git add .
git commit -m "Agregar nueva funcionalidad"

# Subir rama
git push -u origin feature/nueva-funcionalidad

# En GitHub, crear Pull Request para merge a main
```

### Ver historial
```bash
# Último commit
git log -1

# Últimos 10 commits
git log -10

# Con gráfico
git log --graph --oneline --all
```

---

## Despliegue en Servidor

### Clonar en servidor
```bash
ssh usuario@servidor
cd /home/appuser

# Clonar repositorio
git clone https://github.com/tu-usuario/ia-google.git
cd ia-google

# Ver ramas y commits
git branch -a
git log
```

### Actualizar código en servidor
```bash
cd /home/appuser/ia-google

# Actualizar desde GitHub
git pull origin main

# Reiniciar servicios
docker-compose restart
# O
sudo systemctl restart ia-google-backend
```

---

## 🔒 Archivos Sensibles

Los siguientes archivos NO deben subirse (ya están en `.gitignore`):

```
config/.env              # Credenciales API
backend/uploads/         # Archivos subidos
__pycache__/            # Caché Python
.venv/                  # Entorno virtual
*.db                    # Bases de datos
*.log                   # Logs
```

---

## 📚 Comandos Útiles

```bash
# Descartar cambios (¡cuidado!)
git checkout .

# Descartar un archivo específico
git checkout -- archivo.txt

# Ver diferencias
git diff

# Ver diferencias de un commit
git show abc123

# Revertar último commit (sin perder cambios)
git reset --soft HEAD~1

# Revertar último commit (perdiendo cambios)
git reset --hard HEAD~1

# Stash (guardar temporalmente sin commit)
git stash
git stash pop

# Ver quién cambió cada línea
git blame archivo.txt
```

---

## 🆘 Problemas Comunes

### "fatal: not a git repository"
```bash
# Git no inicializado
git init
```

### "Permission denied (publickey)"
```bash
# Generar clave SSH
ssh-keygen -t ed25519 -C "tu-email@ejemplo.com"

# Agregar a ssh-agent
ssh-add ~/.ssh/id_ed25519

# Copiar clave pública a GitHub
cat ~/.ssh/id_ed25519.pub
# Ir a GitHub > Settings > SSH Keys > New SSH Key
```

### "Your branch is ahead of 'origin/main'"
```bash
# Push para sincronizar
git push
```

### Merge conflict
```bash
# Ver conflictos
git status

# Editar archivos en conflicto manualmente
# Luego:
git add .
git commit -m "Resolver conflictos"
git push
```

---

## ✅ Verificación Final

```bash
# Confirmar que todo está en GitHub
git log --oneline  # Ver commits locales

# En GitHub.com, ir a tu repo y verificar:
# - Aparecen los commits
# - Aparecen los archivos (excepto .gitignore)
# - README visible en la página principal
```

---

**¡Listo! Tu repositorio está listo para despliegue en servidor** 🚀
