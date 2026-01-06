"""
Advanced browser fingerprint randomization and management.
Generates realistic, consistent fingerprints for anti-detection.
"""

import random
import json
from typing import Dict, List, Optional, Any
from pathlib import Path


class AdvancedFingerprintManager:
    """Dynamically generate realistic browser fingerprints."""
    
    def __init__(self, fingerprint_dir: Optional[Path] = None):
        self.fingerprint_dir = fingerprint_dir or Path(__file__).parent.parent.parent / 'data' / 'fingerprints'
        self.fingerprint_dir.mkdir(parents=True, exist_ok=True)
        self._load_fingerprint_templates()
    
    def _load_fingerprint_templates(self):
        """Load fingerprint templates from disk."""
        self.canvas_noise_patterns = self._generate_canvas_patterns()
        self.webgl_vendors = ['Intel Inc.', 'NVIDIA Corporation', 'AMD', 'Apple']
        self.webgl_renderers = [
            'Intel Iris OpenGL Engine',
            'NVIDIA GeForce GTX 1060/PCIe/SSE2',
            'AMD Radeon RX 580',
            'Apple M1',
        ]
        self.fonts_list = self._generate_font_list()
        self.timezones = self._load_timezones()
        self.languages = ['en-US', 'en-GB', 'en-CA', 'en-AU', 'de-DE', 'fr-FR', 'es-ES', 'ja-JP']
    
    def generate_fingerprint(self, seed: Optional[int] = None) -> Dict[str, Any]:
        """Generate a complete browser fingerprint."""
        if seed:
            random.seed(seed)
        
        fingerprint = {
            'canvas': self._randomize_canvas_fingerprint(),
            'webgl': self._generate_webgl_parameters(),
            'fonts': self._generate_font_list(),
            'screen': self._randomize_screen_properties(),
            'timezone': self._randomize_timezone(),
            'language': random.choice(self.languages),
            'audio': self._generate_audio_fingerprint(),
            'hardware': self._spoof_hardware_concurrency(),
            'plugins': self._generate_plugin_list(),
            'webdriver': False,
            'chrome': self._spoof_chrome_properties(),
            'performance': self._generate_performance_metrics(),
            'platform': self._randomize_platform(),
            'connection': self._generate_connection_info(),
        }
        
        return fingerprint
    
    def _randomize_canvas_fingerprint(self) -> Dict[str, Any]:
        """Generate canvas fingerprint with noise."""
        return {
            'noise_level': random.uniform(0.0001, 0.001),
            'pattern': random.choice(self.canvas_noise_patterns),
            'text_metrics': {
                'width': random.uniform(100, 200),
                'height': random.uniform(20, 40),
            }
        }
    
    def _generate_webgl_parameters(self) -> Dict[str, Any]:
        """Generate WebGL fingerprint parameters."""
        vendor = random.choice(self.webgl_vendors)
        renderer = random.choice(self.webgl_renderers)
        
        return {
            'vendor': vendor,
            'renderer': renderer,
            'version': f'WebGL {random.choice(["1.0", "2.0"])}',
            'shading_language_version': f'WebGL GLSL ES {random.choice(["1.00", "3.00"])}',
            'max_texture_size': random.choice([4096, 8192, 16384]),
            'max_viewport_dims': [random.randint(8192, 16384), random.randint(8192, 16384)],
            'aliased_line_width_range': [1, random.randint(1, 2)],
            'aliased_point_size_range': [1, random.randint(1, 64)],
        }
    
    def _generate_font_list(self) -> List[str]:
        """Generate a realistic font list."""
        base_fonts = [
            'Arial', 'Arial Black', 'Calibri', 'Cambria', 'Comic Sans MS',
            'Courier New', 'Georgia', 'Helvetica', 'Impact', 'Lucida Console',
            'Lucida Sans Unicode', 'Palatino', 'Tahoma', 'Times New Roman',
            'Trebuchet MS', 'Verdana',
        ]
        
        # Add some random fonts
        additional_fonts = random.sample([
            'Roboto', 'Open Sans', 'Lato', 'Montserrat', 'Source Sans Pro',
            'Oswald', 'Raleway', 'Ubuntu', 'Playfair Display', 'Merriweather',
        ], k=random.randint(3, 7))
        
        return sorted(base_fonts + additional_fonts)
    
    def _randomize_screen_properties(self) -> Dict[str, Any]:
        """Generate realistic screen properties."""
        common_resolutions = [
            {'width': 1920, 'height': 1080},
            {'width': 1366, 'height': 768},
            {'width': 1536, 'height': 864},
            {'width': 1440, 'height': 900},
            {'width': 2560, 'height': 1440},
        ]
        
        resolution = random.choice(common_resolutions)
        
        return {
            'width': resolution['width'],
            'height': resolution['height'],
            'availWidth': resolution['width'],
            'availHeight': resolution['height'] - random.randint(30, 100),
            'colorDepth': random.choice([24, 32]),
            'pixelDepth': random.choice([24, 32]),
        }
    
    def _randomize_timezone(self) -> str:
        """Generate a random timezone."""
        return random.choice(self.timezones)
    
    def _load_timezones(self) -> List[str]:
        """Load common timezones."""
        return [
            'America/New_York', 'America/Chicago', 'America/Denver',
            'America/Los_Angeles', 'America/Phoenix', 'America/Anchorage',
            'Europe/London', 'Europe/Paris', 'Europe/Berlin', 'Europe/Rome',
            'Asia/Tokyo', 'Asia/Shanghai', 'Asia/Dubai', 'Asia/Kolkata',
            'Australia/Sydney', 'Australia/Melbourne',
        ]
    
    def _generate_audio_fingerprint(self) -> Dict[str, Any]:
        """Generate audio context fingerprint."""
        return {
            'sample_rate': random.choice([44100, 48000]),
            'max_channel_count': random.choice([2, 6, 8]),
            'number_of_inputs': random.randint(0, 2),
            'number_of_outputs': random.choice([2, 6, 8]),
        }
    
    def _spoof_hardware_concurrency(self) -> int:
        """Generate realistic hardware concurrency."""
        return random.choice([2, 4, 6, 8, 12, 16])
    
    def _generate_plugin_list(self) -> List[Dict[str, str]]:
        """Generate realistic plugin list."""
        plugins = [
            {'name': 'Chrome PDF Plugin', 'filename': 'internal-pdf-viewer'},
            {'name': 'Chrome PDF Viewer', 'filename': 'mhjfbmdgcfjbbpaeojofohoefgiehjai'},
            {'name': 'Native Client', 'filename': 'internal-nacl-plugin'},
        ]
        
        # Randomly add some plugins
        if random.random() > 0.5:
            plugins.append({
                'name': 'Widevine Content Decryption Module',
                'filename': 'widevinecdmadapter.dll',
            })
        
        return plugins
    
    def _spoof_chrome_properties(self) -> Dict[str, Any]:
        """Generate Chrome-specific properties."""
        return {
            'runtime': {},
            'loadTimes': lambda: {
                'requestTime': random.uniform(1000, 2000),
                'startLoadTime': random.uniform(1000, 2000),
                'commitLoadTime': random.uniform(1500, 2500),
                'finishDocumentLoadTime': random.uniform(2000, 3000),
                'finishLoadTime': random.uniform(2500, 3500),
            },
            'csi': lambda: {
                'startE': random.uniform(1000, 2000),
                'onloadT': random.uniform(2000, 3000),
                'pageT': random.uniform(100, 500),
                'tran': random.randint(10, 20),
            },
        }
    
    def _generate_performance_metrics(self) -> Dict[str, Any]:
        """Generate realistic performance metrics."""
        return {
            'memory': {
                'jsHeapSizeLimit': random.randint(2000000000, 4000000000),
                'totalJSHeapSize': random.randint(10000000, 50000000),
                'usedJSHeapSize': random.randint(5000000, 30000000),
            },
            'timing': {
                'navigationStart': random.randint(1000000000000, 2000000000000),
                'domContentLoaded': random.randint(100, 500),
                'loadEventEnd': random.randint(200, 800),
            },
        }
    
    def _randomize_platform(self) -> str:
        """Generate platform string."""
        platforms = [
            'Win32', 'MacIntel', 'Linux x86_64',
        ]
        return random.choice(platforms)
    
    def _generate_connection_info(self) -> Dict[str, Any]:
        """Generate network connection information."""
        connection_types = ['4g', 'wifi', 'ethernet']
        return {
            'effectiveType': random.choice(connection_types),
            'downlink': random.uniform(1.0, 10.0),
            'rtt': random.randint(50, 200),
            'saveData': False,
        }
    
    def _generate_canvas_patterns(self) -> List[str]:
        """Generate canvas noise patterns."""
        return ['linear', 'radial', 'bezier', 'random']
    
    def save_fingerprint(self, fingerprint: Dict, filename: str):
        """Save fingerprint to disk."""
        filepath = self.fingerprint_dir / f"{filename}.json"
        with open(filepath, 'w') as f:
            json.dump(fingerprint, f, indent=2)
    
    def load_fingerprint(self, filename: str) -> Dict:
        """Load fingerprint from disk."""
        filepath = self.fingerprint_dir / f"{filename}.json"
        if filepath.exists():
            with open(filepath, 'r') as f:
                return json.load(f)
        return self.generate_fingerprint()

