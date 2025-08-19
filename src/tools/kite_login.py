import os
import sys
from pathlib import Path
from dotenv import dotenv_values, set_key
from kiteconnect import KiteConnect

ENV_PATH = Path(__file__).resolve().parents[2] / ".env"

def main():
    api_key = os.getenv("ZERODHA_API_KEY") or input("Enter ZERODHA_API_KEY: ")
    api_secret = os.getenv("ZERODHA_API_SECRET") or input("Enter ZERODHA_API_SECRET: ")

    kite = KiteConnect(api_key=api_key)
    login_url = kite.login_url()
    print("\nOpen this URL in your browser and log in:\n")
    print(login_url)
    print("\nAfter login, paste the request_token here.\n")
    request_token = input("request_token: ").strip()

    try:
        data = kite.generate_session(request_token, api_secret=api_secret)
        access_token = data["access_token"]
        print("\nAccess token received. Writing to .env as ZERODHA_ACCESS_TOKEN ...")
        # ensure .env exists
        ENV_PATH.touch(exist_ok=True)
        # write/update key
        set_key(str(ENV_PATH), "ZERODHA_ACCESS_TOKEN", access_token, quote_mode="always")
        print("Done. You can now start the bot.")
    except Exception as e:
        print(f"Failed to generate session: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
