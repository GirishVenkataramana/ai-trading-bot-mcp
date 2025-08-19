import requests
import json

# Test updated endpoints
base_url = "http://127.0.0.1:8000"

print("=== Testing Updated Endpoints ===")

# Test signals
print("\n=== Recent Signals ===")
try:
    response = requests.get(f"{base_url}/api/signals/recent?limit=3")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Signals count: {len(data['signals'])}")
        for signal in data['signals']:
            print(f"  {signal['type']} at {signal['price']} (Strength: {signal['strength']}%)")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")

# Test GPT insights
print("\n=== GPT Insights ===")
try:
    response = requests.get(f"{base_url}/api/gpt/insights")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Market Sentiment: {data['market_sentiment']}")
        print(f"Confidence: {data['confidence_score']}")
        print(f"Analysis: {data['current_analysis'][:100]}...")
        print(f"Support: {data['key_levels'][0]['price']}")
        print(f"Resistance: {data['key_levels'][1]['price']}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")

# Test portfolio to verify database fix
print("\n=== Portfolio Summary (Database Fix) ===")
try:
    response = requests.get(f"{base_url}/api/portfolio/summary")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Total Capital: ₹{data['total_capital']}")
        print(f"Available Cash: ₹{data['available_cash']}")
        print("✅ Database connection working!")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")

print("\n=== All Tests Complete ===")
