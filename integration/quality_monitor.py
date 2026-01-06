"""
Download quality and ban monitoring.
"""

import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class DownloadMetrics:
    """Metrics for download operations."""
    success_count: int = 0
    failure_count: int = 0
    ban_detected: bool = False
    last_success_time: float = 0
    last_failure_time: float = 0
    average_download_time: float = 0.0
    download_times: List[float] = field(default_factory=list)


class QualityMonitor:
    """Monitor download quality and detect bans."""
    
    def __init__(self):
        self.metrics: Dict[str, DownloadMetrics] = defaultdict(DownloadMetrics)
        self.ban_indicators = [
            'blocked',
            'banned',
            'rate limit',
            '403',
            '429',
            'captcha',
        ]
    
    def record_success(self, url: str, download_time: float = 0.0):
        """Record successful download."""
        metrics = self.metrics[url]
        metrics.success_count += 1
        metrics.last_success_time = time.time()
        
        if download_time > 0:
            metrics.download_times.append(download_time)
            if len(metrics.download_times) > 100:
                metrics.download_times.pop(0)
            
            metrics.average_download_time = sum(metrics.download_times) / len(metrics.download_times)
    
    def record_failure(self, url: str, error: Optional[str] = None):
        """Record failed download."""
        metrics = self.metrics[url]
        metrics.failure_count += 1
        metrics.last_failure_time = time.time()
        
        # Check for ban indicators
        if error:
            error_lower = error.lower()
            for indicator in self.ban_indicators:
                if indicator in error_lower:
                    metrics.ban_detected = True
                    break
    
    def is_banned(self, url: str) -> bool:
        """Check if URL is banned."""
        return self.metrics[url].ban_detected
    
    def get_success_rate(self, url: str) -> float:
        """Get success rate for URL."""
        metrics = self.metrics[url]
        total = metrics.success_count + metrics.failure_count
        if total == 0:
            return 0.0
        return metrics.success_count / total
    
    def get_overall_metrics(self) -> Dict[str, Any]:
        """Get overall system metrics."""
        total_success = sum(m.success_count for m in self.metrics.values())
        total_failure = sum(m.failure_count for m in self.metrics.values())
        total_bans = sum(1 for m in self.metrics.values() if m.ban_detected)
        
        return {
            'total_success': total_success,
            'total_failure': total_failure,
            'total_bans': total_bans,
            'success_rate': total_success / (total_success + total_failure) if (total_success + total_failure) > 0 else 0.0,
            'banned_urls': [url for url, m in self.metrics.items() if m.ban_detected],
        }

