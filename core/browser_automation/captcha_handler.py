"""
CAPTCHA handling integration with solving services.
"""

import asyncio
from typing import Optional, Dict, Any
from playwright.async_api import Page
import aiohttp


class CaptchaHandler:
    """Handle CAPTCHA solving using external services."""
    
    def __init__(self, api_key: Optional[str] = None, service: str = '2captcha'):
        self.api_key = api_key
        self.service = service
        self.base_urls = {
            '2captcha': 'http://2captcha.com',
            'anticaptcha': 'https://api.anti-captcha.com',
            'capmonster': 'https://api.capmonster.cloud',
        }
    
    async def solve_recaptcha_v2(self, page: Page, site_key: str, url: str) -> Optional[str]:
        """Solve reCAPTCHA v2."""
        if not self.api_key:
            return None
        
        if self.service == '2captcha':
            return await self._solve_with_2captcha(site_key, url)
        elif self.service == 'anticaptcha':
            return await self._solve_with_anticaptcha(site_key, url)
        else:
            return None
    
    async def solve_recaptcha_v3(self, page: Page, site_key: str, url: str, action: str = 'submit') -> Optional[float]:
        """Solve reCAPTCHA v3 and return score."""
        if not self.api_key:
            return None
        
        # reCAPTCHA v3 returns a score, not a token
        # This would need integration with a service that supports v3
        return None
    
    async def solve_hcaptcha(self, page: Page, site_key: str, url: str) -> Optional[str]:
        """Solve hCaptcha."""
        if not self.api_key:
            return None
        
        if self.service == '2captcha':
            return await self._solve_hcaptcha_with_2captcha(site_key, url)
        else:
            return None
    
    async def _solve_with_2captcha(self, site_key: str, url: str) -> Optional[str]:
        """Solve using 2Captcha service."""
        async with aiohttp.ClientSession() as session:
            # Submit CAPTCHA
            submit_url = f"{self.base_urls['2captcha']}/in.php"
            params = {
                'key': self.api_key,
                'method': 'userrecaptcha',
                'googlekey': site_key,
                'pageurl': url,
                'json': 1
            }
            
            async with session.post(submit_url, params=params) as resp:
                data = await resp.json()
                if data.get('status') != 1:
                    return None
                
                captcha_id = data.get('request')
            
            # Poll for result
            result_url = f"{self.base_urls['2captcha']}/res.php"
            max_attempts = 60
            attempt = 0
            
            while attempt < max_attempts:
                await asyncio.sleep(5)
                
                params = {
                    'key': self.api_key,
                    'action': 'get',
                    'id': captcha_id,
                    'json': 1
                }
                
                async with session.get(result_url, params=params) as resp:
                    data = await resp.json()
                    
                    if data.get('status') == 1:
                        return data.get('request')
                    elif data.get('request') == 'CAPCHA_NOT_READY':
                        attempt += 1
                        continue
                    else:
                        return None
            
            return None
    
    async def _solve_hcaptcha_with_2captcha(self, site_key: str, url: str) -> Optional[str]:
        """Solve hCaptcha using 2Captcha."""
        async with aiohttp.ClientSession() as session:
            submit_url = f"{self.base_urls['2captcha']}/in.php"
            params = {
                'key': self.api_key,
                'method': 'hcaptcha',
                'sitekey': site_key,
                'pageurl': url,
                'json': 1
            }
            
            async with session.post(submit_url, params=params) as resp:
                data = await resp.json()
                if data.get('status') != 1:
                    return None
                
                captcha_id = data.get('request')
            
            # Poll for result (similar to reCAPTCHA)
            result_url = f"{self.base_urls['2captcha']}/res.php"
            max_attempts = 60
            
            for attempt in range(max_attempts):
                await asyncio.sleep(5)
                
                params = {
                    'key': self.api_key,
                    'action': 'get',
                    'id': captcha_id,
                    'json': 1
                }
                
                async with session.get(result_url, params=params) as resp:
                    data = await resp.json()
                    
                    if data.get('status') == 1:
                        return data.get('request')
                    elif data.get('request') == 'CAPCHA_NOT_READY':
                        continue
                    else:
                        return None
            
            return None
    
    async def _solve_with_anticaptcha(self, site_key: str, url: str) -> Optional[str]:
        """Solve using AntiCaptcha service."""
        # Implementation for AntiCaptcha API
        # Similar pattern to 2Captcha but different API structure
        return None
    
    async def inject_solution(self, page: Page, solution: str, captcha_type: str = 'recaptcha'):
        """Inject CAPTCHA solution into the page."""
        if captcha_type == 'recaptcha':
            await page.evaluate(f"""
                document.getElementById('g-recaptcha-response').innerHTML = '{solution}';
                if (typeof ___grecaptcha_cfg !== 'undefined') {{
                    ___grecaptcha_cfg.clients[0].callback('{solution}');
                }}
            """)
        elif captcha_type == 'hcaptcha':
            await page.evaluate(f"""
                if (window.hcaptcha) {{
                    window.hcaptcha.submit();
                }}
            """)

