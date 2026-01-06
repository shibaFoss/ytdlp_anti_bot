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
                        use_js_runtime: Optional[bool] = None,  # None = auto-detect, True/False = explicit
                        **kwargs) -> Dict[str, Any]:
        """Build yt-dlp options."""
        import shutil
        import os
        
        # Auto-detect JavaScript runtime if not explicitly set
        js_runtime = None
        js_runtime_path = None
        
        # Only auto-detect if use_js_runtime is None (not explicitly disabled)
        if use_js_runtime is not False:
            # Check for Node.js (preferred, but needs v14+)
            node_path = shutil.which('node')
            if node_path:
                # Check Node.js version
                import subprocess
                try:
                    version_output = subprocess.check_output(
                        [node_path, '--version'], 
                        stderr=subprocess.STDOUT
                    ).decode().strip()
                    # Extract version number (e.g., "v12.22.9" -> 12)
                    version_major = int(version_output.lstrip('v').split('.')[0])
                    if version_major >= 14:  # yt-dlp requires Node.js 14+
                        js_runtime = 'node'
                        js_runtime_path = node_path
                except (subprocess.CalledProcessError, ValueError, IndexError):
                    # If version check fails, skip Node.js
                    pass
            
            # Fallback to Deno if Node.js not available or too old
            if not js_runtime:
                deno_path = shutil.which('deno')
                if deno_path and os.path.exists(deno_path) and os.access(deno_path, os.X_OK):
                    js_runtime = 'deno'
                    js_runtime_path = deno_path
        
        # Choose player client - avoid iOS as it requires PO token
        # Use android and web clients which work without PO tokens
        # yt-dlp will try clients in order until one works
        player_clients = ['android', 'web']
        
        opts = {
            'extract_flat': False,
            'ignoreerrors': True,
            'no_warnings': False,
            'quiet': False,
            'sleep_interval_requests': random.uniform(2, 10),
            'throttled_rate': '512K',
            'extractor_args': {
                'youtube': {
                    # Use list format - yt-dlp will try clients in order
                    # Avoid 'ios' as it requires PO token
                    'player_client': player_clients,
                }
            },
            'http_headers': self.request_masking.generate_headers(),
        }
        
        # Add JavaScript runtime if available
        # JS runtime is optional - yt-dlp works without it but with some limitations
        # Only add if runtime was detected and not explicitly disabled
        if js_runtime and js_runtime_path and use_js_runtime is not False:
            # Verify runtime is actually executable
            if os.path.exists(js_runtime_path) and os.access(js_runtime_path, os.X_OK):
                try:
                    opts['js_runtimes'] = {
                        js_runtime: {
                            'path': js_runtime_path
                        }
                    }
                except Exception:
                    # If configuration fails, skip JS runtime (non-critical)
                    pass
        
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
                    
                    # Validate info is not None
                    if info is None:
                        raise Exception("yt-dlp returned None (extraction failed)")
                    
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
        
        # Extract error message safely
        error_msg = str(last_error) if last_error else "Unknown error - extraction failed"
        
        return {
            'success': False,
            'error': error_msg,
            'attempts': max_retries,
            'info': None,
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

