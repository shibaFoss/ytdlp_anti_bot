"""
System performance metrics tracking.
"""

import time
from typing import Dict, List, Any
from collections import deque
from dataclasses import dataclass, field


@dataclass
class PerformanceMetrics:
    """Performance metrics container."""
    request_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    average_response_time: float = 0.0
    response_times: deque = field(default_factory=lambda: deque(maxlen=100))
    throughput: float = 0.0  # requests per minute


class PerformanceTracker:
    """Track system performance metrics."""
    
    def __init__(self):
        self.metrics = PerformanceMetrics()
        self.start_time = time.time()
        self.request_timestamps: deque = deque(maxlen=1000)
    
    def record_request(self, success: bool, response_time: float = 0.0):
        """Record a request."""
        self.metrics.request_count += 1
        self.request_timestamps.append(time.time())
        
        if success:
            self.metrics.success_count += 1
        else:
            self.metrics.failure_count += 1
        
        if response_time > 0:
            self.metrics.response_times.append(response_time)
            if len(self.metrics.response_times) > 0:
                self.metrics.average_response_time = (
                    sum(self.metrics.response_times) / len(self.metrics.response_times)
                )
        
        # Calculate throughput
        if len(self.request_timestamps) > 1:
            time_span = self.request_timestamps[-1] - self.request_timestamps[0]
            if time_span > 0:
                self.metrics.throughput = (len(self.request_timestamps) - 1) / (time_span / 60.0)
    
    def get_metrics(self) -> Dict[str, Any]:
        """Get current performance metrics."""
        uptime = time.time() - self.start_time
        
        return {
            'uptime_seconds': uptime,
            'request_count': self.metrics.request_count,
            'success_count': self.metrics.success_count,
            'failure_count': self.metrics.failure_count,
            'success_rate': (
                self.metrics.success_count / self.metrics.request_count
                if self.metrics.request_count > 0 else 0.0
            ),
            'average_response_time': self.metrics.average_response_time,
            'throughput_rpm': self.metrics.throughput,
        }
    
    def reset(self):
        """Reset metrics."""
        self.metrics = PerformanceMetrics()
        self.start_time = time.time()
        self.request_timestamps.clear()

