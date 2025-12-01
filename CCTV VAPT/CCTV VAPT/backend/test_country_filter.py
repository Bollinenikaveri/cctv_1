"""Test the updated Shodan scanner with country filter."""

import os
import sys
import asyncio
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from scanners.shodan_scanner import get_shodan_scanner

async def test_country_filter():
    """Test Shodan scanner with country name conversion."""
    scanner = get_shodan_scanner()
    
    print("Testing country filter with 'India'...")
    
    # Test search with country name
    devices = await scanner.search_devices(
        country="India",
        max_results=10
    )
    
    print(f"\n✅ Found {len(devices)} devices in India")
    
    if devices:
        print("\nFirst 3 devices:")
        for i, device in enumerate(devices[:3], 1):
            print(f"\n{i}. {device['ip_address']}:{device['port']}")
            print(f"   Product: {device['product']}")
            print(f"   Location: {device['city']}, {device['country']}")
            print(f"   ISP: {device['isp']}")
    
    return devices

if __name__ == "__main__":
    devices = asyncio.run(test_country_filter())
    print(f"\n✅ Test complete: {len(devices)} devices found")
