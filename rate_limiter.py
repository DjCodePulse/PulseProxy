import time
import asyncio

class TokenBucketRateLimiter:
    def __init__(self, capacity: int, refill_rate: float):
        """
        :param capacity: Maximum tokens the bucket can hold.
        :param refill_rate: How many tokens added per second.
        """
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.buckets = {}  # Map of IP strings to [tokens, last_update_time]
        self.lock = asyncio.Lock()

    async def allow_request(self, client_ip: str) -> bool:
        async with self.lock:
            now = time.time()
            if client_ip not in self.buckets:
                self.buckets[client_ip] = [self.capacity, now]
                return True

            tokens, last_check = self.buckets[client_ip]
            
            # Calculate how many tokens to add since the last request
            elapsed = now - last_check
            refilled = elapsed * self.refill_rate
            
            # Update token count without exceeding capacity
            new_tokens = min(self.capacity, tokens + refilled)
            
            if new_tokens >= 1.0:
                self.buckets[client_ip] = [new_tokens - 1.0, now]
                return True
            
            # Update the time even if request is blocked to avoid massive token dumps later
            self.buckets[client_ip] = [new_tokens, now]
            return False