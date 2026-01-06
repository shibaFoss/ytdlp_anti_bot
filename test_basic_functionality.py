#!/usr/bin/env python3
"""
Basic functionality test to verify the project is working.
"""

import sys
import asyncio
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

async def test_fingerprint_manager():
    """Test fingerprint generation."""
    print("Testing Fingerprint Manager...")
    try:
        from core.browser_automation import AdvancedFingerprintManager
        
        manager = AdvancedFingerprintManager()
        fingerprint = manager.generate_fingerprint()
        
        print(f"  ✓ Generated fingerprint with {len(fingerprint)} properties")
        print(f"    - Canvas: {fingerprint.get('canvas', {}).get('pattern', 'N/A')}")
        print(f"    - WebGL: {fingerprint.get('webgl', {}).get('vendor', 'N/A')}")
        print(f"    - Timezone: {fingerprint.get('timezone', 'N/A')}")
        return True
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        return False

async def test_cookie_storage():
    """Test cookie storage."""
    print("\nTesting Cookie Storage...")
    try:
        from core.cookie_engine import EncryptedCookieStorage
        
        storage_dir = Path(__file__).parent / "data" / "cookies"
        storage = EncryptedCookieStorage(storage_dir)
        
        # Test cookies
        test_cookies = [
            {
                'name': 'test_cookie',
                'value': 'test_value',
                'domain': 'example.com',
                'path': '/',
                'expires': 9999999999,
                'secure': True,
            }
        ]
        
        storage.save_cookies('example.com', test_cookies)
        loaded = storage.load_cookies('example.com')
        
        if loaded and len(loaded) > 0:
            print(f"  ✓ Cookie storage working - saved and loaded {len(loaded)} cookies")
            return True
        else:
            print("  ✗ Cookie storage failed - cookies not loaded")
            return False
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        return False

def test_ip_rotator():
    """Test IP rotator."""
    print("\nTesting IP Rotator...")
    try:
        from core.proxy_management import IPRotator, RotationStrategy
        
        rotator = IPRotator(strategy=RotationStrategy.ADAPTIVE)
        
        # Add test proxies
        test_proxies = [
            {
                'protocol': 'http',
                'host': 'proxy1.example.com',
                'port': '8080',
                'country': 'us',
            },
            {
                'protocol': 'http',
                'host': 'proxy2.example.com',
                'port': '8080',
                'country': 'gb',
            },
        ]
        
        for proxy in test_proxies:
            rotator.add_proxy(proxy)
        
        proxy = rotator.get_next_proxy()
        if proxy:
            print(f"  ✓ IP Rotator working - selected proxy: {proxy.get('host', 'N/A')}")
            return True
        else:
            print("  ✗ IP Rotator failed - no proxy selected")
            return False
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        return False

def test_request_masking():
    """Test request masking."""
    print("\nTesting Request Masking...")
    try:
        from core.detection_bypass import RequestMasking
        
        masking = RequestMasking()
        headers = masking.generate_headers()
        
        if headers and 'User-Agent' in headers:
            print(f"  ✓ Request masking working - generated {len(headers)} headers")
            print(f"    - User-Agent: {headers['User-Agent'][:50]}...")
            return True
        else:
            print("  ✗ Request masking failed - no headers generated")
            return False
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        return False

async def main():
    """Run all tests."""
    print("=" * 60)
    print("CookieFlow-IPRotator Basic Functionality Test")
    print("=" * 60)
    
    results = []
    
    results.append(("Fingerprint Manager", await test_fingerprint_manager()))
    results.append(("Cookie Storage", await test_cookie_storage()))
    results.append(("IP Rotator", test_ip_rotator()))
    results.append(("Request Masking", test_request_masking()))
    
    print("\n" + "=" * 60)
    print("Test Results:")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status} - {name}")
    
    print("=" * 60)
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All functionality tests passed!")
        print("\nThe project is ready to use. You can now:")
        print("  1. Configure proxies in config/main.yaml")
        print("  2. Run examples from examples/ directory")
        print("  3. Start using the WorkflowManager for downloads")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

