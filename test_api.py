#!/usr/bin/env python3
"""
Test script to check API responses
"""
import requests
import json

def test_api():
    base_url = "http://127.0.0.1:8000"
    
    endpoints = [
        "/health",
        "/api/zerodha/status", 
        "/api/portfolio/summary",
        "/api/stats/quick",
        "/api/market/live/NIFTY%2050"
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            print(f"\n=== {endpoint} ===")
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(json.dumps(data, indent=2))
            else:
                print(f"Error: {response.text}")
        except Exception as e:
            print(f"\n=== {endpoint} ===")
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    test_api()
