"""
Tor network integration and circuit rotation.
"""

import asyncio
import subprocess
import time
from typing import Optional, Dict, Any
import stem
from stem.control import Controller
from stem import Signal


class TorManager:
    """Manage Tor connections and circuit rotation."""
    
    def __init__(self, tor_port: int = 9050, control_port: int = 9051,
                 control_password: Optional[str] = None):
        self.tor_port = tor_port
        self.control_port = control_port
        self.control_password = control_password
        self.controller: Optional[Controller] = None
        self.proxy_url = f"socks5://127.0.0.1:{tor_port}"
        self.last_rotation: float = 0
    
    async def connect(self) -> bool:
        """Connect to Tor control port."""
        try:
            self.controller = Controller.from_port(port=self.control_port)
            
            if self.control_password:
                self.controller.authenticate(password=self.control_password)
            else:
                self.controller.authenticate()
            
            return True
        except Exception as e:
            print(f"Failed to connect to Tor: {e}")
            return False
    
    def rotate_circuit(self) -> bool:
        """Rotate Tor circuit to get new IP."""
        if not self.controller:
            return False
        
        try:
            self.controller.signal(Signal.NEWNYM)
            self.last_rotation = time.time()
            
            # Wait for new circuit
            time.sleep(5)
            return True
        except Exception as e:
            print(f"Failed to rotate circuit: {e}")
            return False
    
    def get_current_ip(self) -> Optional[str]:
        """Get current Tor exit IP."""
        if not self.controller:
            return None
        
        try:
            import requests
            proxies = {
                'http': self.proxy_url,
                'https': self.proxy_url,
            }
            response = requests.get('https://api.ipify.org', proxies=proxies, timeout=10)
            return response.text
        except Exception:
            return None
    
    def get_proxy_dict(self) -> Dict[str, str]:
        """Get proxy dictionary for requests."""
        return {
            'http': self.proxy_url,
            'https': self.proxy_url,
        }
    
    async def start_tor(self) -> bool:
        """Start Tor process (if not already running)."""
        try:
            # Check if Tor is already running
            result = subprocess.run(
                ['pgrep', '-f', 'tor'],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True
            
            # Start Tor
            subprocess.Popen(['tor'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # Wait for Tor to start
            await asyncio.sleep(5)
            return True
        except Exception as e:
            print(f"Failed to start Tor: {e}")
            return False
    
    def close(self):
        """Close Tor controller connection."""
        if self.controller:
            self.controller.close()

