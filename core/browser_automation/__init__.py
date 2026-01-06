"""Browser automation module for stealth browsing."""

from .stealth_drivers import StealthPlaywrightDriver, StealthSeleniumDriver, create_stealth_browser
from .fingerprint_manager import AdvancedFingerprintManager
from .behavior_simulator import BehaviorSimulator
from .captcha_handler import CaptchaHandler

__all__ = [
    'StealthPlaywrightDriver',
    'StealthSeleniumDriver',
    'create_stealth_browser',
    'AdvancedFingerprintManager',
    'BehaviorSimulator',
    'CaptchaHandler',
]

