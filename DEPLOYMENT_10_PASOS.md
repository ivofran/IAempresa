🚀 DEPLOYMENT EN 10 PASOS (REFERENCIA RÁPIDA)
==============================================

## 1️⃣ INSTALAR GIT (Windows)
```
Descargar: https://git-scm.com/download/win
Instalar: Marcar "Add Git to PATH"
Reiniciar: PowerShell
```

## 2️⃣ INICIALIZAR REPOSITORIO LOCAL
```powershell
cd "c:\Users\Implementador\IA google"
git init
git add -A
git commit -m "Initial commit"
```

## 3️⃣ CREAR REPOSITORIO REMOTO
```
Ir a: https://github.com/new
Nombre: exanet-ai
Tipo: PRIVATE
Crear: Copiar URL HTTPS
```

## 4️⃣ HACER PUSH
```powershell
git remote add origin <URL>
git branch -M main
git push -u origin main
```

## 5️⃣ SSH KEYS PARA SERVIDOR (Opcional)
```bash
ssh-keygen -t rsa -b 4096 -C "tu@email.com"
# Agregar clave pública a GitHub
```

## 6️⃣ CLONAR EN SERVIDOR LINUX
```bash
mkdir -p /home/exanet && cd /home/exanet
git clone https://github.com/tuusuario/exanet-ai.git
cd exanet-ai
```

## 7️⃣ INSTALAR DEPENDENCIAS
```bash
sudo apt update
sudo apt install -y python3.10 python3-pip git tesseract-ocr supervisor nginx postgresql

python3.10 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r backend/requirements.txt
pip install gunicorn
```

## 8️⃣ CONFIGURAR VARIABLES DE ENTORNO
```bash
cp config/.env.example config/.env
nano config/.env
# Editar con tus credenciales
```

## 9️⃣ CONFIGURAR SUPERVISOR
```bash
# Backend
sudo nano /etc/supervisor/conf.d/exanet-backend.conf
# (Copiar contenido de DEPLOYMENT_GUIDE.md)

# Frontend  
sudo nano /etc/supervisor/conf.d/exanet-frontend.conf
# (Copiar contenido de DEPLOYMENT_GUIDE.md)

sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start all
```

## 🔟 VERIFICAR
```bash
sudo supervisorctl status
curl http://localhost:5000/api/health
# Debe devolver: {"status": "ok"}
```

---

## ACTUALIZAR CÓDIGO DESPUÉS

```powershell
# Local (Windows)
git add -A
git commit -m "cambios"
git push origin main
```

```bash
# Servidor
cd /home/exanet/exanet-ai
git pull origin main
sudo supervisorctl restart all
```

---

## REFERENCIAS

- **Instalación Git**: SETUP_GIT_PASO_A_PASO.md
- **Deployment Completo**: DEPLOYMENT_GUIDE.md
- **Deployment Rápido**: QUICK_DEPLOYMENT.md
- **Estado Actual**: ESTADO_ACTUAL.md
- **Documentación**: README.md

---

**Tiempo total**: ~2-3 horas incluida instalación de sistema
**Dificultad**: Media
**Requisitos previos**: SSH a servidor, credenciales GitHub
