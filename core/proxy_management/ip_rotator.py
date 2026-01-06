"""
Dynamic IP rotation strategies and management.
"""

import asyncio
import random
import time
from typing import Optional, List, Dict, Any
from enum import Enum
from dataclasses import dataclass
from collections import deque


class RotationStrategy(Enum):
    """IP rotation strategies."""
    PER_REQUEST = "per_request"
    TIME_BASED = "time_based"
    FAILURE_BASED = "failure_based"
    ADAPTIVE = "adaptive"
    GEOGRAPHIC = "geographic"


@dataclass
class ProxyStats:
    """Statistics for a proxy."""
    requests_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    last_used: float = 0
    ban_detected: bool = False
    response_time: float = 0.0
    quality_score: float = 1.0


class IPRotator:
    """Dynamic IP rotation engine."""
    
    def __init__(self, strategy: RotationStrategy = RotationStrategy.ADAPTIVE):
        self.strategy = strategy
        self.proxies: List[Dict[str, Any]] = []
        self.proxy_stats: Dict[str, ProxyStats] = {}
        self.current_proxy: Optional[Dict[str, Any]] = None
        self.requests_per_proxy: int = 0
        self.max_requests_per_proxy: int = 10
        self.min_requests_per_proxy: int = 3
        self.cooldown_period: int = 300  # seconds
        self.last_rotation: float = 0
        self.rotation_history: deque = deque(maxlen=100)
        self.detection_risk: float = 0.0
    
    def add_proxy(self, proxy: Dict[str, Any]):
        """Add a proxy to the pool."""
        proxy_id = proxy.get('id') or f"{proxy['host']}:{proxy['port']}"
        self.proxies.append(proxy)
        if proxy_id not in self.proxy_stats:
            self.proxy_stats[proxy_id] = ProxyStats()
    
    def add_proxies(self, proxies: List[Dict[str, Any]]):
        """Add multiple proxies."""
        for proxy in proxies:
            self.add_proxy(proxy)
    
    def get_next_proxy(self, target_geo: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Get the next proxy based on rotation strategy."""
        if not self.proxies:
            return None
        
        if self.strategy == RotationStrategy.PER_REQUEST:
            return self._get_per_request_proxy(target_geo)
        elif self.strategy == RotationStrategy.TIME_BASED:
            return self._get_time_based_proxy(target_geo)
        elif self.strategy == RotationStrategy.FAILURE_BASED:
            return self._get_failure_based_proxy(target_geo)
        elif self.strategy == RotationStrategy.ADAPTIVE:
            return self._get_adaptive_proxy(target_geo)
        elif self.strategy == RotationStrategy.GEOGRAPHIC:
            return self._get_geographic_proxy(target_geo)
        else:
            return self._get_random_proxy()
    
    def _get_per_request_proxy(self, target_geo: Optional[str] = None) -> Dict[str, Any]:
        """Rotate proxy on every request."""
        filtered = self._filter_by_geo(target_geo)
        if filtered:
            proxy = random.choice(filtered)
            self.current_proxy = proxy
            self.requests_per_proxy = 0
            return proxy
        return random.choice(self.proxies)
    
    def _get_time_based_proxy(self, target_geo: Optional[str] = None) -> Dict[str, Any]:
        """Rotate proxy based on time."""
        current_time = time.time()
        
        if (current_time - self.last_rotation) > self.cooldown_period:
            filtered = self._filter_by_geo(target_geo)
            if filtered:
                proxy = random.choice(filtered)
                self.current_proxy = proxy
                self.last_rotation = current_time
                self.requests_per_proxy = 0
                return proxy
        
        if self.current_proxy:
            return self.current_proxy
        
        return random.choice(self.proxies)
    
    def _get_failure_based_proxy(self, target_geo: Optional[str] = None) -> Dict[str, Any]:
        """Rotate proxy on failure."""
        if self.current_proxy:
            proxy_id = self._get_proxy_id(self.current_proxy)
            stats = self.proxy_stats.get(proxy_id)
            
            if stats and stats.failure_count > 2:
                # Switch proxy on multiple failures
                filtered = self._filter_by_geo(target_geo)
                if filtered:
                    proxy = random.choice(filtered)
                    self.current_proxy = proxy
                    self.requests_per_proxy = 0
                    return proxy
        
        if not self.current_proxy:
            filtered = self._filter_by_geo(target_geo)
            if filtered:
                self.current_proxy = random.choice(filtered)
            else:
                self.current_proxy = random.choice(self.proxies)
        
        return self.current_proxy
    
    def _get_adaptive_proxy(self, target_geo: Optional[str] = None) -> Dict[str, Any]:
        """Adaptive rotation based on detection risk and performance."""
        # Calculate rotation parameters based on detection risk
        if self.detection_risk < 0.3:
            self.max_requests_per_proxy = 15
            self.cooldown_period = 60
        elif self.detection_risk < 0.6:
            self.max_requests_per_proxy = 8
            self.cooldown_period = 180
        else:
            self.max_requests_per_proxy = 3
            self.cooldown_period = 300
        
        # Check if rotation is needed
        if (self.requests_per_proxy >= self.max_requests_per_proxy or
            (time.time() - self.last_rotation) > self.cooldown_period):
            
            filtered = self._filter_by_geo(target_geo)
            if filtered:
                # Select best quality proxy
                proxy = self._get_best_quality_proxy(filtered)
                self.current_proxy = proxy
                self.last_rotation = time.time()
                self.requests_per_proxy = 0
                return proxy
        
        if not self.current_proxy:
            filtered = self._filter_by_geo(target_geo)
            if filtered:
                self.current_proxy = self._get_best_quality_proxy(filtered)
            else:
                self.current_proxy = self._get_best_quality_proxy(self.proxies)
        
        self.requests_per_proxy += 1
        return self.current_proxy
    
    def _get_geographic_proxy(self, target_geo: Optional[str] = None) -> Dict[str, Any]:
        """Get proxy from specific geographic region."""
        if target_geo:
            filtered = self._filter_by_geo(target_geo)
            if filtered:
                return random.choice(filtered)
        
        return random.choice(self.proxies)
    
    def _get_random_proxy(self) -> Dict[str, Any]:
        """Get a random proxy."""
        return random.choice(self.proxies)
    
    def _filter_by_geo(self, target_geo: Optional[str] = None) -> List[Dict[str, Any]]:
        """Filter proxies by geographic region."""
        if not target_geo:
            return self.proxies
        
        filtered = [
            p for p in self.proxies
            if p.get('country', '').lower() == target_geo.lower() or
            p.get('region', '').lower() == target_geo.lower()
        ]
        
        return filtered if filtered else self.proxies
    
    def _get_best_quality_proxy(self, proxies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get proxy with highest quality score."""
        if not proxies:
            return random.choice(self.proxies)
        
        scored_proxies = []
        for proxy in proxies:
            proxy_id = self._get_proxy_id(proxy)
            stats = self.proxy_stats.get(proxy_id, ProxyStats())
            
            # Skip banned proxies
            if stats.ban_detected:
                continue
            
            # Calculate quality score
            if stats.requests_count > 0:
                success_rate = stats.success_count / stats.requests_count
                quality = success_rate * (1.0 / (1.0 + stats.response_time))
            else:
                quality = 1.0
            
            scored_proxies.append((quality, proxy))
        
        if scored_proxies:
            scored_proxies.sort(reverse=True, key=lambda x: x[0])
            return scored_proxies[0][1]
        
        return random.choice(proxies)
    
    def _get_proxy_id(self, proxy: Dict[str, Any]) -> str:
        """Get unique identifier for proxy."""
        return proxy.get('id') or f"{proxy.get('host', '')}:{proxy.get('port', '')}"
    
    def record_success(self, proxy: Optional[Dict[str, Any]] = None):
        """Record successful request."""
        proxy = proxy or self.current_proxy
        if proxy:
            proxy_id = self._get_proxy_id(proxy)
            if proxy_id in self.proxy_stats:
                self.proxy_stats[proxy_id].success_count += 1
                self.proxy_stats[proxy_id].requests_count += 1
                self.proxy_stats[proxy_id].last_used = time.time()
    
    def record_failure(self, proxy: Optional[Dict[str, Any]] = None):
        """Record failed request."""
        proxy = proxy or self.current_proxy
        if proxy:
            proxy_id = self._get_proxy_id(proxy)
            if proxy_id in self.proxy_stats:
                self.proxy_stats[proxy_id].failure_count += 1
                self.proxy_stats[proxy_id].requests_count += 1
                self.proxy_stats[proxy_id].last_used = time.time()
    
    def record_ban(self, proxy: Optional[Dict[str, Any]] = None):
        """Record ban detection."""
        proxy = proxy or self.current_proxy
        if proxy:
            proxy_id = self._get_proxy_id(proxy)
            if proxy_id in self.proxy_stats:
                self.proxy_stats[proxy_id].ban_detected = True
                self.proxy_stats[proxy_id].last_used = time.time()
    
    def set_detection_risk(self, risk: float):
        """Set current detection risk level (0.0 to 1.0)."""
        self.detection_risk = max(0.0, min(1.0, risk))
    
    def get_proxy_stats(self) -> Dict[str, Dict[str, Any]]:
        """Get statistics for all proxies."""
        return {
            proxy_id: {
                'requests': stats.requests_count,
                'success': stats.success_count,
                'failures': stats.failure_count,
                'success_rate': stats.success_count / stats.requests_count if stats.requests_count > 0 else 0,
                'banned': stats.ban_detected,
                'quality_score': stats.quality_score,
            }
            for proxy_id, stats in self.proxy_stats.items()
        }


class AdaptiveRotationEngine:
    """Dynamically adjust rotation based on detection risk."""
    
    def __init__(self, rotator: IPRotator):
        self.rotator = rotator
    
    def calculate_rotation_timing(self, detection_risk: float) -> Dict[str, Any]:
        """Calculate optimal rotation timing based on detection risk."""
        self.rotator.set_detection_risk(detection_risk)
        
        if detection_risk < 0.3:
            return {"requests_per_ip": 15, "cooldown": 60}
        elif detection_risk < 0.6:
            return {"requests_per_ip": 8, "cooldown": 180}
        else:
            return {"requests_per_ip": 3, "cooldown": 300}

