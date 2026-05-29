# pulseproxy/src/mock_backend.py
import os
import uvicorn
from fastapi import FastAPI

app = FastAPI()

# Get the server name from an environment variable (set by Docker)
SERVER_NAME = os.getenv("SERVER_NAME", "Unknown-Backend")

@app.get("/")
async def root():
    return {
        "message": "Hello from behind PulseProxy!",
        "served_by": SERVER_NAME
    }

@app.get("/health")
async def health():
    # PulseProxy's HealthChecker will hit this endpoint every few seconds
    return {"status": "healthy", "server": SERVER_NAME}

if __name__ == "__main__":
    # Get port from environment variable, default to 8080
    port = int(os.getenv("PORT", 8081))
    uvicorn.run(app, host="0.0.0.0", port=port)