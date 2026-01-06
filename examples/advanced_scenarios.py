"""
Advanced usage scenarios.
"""

import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestration import WorkflowManager
from core.cookie_engine import CookieGenerator
from core.proxy_management import IPRotator, RotationStrategy


async def generate_cookies_example():
    """Example of generating cookies for multiple domains."""
    generator = CookieGenerator()
    
    domains = ['youtube.com', 'google.com']
    
    for domain in domains:
        print(f"Generating cookies for {domain}...")
        cookies = await generator.generate_cookies(domain)
        print(f"Generated {len(cookies)} cookies for {domain}")


async def batch_download_example():
    """Example of batch downloading with rotation."""
    manager = WorkflowManager()
    
    # Add multiple proxies
    proxies = [
        {'protocol': 'http', 'host': 'proxy1.com', 'port': '8080', 'country': 'us'},
        {'protocol': 'http', 'host': 'proxy2.com', 'port': '8080', 'country': 'gb'},
    ]
    
    for proxy in proxies:
        manager.add_proxy(proxy)
    
    # Download multiple videos
    urls = [
        "https://www.youtube.com/watch?v=video1",
        "https://www.youtube.com/watch?v=video2",
        "https://www.youtube.com/watch?v=video3",
    ]
    
    for url in urls:
        result = await manager.download_video(url)
        print(f"Downloaded: {url} - Success: {result.get('success')}")
        
        # Adjust detection risk based on results
        if not result.get('success'):
            manager.set_detection_risk(0.8)  # Increase risk on failure
        else:
            manager.set_detection_risk(0.2)  # Decrease risk on success


async def adaptive_rotation_example():
    """Example of adaptive rotation based on detection."""
    rotator = IPRotator(strategy=RotationStrategy.ADAPTIVE)
    
    # Simulate detection risk changes
    for risk in [0.2, 0.5, 0.8]:
        rotator.set_detection_risk(risk)
        proxy = rotator.get_next_proxy()
        print(f"Risk: {risk}, Selected proxy: {proxy}")


if __name__ == "__main__":
    # Run examples
    asyncio.run(generate_cookies_example())
    # asyncio.run(batch_download_example())
    # asyncio.run(adaptive_rotation_example())

