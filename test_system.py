#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script to verify the document upload and search system works correctly
"""

import requests
import json
import time
from pathlib import Path

# Configuration
BACKEND_URL = "http://localhost:5000"
FRONTEND_URL = "http://localhost:8000"

def print_section(title):
    """Print a formatted section title"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def test_health():
    """Test if backend is running"""
    print_section("1. Testing Backend Health")
    try:
        response = requests.get(f"{BACKEND_URL}/api/health", timeout=5)
        print(f"✅ Backend is running: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Backend is not responding: {e}")
        return False

def test_stats():
    """Check current stats"""
    print_section("2. Current System Stats")
    try:
        response = requests.get(f"{BACKEND_URL}/api/stats", timeout=5)
        stats = response.json()
        print(f"📊 Total documents in system: {stats.get('total_documents', 0)}")
        print(f"🔍 Google Search enabled: {stats.get('google_search_enabled', False)}")
        print(f"🗄️  Database available: {stats.get('database_available', False)}")
        return stats
    except Exception as e:
        print(f"❌ Error getting stats: {e}")
        return None

def test_upload_file(file_path):
    """Test uploading a file"""
    print_section(f"3. Testing File Upload: {Path(file_path).name}")
    
    if not Path(file_path).exists():
        print(f"❌ File not found: {file_path}")
        return None
    
    try:
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(
                f"{BACKEND_URL}/api/upload",
                files=files,
                timeout=30
            )
        
        result = response.json()
        print(f"Response status: {response.status_code}")
        
        if response.status_code in [200, 201]:
            print(f"✅ File uploaded successfully!")
            print(f"   - Title: {result.get('title')}")
            print(f"   - Document ID: {result.get('document_id')}")
            print(f"   - Content length: {result.get('content_length')} characters")
            print(f"   - Message: {result.get('message')}")
            return result
        else:
            print(f"❌ Upload failed: {result.get('error')}")
            return None
            
    except Exception as e:
        print(f"❌ Error uploading file: {e}")
        return None

def test_search(query):
    """Test searching documents"""
    print_section(f"4. Testing Search: '{query}'")
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/search",
            json={"query": query},
            timeout=10
        )
        
        result = response.json()
        
        local_results = result.get('local_results', [])
        google_results = result.get('google_results', [])
        
        print(f"📝 Query: {result.get('query')}")
        print(f"📚 Local results: {len(local_results)}")
        print(f"🌐 Google results: {len(google_results)}")
        print(f"📊 Total results: {result.get('total_results')}")
        
        if local_results:
            print(f"\n🔍 Local Results:")
            for i, doc in enumerate(local_results, 1):
                print(f"\n   {i}. {doc.get('title')}")
                print(f"      Source: {doc.get('source_type')}")
                print(f"      Snippet: {doc.get('content')[:150]}...")
        
        return result
        
    except Exception as e:
        print(f"❌ Error searching: {e}")
        return None

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  SYSTEM TEST SUITE - Document Upload & Search")
    print("="*60)
    
    # Test 1: Backend health
    if not test_health():
        print("\n❌ Backend is not running. Start it first with: python backend/app.py")
        return
    
    # Test 2: Get stats
    stats = test_stats()
    
    # Test 3: Upload test file
    test_file = "load_documents.py"  # Use existing file for testing
    if Path(test_file).exists():
        upload_result = test_upload_file(test_file)
        if not upload_result:
            print("\n⚠️  File upload failed. Checking details...")
    else:
        print(f"\n⚠️  Test file '{test_file}' not found. Creating a test file...")
        test_file = "test_document.txt"
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("Este es un documento de prueba.\n")
            f.write("Contiene información sobre cómo funciona el sistema.\n")
            f.write("El usuario puede buscar en este documento.\n")
        upload_result = test_upload_file(test_file)
    
    time.sleep(1)
    
    # Test 4: Search in uploaded documents
    if upload_result:
        test_search("documento")
        test_search("usuario")
    
    # Test 5: Search with Google
    test_search("Python Flask")
    
    print_section("5. Test Summary")
    print("✅ Basic system tests completed!")
    print("\nNext steps:")
    print("1. Check that local documents were saved to 'backend/documents_store.json'")
    print("2. Upload additional files via the web interface")
    print("3. Verify search returns results from your uploaded files")
    print("\n" + "="*60)

if __name__ == '__main__':
    main()
