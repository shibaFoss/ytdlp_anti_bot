"""
Advanced yt-dlp wrapper with auto-cookie/proxy injection.
"""

import yt_dlp
import random
import sys
from typing import Optional, Dict, List, Any, Callable
from pathlib import Path

# Handle both relative and absolute imports
try:
    from ..core.cookie_engine import CookieInjector
    from ..core.detection_bypass import RequestMasking
except ImportError:
    # Absolute imports for when running as script
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from core.cookie_engine import CookieInjector
    from core.detection_bypass import RequestMasking


class EnhancedYtDlpWrapper:
    """Advanced yt-dlp wrapper with auto-cookie/proxy injection."""
    
    def __init__(self, cookie_engine=None, ip_rotator=None):
        self.cookie_engine = cookie_engine
        self.ip_rotator = ip_rotator
        self.cookie_injector = CookieInjector()
        self.request_masking = RequestMasking()
    
    async def download_with_protection(self, url: str, 
                                output_path: Optional[str] = None,
                                format: Optional[str] = None,
                                **kwargs) -> Dict[str, Any]:
        """Download with automatic cookie and proxy protection."""
        # Get fresh cookies
        cookies = None
        if self.cookie_engine:
            cookies = await self.cookie_engine.get_fresh_cookies('youtube.com')
        
        # Rotate IP
        proxy = None
        if self.ip_rotator:
            proxy_dict = self.ip_rotator.get_next_proxy()
            if proxy_dict:
                proxy = self._format_proxy_url(proxy_dict)
        
        # Configure yt-dlp
        ydl_opts = self._build_ydl_opts(
            cookies=cookies,
            proxy=proxy,
            output_path=output_path,
            format=format,
            **kwargs
        )
        
        # Execute with monitoring
        return await self._execute_with_retry(ydl_opts, url)
    
    def _build_ydl_opts(self, cookies: Optional[List[Dict[str, Any]]] = None,
                        proxy: Optional[str] = None,
                        output_path: Optional[str] = None,
                        format: Optional[str] = None,
                        **kwargs) -> Dict[str, Any]:
        """Build yt-dlp options."""
        import shutil
        
        # Detect JavaScript runtime
        js_runtime = None
        js_runtime_path = None
        if shutil.which('node'):
            js_runtime = 'node'
            js_runtime_path = shutil.which('node')
        elif shutil.which('deno'):
            js_runtime = 'deno'
            js_runtime_path = shutil.which('deno')
        
        opts = {
            'extract_flat': False,
            'ignoreerrors': True,
            'no_warnings': False,
            'quiet': False,
            'sleep_interval_requests': random.uniform(2, 10),
            'throttled_rate': '512K',
            'extractor_args': {
                'youtube': {
                    'player_client': random.choice(['android', 'ios']),  # Removed 'web' to avoid character iteration issue
                }
            },
            'http_headers': self.request_masking.generate_headers(),
        }
        
        # Add JavaScript runtime if available
        # Format: {runtime: {config}} or {runtime: path_string}
        if js_runtime and js_runtime_path:
            # Try both formats - yt-dlp may accept either
            try:
                opts['js_runtimes'] = {
                    js_runtime: {
                        'path': js_runtime_path
                    }
                }
            except Exception:
                # Fallback: try simple path format
                opts['js_runtimes'] = {
                    js_runtime: js_runtime_path
                }
        
        # Add cookies
        if cookies:
            cookie_config = self.cookie_injector.inject_into_ytdlp(cookies, 'youtube.com')
            opts.update(cookie_config)
        
        # Add proxy
        if proxy:
            opts['proxy'] = proxy
        
        # Add output path
        if output_path:
            opts['outtmpl'] = str(Path(output_path) / '%(title)s.%(ext)s')
        else:
            opts['outtmpl'] = '%(title)s.%(ext)s'
        
        # Add format
        if format:
            opts['format'] = format
        else:
            opts['format'] = 'bestvideo+bestaudio/best'
        
        # Add concurrent fragments
        opts['concurrent_fragments'] = kwargs.get('concurrent_fragments', 4)
        
        # Add retries
        opts['retries'] = kwargs.get('retries', 3)
        
        # Add timeout
        opts['socket_timeout'] = kwargs.get('timeout', 30)
        
        # Merge additional options
        opts.update(kwargs)
        
        return opts
    
    def _format_proxy_url(self, proxy_dict: Dict[str, Any]) -> str:
        """Format proxy dictionary to URL."""
        protocol = proxy_dict.get('protocol', 'http')
        host = proxy_dict.get('host', '')
        port = proxy_dict.get('port', '')
        username = proxy_dict.get('username')
        password = proxy_dict.get('password')
        
        if username and password:
            return f"{protocol}://{username}:{password}@{host}:{port}"
        else:
            return f"{protocol}://{host}:{port}"
    
    async def _execute_with_retry(self, ydl_opts: Dict[str, Any], 
                           url: str, max_retries: int = 3) -> Dict[str, Any]:
        """Execute download with retry logic."""
        last_error = None
        
        for attempt in range(max_retries):
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    return {
                        'success': True,
                        'info': info,
                        'attempt': attempt + 1,
                    }
            
            except Exception as e:
                last_error = e
                
                # Rotate proxy on failure
                if self.ip_rotator and attempt < max_retries - 1:
                    proxy_dict = self.ip_rotator.get_next_proxy()
                    if proxy_dict:
                        ydl_opts['proxy'] = self._format_proxy_url(proxy_dict)
                
                # Get fresh cookies on failure
                if self.cookie_engine and attempt < max_retries - 1:
                    cookies = await self.cookie_engine.get_fresh_cookies('youtube.com')
                    if cookies:
                        cookie_config = self.cookie_injector.inject_into_ytdlp(cookies, 'youtube.com')
                        ydl_opts.update(cookie_config)
        
        return {
            'success': False,
            'error': str(last_error),
            'attempts': max_retries,
        }
    
    async def extract_info(self, url: str, download: bool = False) -> Dict[str, Any]:
        """Extract video information without downloading."""
        cookies = None
        if self.cookie_engine:
            cookies = await self.cookie_engine.get_fresh_cookies('youtube.com')
        
        proxy = None
        if self.ip_rotator:
            proxy_dict = self.ip_rotator.get_next_proxy()
            if proxy_dict:
                proxy = self._format_proxy_url(proxy_dict)
        
        ydl_opts = self._build_ydl_opts(cookies=cookies, proxy=proxy)
        ydl_opts['quiet'] = True
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            return ydl.extract_info(url, download=download)

