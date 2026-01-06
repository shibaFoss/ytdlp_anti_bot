# CookieFlow-IPRotator

**Advanced undetectable automation for bypassing Google/YouTube anti-bot systems**

CookieFlow-IPRotator is a comprehensive Python automation system that enables seamless cookie generation and IP rotation specifically designed to bypass sophisticated anti-bot detection systems, particularly Google/YouTube's. The system integrates with yt-dlp for automated video downloading while maintaining undetectable automation patterns.

## Features

### Multi-layer Anti-Detection System
- **Dynamic Cookie Generation/Rotation**: Automated cookie generation with freshness validation
- **Residential Proxy/IP Rotation**: Support for multiple proxy providers with intelligent rotation
- **Browser Fingerprint Randomization**: Advanced fingerprint management for realistic browser profiles
- **Human-like Interaction Patterns**: Behavioral simulation with mouse, keyboard, and timing patterns
- **Request Timing Obfuscation**: Adaptive rate limiting and jittered intervals

### Core Capabilities
- ✅ Seamless integration with yt-dlp
- ✅ Scalable architecture for parallel operations
- ✅ Persistent state management for session continuity
- ✅ Comprehensive monitoring and logging
- ✅ Automatic failure recovery
- ✅ Real-time ban detection

## Installation

### Prerequisites
- Python 3.11+
- Google Chrome or Chromium
- Playwright browsers

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd anti_bot_cookie
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Playwright browsers:
```bash
playwright install chromium
```

4. Configure your settings:
```bash
cp config/main.yaml.example config/main.yaml
# Edit config/main.yaml with your proxy API keys and settings
```

## Quick Start

### Basic Usage

```python
import asyncio
from orchestration import WorkflowManager

async def main():
    manager = WorkflowManager()
    
    # Add proxy
    manager.add_proxy({
        'protocol': 'http',
        'host': 'proxy.example.com',
        'port': '8080',
        'country': 'us',
    })
    
    # Download video
    result = await manager.download_video(
        "https://www.youtube.com/watch?v=VIDEO_ID",
        output_path="./downloads"
    )
    
    print(f"Success: {result.get('success')}")

asyncio.run(main())
```

### Advanced Usage

See `examples/` directory for more advanced scenarios:
- `basic_usage.py`: Simple download example
- `advanced_scenarios.py`: Batch downloads, cookie generation, adaptive rotation
- `production_deployment.py`: Production-ready setup

## Configuration

### Main Configuration (`config/main.yaml`)

```yaml
rotation:
  strategy: "adaptive"
  min_requests_per_ip: 3
  max_requests_per_ip: 10
  cooldown_period: 300

proxies:
  sources:
    - type: "residential"
      provider: "luminati"
      api_key: "${LUMINATI_API_KEY}"

cookies:
  renewal_threshold: 0.8
  storage:
    encrypted: true
    ttl_days: 7
```

### Environment Variables

Set these in your environment or `.env` file:

```bash
LUMINATI_API_KEY=your_key
LUMINATI_CUSTOMER_ID=your_id
ENCRYPTION_KEY=your_encryption_key
COOKIE_ENCRYPTION_KEY=your_cookie_key
```

## Architecture

```
cookieflow-iprotator/
├── core/                    # Core functionality
│   ├── browser_automation/  # Stealth browsers, fingerprints, behavior
│   ├── proxy_management/   # IP rotation, proxy validation
│   ├── cookie_engine/      # Cookie generation, validation, storage
│   └── detection_bypass/   # Anti-detection techniques
├── integration/            # External tool integration
│   ├── ytdlp_wrapper.py    # yt-dlp integration
│   └── ...
├── orchestration/          # Workflow management
├── monitoring/            # Detection analysis, ban detection
├── utils/                 # Utilities (config, encryption, logging)
└── config/                # Configuration files
```

## Key Components

### Browser Automation
- **Stealth Drivers**: Playwright and Selenium with anti-detection
- **Fingerprint Manager**: Realistic browser fingerprint generation
- **Behavior Simulator**: Human-like mouse/keyboard patterns
- **CAPTCHA Handler**: Integration with solving services

### Proxy Management
- **IP Rotator**: Multiple rotation strategies (adaptive, time-based, etc.)
- **Proxy Validator**: Real-time quality testing
- **Residential Proxies**: Support for Luminati, Smartproxy, GeoSurf
- **Tor Manager**: Tor circuit rotation

### Cookie Engine
- **Generator**: Automated cookie generation via browser
- **Validator**: Freshness and validity checks
- **Storage**: Encrypted cookie database with TTL
- **Injector**: Cookie injection into yt-dlp

### Detection Bypass
- **Request Masking**: Header and parameter randomization
- **TLS Fingerprint**: Custom TLS fingerprint implementation
- **WebSocket Emulation**: Real WebSocket traffic simulation
- **reCAPTCHA v3 Bypass**: Score manipulation techniques

## Docker Deployment

### Build Image
```bash
docker build -t cookieflow-iprotator .
```

### Run Container
```bash
docker run -d \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/config:/app/config \
  -e LUMINATI_API_KEY=your_key \
  cookieflow-iprotator
```

## Monitoring

The system includes comprehensive monitoring:

- **Detection Analyzer**: Real-time detection risk calculation
- **Ban Detector**: Early ban detection through pattern analysis
- **Quality Monitor**: Download success rate tracking
- **Performance Tracker**: System performance metrics

Access statistics:
```python
stats = manager.get_stats()
print(stats)
```

## Best Practices

1. **Start Conservative**: Begin with low request rates and gradually increase
2. **Monitor Detection Risk**: Adjust rotation strategy based on risk levels
3. **Use Residential Proxies**: Higher quality proxies reduce detection risk
4. **Rotate Fingerprints**: Use different fingerprints for each session
5. **Respect Rate Limits**: Don't exceed reasonable request rates
6. **Monitor Logs**: Regularly check logs for detection patterns

## Troubleshooting

### Common Issues

**Cookies not generating:**
- Check proxy connectivity
- Verify browser installation
- Check logs for errors

**High detection rate:**
- Increase delays between requests
- Rotate proxies more frequently
- Use residential proxies
- Adjust fingerprint settings

**Download failures:**
- Verify proxy is working
- Check cookie freshness
- Review yt-dlp error messages

## Security Considerations

- All sensitive data (cookies, API keys) encrypted at rest
- Browser instances run in isolated containers
- Automatic cleanup of browser artifacts
- Comprehensive audit logging
- Respectful rate limiting

## Contributing

Contributions are welcome! Please read the contributing guidelines first.

## License

[Specify your license here]

## Disclaimer

This tool is for educational and research purposes only. Users are responsible for complying with terms of service of websites they interact with. The authors are not responsible for misuse of this software.

## Support

For issues and questions:
- Check the troubleshooting guide
- Review example scripts
- Open an issue on GitHub

## Roadmap

- [ ] Kubernetes deployment manifests
- [ ] Grafana/Prometheus dashboards
- [ ] Additional proxy provider integrations
- [ ] Enhanced CAPTCHA solving
- [ ] Machine learning-based detection evasion

