import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
import httpx

from src.rate_limiter import TokenBucketRateLimiter
from src.balancer import LoadBalancer
from src.health_check import HealthChecker

# 1. Global System Configuration
ALL_BACKENDS = ["http://127.0.0.1:8080"]  # Pointing to local mock backend for now
limiter = TokenBucketRateLimiter(capacity=10, refill_rate=2.0)
balancer = LoadBalancer(ALL_BACKENDS, strategy="least_connections")
health_checker = HealthChecker(ALL_BACKENDS, balancer, interval=5)
async_client = httpx.AsyncClient()


# 2. Modern Lifespan Event Handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Launch the background health checks
    health_task = asyncio.create_task(health_checker.run_loop())
    print("[SYSTEM] PulseProxy core and background health checker started.")
    
    yield  # Application runs while suspended here
    
    # Shutdown: Clean up resources neatly
    health_task.cancel()
    await async_client.aclose()
    print("[SYSTEM] PulseProxy cleanly shut down.")


app = FastAPI(title="PulseProxy L7 Load Balancer", lifespan=lifespan)


# 3. Main Reverse Proxy Routing Engine
@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_handler(request: Request, path: str):
    client_ip = request.client.host

    # Step A: Evaluate Rate Limiting
    if not await limiter.allow_request(client_ip):
        return JSONResponse(
            status_code=429, 
            content={"error": "Too Many Requests - Rate Limit Exceeded"}
        )

    # Step B: Select a Healthy Backend Server
    try:
        backend = balancer.get_backend(client_ip)
    except Exception as e:
        return JSONResponse(status_code=503, content={"error": str(e)})

    # Step C: Forward the Traffic and Track Connections
    balancer.increment_conn(backend)
    url = f"{backend}/{path}"
    
    # Safely read incoming payload, query strings, and headers
    body = await request.body()
    headers = dict(request.headers)
    
    # Injected standard proxy headers for backward compatibility
    headers["X-Forwarded-For"] = client_ip
    headers["host"] = backend.replace("http://", "").replace("https://", "")

    try:
        response = await async_client.request(
            method=request.method,
            url=url,
            headers=headers,
            params=request.query_params,
            content=body,
            timeout=10.0
        )
        return Response(
            content=response.content,
            status_code=response.status_code,
            headers=dict(response.headers)
        )
    except httpx.HTTPError:
        return JSONResponse(status_code=502, content={"error": "Bad Gateway - Backend failed to respond."})
    finally:
        # Always decrement active connections, even if the request failed
        balancer.decrement_conn(backend)


if __name__ == "__main__":
    import uvicorn
    # This keeps the script alive and listens for incoming browser connections
    uvicorn.run(app, host="0.0.0.0", port=8000)
