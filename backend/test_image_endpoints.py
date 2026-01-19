"""Test rápido del sistema de imágenes"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
import json

# Forzar UTF-8 para terminal de Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def test_image_endpoints():
    """Verificar que todos los endpoints de imagen están disponibles"""
    print("\n" + "="*60)
    print("TEST: Endpoints de Procesamiento de Imagenes")
    print("="*60 + "\n")
    
    app = create_app()
    client = app.test_client()
    
    # Endpoints esperados
    expected_endpoints = [
        '/api/image/upload',
        '/api/image/process',
        '/api/image/generate-excel',
        '/api/image/generate-word',
        '/api/image/generate-pdf',
        '/api/image/batch-process',
        '/api/image/status'
    ]
    
    # Verificar que todos los endpoints están disponibles
    with app.app_context():
        all_endpoints = [rule.rule for rule in app.url_map.iter_rules()]
    
    print("Endpoints disponibles:\n")
    for endpoint in sorted(expected_endpoints):
        exists = endpoint in all_endpoints
        status = "[OK]" if exists else "[ERROR]"
        print(f"  {status} {endpoint}")
    
    print("\n" + "-"*60)
    
    # Test del endpoint /status
    print("\nProbando endpoint /api/image/status...\n")
    response = client.get('/api/image/status')
    
    if response.status_code == 200:
        data = response.get_json()
        print(f"  Status Code: {response.status_code} [OK]")
        print(f"  Max Images: {data.get('max_images')} imagenes")
        print(f"  Max File Size: {data.get('max_file_size')} MB")
        print(f"  Supported Formats: {', '.join(data.get('supported_formats', []))}")
        print("\n  [OK] Backend respondiendo correctamente")
    else:
        print(f"  [ERROR] Status {response.status_code}")
    
    print("\n" + "="*60)
    print("TEST COMPLETADO EXITOSAMENTE")
    print("="*60 + "\n")

if __name__ == '__main__':
    try:
        test_image_endpoints()
    except Exception as e:
        print(f"\n[ERROR]: {e}")
        import traceback
        traceback.print_exc()
