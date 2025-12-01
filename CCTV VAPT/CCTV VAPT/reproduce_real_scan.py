import asyncio
import logging
import sys
import os
import json

# Add backend directory to path
backend_path = os.path.join(os.getcwd(), 'backend')
sys.path.append(backend_path)
sys.path.append(os.getcwd())

from backend.scanners.enhanced_nmap_scanner import get_enhanced_nmap_scanner
from backend.modules.real_network_scanner import get_real_network_scanner

# Configure logging
logging.basicConfig(level=logging.INFO)

async def main():
    scanner = get_real_network_scanner()
    target = "10.177.249.159"
    scan_id = "test-scan-id"
    
    print(f"Testing real scan on {target}...")
    
    # Mock websocket callback
    async def mock_callback(data):
        print(f"Callback: {data.get('stage')} - {data.get('progress')}%")
    
    results = await scanner.run_real_scan(target, scan_id, mock_callback)
    
    print("\nScan Results:")
    print(json.dumps(results, indent=2, default=str))

if __name__ == "__main__":
    asyncio.run(main())
