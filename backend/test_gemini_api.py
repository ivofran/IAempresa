#!/usr/bin/env python
"""
TEST OFICIAL: Verificar que Gemini API funciona correctamente
con la arquitectura oficial de Google Generative Language API
"""
import os
import json
from dotenv import load_dotenv
import requests

# Load .env
load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
GEMINI_ENDPOINT = f"https://generativelanguage.googleapis.com/v1/models/{GEMINI_MODEL}:generateContent"

print("=" * 70)
print(" TEST: Google Generative Language API")
print("=" * 70)

# PASO 1: Verificar configuración
print(f"\n1️   VERIFICAR CONFIGURACIÓN:")
print(f"   API Key configurada: {' SÍ' if GEMINI_API_KEY else '❌ NO'}")
print(f"   Modelo: {GEMINI_MODEL}")
print(f"   Endpoint: {GEMINI_ENDPOINT}")

if not GEMINI_API_KEY:
    print("\n  ERROR: GEMINI_API_KEY no configurada en .env")
    exit(1)

# PASO 2: Hacer solicitud de prueba
print(f"\n2️   HACER SOLICITUD DE PRUEBA:")

payload = {
    "contents": [
        {
            "parts": [
                {
                    "text": "¿Qué es un ping? Explica en una frase corta."
                }
            ]
        }
    ],
    "generationConfig": {
        "temperature": 0.7,
        "maxOutputTokens": 200,
        "topP": 0.95,
    }
}

params = {
    "key": GEMINI_API_KEY
}

headers = {
    "Content-Type": "application/json"
}

print(f"   URL: {GEMINI_ENDPOINT}?key=****")
print(f"   Método: POST")
print(f"   Content-Type: {headers['Content-Type']}")

try:
    response = requests.post(
        GEMINI_ENDPOINT,
        json=payload,
        headers=headers,
        params=params,
        timeout=30
    )
    
    print(f"   Status Code: {response.status_code}")
    
    # PASO 3: Analizar respuesta
    print(f"\n3️⃣  ANALIZAR RESPUESTA:")
    
    if response.status_code == 200:
        data = response.json()
        
        if 'candidates' in data and len(data['candidates']) > 0:
            candidate = data['candidates'][0]
            
            if 'content' in candidate and 'parts' in candidate['content']:
                parts = candidate['content']['parts']
                
                if len(parts) > 0 and 'text' in parts[0]:
                    answer = parts[0]['text']
                    
                    print(f"    RESPUESTA RECIBIDA:")
                    print(f"   {answer}")
                    print(f"\n TEST EXITOSO - API FUNCIONA CORRECTAMENTE")
                    
                else:
                    print(f"    No hay texto en la respuesta")
                    print(f"   Response completa: {json.dumps(data, indent=2)}")
            else:
                print(f"    Estructura de contenido inesperada")
                print(f"   Response: {json.dumps(data, indent=2)}")
        else:
            print(f"    No hay candidatos en la respuesta")
            print(f"   Response: {json.dumps(data, indent=2)}")
    
    else:
        print(f"    ERROR HTTP {response.status_code}")
        print(f"   Response: {response.text[:500]}")
        
        if response.status_code == 401:
            print(f"\n   Posible solución:")
            print(f"      - Verifica que la API key sea válida")
            print(f"      - Verifica que Generative Language API esté habilitada en Google Cloud")
        elif response.status_code == 400:
            print(f"\n    Posible solución:")
            print(f"      - El payload es inválido")
            print(f"      - Verifica el formato JSON")

except Exception as e:
    print(f"\n    EXCEPCIÓN: {str(e)}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
