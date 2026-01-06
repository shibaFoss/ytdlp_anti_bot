"""
Adaptive rate limiting to avoid detection.
"""

import time
import random
from typing import Optional, Callable
from collections import deque


class AdaptiveRateLimiter:
    """Adaptive rate limiting based on detection risk."""
    
    def __init__(self, base_delay: float = 2.0, max_delay: float = 10.0):
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.detection_risk = 0.0
        self.request_times = deque(maxlen=100)
        self.last_request_time = 0
    
    def wait(self):
        """Wait before next request based on current risk."""
        current_time = time.time()
        
        # Calculate delay based on detection risk
        if self.detection_risk < 0.3:
            delay = self.base_delay * random.uniform(0.8, 1.2)
        elif self.detection_risk < 0.6:
            delay = self.base_delay * 2 * random.uniform(0.8, 1.2)
        else:
            delay = self.max_delay * random.uniform(0.8, 1.2)
        
        # Ensure minimum time since last request
        time_since_last = current_time - self.last_request_time
        if time_since_last < delay:
            time.sleep(delay - time_since_last)
        
        self.last_request_time = time.time()
        self.request_times.append(self.last_request_time)
    
    def set_detection_risk(self, risk: float):
        """Set detection risk level (0.0 to 1.0)."""
        self.detection_risk = max(0.0, min(1.0, risk))
    
    def get_requests_per_minute(self) -> float:
        """Calculate current requests per minute."""
        if len(self.request_times) < 2:
            return 0.0
        
        time_span = self.request_times[-1] - self.request_times[0]
        if time_span == 0:
            return 0.0
        
        return (len(self.request_times) - 1) / (time_span / 60.0)

