#!/usr/bin/env python
"""Test RAG pipeline"""
import os
from dotenv import load_dotenv

# ✅ LOAD .env FIRST
load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'config', '.env'))

from rag_processor import generate_answer
from gemini_service import get_gemini_service
from local_store import LocalDocumentStore
import json

print(f"✅ GEMINI_API_KEY loaded: {bool(os.getenv('GEMINI_API_KEY'))}")

# Buscar documentos sobre ping
docs = LocalDocumentStore.search_documents("¿Qué es un ping?", limit=2)
print(f"✅ Documentos encontrados: {len(docs)}")

# Obtener documentos completos
retrieved = []
for doc in docs:
    full_doc = LocalDocumentStore.get_document_by_id(doc.get('id'))
    if full_doc:
        retrieved.append(full_doc)

# Usar RAG pipeline
gemini = get_gemini_service()
result = generate_answer("¿Qué es un ping?", retrieved, gemini)

print(f"✅ Success: {result.get('success')}")
if result.get('success'):
    answer = result.get('answer', '')
    print(f"\n📝 RESPUESTA FINAL:")
    print(f"{answer}")
    print(f"\n✅ Palabras prohibidas encontradas: ", end="")
    
    forbidden = ['Relevancia', 'puntos', 'Documentos relacionados', 'Según el documento']
    found = []
    for word in forbidden:
        if word.lower() in answer.lower():
            found.append(word)
    
    if found:
        print(f"❌ {found}")
    else:
        print("NINGUNA - ✅ LIMPIO")
    
    if result.get('documents'):
        print(f"\n📄 Documentos para descargar: {len(result.get('documents', []))}")
else:
    print(f"❌ Error: {result.get('error')}")
