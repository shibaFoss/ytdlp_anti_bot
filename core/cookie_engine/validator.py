"""
Cookie freshness and validity validation.
"""

import asyncio
import time
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import aiohttp


class CookieValidator:
    """Validate cookie freshness and validity."""
    
    def __init__(self, renewal_threshold: float = 0.8):
        self.renewal_threshold = renewal_threshold  # Renew at 80% expiry
    
    def is_expiring_soon(self, cookies: List[Dict[str, Any]]) -> bool:
        """Check if cookies are expiring soon."""
        if not cookies:
            return True
        
        current_time = time.time()
        
        for cookie in cookies:
            expires = cookie.get('expires', -1)
            
            if expires == -1:
                # Session cookie - consider as expiring
                continue
            
            # Calculate time until expiry
            time_until_expiry = expires - current_time
            
            # Get max expiry time
            max_expiry = max(c.get('expires', 0) for c in cookies if c.get('expires', -1) > 0)
            
            if max_expiry > 0:
                total_lifetime = max_expiry - (current_time - 86400)  # Approximate
                remaining_ratio = time_until_expiry / total_lifetime if total_lifetime > 0 else 0
                
                if remaining_ratio < (1 - self.renewal_threshold):
                    return True
        
        return False
    
    async def test_cookies(self, domain: str, cookies: List[Dict[str, Any]],
                          proxy: Optional[str] = None) -> bool:
        """Test if cookies are valid by making a request."""
        try:
            # Convert cookies to cookie string
            cookie_string = self._cookies_to_string(cookies, domain)
            
            headers = {
                'Cookie': cookie_string,
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            }
            
            async with aiohttp.ClientSession() as session:
                timeout = aiohttp.ClientTimeout(total=10)
                
                if proxy:
                    connector = aiohttp.ProxyConnector.from_url(proxy)
                    async with session.get(
                        f"https://{domain}",
                        headers=headers,
                        connector=connector,
                        timeout=timeout,
                        ssl=False
                    ) as response:
                        # Check if we get a valid response (not redirected to login)
                        return response.status == 200 and 'login' not in str(response.url).lower()
                else:
                    async with session.get(
                        f"https://{domain}",
                        headers=headers,
                        timeout=timeout
                    ) as response:
                        return response.status == 200 and 'login' not in str(response.url).lower()
        
        except Exception:
            return False
    
    def _cookies_to_string(self, cookies: List[Dict[str, Any]], domain: str) -> str:
        """Convert cookie list to cookie string."""
        cookie_parts = []
        
        for cookie in cookies:
            cookie_domain = cookie.get('domain', '')
            if domain in cookie_domain or cookie_domain in domain:
                name = cookie.get('name', '')
                value = cookie.get('value', '')
                cookie_parts.append(f"{name}={value}")
        
        return '; '.join(cookie_parts)
    
    def validate_cookie_structure(self, cookies: List[Dict[str, Any]]) -> bool:
        """Validate cookie structure and required fields."""
        if not cookies:
            return False
        
        required_fields = ['name', 'value', 'domain']
        
        for cookie in cookies:
            for field in required_fields:
                if field not in cookie:
                    return False
        
        return True
    
    def get_cookie_expiry(self, cookies: List[Dict[str, Any]]) -> Optional[float]:
        """Get the earliest expiry time from cookies."""
        expiries = [
            c.get('expires', -1) for c in cookies
            if c.get('expires', -1) > 0
        ]
        
        return min(expiries) if expiries else None
    
    def filter_valid_cookies(self, cookies: List[Dict[str, Any]], domain: str) -> List[Dict[str, Any]]:
        """Filter out invalid or expired cookies."""
        current_time = time.time()
        valid_cookies = []
        
        for cookie in cookies:
            # Check domain match
            cookie_domain = cookie.get('domain', '')
            if domain not in cookie_domain and cookie_domain not in domain:
                continue
            
            # Check expiry
            expires = cookie.get('expires', -1)
            if expires > 0 and expires < current_time:
                continue
            
            # Check required fields
            if not cookie.get('name') or not cookie.get('value'):
                continue
            
            valid_cookies.append(cookie)
        
        return valid_cookies


class CookieFreshnessValidator:
    """Ensure cookies are always valid and fresh."""
    
    def __init__(self, validator: CookieValidator, generator):
        self.validator = validator
        self.generator = generator
    
    async def validate_and_renew(self, domain: str, cookies: List[Dict[str, Any]],
                                proxy: Optional[str] = None) -> List[Dict[str, Any]]:
        """Validate cookies and renew if needed."""
        # Check cookie expiration
        if self.validator.is_expiring_soon(cookies):
            return await self._renew_cookies(domain, proxy)
        
        # Test cookie validity
        if not await self.validator.test_cookies(domain, cookies, proxy):
            return await self._generate_new_cookies(domain, proxy)
        
        return cookies
    
    async def _renew_cookies(self, domain: str, proxy: Optional[str] = None) -> List[Dict[str, Any]]:
        """Renew cookies before expiration."""
        return await self.generator.generate_cookies(domain, proxy)
    
    async def _generate_new_cookies(self, domain: str, proxy: Optional[str] = None) -> List[Dict[str, Any]]:
        """Generate new cookies if current ones are invalid."""
        return await self.generator.generate_cookies(domain, proxy)

