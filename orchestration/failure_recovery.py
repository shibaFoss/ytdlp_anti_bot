"""
Automatic failure recovery mechanisms.
"""

import asyncio
import time
from typing import Optional, Dict, Any, Callable, List
from enum import Enum


class RecoveryStrategy(Enum):
    """Failure recovery strategies."""
    RETRY = "retry"
    ROTATE_PROXY = "rotate_proxy"
    RENEW_COOKIES = "renew_cookies"
    INCREASE_DELAYS = "increase_delays"
    FULL_RESET = "full_reset"


class FailureRecovery:
    """Automatic failure recovery system."""
    
    def __init__(self, max_retries: int = 3, backoff_factor: float = 2.0):
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.failure_history: Dict[str, int] = {}
    
    async def recover(self, error: Exception, 
                     recovery_strategies: List[RecoveryStrategy],
                     recovery_callbacks: Dict[RecoveryStrategy, Callable]) -> bool:
        """Attempt recovery using specified strategies."""
        for strategy in recovery_strategies:
            if strategy in recovery_callbacks:
                try:
                    await recovery_callbacks[strategy]()
                    return True
                except Exception as e:
                    print(f"Recovery strategy {strategy} failed: {e}")
                    continue
        
        return False
    
    def should_retry(self, operation_id: str) -> bool:
        """Check if operation should be retried."""
        failures = self.failure_history.get(operation_id, 0)
        return failures < self.max_retries
    
    def record_failure(self, operation_id: str):
        """Record a failure."""
        self.failure_history[operation_id] = self.failure_history.get(operation_id, 0) + 1
    
    def record_success(self, operation_id: str):
        """Record a success (reset failure count)."""
        if operation_id in self.failure_history:
            del self.failure_history[operation_id]
    
    def get_backoff_delay(self, attempt: int) -> float:
        """Calculate exponential backoff delay."""
        return min(self.backoff_factor ** attempt, 60.0)  # Cap at 60 seconds

