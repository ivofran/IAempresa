import requests
import json

# Test search endpoint
print("Testing search endpoint...")
try:
    response = requests.get('http://127.0.0.1:5000/api/search?q=ping', timeout=5)
    data = response.json()
    print(f"Status: {response.status_code}")
    print(f"Local results found: {len(data.get('local_results', []))}")
    for result in data.get('local_results', []):
        print(f"  - ID: {result['id']}, Title: {result['title']}")
        print(f"    File path: {result.get('file_path', 'N/A')}")
except Exception as e:
    print(f"Error: {e}")

# Test download endpoint
print("\nTesting download endpoint...")
try:
    response = requests.get('http://127.0.0.1:5000/api/documents/1/download', timeout=5)
    if response.status_code == 200:
        print(f" Download successful (status: {response.status_code})")
        print(f"Content length: {len(response.content)} bytes")
        print(f"Content-Type: {response.headers.get('content-type', 'N/A')}")
    else:
        print(f" Download failed (status: {response.status_code})")
        print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
