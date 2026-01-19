#!/usr/bin/env python
import requests
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))
key = os.getenv('GEMINI_API_KEY')

url = f'https://generativelanguage.googleapis.com/v1/models?key={key}'
response = requests.get(url)

if response.status_code == 200:
    data = response.json()
    if 'models' in data:
        print("✅ Modelos disponibles:")
        for model in data['models']:
            name = model.get('name', '?')
            print(f"  {name}")
else:
    print(f'Error: {response.text[:300]}')
