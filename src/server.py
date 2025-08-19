from fastapi import FastAPI
from src.api.main import app as api_app

# Expose FastAPI for MCP stdio launcher if needed
app = FastAPI()
app.mount("/", api_app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.server:app", host="0.0.0.0", port=8000, reload=False)
