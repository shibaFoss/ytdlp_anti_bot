"""
Real-time cookie injection into requests.
"""

import sys
from typing import List, Dict, Any, Optional
from pathlib import Path

# Handle both relative and absolute imports
try:
    from ..core.cookie_engine import CookieInjector
except ImportError:
    # Absolute imports for when running as script
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from core.cookie_engine import CookieInjector


class RealTimeCookieInjector:
    """Inject cookies into requests in real-time."""
    
    def __init__(self, cookie_storage=None):
        self.cookie_storage = cookie_storage
        self.cookie_injector = CookieInjector()
    
    def get_cookies_for_request(self, domain: str) -> Optional[str]:
        """Get cookie string for a request."""
        if not self.cookie_storage:
            return None
        
        cookies = self.cookie_storage.load_cookies(domain)
        if not cookies:
            return None
        
        # Convert to cookie string
        cookie_parts = [f"{c.get('name', '')}={c.get('value', '')}" for c in cookies]
        return '; '.join(cookie_parts)
    
    def inject_into_headers(self, headers: Dict[str, str], domain: str) -> Dict[str, str]:
        """Inject cookies into request headers."""
        cookie_string = self.get_cookies_for_request(domain)
        if cookie_string:
            headers['Cookie'] = cookie_string
        return headers

