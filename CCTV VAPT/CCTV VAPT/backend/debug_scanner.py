import asyncio
import logging
import sys
import os

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scanners.enhanced_nmap_scanner import EnhancedNmapScanner

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

async def test_scanner():
    print("Initializing Scanner...")
    scanner = EnhancedNmapScanner()
    
    target = "10.188.26.0/24"
    print(f"Scanning target: {target}")
    
    hosts = await scanner.discover_hosts(target)
    print(f"Discovered Hosts: {hosts}")
    
    if hosts:
        print(f"Success! Found {len(hosts)} hosts. Testing connectivity with socket (fallback)...")
        for host in hosts:
            print(f"Scanning ports on {host}...")
            # Force fallback scan by calling it directly
            port_result = await scanner._fallback_scan(host, scanner.CCTV_PORTS)
            print(f"Host: {host}, Open Ports: {port_result.get('open_ports_count', 0)}")
            if port_result.get('open_ports_count', 0) > 0:
                print(f"  Ports: {port_result.get('ports')}")
    else:
        print("Failure! No hosts found.")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    asyncio.run(test_scanner())
