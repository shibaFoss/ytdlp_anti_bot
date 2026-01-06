# Troubleshooting Guide

## Common Issues

### Cookies Not Generating

**Symptoms:**
- Cookie generation fails
- Browser automation errors

**Solutions:**
1. Check proxy connectivity
2. Verify Playwright browsers are installed: `playwright install chromium`
3. Check browser binary path
4. Review logs for specific errors
5. Try running in non-headless mode for debugging

### High Detection Rate

**Symptoms:**
- Frequent bans
- CAPTCHA challenges
- 403/429 errors

**Solutions:**
1. Increase delays between requests
2. Rotate proxies more frequently
3. Use residential proxies instead of datacenter
4. Adjust fingerprint settings
5. Reduce request rate
6. Use different user agents

### Download Failures

**Symptoms:**
- yt-dlp errors
- Video download fails

**Solutions:**
1. Verify proxy is working
2. Check cookie freshness
3. Review yt-dlp error messages
4. Try different video format
5. Check network connectivity

### Proxy Connection Issues

**Symptoms:**
- Proxy connection timeouts
- Invalid proxy errors

**Solutions:**
1. Verify proxy credentials
2. Check proxy server status
3. Test proxy manually
4. Try different proxy provider
5. Check firewall rules

## Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Getting Help

1. Check logs in `data/logs/`
2. Review error messages
3. Check proxy and cookie status
4. Review configuration files

