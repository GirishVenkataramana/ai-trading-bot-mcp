import os
from dotenv import load_dotenv
from kiteconnect import KiteConnect

# Load environment variables
load_dotenv()

print("=== Testing Zerodha Connection Directly ===")

# Get credentials
api_key = os.getenv("ZERODHA_API_KEY")
access_token = os.getenv("ZERODHA_ACCESS_TOKEN")

print(f"API Key: {api_key}")
print(f"Access Token: {access_token}")

# Initialize KiteConnect
kite = KiteConnect(api_key=api_key)
kite.set_access_token(access_token)

try:
    # Test basic connection
    print("\n=== Testing Profile ===")
    profile = kite.profile()
    print(f"User ID: {profile.get('user_id')}")
    print(f"User Name: {profile.get('user_name')}")
    print(f"Email: {profile.get('email')}")
    
    print("\n=== Testing Positions ===")
    positions = kite.positions()
    print(f"Positions: {positions}")
    
    print("\n=== Testing Holdings ===")
    holdings = kite.holdings()
    print(f"Holdings: {holdings}")
    
    print("\n=== Testing Margins ===")
    margins = kite.margins()
    print(f"Available Cash: {margins.get('equity', {}).get('available', {}).get('cash', 0)}")
    
    print("\n=== Testing NIFTY 50 Quote ===")
    # Try different instrument tokens for NIFTY 50
    instruments = [
        "NSE:NIFTY 50",
        "NSE:NIFTY50",
        "256265",  # NIFTY 50 instrument token
    ]
    
    for instrument in instruments:
        try:
            quote = kite.quote(instrument)
            print(f"Quote for {instrument}: {quote}")
            if quote:
                break
        except Exception as e:
            print(f"Failed to get quote for {instrument}: {e}")
    
    print("\n✅ Connection successful!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("This suggests the access token might be invalid or expired.")
