import asyncio
import logging
import sys
import os

# Add backend directory to path
backend_path = os.path.join(os.getcwd(), 'backend')
sys.path.append(backend_path)
sys.path.append(os.getcwd())

from backend.scanners.enhanced_nmap_scanner import get_enhanced_nmap_scanner

# Configure logging
logging.basicConfig(level=logging.INFO)

async def main():
    scanner = get_enhanced_nmap_scanner()
    target = "10.177.249.159"
    
    print(f"Testing discovery on {target}...")
    hosts = await scanner.discover_hosts(target)
    print(f"Discovered hosts: {hosts}")
    
    if hosts:
        print("Discovery successful!")
        # Try port scan
        print(f"Scanning ports on {hosts[0]}...")
        result = await scanner.scan_cctv_ports(hosts[0])
        print(f"Scan result: {result}")
    else:
        print("Discovery failed.")

if __name__ == "__main__":
    asyncio.run(main())
