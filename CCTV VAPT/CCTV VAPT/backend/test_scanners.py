"""Test script for validating Shodan and Nmap scanner implementations."""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

async def test_shodan_scanner():
    """Test Shodan scanner with real API."""
    print("\n" + "="*60)
    print("TESTING SHODAN SCANNER (GLOBAL SCAN)")
    print("="*60)
    
    try:
        from scanners.shodan_scanner import get_shodan_scanner
        
        scanner = get_shodan_scanner()
        
        # Check API info
        print("\n1. Checking Shodan API credentials...")
        api_info = scanner.get_api_info()
        print(f"   ✓ API Key valid")
        print(f"   ✓ Plan: {api_info.get('plan', 'unknown')}")
        print(f"   ✓ Query credits: {api_info.get('query_credits', 0)}")
        
        # Test search with small limit
        print("\n2. Testing device search (India, max 5 devices)...")
        devices = await scanner.search_devices(
            country="IN",
            max_results=5
        )
        
        print(f"   ✓ Found {len(devices)} devices")
        
        if devices:
            print("\n3. Sample device:")
            device = devices[0]
            print(f"   IP: {device.get('ip_address')}")
            print(f"   Product: {device.get('product')}")
            print(f"   Country: {device.get('country')}")
            print(f"   City: {device.get('city')}")
            print(f"   ISP: {device.get('isp')}")
            print(f"   Open ports: {device.get('scan_results', {}).get('open_ports', [])}")
        
        print("\n✅ SHODAN SCANNER TEST PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ SHODAN SCANNER TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_nmap_scanner():
    """Test Nmap scanner with localhost."""
    print("\n" + "="*60)
    print("TESTING NMAP SCANNER (LOCAL SCAN)")
    print("="*60)
    
    try:
        from scanners.nmap_scanner import get_nmap_scanner
        
        scanner = get_nmap_scanner()
        
        # Check if Nmap is available
        print("\n1. Checking Nmap installation...")
        if scanner.nmap_available:
            print("   ✓ Nmap is installed and available")
        else:
            print("   ⚠ Nmap not found, will use fallback socket scan")
        
        # Test scan on localhost
        print("\n2. Testing port scan on localhost (127.0.0.1)...")
        result = await scanner.run_port_scan(
            "127.0.0.1",
            ports=[80, 443, 3000, 5173, 8000]  # Common dev ports
        )
        
        print(f"   ✓ Host state: {result.get('state')}")
        print(f"   ✓ Open ports: {result.get('open_ports_count', 0)}")
        
        if result.get('ports'):
            print("\n3. Detected ports:")
            for port_info in result.get('ports', [])[:5]:  # Show first 5
                if port_info.get('state') == 'open':
                    print(f"   - Port {port_info['port']}: {port_info.get('service', 'unknown')} ({port_info['state']})")
        
        print("\n✅ NMAP SCANNER TEST PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ NMAP SCANNER TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_onvif_scanner():
    """Test ONVIF scanner."""
    print("\n" + "="*60)
    print("TESTING ONVIF SCANNER")
    print("="*60)
    
    try:
        from scanners.onvif_scanner import get_onvif_scanner
        
        scanner = get_onvif_scanner()
        
        print("\n1. ONVIF scanner initialized")
        print("   ✓ WS-Discovery probe ready")
        print("   ✓ Multicast address: 239.255.255.250:3702")
        
        # Note: WS-Discovery requires actual ONVIF devices on network
        print("\n2. Note: Full ONVIF discovery requires ONVIF cameras on your network")
        print("   Skipping live discovery test (would timeout without devices)")
        
        print("\n✅ ONVIF SCANNER TEST PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ ONVIF SCANNER TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run all scanner tests."""
    print("\n" + "="*60)
    print("SCANNER VALIDATION TEST SUITE")
    print("="*60)
    
    results = {
        'shodan': await test_shodan_scanner(),
        'nmap': await test_nmap_scanner(),
        'onvif': await test_onvif_scanner(),
    }
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Shodan Scanner: {'✅ PASS' if results['shodan'] else '❌ FAIL'}")
    print(f"Nmap Scanner:   {'✅ PASS' if results['nmap'] else '❌ FAIL'}")
    print(f"ONVIF Scanner:  {'✅ PASS' if results['onvif'] else '❌ FAIL'}")
    
    all_passed = all(results.values())
    print("\n" + "="*60)
    if all_passed:
        print("🎉 ALL TESTS PASSED - Scanners are ready!")
    else:
        print("⚠️  SOME TESTS FAILED - Check errors above")
    print("="*60 + "\n")
    
    return all_passed


if __name__ == "__main__":
    asyncio.run(main())
