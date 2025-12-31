"""
Rate limiter module to add random delays between email sends.
"""
import time
import random
from typing import Optional


class RateLimiter:
    """Rate limiter with random delays to avoid burst sending."""
    
    def __init__(self, min_delay: int = 2, max_delay: int = 6):
        """Initialize rate limiter.
        
        Args:
            min_delay: Minimum delay in seconds
            max_delay: Maximum delay in seconds
        """
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.last_send_time: Optional[float] = None
    
    def wait(self) -> float:
        """Wait for a random delay before the next send.
        
        Returns:
            The actual delay time in seconds
        """
        delay = random.uniform(self.min_delay, self.max_delay)
        time.sleep(delay)
        self.last_send_time = time.time()
        return delay
    
    def get_delay_time(self) -> float:
        """Get a random delay time without actually waiting.
        
        Returns:
            Random delay time in seconds
        """
        return random.uniform(self.min_delay, self.max_delay)
    
    def time_since_last_send(self) -> Optional[float]:
        """Get time elapsed since last send.
        
        Returns:
            Time in seconds since last send, or None if no sends yet
        """
        if self.last_send_time is None:
            return None
        return time.time() - self.last_send_time
