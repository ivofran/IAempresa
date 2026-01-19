#!/usr/bin/env python3
"""Test API endpoints"""
import requests
import json

API_URL = "http://localhost:5000"

def test_chat():
    """Test the /api/chat endpoint"""
    print("[*] Probando /api/chat...")
    
    payload = {
        "question": "¿Qué es Python?",
        "user_id": "test_user"
    }
    
    try:
        response = requests.post(
            f"{API_URL}/api/chat",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        
    except Exception as e:
        print(f"[!] Error: {e}")

def test_stats():
    """Test the /api/stats endpoint"""
    print("\n[*] Probando /api/stats...")
    
    try:
        response = requests.get(f"{API_URL}/api/stats", timeout=10)
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
    except Exception as e:
        print(f"[!] Error: {e}")

if __name__ == "__main__":
    test_stats()
    test_chat()
