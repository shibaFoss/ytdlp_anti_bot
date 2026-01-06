# Quick Start Guide

## Installation Steps

1. **Install Python 3.11+**
   ```bash
   python --version  # Should be 3.11 or higher
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright Browsers**
   ```bash
   playwright install chromium
   ```

4. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

5. **Configure Proxy Settings**
   ```bash
   # Edit config/main.yaml with your proxy settings
   ```

## Basic Usage

### Example 1: Download a YouTube Video

```python
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from orchestration import WorkflowManager

async def main():
    manager = WorkflowManager()
    
    # Add a proxy
    manager.add_proxy({
        'protocol': 'http',
        'host': 'your-proxy.com',
        'port': '8080',
        'username': 'user',
        'password': 'pass',
        'country': 'us',
    })
    
    # Download video
    url = "https://www.youtube.com/watch?v=VIDEO_ID"
    result = await manager.download_video(url, output_path="./downloads")
    
    if result.get('success'):
        print("Download successful!")
    else:
        print(f"Error: {result.get('error')}")

if __name__ == "__main__":
    asyncio.run(main())
```

### Example 2: Generate Cookies Only

```python
import asyncio
from core.cookie_engine import CookieGenerator

async def main():
    generator = CookieGenerator()
    
    # Generate YouTube cookies
    cookies = await generator.generate_youtube_cookies()
    print(f"Generated {len(cookies)} cookies")
    
    # Save cookies
    from core.cookie_engine import EncryptedCookieStorage
    from pathlib import Path
    
    storage = EncryptedCookieStorage(Path("./data/cookies"))
    storage.save_cookies("youtube.com", cookies)

asyncio.run(main())
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [examples/](examples/) for more use cases
- Review [docs/](docs/) for API and deployment guides

## Troubleshooting

See [docs/troubleshooting/README.md](docs/troubleshooting/README.md) for common issues and solutions.

