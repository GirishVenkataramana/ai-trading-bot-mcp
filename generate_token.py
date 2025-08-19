import os
from kiteconnect import KiteConnect
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

api_key = os.getenv("ZERODHA_API_KEY")
api_secret = os.getenv("ZERODHA_API_SECRET")
request_token = "YNzS705Z1rBmscXNFcuH6qqj552205a5"

print(f"API Key: {api_key}")
print(f"API Secret: {api_secret}")
print(f"Request Token: {request_token}")

kite = KiteConnect(api_key=api_key)

try:
    data = kite.generate_session(request_token, api_secret=api_secret)
    access_token = data["access_token"]
    print(f"\nGenerated Access Token: {access_token}")
    print(f"User ID: {data.get('user_id', 'N/A')}")
    print(f"User Name: {data.get('user_name', 'N/A')}")
    
    # Test the access token
    kite.set_access_token(access_token)
    profile = kite.profile()
    print(f"\nProfile test successful: {profile['user_name']}")
    
except Exception as e:
    print(f"Error: {e}")
