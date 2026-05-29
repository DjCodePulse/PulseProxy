import hashlib
from typing import List, Dict

class LoadBalancer:
    def __init__(self, backends: List[str], strategy: str = "round_robin"):
        self.backends = backends  # List of URLs e.g., ["http://localhost:8081", ...]
        self.strategy = strategy
        self.rr_index = 0
        self.active_connections: Dict[str, int] = {b: 0 for b in backends}

    def update_backends(self, healthy_backends: List[str]):
        """Dynamically updated by the health checker."""
        self.backends = healthy_backends
        # Retain connection tracking only for healthy backends
        self.active_connections = {b: self.active_connections.get(b, 0) for b in healthy_backends}

    def get_backend(self, client_ip: str) -> str:
        if not self.backends:
            raise Exception("503 Service Unavailable: No healthy backends.")

        if self.strategy == "round_robin":
            backend = self.backends[self.rr_index % len(self.backends)]
            self.rr_index += 1
            return backend

        elif self.strategy == "least_connections":
            # Pick the backend with the fewest active tasks
            backend = min(self.backends, key=lambda b: self.active_connections.get(b, 0))
            return backend

        elif self.strategy == "ip_hash":
            # Consistently map an IP to the same backend
            hash_val = int(hashlib.md5(client_ip.encode()).hexdigest(), 16)
            return self.backends[hash_val % len(self.backends)]

        return self.backends[0]

    def increment_conn(self, backend: str):
        if backend in self.active_connections:
            self.active_connections[backend] += 1

    def decrement_conn(self, backend: str):
        if backend in self.active_connections and self.active_connections[backend] > 0:
            self.active_connections[backend] -= 1