"""
Early ban detection system.
"""

import time
from typing import Dict, List, Optional
from collections import defaultdict


class BanDetector:
    """Detect bans early through pattern analysis."""
    
    def __init__(self):
        self.ban_indicators = [
            'blocked', 'banned', 'suspended', '403 forbidden',
            '429 too many requests', 'captcha required',
            'access denied', 'ip blocked',
        ]
        self.recent_responses: List[Dict] = []
        self.ban_history: Dict[str, float] = {}
    
    def analyze_response(self, url: str, status_code: Optional[int] = None,
                        response_text: Optional[str] = None,
                        error: Optional[str] = None) -> bool:
        """Analyze response for ban indicators."""
        indicators_found = []
        
        # Check status code
        if status_code in [403, 429]:
            indicators_found.append(f'status_{status_code}')
        
        # Check response text
        if response_text:
            response_lower = response_text.lower()
            for indicator in self.ban_indicators:
                if indicator in response_lower:
                    indicators_found.append(indicator)
        
        # Check error message
        if error:
            error_lower = error.lower()
            for indicator in self.ban_indicators:
                if indicator in error_lower:
                    indicators_found.append(indicator)
        
        # Record response
        self.recent_responses.append({
            'url': url,
            'timestamp': time.time(),
            'status_code': status_code,
            'indicators': indicators_found,
        })
        
        # Keep only recent responses
        if len(self.recent_responses) > 100:
            self.recent_responses.pop(0)
        
        # Detect ban if multiple indicators
        if len(indicators_found) >= 2:
            self.ban_history[url] = time.time()
            return True
        
        return False
    
    def is_banned(self, url: str) -> bool:
        """Check if URL is currently banned."""
        return url in self.ban_history
    
    def get_ban_history(self) -> Dict[str, float]:
        """Get ban history."""
        return self.ban_history.copy()

