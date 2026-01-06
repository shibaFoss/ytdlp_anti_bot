"""
Main orchestration engine for cookie generation and IP rotation.
"""

import asyncio
import sys
from typing import Optional, Dict, List, Any
from pathlib import Path

# Handle both relative and absolute imports
try:
    from ..core.browser_automation import StealthPlaywrightDriver, AdvancedFingerprintManager
    from ..core.proxy_management import IPRotator, RotationStrategy
    from ..core.cookie_engine import CookieGenerator, EncryptedCookieStorage, CookieFreshnessValidator, CookieValidator
    from ..integration import EnhancedYtDlpWrapper, AdaptiveRateLimiter, QualityMonitor
except ImportError:
    # Absolute imports for when running as script
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from core.browser_automation import StealthPlaywrightDriver, AdvancedFingerprintManager
    from core.proxy_management import IPRotator, RotationStrategy
    from core.cookie_engine import CookieGenerator, EncryptedCookieStorage, CookieFreshnessValidator, CookieValidator
    from integration import EnhancedYtDlpWrapper, AdaptiveRateLimiter, QualityMonitor


class WorkflowManager:
    """Main orchestration engine."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.fingerprint_manager = AdvancedFingerprintManager()
        self.cookie_storage = EncryptedCookieStorage(
            Path(__file__).parent.parent.parent / 'data' / 'cookies'
        )
        self.cookie_generator = CookieGenerator(self.fingerprint_manager)
        self.cookie_validator = CookieValidator()
        self.cookie_freshness = CookieFreshnessValidator(
            self.cookie_validator,
            self.cookie_generator
        )
        self.ip_rotator = IPRotator(
            strategy=RotationStrategy.ADAPTIVE
        )
        self.rate_limiter = AdaptiveRateLimiter()
        self.quality_monitor = QualityMonitor()
        self.ytdlp_wrapper = EnhancedYtDlpWrapper(
            cookie_engine=self,
            ip_rotator=self.ip_rotator
        )
    
    async def get_fresh_cookies(self, domain: str) -> List[Dict[str, Any]]:
        """Get fresh cookies for domain."""
        # Try loading from storage
        cookies = self.cookie_storage.load_cookies(domain)
        
        # Validate and renew if needed
        if cookies:
            # Check if expiring soon
            if not self.cookie_validator.is_expiring_soon(cookies):
                return cookies
        
        # Generate new cookies
        return await self._generate_cookies_async(domain)
    
    async def _generate_cookies_async(self, domain: str) -> List[Dict[str, Any]]:
        """Generate cookies asynchronously."""
        proxy = None
        if self.ip_rotator:
            proxy_dict = self.ip_rotator.get_next_proxy()
            if proxy_dict:
                proxy = f"{proxy_dict.get('protocol', 'http')}://{proxy_dict.get('host', '')}:{proxy_dict.get('port', '')}"
        
        if domain == 'youtube.com' or 'youtube' in domain:
            cookies = await self.cookie_generator.generate_youtube_cookies(proxy=proxy)
        else:
            cookies = await self.cookie_generator.generate_cookies(domain, proxy=proxy)
        
        # Save cookies
        self.cookie_storage.save_cookies(domain, cookies)
        
        return cookies
    
    async def download_video(self, url: str, output_path: Optional[str] = None) -> Dict[str, Any]:
        """Download video with full protection."""
        # Rate limiting
        self.rate_limiter.wait()
        
        # Download
        result = await self.ytdlp_wrapper.download_with_protection(url, output_path)
        
        # Monitor
        if result.get('success'):
            self.quality_monitor.record_success(url)
            self.ip_rotator.record_success()
        else:
            self.quality_monitor.record_failure(url, result.get('error'))
            self.ip_rotator.record_failure()
            
            # Check for ban
            if 'ban' in str(result.get('error', '')).lower():
                self.ip_rotator.record_ban()
        
        return result
    
    def add_proxy(self, proxy: Dict[str, Any]):
        """Add proxy to rotation pool."""
        self.ip_rotator.add_proxy(proxy)
    
    def set_detection_risk(self, risk: float):
        """Set detection risk level."""
        self.ip_rotator.set_detection_risk(risk)
        self.rate_limiter.set_detection_risk(risk)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get system statistics."""
        return {
            'proxy_stats': self.ip_rotator.get_proxy_stats(),
            'quality_metrics': self.quality_monitor.get_overall_metrics(),
            'requests_per_minute': self.rate_limiter.get_requests_per_minute(),
        }

