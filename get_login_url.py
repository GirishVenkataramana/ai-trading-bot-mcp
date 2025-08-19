import os
from kiteconnect import KiteConnect
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

api_key = os.getenv("ZERODHA_API_KEY")
print(f"API Key: {api_key}")

kite = KiteConnect(api_key=api_key)
login_url = kite.login_url()

print(f"\n🔗 Open this URL in your browser to get a new request token:")
print(f"{login_url}")
print(f"\n📋 After login, you'll get redirected to a URL like:")
print(f"https://localhost:8080/?type=login&status=success&request_token=YOUR_NEW_TOKEN&action=login")
print(f"\n⚡ Copy the request_token from that URL and paste it here quickly (it expires in 2-3 minutes):")
