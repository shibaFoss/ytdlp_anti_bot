# API Documentation

## Core Modules

### Browser Automation

#### `StealthPlaywrightDriver`
Main browser automation driver with anti-detection measures.

**Methods:**
- `create_browser(headless: bool) -> Browser`
- `create_context(user_agent: Optional[str]) -> BrowserContext`
- `create_page() -> Page`
- `close()`

#### `AdvancedFingerprintManager`
Generate realistic browser fingerprints.

**Methods:**
- `generate_fingerprint(seed: Optional[int]) -> Dict`
- `save_fingerprint(fingerprint: Dict, filename: str)`
- `load_fingerprint(filename: str) -> Dict`

### Proxy Management

#### `IPRotator`
Dynamic IP rotation engine.

**Methods:**
- `add_proxy(proxy: Dict)`
- `get_next_proxy(target_geo: Optional[str]) -> Dict`
- `record_success(proxy: Optional[Dict])`
- `record_failure(proxy: Optional[Dict])`
- `set_detection_risk(risk: float)`

### Cookie Engine

#### `CookieGenerator`
Generate cookies through browser automation.

**Methods:**
- `generate_cookies(domain: str, proxy: Optional[str], headless: bool) -> List[Dict]`
- `generate_youtube_cookies(proxy: Optional[str], headless: bool) -> List[Dict]`

#### `EncryptedCookieStorage`
Encrypted cookie storage with TTL.

**Methods:**
- `save_cookies(domain: str, cookies: List[Dict], ttl_days: int)`
- `load_cookies(domain: str) -> Optional[List[Dict]]`
- `delete_cookies(domain: str)`

### Orchestration

#### `WorkflowManager`
Main orchestration engine.

**Methods:**
- `get_fresh_cookies(domain: str) -> List[Dict]`
- `download_video(url: str, output_path: Optional[str]) -> Dict`
- `add_proxy(proxy: Dict)`
- `set_detection_risk(risk: float)`
- `get_stats() -> Dict`

## Integration

### `EnhancedYtDlpWrapper`
Advanced yt-dlp wrapper with auto-cookie/proxy injection.

**Methods:**
- `download_with_protection(url: str, output_path: Optional[str], **kwargs) -> Dict`
- `extract_info(url: str, download: bool) -> Dict`

