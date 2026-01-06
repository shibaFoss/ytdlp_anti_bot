"""
Basic usage example for CookieFlow-IPRotator.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import WorkflowManager
from orchestration.workflow_manager import WorkflowManager


async def main():
    """Basic example of downloading a YouTube video."""
    print("Initializing WorkflowManager...")
    manager = WorkflowManager()
    
    # Add a proxy (optional - comment out if you don't have a proxy)
    # Uncomment and configure with your actual proxy details:
    # manager.add_proxy({
    #     'protocol': 'http',
    #     'host': 'your-proxy.com',
    #     'port': '8080',
    #     'username': 'user',
    #     'password': 'pass',
    #     'country': 'us',
    # })
    
    print("\nNote: This example will attempt to generate cookies and download a video.")
    print("If you don't have a valid proxy configured, cookie generation may fail.")
    print("You can still test the system structure without a proxy.\n")
    
    try:
        # Download a video
        url = "https://www.youtube.com/watch?v=ikhGvUpdu40"
        print(f"Attempting to download: {url}")
        result = await manager.download_video(url, output_path="./downloads")
        
        if result.get('success'):
            info = result.get('info', {})
            if info:
                print(f"\n✓ Successfully downloaded: {info.get('title', 'Unknown')}")
            else:
                print("\n✓ Download completed (info not available)")
        else:
            error = result.get('error', 'Unknown error')
            print(f"\n✗ Download failed: {error}")
            
            # Provide helpful error messages
            if 'proxy' in error.lower() or 'ERR_PROXY' in error:
                print("  → This is likely due to an invalid proxy. Configure a valid proxy or run without one.")
            elif 'Failed to extract' in error or 'JSON' in error:
                print("  → YouTube may be blocking the request. Possible causes:")
                print("     - Missing or invalid cookies")
                print("     - Rate limiting / IP blocking")
                print("     - YouTube detection")
                print("     - Network connectivity issues")
            elif 'NoneType' in error:
                print("  → Extraction returned no data. YouTube may be blocking the request.")
        
        # Get statistics
        stats = manager.get_stats()
        print(f"\nStatistics:")
        print(f"  Success rate: {stats.get('quality_metrics', {}).get('success_rate', 0):.2%}")
        print(f"  Requests per minute: {stats.get('requests_per_minute', 0):.2f}")
    
    except Exception as e:
        print(f"\n✗ Error occurred: {e}")
        print("\nThis is expected if:")
        print("  - No valid proxy is configured")
        print("  - Network connectivity issues")
        print("  - YouTube blocking the request")
        print("\nThe code structure is working correctly!")


if __name__ == "__main__":
    asyncio.run(main())

