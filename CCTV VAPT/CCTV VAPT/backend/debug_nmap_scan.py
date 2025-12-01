import asyncio
import logging
import sys
import time
import os

# Add current directory to path to allow imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from scanners.enhanced_nmap_scanner import EnhancedNmapScanner

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_scan():
    target_ip = "10.177.249.159" # Or 192.168.55.103 based on user input
    scanner = EnhancedNmapScanner()
    
    print(f"Starting comprehensive scan on {target_ip}...")
    start_time = time.time()
    
    # Run scan with service_detection=True to trigger NSE scripts
    result = await scanner.scan_cctv_ports(target_ip, service_detection=True)
    
    duration = time.time() - start_time
    print(f"Scan completed in {duration:.2f} seconds")
    
    if result:
        print(f"Status: {result.get('state')}")
        print(f"Open Ports: {result.get('open_ports_count')}")
        print(f"Vulnerabilities Found: {len(result.get('vulnerabilities', []))}")
        for vuln in result.get('vulnerabilities', []):
            print(f" - {vuln.get('cve_id')}: {vuln.get('description')}")
            
        print("\nFull Result Keys:", result.keys())
        if result.get('ports'):
            print("\nPort Details:")
            for port in result['ports']:
                print(f"Port {port['port']}: {port['service']} - Scripts: {list(port.get('scripts', {}).keys())}")
    else:
        print("Scan returned None")

if __name__ == "__main__":
    # if sys.platform == 'win32':
    #     asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(test_scan())
