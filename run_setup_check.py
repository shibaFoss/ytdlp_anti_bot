#!/usr/bin/env python3
"""
Setup verification script to check if everything is installed correctly.
"""

import sys
from pathlib import Path

def check_imports():
    """Check if all required modules can be imported."""
    print("Checking Python imports...")
    
    modules = [
        'playwright',
        'selenium',
        'undetected_chromedriver',
        'yt_dlp',
        'aiohttp',
        'requests',
        'cryptography',
        'yaml',
    ]
    
    failed = []
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except ImportError as e:
            print(f"  ✗ {module} - {e}")
            failed.append(module)
    
    return len(failed) == 0

def check_project_structure():
    """Check if project structure is correct."""
    print("\nChecking project structure...")
    
    required_dirs = [
        'core',
        'core/browser_automation',
        'core/proxy_management',
        'core/cookie_engine',
        'core/detection_bypass',
        'integration',
        'orchestration',
        'monitoring',
        'utils',
        'config',
        'data',
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"  ✓ {dir_path}/")
        else:
            print(f"  ✗ {dir_path}/ - Missing!")
            all_exist = False
    
    return all_exist

def check_config_files():
    """Check if config files exist."""
    print("\nChecking configuration files...")
    
    config_files = [
        'config/main.yaml',
        'config/proxies.yaml',
        'config/behavior_profiles.yaml',
    ]
    
    all_exist = True
    for config_file in config_files:
        path = Path(config_file)
        if path.exists():
            print(f"  ✓ {config_file}")
        else:
            print(f"  ✗ {config_file} - Missing!")
            all_exist = False
    
    return all_exist

def check_playwright():
    """Check if Playwright browsers are installed."""
    print("\nChecking Playwright browsers...")
    
    try:
        from playwright.sync_api import sync_playwright
        
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
                browser.close()
                print("  ✓ Chromium browser installed and working")
                return True
            except Exception as e:
                print(f"  ✗ Chromium browser issue: {e}")
                print("  Run: playwright install chromium")
                return False
    except Exception as e:
        print(f"  ✗ Playwright check failed: {e}")
        return False

def main():
    """Run all checks."""
    print("=" * 60)
    print("CookieFlow-IPRotator Setup Verification")
    print("=" * 60)
    
    results = []
    
    results.append(("Python Imports", check_imports()))
    results.append(("Project Structure", check_project_structure()))
    results.append(("Config Files", check_config_files()))
    results.append(("Playwright Browsers", check_playwright()))
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status} - {name}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All checks passed! The project is ready to use.")
        print("\nNext steps:")
        print("  1. Configure your proxy settings in config/main.yaml")
        print("  2. Set environment variables (see .env.example)")
        print("  3. Run examples from the examples/ directory")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

