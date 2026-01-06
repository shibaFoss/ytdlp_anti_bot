"""
Analyze detection patterns and risks.
"""

import time
from typing import Dict, List, Any, Optional
from collections import deque, defaultdict


class DetectionAnalyzer:
    """Analyze detection patterns and calculate risk."""
    
    def __init__(self, window_size: int = 100):
        self.window_size = window_size
        self.request_history: deque = deque(maxlen=window_size)
        self.error_patterns: Dict[str, int] = defaultdict(int)
        self.detection_indicators = [
            'captcha', 'blocked', 'banned', 'rate limit',
            '403', '429', 'cloudflare', 'datadome',
        ]
    
    def record_request(self, success: bool, error: Optional[str] = None, 
                      response_time: float = 0.0):
        """Record a request and analyze for detection patterns."""
        entry = {
            'timestamp': time.time(),
            'success': success,
            'error': error,
            'response_time': response_time,
        }
        
        self.request_history.append(entry)
        
        if error:
            error_lower = error.lower()
            for indicator in self.detection_indicators:
                if indicator in error_lower:
                    self.error_patterns[indicator] += 1
    
    def calculate_detection_risk(self) -> float:
        """Calculate current detection risk (0.0 to 1.0)."""
        if not self.request_history:
            return 0.0
        
        # Calculate failure rate
        failures = sum(1 for r in self.request_history if not r['success'])
        failure_rate = failures / len(self.request_history)
        
        # Calculate detection indicator rate
        total_indicators = sum(self.error_patterns.values())
        indicator_rate = min(total_indicators / len(self.request_history), 1.0) if self.request_history else 0.0
        
        # Combine factors
        risk = (failure_rate * 0.6) + (indicator_rate * 0.4)
        
        return min(risk, 1.0)
    
    def get_detection_patterns(self) -> Dict[str, Any]:
        """Get detected patterns."""
        return {
            'error_patterns': dict(self.error_patterns),
            'failure_rate': self._calculate_failure_rate(),
            'recent_errors': self._get_recent_errors(),
        }
    
    def _calculate_failure_rate(self) -> float:
        """Calculate recent failure rate."""
        if not self.request_history:
            return 0.0
        
        failures = sum(1 for r in self.request_history if not r['success'])
        return failures / len(self.request_history)
    
    def _get_recent_errors(self, count: int = 10) -> List[str]:
        """Get recent error messages."""
        errors = [r.get('error') for r in self.request_history if r.get('error')]
        return errors[-count:] if errors else []
