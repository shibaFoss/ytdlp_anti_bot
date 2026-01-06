"""
Real-time proxy quality testing and validation.
"""

import asyncio
import aiohttp
import time
from typing import Optional, Dict, Any, List
from dataclasses import dataclass


@dataclass
class ProxyValidationResult:
    """Result of proxy validation."""
    valid: bool
    response_time: float
    status_code: Optional[int] = None
    error: Optional[str] = None
    country: Optional[str] = None
    isp: Optional[str] = None
    anonymity_level: Optional[str] = None


class ProxyValidator:
    """Validate proxy quality and performance."""
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.test_urls = [
            'https://httpbin.org/ip',
            'https://api.ipify.org?format=json',
            'https://ifconfig.me/all.json',
        ]
    
    async def validate_proxy(self, proxy: Dict[str, Any]) -> ProxyValidationResult:
        """Validate a single proxy."""
        proxy_url = self._format_proxy_url(proxy)
        
        try:
            start_time = time.time()
            
            async with aiohttp.ClientSession() as session:
                connector = aiohttp.ProxyConnector.from_url(proxy_url)
                timeout = aiohttp.ClientTimeout(total=self.timeout)
                
                async with session.get(
                    self.test_urls[0],
                    connector=connector,
                    timeout=timeout,
                    ssl=False
                ) as response:
                    response_time = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        return ProxyValidationResult(
                            valid=True,
                            response_time=response_time,
                            status_code=response.status,
                            country=proxy.get('country'),
                            isp=proxy.get('isp'),
                        )
                    else:
                        return ProxyValidationResult(
                            valid=False,
                            response_time=response_time,
                            status_code=response.status,
                            error=f"HTTP {response.status}",
                        )
        
        except asyncio.TimeoutError:
            return ProxyValidationResult(
                valid=False,
                response_time=self.timeout,
                error="Timeout",
            )
        except Exception as e:
            return ProxyValidationResult(
                valid=False,
                response_time=0.0,
                error=str(e),
            )
    
    async def validate_proxies(self, proxies: List[Dict[str, Any]], 
                               max_concurrent: int = 10) -> List[ProxyValidationResult]:
        """Validate multiple proxies concurrently."""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def validate_with_semaphore(proxy):
            async with semaphore:
                return await self.validate_proxy(proxy)
        
        tasks = [validate_with_semaphore(proxy) for proxy in proxies]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Convert exceptions to validation results
        validated_results = []
        for result in results:
            if isinstance(result, Exception):
                validated_results.append(ProxyValidationResult(
                    valid=False,
                    response_time=0.0,
                    error=str(result),
                ))
            else:
                validated_results.append(result)
        
        return validated_results
    
    async def check_anonymity(self, proxy: Dict[str, Any]) -> str:
        """Check proxy anonymity level."""
        proxy_url = self._format_proxy_url(proxy)
        
        try:
            async with aiohttp.ClientSession() as session:
                connector = aiohttp.ProxyConnector.from_url(proxy_url)
                timeout = aiohttp.ClientTimeout(total=self.timeout)
                
                # Check for proxy headers
                async with session.get(
                    'https://httpbin.org/headers',
                    connector=connector,
                    timeout=timeout,
                    ssl=False
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        headers = data.get('headers', {})
                        
                        # Check for proxy detection headers
                        if 'X-Forwarded-For' in headers or 'X-Real-Ip' in headers:
                            return 'transparent'
                        elif 'Via' in headers or 'Proxy-Connection' in headers:
                            return 'anonymous'
                        else:
                            return 'elite'
        
        except Exception:
            return 'unknown'
    
    def _format_proxy_url(self, proxy: Dict[str, Any]) -> str:
        """Format proxy dictionary to URL string."""
        protocol = proxy.get('protocol', 'http')
        host = proxy.get('host', '')
        port = proxy.get('port', '')
        username = proxy.get('username')
        password = proxy.get('password')
        
        if username and password:
            return f"{protocol}://{username}:{password}@{host}:{port}"
        else:
            return f"{protocol}://{host}:{port}"
    
    async def get_proxy_info(self, proxy: Dict[str, Any]) -> Dict[str, Any]:
        """Get detailed information about proxy."""
        proxy_url = self._format_proxy_url(proxy)
        
        try:
            async with aiohttp.ClientSession() as session:
                connector = aiohttp.ProxyConnector.from_url(proxy_url)
                timeout = aiohttp.ClientTimeout(total=self.timeout)
                
                async with session.get(
                    'https://ifconfig.me/all.json',
                    connector=connector,
                    timeout=timeout,
                    ssl=False
                ) as response:
                    if response.status == 200:
                        return await response.json()
        
        except Exception:
            return {}
        
        return {}

