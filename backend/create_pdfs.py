from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

# Create uploads directory
uploads_dir = r'c:\Users\Implementador\IA google\backend\uploads'
os.makedirs(uploads_dir, exist_ok=True)

# Create PDF 1: como_hacer_ping.pdf
pdf_path1 = os.path.join(uploads_dir, 'como_hacer_ping.pdf')
c = canvas.Canvas(pdf_path1, pagesize=letter)
c.setFont("Helvetica-Bold", 16)
c.drawString(50, 750, "Cómo hacer un PING")
c.setFont("Helvetica", 11)
y = 700
text = """El comando ping se utiliza para verificar la conectividad entre tu computadora y otro dispositivo o servidor en la red.

PING en Windows
- Abrir el Símbolo del sistema (CMD)
- Escribir el comando: ping 8.8.8.8 o ping google.com

PING en Linux / macOS
- Abrir la Terminal
- Ejecutar el comando: ping 8.8.8.8
- Para detenerlo presionar Ctrl + C

Opciones útiles
- Windows (4 intentos): ping google.com -n 4
- Linux/macOS (4 intentos): ping -c 4 google.com

Interpretación de resultados
- Respuesta con tiempo en ms: conexión correcta
- Request timed out: el equipo no responde
- Host inaccesible: problema de red o IP incorrecta"""

for line in text.split('\n'):
    c.drawString(50, y, line)
    y -= 15

c.save()
print(f"✅ Created: {pdf_path1}")

# Create PDF 2: verificar_red_cmd.pdf
pdf_path2 = os.path.join(uploads_dir, 'verificar_red_cmd.pdf')
c = canvas.Canvas(pdf_path2, pagesize=letter)
c.setFont("Helvetica-Bold", 16)
c.drawString(50, 750, "Cómo verificar si la red está funcionando (CMD)")
c.setFont("Helvetica", 11)
y = 700
text2 = """Comandos útiles en CMD (Símbolo del sistema) para diagnosticar problemas de red en Windows.

1. Ver configuración de red
   ipconfig /all

2. Probar conectividad básica (Ping)
   ping 192.168.1.1  (router)
   ping 8.8.8.8  (internet)

3. Ver dispositivos en la red (ARP)
   arp -a

4. Ver rutas de red
   route print

5. Analizar el camino a un destino
   tracert google.com

6. Ver conexiones activas
   netstat -an

7. Probar DNS
   nslookup google.com

Diagnóstico rápido:
- No hay IP → problema de cable, WiFi o DHCP
- Ping al gateway falla → problema local de red
- Ping a IP funciona pero no a dominios → problema de DNS
- Tracert se corta → posible problema del proveedor o firewall"""

for line in text2.split('\n'):
    c.drawString(50, y, line)
    y -= 15

c.save()
print(f"✅ Created: {pdf_path2}")
