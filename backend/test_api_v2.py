import requests
import json

# Test search endpoint with better error handling
print("Testing search endpoint...")
try:
    response = requests.get('http://127.0.0.1:5000/api/search?q=ping', timeout=5)
    print(f"Status code: {response.status_code}")
    print(f"Response headers: {dict(response.headers)}")
    print(f"Response text (first 500 chars): {response.text[:500]}")
    
    if response.status_code == 200:
        try:
            data = response.json()
            print(f"\n  Search response:")
            print(f"  Local results: {len(data.get('local_results', []))}")
            for result in data.get('local_results', []):
                print(f"    - ID: {result['id']}, Title: {result['title']}")
                print(f"      File path: {result.get('file_path', 'N/A')}")
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}")
except Exception as e:
    print(f"Error: {e}")

# Test GET documents endpoint
print("\n\nTesting GET documents endpoint...")
try:
    response = requests.get('http://127.0.0.1:5000/api/documents', timeout=5)
    print(f"Status code: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Documents found: {len(data.get('documents', []))}")
        for doc in data.get('documents', []):
            print(f"  - ID: {doc['id']}, Title: {doc['title']}")
except Exception as e:
    print(f"Error: {e}")
