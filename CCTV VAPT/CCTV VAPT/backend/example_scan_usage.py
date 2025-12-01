"""
Example: How to use the fixed Global and Local scan systems

This demonstrates the corrected scan functionality that now returns
real device counts instead of mock data.
"""

import asyncio
import httpx


async def example_global_scan():
    """Example: Global scan using Shodan API"""
    print("\n" + "="*60)
    print("EXAMPLE: Global Scan (Shodan)")
    print("="*60)
    
    # API endpoint
    url = "http://localhost:8000/api/scan/orchestrated"
    
    # Request payload for global scan
    payload = {
        "mode": "global",
        "country": "IN",  # India
        "max_devices": 50,
        "scan_type": "full"
    }
    
    print(f"\nRequest: POST {url}")
    print(f"Payload: {payload}")
    print("\nScanning... (this may take 30-60 seconds)")
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(url, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"\n✅ Scan completed successfully!")
            print(f"\nSummary:")
            print(f"  Total devices: {result['summary']['total_devices']}")
            print(f"  Vulnerable: {result['summary']['vulnerable_devices']}")
            print(f"  Critical findings: {result['summary']['critical_findings']}")
            print(f"  High risk: {result['summary']['high_risk_devices']}")
            
            # Show first 3 devices
            print(f"\nFirst 3 devices:")
            for i, device in enumerate(result['devices'][:3], 1):
                print(f"\n  Device {i}:")
                print(f"    IP: {device['ip_address']}")
                print(f"    Product: {device['product']}")
                print(f"    Location: {device['city']}, {device['country']}")
                print(f"    ISP: {device['isp']}")
                print(f"    Open ports: {device['scan_results']['open_ports']}")
        else:
            print(f"\n❌ Scan failed: {response.status_code}")
            print(response.text)


async def example_local_scan():
    """Example: Local scan using Nmap"""
    print("\n" + "="*60)
    print("EXAMPLE: Local Scan (Nmap)")
    print("="*60)
    
    # API endpoint
    url = "http://localhost:8000/api/scan/orchestrated"
    
    # Request payload for local scan
    payload = {
        "mode": "local",
        "ip_range": "192.168.1.0/24",  # Your local network
        "max_devices": 20,
        "scan_type": "full"
    }
    
    print(f"\nRequest: POST {url}")
    print(f"Payload: {payload}")
    print("\nScanning... (this may take 2-5 minutes for /24 subnet)")
    
    async with httpx.AsyncClient(timeout=300.0) as client:
        response = await client.post(url, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"\n✅ Scan completed successfully!")
            print(f"\nSummary:")
            print(f"  Total devices found: {result['summary']['total_devices']}")
            print(f"  Vulnerable: {result['summary']['vulnerable_devices']}")
            
            # Show all devices
            print(f"\nDiscovered devices:")
            for i, device in enumerate(result['devices'], 1):
                print(f"\n  Device {i}:")
                print(f"    IP: {device['ip_address']}")
                print(f"    Product: {device['product']}")
                print(f"    OS: {device['os']}")
                print(f"    Open ports: {device['scan_results']['open_ports']}")
                if device['scan_results'].get('onvif_detected'):
                    print(f"    ONVIF: Detected ({device['scan_results']['onvif_auth']} auth)")
        else:
            print(f"\n❌ Scan failed: {response.status_code}")
            print(response.text)


async def example_filtered_scan():
    """Example: Filtered scan for specific vendor"""
    print("\n" + "="*60)
    print("EXAMPLE: Filtered Scan (Hikvision cameras in US)")
    print("="*60)
    
    url = "http://localhost:8000/api/scan/orchestrated"
    
    payload = {
        "mode": "global",
        "country": "US",
        "vendor": "Hikvision",
        "max_devices": 30,
        "scan_type": "full"
    }
    
    print(f"\nRequest: POST {url}")
    print(f"Payload: {payload}")
    print("\nScanning...")
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(url, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"\n✅ Found {result['summary']['total_devices']} Hikvision cameras in US")
            
            # Show device distribution
            cities = {}
            for device in result['devices']:
                city = device.get('city', 'Unknown')
                cities[city] = cities.get(city, 0) + 1
            
            print(f"\nCity distribution:")
            for city, count in sorted(cities.items(), key=lambda x: x[1], reverse=True)[:5]:
                print(f"  {city}: {count} devices")
        else:
            print(f"\n❌ Scan failed: {response.status_code}")


async def main():
    """Run examples"""
    print("\n" + "="*70)
    print("SCAN SYSTEM USAGE EXAMPLES")
    print("="*70)
    print("\nNOTE: Make sure the backend is running (uvicorn app:app --reload)")
    print("Press Ctrl+C to skip any example\n")
    
    try:
        # Example 1: Global scan
        await example_global_scan()
        
        # Example 2: Local scan
        # await example_local_scan()
        
        # Example 3: Filtered scan
        # await example_filtered_scan()
        
    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user")
    except httpx.ConnectError:
        print("\n❌ ERROR: Cannot connect to backend")
        print("   Make sure the backend is running:")
        print("   cd backend && uvicorn app:app --reload")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("\n🔍 Scan System Examples")
    print("="*70)
    print("\nThese examples demonstrate the FIXED scan system:")
    print("  ✓ Global scan returns REAL device counts (not 1)")
    print("  ✓ Local scan uses REAL Nmap (not random data)")
    print("  ✓ All data comes from actual API/network scans")
    print("\nUncomment examples in main() to test different scenarios")
    print("="*70)
    
    asyncio.run(main())
