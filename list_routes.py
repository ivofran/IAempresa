#!/usr/bin/env python3
"""List all available routes in the Flask app"""

import requests

print("Fetching available routes from Flask app...")
print("-" * 50)

try:
    # Query the /api endpoint or root to see what's available
    response = requests.get("http://localhost:5000/api/test", timeout=5)
    print(f"Test endpoint status: {response.status_code}")
    print(f"Response: {response.text}")
    
    # Try root
    response_root = requests.get("http://localhost:5000/", timeout=5)
    print(f"\nRoot endpoint status: {response_root.status_code}")
    
    # Try image endpoints
    endpoints_to_test = [
        "http://localhost:5000/api/image/upload",
        "http://localhost:5000/api/image/process",
        "http://localhost:5000/api/image/status",
    ]
    
    print("\nTesting image endpoints:")
    for url in endpoints_to_test:
        try:
            resp = requests.options(url, timeout=2)
            print(f"  {url}: {resp.status_code}")
        except:
            print(f"  {url}: No response")
            
except requests.exceptions.ConnectionError:
    print("❌ Could not connect to backend at http://localhost:5000")
    print("Backend might not be running")
except Exception as e:
    print(f"❌ Error: {e}")
