import asyncio
import httpx
from typing import List
from src.balancer import LoadBalancer

class HealthChecker:
    def __init__(self, all_backends: List[str], balancer: LoadBalancer, interval: int = 5):
        self.all_backends = all_backends
        self.balancer = balancer
        self.interval = interval

    async def check_backend(self, client: httpx.AsyncClient, backend: str) -> bool:
        try:
            # Send a lightweight GET or HEAD request to a health endpoint
            response = await client.get(f"{backend}/health", timeout=2.0)
            return response.status_code == 200
        except (httpx.HTTPError, Exception):
            return False

    async def run_loop(self):
        """Infinite loop to check backend health status."""
        async with httpx.AsyncClient() as client:
            while True:
                healthy = []
                tasks = [self.check_backend(client, b) for b in self.all_backends]
                results = await asyncio.gather(*tasks)

                for backend, is_healthy in zip(self.all_backends, results):
                    if is_healthy:
                        healthy.append(backend)
                    else:
                        print(f"[HEALTH WARN] Backend {backend} is UNHEALTHY.")

                self.balancer.update_backends(healthy)
                await asyncio.sleep(self.interval)