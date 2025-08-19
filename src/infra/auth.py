from fastapi import Header, HTTPException, status
import os

API_TOKEN = os.getenv("ADMIN_API_TOKEN", "change-me")
ALLOWED_IPS = set(os.getenv("ALLOWED_IPS", "127.0.0.1").split(","))

async def verify_auth(x_api_token: str = Header(None), x_forwarded_for: str | None = Header(None)):
    if x_api_token != API_TOKEN:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    if x_forwarded_for and x_forwarded_for not in ALLOWED_IPS:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="IP not allowed")
    return True
