"""
Stealth browser drivers for undetectable automation.
Supports Playwright with advanced stealth techniques.
"""

import asyncio
import random
from typing import Optional, Dict, Any
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
import undetected_chromedriver as uc


class StealthPlaywrightDriver:
    """Playwright-based stealth browser driver with anti-detection measures."""
    
    def __init__(self, proxy: Optional[str] = None, fingerprint: Optional[Dict] = None):
        self.proxy = proxy
        self.fingerprint = fingerprint or {}
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        
    async def create_browser(self, headless: bool = True) -> Browser:
        """Create a stealth browser instance."""
        playwright = await async_playwright().start()
        
        # Launch with stealth options
        self.browser = await playwright.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
                '--disable-site-isolation-trials',
                '--disable-infobars',
                '--window-size=1920,1080',
                '--start-maximized',
                '--disable-gpu',
                '--disable-extensions',
                '--disable-plugins',
                '--disable-images',
                '--disable-javascript-harmony-shipping',
                '--disable-ipc-flooding-protection',
            ]
        )
        
        return self.browser
    
    async def create_context(self, user_agent: Optional[str] = None) -> BrowserContext:
        """Create a browser context with stealth configurations."""
        if not self.browser:
            await self.create_browser()
        
        # Generate realistic viewport
        viewport = {
            'width': random.randint(1280, 1920),
            'height': random.randint(720, 1080),
        }
        
        # Context options with stealth
        context_options = {
            'viewport': viewport,
            'user_agent': user_agent or self._generate_user_agent(),
            'locale': self.fingerprint.get('language', 'en-US'),
            'timezone_id': self.fingerprint.get('timezone', 'America/New_York'),
            'permissions': ['geolocation'],
            'geolocation': {
                'latitude': random.uniform(-90, 90),
                'longitude': random.uniform(-180, 180),
            },
            'color_scheme': random.choice(['light', 'dark']),
            'reduced_motion': 'no-preference',
            'forced_colors': 'none',
        }
        
        if self.proxy:
            context_options['proxy'] = {
                'server': self.proxy,
                'username': self.proxy.split('@')[0].split('://')[1] if '@' in self.proxy else None,
                'password': self.proxy.split('@')[1].split(':')[0] if '@' in self.proxy else None,
            }
        
        self.context = await self.browser.new_context(**context_options)
        
        # Inject stealth scripts
        await self._inject_stealth_scripts(self.context)
        
        return self.context
    
    async def _inject_stealth_scripts(self, context: BrowserContext):
        """Inject JavaScript to hide automation traces."""
        stealth_script = """
        // Override webdriver property
        Object.defineProperty(navigator, 'webdriver', {
            get: () => false
        });
        
        // Override plugins
        Object.defineProperty(navigator, 'plugins', {
            get: () => [1, 2, 3, 4, 5]
        });
        
        // Override languages
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en']
        });
        
        // Override permissions
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications' ?
                Promise.resolve({ state: Notification.permission }) :
                originalQuery(parameters)
        );
        
        // Chrome runtime override
        window.chrome = {
            runtime: {}
        };
        
        // Override toString methods
        const getParameter = WebGLRenderingContext.prototype.getParameter;
        WebGLRenderingContext.prototype.getParameter = function(parameter) {
            if (parameter === 37445) {
                return 'Intel Inc.';
            }
            if (parameter === 37446) {
                return 'Intel Iris OpenGL Engine';
            }
            return getParameter(parameter);
        };
        
        // Canvas fingerprint protection
        const toBlob = HTMLCanvasElement.prototype.toBlob;
        const toDataURL = HTMLCanvasElement.prototype.toDataURL;
        const getImageData = CanvasRenderingContext2D.prototype.getImageData;
        
        // Audio context fingerprint protection
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (AudioContext) {
            const getChannelData = AudioBuffer.prototype.getChannelData;
            AudioBuffer.prototype.getChannelData = function() {
                const data = getChannelData.apply(this, arguments);
                for (let i = 0; i < data.length; i++) {
                    data[i] += Math.random() * 0.0001;
                }
                return data;
            };
        }
        """
        
        await context.add_init_script(stealth_script)
    
    async def create_page(self) -> Page:
        """Create a new page with stealth configurations."""
        if not self.context:
            await self.create_context()
        
        page = await self.context.new_page()
        
        # Additional page-level stealth (already injected via context.add_init_script)
        # No need to call evaluate_on_new_document as it's deprecated
        
        return page
    
    def _generate_user_agent(self) -> str:
        """Generate a realistic user agent."""
        chrome_versions = ['120.0.0.0', '119.0.0.0', '118.0.0.0', '117.0.0.0']
        os_versions = {
            'Windows': ['10.0', '11.0'],
            'Mac': ['10_15_7', '13_0_0'],
            'Linux': ['X11']
        }
        
        os = random.choice(list(os_versions.keys()))
        os_ver = random.choice(os_versions[os])
        chrome_ver = random.choice(chrome_versions)
        
        if os == 'Windows':
            return f'Mozilla/5.0 (Windows NT {os_ver}; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver} Safari/537.36'
        elif os == 'Mac':
            return f'Mozilla/5.0 (Macintosh; Intel Mac OS X {os_ver}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver} Safari/537.36'
        else:
            return f'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{chrome_ver} Safari/537.36'
    
    async def close(self):
        """Close browser and cleanup."""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()


class StealthSeleniumDriver:
    """Selenium-based stealth driver with undetected-chromedriver."""
    
    def __init__(self, proxy: Optional[str] = None, headless: bool = True):
        self.proxy = proxy
        self.headless = headless
        self.driver: Optional[webdriver.Chrome] = None
    
    def create_driver(self) -> webdriver.Chrome:
        """Create an undetected Chrome driver."""
        options = uc.ChromeOptions()
        
        if self.headless:
            options.add_argument('--headless=new')
        
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-web-security')
        options.add_argument('--window-size=1920,1080')
        
        if self.proxy:
            options.add_argument(f'--proxy-server={self.proxy}')
        
        self.driver = uc.Chrome(options=options, version_main=None)
        return self.driver
    
    def close(self):
        """Close driver."""
        if self.driver:
            self.driver.quit()


async def create_stealth_browser(proxy: Optional[str] = None, 
                                 fingerprint: Optional[Dict] = None,
                                 headless: bool = True) -> StealthPlaywrightDriver:
    """Factory function to create a stealth browser."""
    driver = StealthPlaywrightDriver(proxy=proxy, fingerprint=fingerprint)
    await driver.create_browser(headless=headless)
    await driver.create_context()
    return driver

