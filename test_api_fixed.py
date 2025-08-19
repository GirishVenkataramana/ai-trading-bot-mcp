import requests
import json

def test_portfolio():
    """Test portfolio endpoint specifically"""
    try:
        response = requests.get("http://127.0.0.1:8000/api/portfolio/summary")
        print(f"=== Portfolio Summary Test ===")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response:")
            print(json.dumps(data, indent=2))
            
            # Check key values
            print(f"\n=== Key Values ===")
            print(f"Total Capital: ₹{data.get('total_capital', 'N/A')}")
            print(f"Available Cash: ₹{data.get('available_cash', 'N/A')}")
            print(f"Invested Amount: ₹{data.get('invested_amount', 'N/A')}")
            print(f"Today's P&L: ₹{data.get('todays_pnl', 'N/A')}")
            
            if 'error' in data:
                print(f"❌ Error: {data['error']}")
            else:
                print(f"✅ Portfolio data fetched successfully!")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Request failed: {e}")

def test_quick_stats():
    """Test quick stats endpoint"""
    try:
        response = requests.get("http://127.0.0.1:8000/api/stats/quick")
        print(f"\n=== Quick Stats Test ===")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response:")
            print(json.dumps(data, indent=2))
            
            if 'error' in data:
                print(f"❌ Error: {data['error']}")
            else:
                print(f"✅ Quick stats fetched successfully!")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Request failed: {e}")

def test_live_market():
    """Test live market data"""
    try:
        response = requests.get("http://127.0.0.1:8000/api/market/live/NIFTY%2050")
        print(f"\n=== Live Market Data Test ===")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"NIFTY 50 Price: {data.get('price', 'N/A')}")
            print(f"Change: {data.get('change', 'N/A')} ({data.get('change_percent', 'N/A')}%)")
            print(f"Volume: {data.get('volume', 'N/A')}")
            
            if 'error' in data:
                print(f"❌ Error: {data['error']}")
            else:
                print(f"✅ Live market data fetched successfully!")
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Request failed: {e}")

if __name__ == "__main__":
    test_portfolio()
    test_quick_stats()
    test_live_market()
