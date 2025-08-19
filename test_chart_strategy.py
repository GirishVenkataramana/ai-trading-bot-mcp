import requests
import json

# Test chart and strategy endpoints
base_url = "http://127.0.0.1:8000"

print("=== Testing Chart and Strategy Endpoints ===")

# Test chart data
print("\n=== Chart Data Test ===")
try:
    response = requests.get(f"{base_url}/api/market/chart/NIFTY%2050?timeframe=5minute&days=1")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        if 'data' in data and len(data['data']) > 0:
            latest_candle = data['data'][-1]
            print(f"Latest candle close: {latest_candle['close']}")
            print(f"Total candles: {len(data['data'])}")
            print(f"Timestamp: {latest_candle['timestamp']}")
            print("✅ Chart data working!")
        else:
            print(f"No chart data returned: {data}")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")

# Test strategy config
print("\n=== Strategy Configuration Test ===")
try:
    response = requests.get(f"{base_url}/api/config/strategy")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Capital: ₹{data['capital']}")
        print(f"Risk Percent: {data['risk_percent']}%")
        print(f"Strategy Mode: {data['strategy_mode']}")
        print(f"Trading Hours: {data['trading_hours']['start']} - {data['trading_hours']['end']}")
        print(f"Max Trades/Day: {data['max_trades_per_day']}")
        print("✅ Strategy config working!")
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Request failed: {e}")

print("\n=== Tests Complete ===")
