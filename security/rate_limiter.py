"""
⏱️ RATE LIMITING - Single Responsibility: Request throttling
Fallback: In-memory tracking (no Redis needed)
"""

import time
from collections import defaultdict
from typing import Tuple


class RateLimiter:
    """Simple in-memory rate limiter"""

    def __init__(self):
        # { "ip:endpoint": [(timestamp, 1), ...] }
        self.requests = defaultdict(list)

    def is_allowed(self, identifier: str, max_requests: int = 10, window: int = 60) -> Tuple[bool, dict]:
        """
        Check if request is allowed

        Args:
            identifier: IP + endpoint (e.g., "192.168.1.1:/api/download")
            max_requests: Max requests allowed
            window: Time window in seconds

        Returns:
            (allowed, info)
        """
        now = time.time()
        cutoff = now - window

        # Remove old requests
        self.requests[identifier] = [
            (ts, count) for ts, count in self.requests[identifier]
            if ts > cutoff
        ]

        # Count current requests
        total_requests = sum(count for _, count in self.requests[identifier])

        if total_requests < max_requests:
            self.requests[identifier].append((now, 1))
            return True, {
                'remaining': max_requests - total_requests - 1,
                'reset': int(cutoff + window)
            }
        else:
            return False, {
                'remaining': 0,
                'reset': int(cutoff + window),
                'retry_after': int(cutoff + window - now)
            }


# Global instance
limiter = RateLimiter()
