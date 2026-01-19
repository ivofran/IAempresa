"""
Script para cargar documentos iniciales en la base de datos
Uso: python load_documents.py
"""

import requests
import json
from datetime import datetime

API_URL = "http://localhost:5000"

# Documentos de ejemplo
SAMPLE_DOCUMENTS = [
    {
        "title": "Política de Privacidad",
        "content": "Nuestra política de privacidad describe cómo recopilamos, usamos y protegemos tus datos personales. Nos comprometemos a mantener tu información segura y confidencial. Los usuarios tienen derecho a acceder, modificar o eliminar sus datos en cualquier momento.",
        "source_type": "policy",
        "file_path": "/company/policies/privacy.pdf"
    },
    {
        "title": "Guía de Onboarding para Empleados",
        "content": "Bienvenido a la empresa. Esta guía te ayudará a integrarte rápidamente. Aquí encontrarás información sobre beneficios, procedimientos, sistemas internos y contactos importantes del departamento de recursos humanos.",
        "source_type": "guide",
        "file_path": "/company/hr/onboarding-guide.pdf"
    },
    {
        "title": "Manual de Procedimientos Administrativos",
        "content": "Este manual describe todos los procedimientos administrativos de la empresa incluyendo solicitudes de vacaciones, gastos, viáticos, permiso de ausencia y procedimientos de reembolso.",
        "source_type": "manual",
        "file_path": "/company/admin/procedures.docx"
    },
    {
        "title": "Código de Conducta Empresarial",
        "content": "El código de conducta establece los estándares éticos y de comportamiento esperados de todos los empleados. Incluye normas sobre conflictos de interés, discriminación y acoso en el lugar de trabajo.",
        "source_type": "policy",
        "file_path": "/company/policies/code-of-conduct.pdf"
    },
    {
        "title": "Listado de Beneficios y Prestaciones",
        "content": "Nuestros empleados disfrutan de beneficios completos incluyendo seguro de salud, pensión, bonificaciones, descuentos en productos, programa de bienestar y días de vacaciones flexible.",
        "source_type": "benefit",
        "file_path": "/company/hr/benefits.pdf"
    },
    {
        "title": "Contactos Internos Departamento IT",
        "content": "Departamento de Tecnología: Teléfono 5555-0100, Email: it@empresa.com. Horario de soporte 8:00 a 18:00. Para emergencias fuera de horario llamar a 5555-0199. Especialistas: Email individual disponible en directorio.",
        "source_type": "directory",
        "file_path": "/company/contacts/it-department.txt"
    },
    {
        "title": "Normas de Seguridad Física",
        "content": "Todos los empleados deben mantener sus tarjetas de acceso seguras. No se permiten puertas abiertas sin supervisión. Los visitantes deben ser acompañados. En caso de alarma de emergencia, dirigirse a los puntos de encuentro designados.",
        "source_type": "policy",
        "file_path": "/company/security/physical-security.pdf"
    },
    {
        "title": "Guía de Seguridad Informática",
        "content": "Usa contraseñas fuertes y cámbialas cada 90 días. No compartas credenciales. Haz logout antes de dejar tu computadora. Reporta actividad sospechosa inmediatamente al departamento IT.",
        "source_type": "security",
        "file_path": "/company/security/cyber-security.pdf"
    }
]

def load_documents():
    """Carga documentos de ejemplo en la base de datos"""
    print("🔄 Cargando documentos de ejemplo...")
    
    loaded = 0
    failed = 0
    
    for doc in SAMPLE_DOCUMENTS:
        try:
            response = requests.post(
                f"{API_URL}/api/documents",
                json=doc,
                timeout=5
            )
            
            if response.status_code == 201:
                print(f"✅ Documento cargado: {doc['title']}")
                loaded += 1
            else:
                print(f"❌ Error al cargar {doc['title']}: {response.status_code}")
                failed += 1
                
        except Exception as e:
            print(f"❌ Error con {doc['title']}: {str(e)}")
            failed += 1
    
    print(f"\n📊 Resumen: {loaded} documentos cargados, {failed} errores")
    
    # Mostrar estadísticas
    try:
        stats = requests.get(f"{API_URL}/api/stats").json()
        print(f"📈 Total de documentos en BD: {stats['total_documents']}")
    except:
        pass

if __name__ == "__main__":
    print("=" * 50)
    print("🚀 Cargador de Documentos")
    print("=" * 50)
    print(f"📍 API URL: {API_URL}")
    print()
    
    try:
        # Verificar que el servidor está corriendo
        response = requests.get(f"{API_URL}/api/health", timeout=3)
        if response.status_code == 200:
            print("✅ Servidor backend disponible\n")
            load_documents()
        else:
            print("❌ El servidor respondió con error")
    except requests.exceptions.ConnectionError:
        print("❌ No se puede conectar al servidor backend")
        print(f"   Asegúrate que está corriendo en {API_URL}")
        print("\n   Para iniciar el servidor:")
        print("   cd backend")
        print("   python app.py")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
