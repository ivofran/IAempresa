#!/usr/bin/env python3
"""Test the /api/image/process endpoint"""

import requests
import json
import os

# Make sure a test file exists
test_file_path = "uploads/images/test_document.txt"
os.makedirs("uploads/images", exist_ok=True)
with open(test_file_path, 'w') as f:
    f.write("This is a test document for the process endpoint.\nIt should be processed successfully.")

# Test the process endpoint
url = "http://localhost:5000/api/image/process"
payload = {
    "filepath": test_file_path
}

print(f"Testing endpoint: {url}")
print(f"Payload: {json.dumps(payload, indent=2)}")
print("-" * 50)

try:
    response = requests.post(url, json=payload, timeout=5)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"Response Body: {response.text}")
    
    if response.status_code == 200:
        data = response.json()
        print("\n✅ SUCCESS - Response JSON:")
        print(json.dumps(data, indent=2))
    else:
        print(f"\n❌ ERROR - Status {response.status_code}")
        try:
            error_data = response.json()
            print("Error details:", json.dumps(error_data, indent=2))
        except:
            print("Could not parse error response as JSON")
            
except requests.exceptions.ConnectionError:
    print("❌ ERROR - Could not connect to backend at http://localhost:5000")
    print("Make sure the backend is running: python backend/app.py")
except Exception as e:
    print(f"❌ ERROR - {type(e).__name__}: {e}")
